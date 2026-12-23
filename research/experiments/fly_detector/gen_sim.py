"""Healthy and faulted feature runs from the simulator (SIMULATION), cached for bench_sim.py.

One job = one engine type x one tail (seed). The tail is calibrated on its own healthy frames as in the runtime, then
unseen healthy runs and every applicable registry fault at three severities are scored. Dev tails choose the detector
design; test tails (seed >= 1000) are touched only by the final run. The injected fault is used only as the label.
Usage: python research/experiments/fly_detector/gen_sim.py [workers]
"""
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
OUT = Path(__file__).parent / "cache"
ENGINES = ("rotax_912is", "rotax_914", "rotax_915is", "austro_ae300", "vrde_jayem_2_2l")
DEV, TEST = (1, 2), (1001, 1002, 1003, 1004, 1005)
SEVERITIES = (0.3, 0.6, 1.0)
CAL_N, SETTLE, RAMP, AFTER, HOLD = 900, 60, 20, 120, 30
ACES_CH = ("rpm", "egt_1", "egt_2", "egt_3", "egt_4", "cht", "coolant_t", "oil_t", "oil_p")


def aces_row(f):
    g = lambda v: np.nan if v is None else float(v)                                       # noqa: E731
    return [g(f.rpm), *[g(v) for v in f.egt[:4]], g(max((c for c in f.cht if c is not None), default=None)),
            g(f.coolant_t), g(f.oil_t), g(f.oil_p)]


def job(engine, seed):
    from backend.runtime.engine_runtime import _WARM_SCHEDULE as ops
    from backend.detect.calibration import TailCalibration
    from backend.sim.source import registry
    from backend.sources.plant_source import PlantSource
    import copy

    def run(n, rng, burn, fault=None, sev=0.0, cyl=None):
        """Same tail (same build spread), other flight: a random burn-in shifts the sensor-noise sequence."""
        s, fr, order = PlantSource(engine, seed=seed), [], []
        for i in range(burn + n):
            if i % HOLD == 0:
                order = order or list(rng.permutation(len(ops)))
                op = ops[int(order.pop())]
            if fault and i == burn + SETTLE:
                s.inject_fault(fault, cylinder=cyl, severity=sev, ramp_sec=RAMP)
            f, _ = s.step(1.0, throttle_pct=op[0], altitude_ft=op[1], oat_c=op[2])
            if i >= burn:
                fr.append(f)
        return fr

    frames = run(CAL_N, np.random.default_rng(seed + 12345), 24)
    cut = int(CAL_N * 0.7)
    cal = TailCalibration.fit(frames[:cut])
    feat = lambda c, fr: np.vstack([c.features(c.z(f)) for f in fr])                      # noqa: E731
    d = {"cal": feat(cal, frames)}                                                       # first 70 % fit, rest thresholds
    for k in range(3):
        fr = run(SETTLE + 500, np.random.default_rng(seed * 97 + k), 41 + 17 * k)
        d[f"ok|{k}"] = feat(copy.deepcopy(cal), fr)[SETTLE:]
    skipped = []
    for j, spec in enumerate(registry().applicable(PlantSource(engine, seed=seed).cfg)):
        for s, sev in enumerate(SEVERITIES):
            r = np.random.default_rng(seed * 1009 + j * 11 + s)
            burn, cyl, state = int(r.integers(20, 60)), int(r.integers(1, 5)), int(r.integers(1 << 30))
            try:
                fr = run(SETTLE + RAMP + AFTER, np.random.default_rng(state), burn, spec.id, sev, cyl)
                d[f"f|{spec.id}|{sev}"] = feat(copy.deepcopy(cal), fr)[SETTLE:]
                if engine == "rotax_914":                                                # effect to overlay on ACES
                    ref = run(SETTLE + RAMP + AFTER, np.random.default_rng(state), burn)
                    d[f"a|{spec.id}|{sev}"] = (np.array([aces_row(f) for f in fr]) - np.array([aces_row(f) for f in ref]))[SETTLE:]
            except Exception as e:                                                       # noqa: BLE001 - reported below
                skipped.append(f"{spec.id}: {type(e).__name__} {str(e)[:80]}")
    np.savez_compressed(OUT / f"sim_{engine}_{seed}.npz", **d)
    return engine, seed, len(d), sorted(set(skipped))


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    t0 = time.time()
    with ProcessPoolExecutor(int(sys.argv[1]) if len(sys.argv) > 1 else 10) as ex:
        for r in as_completed([ex.submit(job, e, s) for s in DEV + TEST for e in ENGINES]):
            print(*r.result(), f"{time.time() - t0:.0f}s", flush=True)
