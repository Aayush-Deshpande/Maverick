"""Simulated run-to-failure fleet and the RUL pipeline on it (cards M4-01 fleet / M4-03, idea text I-08, D18).
Evidence class: SIMULATION.

Fleet: each trajectory is one tail (seed) with its own build spread, sensor noise, wear-rate multipliers
(backend/sim/wear.py) and cruise point. Wear advances SAMPLE_H flight hours at a time; then the engine runs SETTLE_S
plant seconds at that wear before the sample is taken. Wear takes hundreds of hours and a heat-soaked engine tens of
minutes, so in service the temperatures have always settled. (Until Dec 2026 wear advanced 2 h per plant second and
they never did: the 95 % interval held on that data but covered 39 % of settled engines.) End of life = the first wear
process reaching severity 1, or the engine stopping in cruise before that. The tail's own residual detector is calibrated at the start (healthy), exactly as in
service.

Features at each sample (one per SAMPLE_H): the mean residual z-vector of the tail over the last
SAMPLE_EVERY seconds (what the twin can see) and the flight hours so far. Label: flight hours to end of life (the plant knows it;
labels are training data, never runtime inputs). RUL model: backend/prognose/rul_model.ConformalRUL,
calibrated per ENGINE by five folds (D99); 95 % target (D18). Coverage is measured on engines no fold has seen, and
reported per engine.
Run: python -m backend.evaluation.sim_rul [engine_id] [n_trajectories]
"""
from __future__ import annotations

import datetime as _dt
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Dict, Tuple

import numpy as np

from backend.evaluation.tail import calibrated
from backend.prognose.rul_model import ConformalRUL, coverage_by_engine, split_groups
from backend.sim.wear import WearModel, load_wear_config

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "reports" / "evaluation"
HOURS_PER_STEP = 2.0                     # wear resolution: end of life is known to this many hours
SAMPLE_H = 50.0
SETTLE_S = 900                           # the wear increment is small, so what is left unsettled is small too
SAMPLE_EVERY = 60
MAX_SAMPLES = 200
PARALLEL_FROM = 12                       # smaller fleets (tests) are done in this process
STOPPED_RPM = 200.0                      # far below any idle speed: the engine has stopped
CRUISE_THROTTLE, CRUISE_ALT_FT, CRUISE_OAT_C = (55.0, 85.0), (5000.0, 14000.0), (-5.0, 25.0)
FIRST_SEED = 5000                        # fleet seeds: 5000.. (disjoint from signature 11/12 and test 1001/1002)


def trajectory(engine_id: str, seed: int, settle_s: int = SETTLE_S) -> Tuple[np.ndarray, np.ndarray]:
    src, det = calibrated(engine_id, seed)
    wear = WearModel(src, seed)
    rng = np.random.default_rng(seed)
    cruise = tuple(float(rng.uniform(*lim)) for lim in (CRUISE_THROTTLE, CRUISE_ALT_FT, CRUISE_OAT_C))
    feats, hours = [], []
    fail_h = None
    h = 0.0
    for _ in range(MAX_SAMPLES):
        z = []
        for i in range(max(settle_s, SAMPLE_EVERY)):
            f, _ = src.step(1.0, *cruise)
            z.append(det.score(f).z_raw)
            if not f.rpm or f.rpm <= STOPPED_RPM:           # it no longer holds the cruise: that is the end of its life
                fail_h = h
                break
        if fail_h is not None:
            break
        feats.append(np.r_[np.mean(z[-SAMPLE_EVERY:], axis=0), h])
        hours.append(h)
        for _ in range(int(SAMPLE_H / HOURS_PER_STEP)):
            wear.advance(HOURS_PER_STEP * 3600.0)
            h += HOURS_PER_STEP
            if max(wear.state().values(), default=0.0) >= 1.0:
                fail_h = h
                break
        if fail_h is not None:
            break
    if fail_h is None or not feats:                     # did not wear out within MAX_SAMPLES: right-censored, dropped
        return np.empty((0, 0)), np.empty(0)
    return np.array(feats), fail_h - np.array(hours)


