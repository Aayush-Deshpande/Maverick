"""Does the diagnosis stay right while a fault is held? (SIMULATION, unseen tails >= 1001)

Every applicable engine fault is held at full and at 60 % strength until the engine fails or HOLD_S passes. Counted from the
first moment the right fault leads: the share of time it keeps leading. Before 26 Dec 2026 only the first detection was
checked, and F23 on the 912 turned into "bad speed sensor" after four minutes.

Usage: python scripts/verify/held_faults.py [seed ...]      (about 2 minutes on 12 processes)
"""
import collections
import os
import sys
import warnings
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from types import SimpleNamespace

os.environ.setdefault("OMP_NUM_THREADS", "1")
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
warnings.filterwarnings("ignore")

HOLD_S, EVERY_S, RAMP_S = 600, 5, 30.0
SEVERITIES = (0.6, 1.0)
CRUISE = (70.0, 8000.0, 10.0)


def one(a):
    from backend.diagnose.isolator import BayesianIsolator
    from backend.evaluation.tail import calibrated
    from backend.faults.registry import load_fault_registry
    from backend.physics.engine_config import load_engine_config
    import copy
    engine, seed = a
    src0, det0 = calibrated(engine, seed)
    for _ in range(300):
        f, _t = src0.step(1.0, *CRUISE)
        det0.cal.z(f)
    out = []
    for spec in load_fault_registry().applicable(load_engine_config(engine)):
        if spec.kind == "SENSOR":
            continue
        for sev in SEVERITIES:
            src, det = copy.deepcopy((src0, det0))
            iso = BayesianIsolator(engine, det.cal.channel_names())
            src.apply(SimpleNamespace(fault_id=spec.id, cylinder=3 if spec.raw["scope"] == "CYLINDER" else None, channel=None, severity=sev,
                                      ramp_s=RAMP_S, t0_s=src.now()))
            lead, end = [], HOLD_S
            for i in range(HOLD_S):
                f, truth = src.step(1.0, *CRUISE)
                if truth.failed:
                    end = i
                    break
                iso.update(det.cal.z(f, clip=False))
                if i % EVERY_S == 0:
                    lead.append(iso.posterior(det.cal.sensor_coupling(f), t=f.t)[0])
            ids = [h.fault_id for h in lead]
            first = ids.index(spec.id) if spec.id in ids else None
            after = ids[first:] if first is not None else []
            wrong = collections.Counter(x for x in after if x != spec.id)
            sure = [h.posterior >= 0.7 and h.fault_id not in (spec.id, None) for h in lead]
            out.append((engine, spec.id, sev, None if first is None else first * EVERY_S, sum(x == spec.id for x in after) / len(after) if after else None,
                        wrong.most_common(2), end, sum(sure) / len(sure)))
    return out


if __name__ == "__main__":
    from backend.physics.engine_config import available_engines
    seeds = [int(s) for s in sys.argv[1:]] or [1001, 1002]
    with ProcessPoolExecutor(10) as pool:
        rows = [r for part in pool.map(one, [(e, s) for e in available_engines() for s in seeds]) for r in part]
    found = [r for r in rows if r[3] is not None]
    print(f"{len(rows)} held faults; the right one led at some point in {len(found)}")
    print(f"once found, it kept leading for {sum(r[4] for r in found) / len(found):.1%} of the time; for the whole time in {sum(r[4] == 1 for r in found)}; for less than half in {sum(r[4] < 0.5 for r in found)}")
    print(f"a wrong fault stated with 70 % confidence or more: {sum(r[7] for r in rows) / len(rows):.1%} of all time")
    for r in sorted(found, key=lambda r: r[4])[:25]:
        if r[4] < 0.8:
            print(f"  {r[0]:16s}{r[1]} at {r[2]:.0%}: found after {r[3]} s, then right {r[4]:.0%} of the time, instead {r[5]}, ended at {r[6]} s")
