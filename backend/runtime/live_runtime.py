"""An engine that is only listened to (D104): frames come from a CAN bus, not from the simulator of this process.

Everything after the source is the code the simulator uses (EngineRuntime.ingest). What differs:
  - "normal" is learned from the engine's own first healthy frames (its ground run-up), received over the bus. Until then the certified
    limits are watched, but nothing is compared with the twin;
  - time is the engine's clock;
  - when the bus goes quiet the readings are withdrawn (NO DATA), never held or repeated;
  - faults, levers and engine commands belong to the engine: asking for them here is refused."""
from __future__ import annotations

import copy
import logging
import os
import threading
from collections import Counter
from types import SimpleNamespace
from typing import Any, Dict, List, Optional

from backend.core.frame import Frame, TruthRecord
from backend.detect import ResidualDetector
from backend.detect.sensor_fdi import SensorFDI
from backend.runtime.engine_runtime import EngineRuntime, Tick
from backend.sources.live_link import LiveLink

logger = logging.getLogger("anumaan.live")
LEARNED_SCALARS = ("throttle", "alt", "oat", "rpm", "map_kpa", "coolant_t", "gearbox_t", "oil_p", "oil_t", "fuel_flow", "fuel_p",
                   "rail_p", "bus_v", "batt_i", "ign_cmd")
WAITING, LEARNING, LIVE, STALE = "WAITING", "LEARNING", "LIVE", "STALE"


class EngineOwnsControls(RuntimeError):
    """A command for an engine that is only listened to."""


def live_engine(settings: Dict[str, Any]) -> Optional[str]:
    """The engine id in the environment, or None: the live link is off by default."""
    return os.environ.get(settings["live_link"]["engine_env"], "").strip() or None


class LiveEngineRuntime(EngineRuntime):
    def __init__(self, engine_config_id: str, seed: int, warmup_ticks: int, settings: Dict[str, Any], link: Optional[LiveLink] = None) -> None:
        super().__init__(engine_config_id, seed=seed, tail_id=f"LIVE-{engine_config_id}", warmup_ticks=warmup_ticks, data_source="DIRECT")
        self.data_source = "LIVE"
        self._last_t = 0.0
        self.source = SimpleNamespace(now=lambda: self._last_t, faults=[])          # the engine's clock; there is no plant here
        self.link = link or LiveLink(engine_config_id, self.cfg.cylinder_count, self.tail_id, settings["live_link"])
        self._healthy: List[Frame] = []
        self._fitting: Optional[threading.Thread] = None
        self.learn_error: Optional[str] = None

    # ---- lifecycle ---------------------------------------------------------------------------------------------------
    def calibrate(self) -> None:
        """Nothing to run up: start listening. The twin is calibrated on what the engine sends (learn)."""
        self.link.start()
        self.ready = True

    def ensure_heavy(self) -> None:
        """The tier-1 readout is trained on simulated faults of a simulated tail; it is not used on a live engine."""

    def learn(self) -> None:
        """Learn "normal" again from the next healthy frames (after maintenance, or when listening began in mid-flight)."""
        with self._lock:
            self._healthy, self.detector, self.isolator, self.trends, self.learn_error = [], None, None, None, None
            self._reset_inference()

    @staticmethod
    def _missing(f: Frame) -> frozenset:
        have = f.channels()
        return frozenset([n for n in LEARNED_SCALARS if getattr(f, n) is None]
                         + [f"{p}_{i}" for p in ("cht", "egt") for i in range(1, len(getattr(f, p)) + 1) if have.get(f"{p}_{i}") is None])

    def _fit(self, frames: List[Frame]) -> None:
        # a lost message leaves holes in single frames; those are left out. A reading this engine never sends is no hole
        usual = Counter(map(self._missing, frames)).most_common(1)[0][0]
        frames = [f for f in frames if self._missing(f) == usual]
        try:
            fdi = SensorFDI(self.engine_id)
            fdi.learn(frames)
            detector = ResidualDetector.calibrate(frames, alpha=0.01)
        except ValueError as exc:                                   # for example a channel that never arrived
            logger.warning("%s: cannot learn from these frames: %s", self.engine_id, exc)
            with self._lock:
                self._healthy, self.learn_error = [], str(exc)
            return
        self.install_calibration(detector, fdi)
        self._reset_inference()
        self.learn_error = None

    # ---- frames ------------------------------------------------------------------------------------------------------
    def tick(self, heavy: bool = False) -> Tick:
        with self._lock:
            out: Optional[Tick] = None
            for frame in self.link.take():
                if frame.t < self._last_t:                          # the engine's clock went back: it was restarted
                    self._reset_inference()
                self._last_t = frame.t
                self._learn_from(frame)
                if self.recorder is not None:
                    self.recorder.add_frame(frame)
                out = self.ingest(frame, TruthRecord(t=frame.t, origin="LIVE"))
                self.ticks_since_calibration += 1
                if self.recorder is not None:
                    self.recorder.add_tick(out)
            if out is None:
                out = self.buffer[-1] if self.buffer and not self.link.stale else self._no_data()
            out.link = self.link_state()
            return out

    def _learn_from(self, frame: Frame) -> None:
        if self.detector is not None or (self._fitting is not None and self._fitting.is_alive()):
            return
        if frame.engine_state in (None, "RUNNING"):
            self._healthy.append(copy.deepcopy(frame))              # ingest marks its frame; learning needs it as received
        if len(self._healthy) >= self._warmup_ticks:
            frames, self._healthy = self._healthy, []
            self._fitting = threading.Thread(target=self._fit, args=(frames,), daemon=True, name=f"learn-{self.engine_id}")
            self._fitting.start()

    def _no_data(self) -> Tick:
        n = self.cfg.cylinder_count
        return Tick(engine_id=self.engine_id, truth=TruthRecord(t=self._last_t, origin="LIVE"), detection=None, heavy=None,
                    frame=Frame(t=self._last_t, source="CAN", engine_config_id=self.engine_id, tail_id=self.tail_id, cht=[None] * n, egt=[None] * n))

    def link_state(self) -> Dict[str, Any]:
        link, age = self.link, self.link.age_s()
        state = WAITING if age is None else STALE if link.stale else LIVE if self.detector is not None else LEARNING
        fitting = self._fitting is not None and self._fitting.is_alive()
        return {"state": state, "age_s": None if age is None else round(age, 1), "frames": link.frames, "incomplete": link.incomplete,
                "learned_frames": self._warmup_ticks if self.detector is not None or fitting else len(self._healthy),
                "needed_frames": self._warmup_ticks, "simulated_engine": link.simulated, "bus_alerts": len(link.ids.alerts),
                "error": self.learn_error}

    # ---- commands belong to the engine ---------------------------------------------------------------------------------
    def _refuse(self, *_a: Any, **_k: Any) -> Any:
        raise EngineOwnsControls("This engine is only listened to. Faults, levers and engine commands are set on the engine itself.")

    set_levers = inject_fault = apply_fault = engine_command = clear_faults = start_mission = set_sensor_fault = _refuse

    def set_data_source(self, source: str) -> None:
        """The hub switches the simulated engines between DIRECT and CAN; a live engine has one source."""
