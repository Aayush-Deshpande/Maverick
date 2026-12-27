"""Does a healthy engine stay quiet? (SIMULATION, unseen tails >= 1001)

Every tail is calibrated like the live app and flies healthy for HOURS simulated hours; power, altitude and air temperature
change every 5 to 15 minutes. Counted as episodes (less than 60 s apart is one):
  shown      the status leaves GO, so the operator sees something
  internal   a confirmed alarm, slow drift or new pattern inside the detector; it only starts the diagnosis

Usage: python scripts/verify/healthy_alarms.py [engine ...]      (about 2 minutes for two engines on 12 processes)
"""
import collections
import os
import sys
import warnings
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
warnings.filterwarnings("ignore")

TAILS, HOURS, JOIN_S = range(1001, 1007), 2, 60


def one(a):
    import numpy as np

    from backend.runtime.engine_runtime import EngineRuntime
    engine, seed = a
    rt = EngineRuntime(engine, seed=seed)
    rt.calibrate()
    rng = np.random.default_rng(seed)
    left, last, episodes, status, why = 0, [-JOIN_S - 1] * 2, [0, 0], collections.Counter(), collections.Counter()
    for i in range(HOURS * 3600):
        if left == 0:
            left = int(rng.integers(300, 900))
            rt.set_levers(throttle_pct=float(rng.uniform(45, 85)), altitude_ft=float(rng.uniform(3000, 16000)),
                          oat_c=float(rng.uniform(-10, 25)))
        left -= 1
        t = rt.tick()
        d = t.detection
        level = t.status["level"] if isinstance(t.status, dict) else getattr(t.status, "level", None)
        status[str(level)] += 1
        inside = bool(d and (d.confirmed or (d.drift or {}).get("alarm") or (d.novelty or {}).get("alarm")))
        for k, on in enumerate((str(level) != "GO", inside)):
            if on:
                episodes[k] += i - last[k] > JOIN_S
                last[k] = i
        if str(level) != "GO":
            reasons = t.status["reasons"] if isinstance(t.status, dict) else t.status.reasons
            why.update({str(r["code"] if isinstance(r, dict) else r.code) for r in reasons})
    return engine, seed, episodes, status, why


if __name__ == "__main__":
    from backend.physics.engine_config import available_engines
    engines = sys.argv[1:] or sorted(available_engines())
    with ProcessPoolExecutor(min(12, os.cpu_count() or 2)) as pool:
        rows = list(pool.map(one, [(e, s) for e in engines for s in TAILS]))
    for e in engines:
        mine = [r for r in rows if r[0] == e]
        hours, (shown, inside) = HOURS * len(mine), (sum(r[2][k] for r in mine) for k in (0, 1))
        total, why = sum((r[3] for r in mine), collections.Counter()), sum((r[4] for r in mine), collections.Counter())
        share = {k: f"{v / (hours * 3600):.1%}" for k, v in total.most_common()}
        print(f"{e:16s} {hours} h: shown {shown} ({shown / hours:.2f} per hour), internal {inside} ({inside / hours:.2f}); status {share}; {why.most_common(4)}")
