"""The engine side of the live link (D104): a simulated engine in its own program that sends its readings on the CAN bus.

It stands in for a real engine control unit. The application only listens (start the server with ANUMAAN_LIVE_ENGINE=<engine>).
Order: 1. start the server, 2. start this program. It begins with a healthy run-up (the 14 calibration points), from which the
application learns what is normal, and then cruises. Type commands while it runs:
    lever 80 | altitude 12000 | oat -10 | fault F23 1.0 | fault F05 0.8 3 (cylinder) | sensor S02 oil_t 1.0 | clear | runup | stop | quit

Usage: python scripts/live/engine_side.py rotax_912is [--rate 20] [--seed 1101] [--at "1200:fault F23 1.0"] [--seconds N]
--rate: frames per wall second; each frame is one engine second, so 1 is real time."""
import argparse
import queue
import sys
import threading
import time
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from backend.runtime.engine_runtime import _WARM_SCHEDULE, WARMUP_TICKS      # noqa: E402
from backend.runtime.hub import load_runtime_settings                       # noqa: E402
from backend.sources import PlantSource                                     # noqa: E402
from backend.sources.live_link import LiveCodec                             # noqa: E402

DWELL_S, CRUISE = 30, (70.0, 8000.0, 10.0)


class EngineSide:
    def __init__(self, engine: str, seed: int, send) -> None:
        self.plant, self.codec, self.send = PlantSource(engine, seed=seed), LiveCodec(), send
        self.op, self.n, self.runup_left = list(CRUISE), 0, WARMUP_TICKS + 2 * DWELL_S

    def command(self, line: str) -> bool:
        """One typed command; False = quit."""
        w = line.split()
        if not w:
            return True
        if w[0] in ("lever", "altitude", "oat"):
            self.op[("lever", "altitude", "oat").index(w[0])] = float(w[1])
        elif w[0] == "fault":
            self.plant.apply(SimpleNamespace(fault_id=w[1], cylinder=int(w[3]) if len(w) > 3 else None, channel=None,
                                             severity=float(w[2]), ramp_s=30.0, t0_s=self.plant.now()))
        elif w[0] == "sensor":
            self.plant.apply(SimpleNamespace(fault_id=w[1], cylinder=None, channel=w[2], severity=float(w[3]), ramp_s=30.0, t0_s=self.plant.now()))
        elif w[0] == "clear":
            self.plant.clear_faults()
            if self.plant.has_failed:
                self.plant.reset()
        elif w[0] == "runup":
            self.runup_left = WARMUP_TICKS + 2 * DWELL_S
        elif w[0] == "stop":
            self.plant.stop()
        elif w[0] == "quit":
            return False
        else:
            print(f"unknown command {w[0]!r}")
        return True

    def step(self):
        """One engine second: run, measure, send the message set."""
        op = self.op
        if self.runup_left > 0:
            op = _WARM_SCHEDULE[(self.n // DWELL_S) % len(_WARM_SCHEDULE)]
            self.runup_left -= 1
        frame, _truth = self.plant.step(1.0, throttle_pct=op[0], altitude_ft=op[1], oat_c=op[2])     # the truth stays on this side
        for msg, data in self.codec.encode(frame, self.n, simulated=True):
            self.send(msg.frame_id, data)
        self.n += 1
        return frame


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("engine")
    ap.add_argument("--rate", type=float, default=20.0)
    ap.add_argument("--seed", type=int, default=1101)
    ap.add_argument("--at", action="append", default=[], help='"<engine second>:<command>"')
    ap.add_argument("--seconds", type=int, default=None)
    a = ap.parse_args()
    import can
    cfg = load_runtime_settings()["live_link"]
    bus = can.Bus(interface=cfg["interface"], channel=cfg["channel"])
    side = EngineSide(a.engine, a.seed, lambda i, d: bus.send(can.Message(arbitration_id=i, is_extended_id=True, data=d)))
    timed = sorted((int(s.partition(":")[0]), s.partition(":")[2]) for s in a.at)
    typed: "queue.Queue[str]" = queue.Queue()
    threading.Thread(target=lambda: [typed.put(line) for line in sys.stdin], daemon=True).start()
    print(f"{a.engine}, seed {a.seed}: healthy run-up of {side.runup_left} engine seconds, then cruise", flush=True)
    go, due = True, time.perf_counter()
    while go and (a.seconds is None or side.n < a.seconds):
        while timed and side.n >= timed[0][0]:
            print(f"t={side.n} {timed[0][1]}", flush=True)
            go = side.command(timed.pop(0)[1]) and go
        while not typed.empty():
            try:
                go = side.command(typed.get()) and go
            except (IndexError, ValueError, KeyError) as exc:
                print(f"not understood: {exc}")
        f = side.step()
        if side.n % 200 == 0:
            print(f"t={f.t:.0f} s rpm {f.rpm:.0f} {f.engine_state}", flush=True)
        due += 1.0 / a.rate
        time.sleep(max(0.0, due - time.perf_counter()))
    bus.shutdown()


if __name__ == "__main__":
    main()
