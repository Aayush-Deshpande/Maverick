"""Record the first lessons of the fly-inspired fault memory (backend/diagnose/fly_memory.py, D92).

Evidence class: SIMULATION. For every engine fault, and an offset of every sensor, the runtime runs as in the app until
the fault has developed. The averaged residual the isolator saw is kept at four moments of the second half of the alarm.
Two recordings per fault, on tails and flight conditions that no evaluation uses.

Run: python scripts/diagnose/gen_fly_lessons.py [engine_id ...]   -> configs/diagnose/fly_lessons/<engine>.json
"""
import datetime as dt
import json
import logging
import sys
import warnings
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
OUT = ROOT / "configs" / "diagnose" / "fly_lessons"
CYLINDER, WATCH_S, MOMENTS = 2, 150, 4
# tail seed, (lever %, altitude ft, outside air C), engine fault severity, seconds to settle at the condition
RECORDINGS = ((0, (60.0, 9000.0, 10.0), 1.0, 40), (2010, (45.0, 12000.0, -5.0), 0.7, 400))
SENSOR_SEVERITY = 0.6


def record(job):
    engine, fault, channel, (seed, (lever, alt, oat), severity, settle) = job
    logging.disable(logging.CRITICAL)
    import numpy as np
    from backend.runtime.engine_runtime import EngineRuntime
    rt = EngineRuntime(engine, seed=seed, warmup_ticks=600)
    rt.calibrate()
    rt.levers.set_targets(throttle_pct=lever, altitude_ft=alt, oat_c=oat, snap=True)
    for _ in range(settle):
        rt.tick(1.0)
    if channel is None:
        rt.source.inject_fault(fault, cylinder=CYLINDER, severity=severity, ramp_sec=30)
    else:
        rt.source.inject_fault(fault, channel=channel, severity=SENSOR_SEVERITY, ramp_sec=10)
    seen = []
    for _ in range(WATCH_S):
        t = rt.tick(1.0)
        d = t.detection
        if d and (d.confirmed or (d.drift or {}).get("alarm") or (d.novelty or {}).get("alarm")) and rt.isolator.zbar is not None:
            seen.append(rt.isolator.zbar.copy())
    half = seen[len(seen) // 2:]
    keep = [half[i] for i in np.unique(np.linspace(0, len(half) - 1, MOMENTS).astype(int))] if half else []
    name = channel.replace("[", "_").replace("]", "") if channel else None
    return rt.detector.cal.channel_names(), {"fault_id": fault, "channel": name, "z": [[round(float(v), 1) for v in z] for z in keep]}


def main(engines) -> None:
    from backend.runtime.engine_runtime import EngineRuntime
    from backend.sim.source import registry
    from backend.status.evaluator import frame_readings
    OUT.mkdir(parents=True, exist_ok=True)
    for engine in engines:
        rt = EngineRuntime(engine, seed=0, warmup_ticks=30)
        frame = rt.source.step(1.0, throttle_pct=60, altitude_ft=9000, oat_c=10)[0]
        sensors = [n for n, v in frame_readings(frame).items() if v is not None]
        what = [(f.id, None) for f in registry().applicable(rt.cfg) if f.kind != "SENSOR"] + [("S02", c) for c in sensors]
        jobs = [(engine, f, c, r) for r in RECORDINGS for f, c in what]
        with ProcessPoolExecutor(10) as pool:
            results = list(pool.map(record, jobs))
        lessons = [lesson for _, lesson in results if lesson["z"]]
        doc = {"schema": "fly_lessons/1", "engine_id": engine, "status": "CALIBRATED",
               "ref": "scripts/diagnose/gen_fly_lessons.py on the backend/sim plant (SIMULATION evidence class)",
               "date": dt.date.today().isoformat(), "location_cylinder": CYLINDER, "channels": results[0][0], "lessons": lessons}
        (OUT / f"{engine}.json").write_text(json.dumps(doc, separators=(",", ":")) + "\n", encoding="utf-8")
        print(engine, len(lessons), "lessons")


if __name__ == "__main__":
    from backend.physics.engine_config import available_engines
    main(sys.argv[1:] or available_engines())
