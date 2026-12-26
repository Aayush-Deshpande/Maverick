"""Listen to an engine on a CAN bus (D104). The engine is another program or a real engine control unit; this side never sends.

A listener thread collects messages. The closing message completes a set: the messages that carry the same counter become one Frame,
stamped with the ENGINE's clock. A message that did not arrive leaves its readings empty (None); nothing is repeated or filled in.
Libraries: python-can 4.6 (can.Bus, udp_multicast needs msgpack; https://python-can.readthedocs.io/en/stable/), cantools 45.2."""
from __future__ import annotations

import json
import threading
import time
from collections import deque
from pathlib import Path
from typing import Any, Callable, Deque, Dict, List, Optional, Tuple

from backend.core.frame import Frame
from backend.security.can_ids import CANIntrusionDetector
from backend.sources.can_link import ROOT, _get, _Sig

LIVE_MAP = ROOT / "configs" / "can" / "channel_map_live.json"
RECV_TIMEOUT_S = 0.2
COUNTER_MODULO = 16


class LiveCodec:
    """Frame <-> message set, by the DBC and the channel map (both exchangeable for another engine's)."""

    def __init__(self, map_path: Path = LIVE_MAP) -> None:
        import cantools
        self.map = json.loads(map_path.read_text(encoding="utf-8"))
        self.db = cantools.database.load_file(str(ROOT / self.map["dbc"]))
        self.sigs = [_Sig(path, self.db.get_message_by_name(m), self.db.get_message_by_name(m).get_signal_by_name(s))
                     for path, (m, s) in self.map["signals"].items()]
        self.counter = self.map["counter_signal"]
        self.closing = self.db.get_message_by_name(self.map["closing_message"])
        self.known = {m.frame_id: m for m in self.db.messages}

    def encode(self, frame: Frame, counter: int, simulated: bool) -> List[Tuple[Any, bytes]]:
        """The engine side: one frame as its message set, the closing message last."""
        extra = {tuple(self.map["engine_signal"]): self.map["engines"].index(frame.engine_config_id),
                 tuple(self.map["simulated_signal"]): int(simulated)}
        if frame.engine_state in self.map["states"]:
            extra[tuple(self.map["state_signal"])] = self.map["states"].index(frame.engine_state)
        out = []
        for msg in sorted(self.db.messages, key=lambda m: m is self.closing):
            raw = {s.name: (1 << (s.length - 1)) - 1 if s.is_signed else (1 << s.length) - 1 for s in msg.signals}
            raw.update({s.signal.name: s.raw(_get(frame, s.path)) for s in self.sigs if s.message is msg})
            raw.update({name: v for (m, name), v in extra.items() if m == msg.name})
            raw[self.counter] = counter % COUNTER_MODULO
            out.append((msg, msg.encode(raw, scaling=False, strict=False)))
        return out

    def decode(self, data: Dict[str, bytes], n_cylinders: int, tail_id: str) -> Tuple[Frame, Optional[str], Optional[bool]]:
        """-> (frame, engine id, does the sender say it is a simulator). A missing message leaves its fields None."""
        raws = {name: self.db.get_message_by_name(name).decode(d, scaling=False, decode_choices=False) for name, d in data.items()}

        def code(key: str) -> Optional[int]:
            m, s = self.map[key]
            length = self.db.get_message_by_name(m).get_signal_by_name(s).length
            v = raws.get(m, {}).get(s)
            return None if v is None or int(v) == (1 << length) - 1 else int(v)

        vals = {s.path: s.physical(int(raws[s.message.name][s.signal.name])) if s.message.name in raws else None for s in self.sigs}
        engine, state, sim = code("engine_signal"), code("state_signal"), code("simulated_signal")
        name = self.map["engines"][engine] if engine is not None and engine < len(self.map["engines"]) else None
        lists = {p: [vals.get(f"{p}.{i}") for i in range(n_cylinders)] for p in ("cht", "egt")}
        soi, lanes = vals.get("soi_cmd.0"), vals.get("ecu_lanes_ok")
        frame = Frame(t=vals["t"], source="CAN", engine_config_id=name or "UNKNOWN", tail_id=tail_id,
                      engine_state=self.map["states"][state] if state is not None and state < len(self.map["states"]) else None,
                      soi_cmd=[] if soi is None else [soi] * n_cylinders, ecu_lanes_ok=None if lanes is None else int(lanes),
                      vibration_orders={p.partition(".")[2]: v for p, v in vals.items()
                                        if p.startswith("vibration_orders.") and v is not None}, **lists,
                      **{p: v for p, v in vals.items() if "." not in p and p not in ("t", "ecu_lanes_ok")})
        return frame, name, None if sim is None else bool(sim)


