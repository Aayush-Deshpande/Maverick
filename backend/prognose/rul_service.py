"""Remaining useful life in service (card M4-03, idea text I-08, D18).

Uses the conformal RUL model trained on the simulated run-to-failure fleet of this engine type
(backend/evaluation/sim_rul.py -> var/models/rul_<engine>.pkl). In service it builds the SAME features from what the
twin sees: the mean residual z-vector over the last sample window and the engine's operating hours, and returns the
point estimate with its 95 % conformal interval. Mission planning uses the LOWER bound. Without a trained model the
service reports UNAVAILABLE with the command that trains it - it never invents a number.
"""
from __future__ import annotations

import pickle
from collections import deque
from pathlib import Path
from typing import Any, Deque, Dict, List, Optional

import numpy as np

S_PER_H = 3600.0
MEDIAN_OF = 5                            # wear moves over hours: publish the median of the last estimates, not each noisy one
SEED_DIR = Path(__file__).resolve().parents[2] / "data" / "models"


def _load(path: Any) -> Optional[Dict[str, Any]]:
    if not path.exists():
        return None
    with path.open("rb") as fh:
        return pickle.load(fh)


class RULService:
    def __init__(self, engine_id: str, path: Optional[Any] = None) -> None:
        from backend.runtime.paths import seeded_file       # lazy: backend.runtime imports this module
        self.engine_id = engine_id
        # the tracked model (data/models/rul_<id>.seed.pkl) is copied to var/models once, so a fresh container has RUL
        # without training; a local retrain there wins, unless an update of the app brought a model trained later
        seed = SEED_DIR / f"rul_{engine_id}.seed.pkl"
        self.path = path or seeded_file(seed, "models", f"rul_{engine_id}.pkl")
        self.bundle: Optional[Dict[str, Any]] = _load(self.path)
        if path is None:
            tracked = _load(seed)
            if tracked and (self.bundle is None or tracked["trained"] > self.bundle["trained"]):
                self.path, self.bundle = seed, tracked
        self.window: List[np.ndarray] = []
        self.recent: Deque[np.ndarray] = deque(maxlen=MEDIAN_OF)      # (point, lower, upper) of the last estimates
        self.hours = 0.0
        self.last_t: Optional[float] = None
        self.latest: Dict[str, Any] = self._unavailable()

    def _unavailable(self) -> Dict[str, Any]:
        if self.bundle is not None:                          # trained, but the first window of readings is not full yet
            return {"status": "UNAVAILABLE", "reason": "collecting readings for the first estimate"}
        return {"status": "UNAVAILABLE",
                "reason": f"no trained RUL model for {self.engine_id}: run python -m backend.evaluation.sim_rul "
                          f"{self.engine_id} 200"}

    @property
    def available(self) -> bool:
        return self.bundle is not None

    def restart(self) -> None:
        """A repair or a cleared fault: forget the residuals seen before it (the operating hours stay)."""
        self.window = []
        self.recent.clear()

    def assumes_repair_of(self, hypotheses: List[Dict[str, Any]], posterior_min: float) -> List[str]:
        """Confidently diagnosed engine faults the wear model was not trained on: the published life is the wear life
        with these repaired, so the display must say so."""
        if self.bundle is None or self.latest.get("status") != "OK":
            return []
        covered = set(self.bundle.get("covers_faults", ()))
        return [f"{h['fault_id']} {h['name'].replace('_', ' ').lower()}" for h in hypotheses
                if h["kind"] == "PROCESS" and h["posterior"] >= posterior_min and h["fault_id"] not in covered]

    def update(self, t: float, z_raw: Optional[np.ndarray], running: bool) -> None:
        if self.last_t is not None and t > self.last_t and running:
            self.hours += (t - self.last_t) / S_PER_H
        self.last_t = t
        if not self.available or z_raw is None:
            return
        self.window.append(np.asarray(z_raw, dtype=float))
        if len(self.window) >= self.bundle["sample_every"]:
            x = np.r_[np.nan_to_num(np.mean(self.window, axis=0)), self.hours][None, :]
            self.window = []
            m = self.bundle["model"]
            if x.shape[1] != m.model.n_features_in_:
                self.latest = {"status": "UNAVAILABLE", "reason": "trained on a different channel set: retrain"}
                return
            r = m.predict(x)
            self.recent.append(np.array([r.point[0], r.lower[0], r.upper[0]], dtype=float))
            point, lower, upper = (round(float(v), 1) for v in np.median(self.recent, axis=0))
            self.latest = {"status": "OK", "rul_h": point, "rul_lower_h": lower, "rul_upper_h": upper, "coverage_target": round(1 - m.alpha, 3),
                           "engine_hours": round(self.hours, 3), "method": "gradient boosting + split conformal",
                           "trained_on": f"{self.bundle['trajectories']} simulated run-to-failure tails "
                                         f"({self.bundle['trained']})", "evidence_class": self.bundle["evidence_class"]}