def fleet(engine_id: str, n: int, settle_s: int = SETTLE_S) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    X, y, g = [], [], []
    seeds = [FIRST_SEED + k for k in range(n)]
    if n >= PARALLEL_FROM:                                   # the engines of a fleet do not depend on each other
        with ProcessPoolExecutor(max(1, min(10, (os.cpu_count() or 2) - 2))) as pool:
            runs = list(pool.map(trajectory, [engine_id] * n, seeds, [settle_s] * n))
    else:
        runs = [trajectory(engine_id, seed, settle_s) for seed in seeds]
    for seed, (Xi, yi) in zip(seeds, runs):
        if len(yi):
            X.append(Xi)
            y.append(yi)
            g.append(np.full(len(yi), seed))
    return np.vstack(X), np.concatenate(y), np.concatenate(g)


def evaluate(engine_id: str, n: int, alpha: float = 0.05, seeds=(0, 1, 2), settle_s: int = SETTLE_S) -> Dict:
    return evaluate_arrays(engine_id, *fleet(engine_id, n, settle_s), alpha=alpha, seeds=seeds)


def evaluate_arrays(engine_id: str, X: np.ndarray, y: np.ndarray, g: np.ndarray, alpha: float = 0.05,
                    seeds=(0, 1, 2)) -> Dict:
    runs = []
    for s in seeds:
        tr, ca, te = split_groups(g, seed=s)
        use = ~np.isin(g, list(te))                                 # test engines are never seen by any fold
        m = ConformalRUL(alpha=alpha).fit_cross(X[use], y[use], g[use])
        sel = np.isin(g, list(te))
        r = m.predict(X[sel])
        yt = y[sel]
        runs.append({"split": s, "test_trajectories": int(len(np.unique(g[sel]))),
                     "rmse_h": float(np.sqrt(np.mean((r.point - yt) ** 2))),
                     "coverage": float(np.mean((yt >= r.lower) & (yt <= r.upper))),
                     "coverage_by_engine": coverage_by_engine(r, yt, g[sel]),
                     "coverage_whole_life": coverage_by_engine(m.predict(X[sel], whole_life=True), yt, g[sel])["whole_life"],
                     "mean_width_h": float(np.mean(r.upper - r.lower))})
    return {"engine_id": engine_id, "evidence_class": "SIMULATION", "trajectories": int(len(np.unique(g))),
            "samples": int(len(y)), "target_coverage": 1 - alpha, "hours_per_step": HOURS_PER_STEP,
            "mean_life_h": float(np.mean([y[g == k].max() for k in np.unique(g)])), "runs": runs,
            "mean": {k: float(np.mean([r[k] for r in runs])) for k in ("rmse_h", "coverage", "mean_width_h")}}


def train_and_save(engine_id: str, X: np.ndarray, y: np.ndarray, g: np.ndarray, alpha: float = 0.05) -> Path:
    """Final service model: every engine is used, scored by a fold that did not see it (ConformalRUL.fit_cross),
    saved to var/models/rul_<engine>.pkl; the reviewed copy is tracked as data/models/rul_<engine>.seed.pkl."""
    import pickle
    from backend.runtime.paths import var_path
    ids = np.unique(g)
    m = ConformalRUL(alpha=alpha).fit_cross(X, y, g)
    path = var_path("models") / f"rul_{engine_id}.pkl"
    with path.open("wb") as fh:
        pickle.dump({"model": m, "sample_every": SAMPLE_EVERY, "hours_per_step": HOURS_PER_STEP,
                     "trajectories": int(len(ids)), "trained": _dt.date.today().isoformat(),
                     "covers_faults": [p["fault_id"] for p in load_wear_config()["processes"]["value"]],
                     "evidence_class": "SIMULATION"}, fh)
    return path


def main(engine_id: str, n: int) -> None:
    X, y, g = fleet(engine_id, n)
    train_and_save(engine_id, X, y, g)
    res = evaluate_arrays(engine_id, X, y, g)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"sim_rul_{engine_id}_{_dt.date.today().isoformat()}.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    print(json.dumps({k: res[k] for k in ("engine_id", "trajectories", "mean_life_h", "mean")}, indent=1))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "rotax_912is", int(sys.argv[2]) if len(sys.argv) > 2 else 200)