class LiveLink:
    def __init__(self, engine_id: str, n_cylinders: int, tail_id: str, settings: Dict[str, Any], bus: Any = None,
                 wall: Callable[[], float] = time.monotonic) -> None:
        self.engine_id, self.n_cylinders, self.tail_id = engine_id, n_cylinders, tail_id
        self.stale_after_s = float(settings["stale_after_s"])
        self.codec = LiveCodec()
        self.ids = CANIntrusionDetector.from_dbc(self.codec.db, self.codec.counter)
        self._wall, self._bus = wall, bus
        self._settings = settings
        self._set: Dict[str, Tuple[int, bytes]] = {}
        self._queue: Deque[Frame] = deque(maxlen=int(settings["queue_frames"]))
        self._lock = threading.Lock()
        self._stop = threading.Event()
        self._thread: Optional[threading.Thread] = None
        self._clock = 0.0
        self.last_set_at: Optional[float] = None
        self.simulated: Optional[bool] = None
        self.frames = self.incomplete = self.overflow = self.other_engine = 0

    def start(self) -> None:
        import can
        if self._bus is None:
            self._bus = can.Bus(interface=self._settings["interface"], channel=self._settings["channel"])
        self._thread = threading.Thread(target=self._listen, daemon=True, name=f"live-{self.engine_id}")
        self._thread.start()

    def _listen(self) -> None:
        while not self._stop.is_set():
            m = self._bus.recv(timeout=RECV_TIMEOUT_S)
            if m is not None:
                self.on_message(m.arbitration_id, bytes(m.data))

    def on_message(self, arb_id: int, data: bytes) -> None:
        with self._lock:
            self.ids.inspect_frame(arb_id, len(data), data, self._clock)
            msg = self.codec.known.get(arb_id)
            if msg is None or len(data) != msg.length:
                return                                              # reported by the intrusion detector, never decoded
            c = int(msg.decode(data, scaling=False, decode_choices=False)[self.codec.counter])
            self._set[msg.name] = (c, data)
            if msg is not self.codec.closing:
                return
            got = {name: d for name, (k, d) in self._set.items() if k == c}
            self._set.clear()
            frame, engine, simulated = self.codec.decode(got, self.n_cylinders, self.tail_id)
            if frame.t is None:
                self.incomplete += 1
                return                                              # without the engine's clock a set cannot be placed in time
            self._clock = frame.t
            if engine is not None and engine != self.engine_id:
                self.other_engine += 1
                return
            self.incomplete += len(got) < len(self.codec.known)
            self.overflow += len(self._queue) == self._queue.maxlen
            self.simulated = simulated if simulated is not None else self.simulated
            self.frames += 1
            self.last_set_at = self._wall()
            self._queue.append(frame)

    def take(self) -> List[Frame]:
        """Every complete frame since the last call, oldest first."""
        with self._lock:
            out = list(self._queue)
            self._queue.clear()
            return out

    def age_s(self) -> Optional[float]:
        return None if self.last_set_at is None else self._wall() - self.last_set_at

    @property
    def stale(self) -> bool:
        age = self.age_s()
        return age is None or age > self.stale_after_s

    def close(self) -> None:
        self._stop.set()
        if self._thread is not None:
            self._thread.join(timeout=2 * RECV_TIMEOUT_S + 1)
        if self._bus is not None:
            self._bus.shutdown()
