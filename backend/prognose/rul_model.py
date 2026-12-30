"""Remaining-useful-life model with split-conformal intervals (cards M4-03 / M4-07, idea text I-08, D18).

Point model: gradient-boosted trees (scikit-learn HistGradientBoostingRegressor) from health features to RUL.
Interval: split conformal, calibrated on WHOLE engines held out from training. Samples of one engine are strongly
correlated, so the engine is the unit: 24 engines with 15 samples each are 24 pieces of evidence, not 360. With scores
s_ij = |y_ij - f(x_ij)| / scale(x_ij) of sample i of calibration engine j (K engines, n_j samples each) there are two targets:
  one check   "looking at a new engine at one moment, the true life is inside": every engine gets the same weight,
              s_ij counts 1 / ((K + 1) n_j) and one more engine is placed at infinity (hierarchical conformal prediction,
              Lee, Barber and Willett 2023, arXiv 2306.06342). This is the interval shown in service.
  whole life  "inside at EVERY check of a new engine's life": the score of an engine is its largest s_ij; the quantile is
              the ceil((K + 1)(1 - alpha))-th smallest. Wider; reported in the evaluation.
scale(x) is the error to expect at x. fit_cross learns it with a second small model from the errors on engines the point model
had not seen, so the interval is wide only where the estimate really is poor (locally weighted conformal prediction, Lei et
al. 2018, sec. 5.2). With fit + calibrate it is the predicted life. Both targets hold only for engines drawn from the same population; coverage is MEASURED on
other engines and reported per engine.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Dict, Optional, Sequence

import numpy as np
from sklearn.base import clone
from sklearn.ensemble import HistGradientBoostingRegressor


SPREAD_MODEL = {"max_leaf_nodes": 6, "learning_rate": 0.05, "max_iter": 80, "min_samples_leaf": 20}      # small: errors are noisy
SPREAD_FLOOR = 0.2            # no expected error below this share of the average one


@dataclass
class RULInterval:
    point: np.ndarray
    lower: np.ndarray
    upper: np.ndarray


class ConformalRUL:
    def __init__(self, alpha: float = 0.05, scale_floor: float = 10.0, random_state: int = 7,
                 model_params: Optional[Dict] = None) -> None:
        self.alpha = alpha
        self.scale_floor = scale_floor            # RUL units: scale(x) = max(floor, predicted RUL) * ...
        self.model = HistGradientBoostingRegressor(random_state=random_state, **(model_params or {}))
        self.spread: Optional[HistGradientBoostingRegressor] = None      # expected |error|, learned by fit_cross
        self.spread_floor: float = 0.0
        self.q: Optional[float] = None            # one check of a new engine
        self.q_life: Optional[float] = None       # every check of a new engine
        self.engines: int = 0                     # calibration engines behind both

    def _scale(self, pred: np.ndarray, X: Optional[np.ndarray] = None) -> np.ndarray:
        if getattr(self, "spread", None) is None:                         # also models saved before the spread was learned
            return np.maximum(pred, self.scale_floor)
        return np.maximum(self.spread.predict(np.c_[X, pred]), self.spread_floor)

    def fit(self, X: np.ndarray, y: np.ndarray) -> "ConformalRUL":
        self.model.fit(X, y)
        return self

    def calibrate(self, X_cal: np.ndarray, y_cal: np.ndarray, groups: Sequence) -> float:
        """groups: the engine each row belongs to."""
        return self._set_quantiles(self.model.predict(X_cal), y_cal, groups)

    def fit_cross(self, X: np.ndarray, y: np.ndarray, groups: Sequence, folds: int = 5, seed: int = 0) -> "ConformalRUL":
        """Use every engine for both jobs: each fold of engines is scored by a model that never saw them, then the final
        model is fitted on all. With few engines this gives a narrower interval than setting some aside (the engine at
        infinity weighs 1 / (K + 1)). The price: the 95 % is no longer a theorem for the final model, so it must be measured
        on other engines (as in cross-conformal prediction)."""
        g = np.asarray(groups)
        ids = np.unique(g)
        np.random.default_rng(seed).shuffle(ids)
        parts = [np.isin(g, part) for part in np.array_split(ids, folds)]

        def unseen(model, inputs: np.ndarray, target: np.ndarray) -> np.ndarray:
            got = np.empty(len(target))
            for out in parts:
                got[out] = clone(model).fit(inputs[~out], target[~out]).predict(inputs[out])
            return got

        pred = np.maximum(unseen(self.model, X, y), 0.0)
        error, seen = np.abs(y - pred), np.c_[X, pred]
        spread = HistGradientBoostingRegressor(random_state=self.model.random_state, **SPREAD_MODEL)
        self.spread_floor = max(SPREAD_FLOOR * float(error.mean()), 1e-9)
        self._set_quantiles(pred, y, g, np.maximum(unseen(spread, seen, error), self.spread_floor))
        self.spread = spread.fit(seen, error)
        self.model.fit(X, y)
        return self

    def _set_quantiles(self, pred: np.ndarray, y_cal: np.ndarray, groups: Sequence, scale: Optional[np.ndarray] = None) -> float:
        score, g = np.abs(y_cal - pred) / (self._scale(pred) if scale is None else scale), np.asarray(groups)
        ids, idx, n = np.unique(g, return_inverse=True, return_counts=True)
        k = len(ids)
        need = int(math.ceil(1.0 / self.alpha)) - 1
        if k < need:
            raise ValueError(f"{1 - self.alpha:.0%} coverage needs at least {need} calibration engines, got {k}")
        order = np.argsort(score)
        mass = np.cumsum((1.0 / ((k + 1) * n[idx]))[order])
        self.q = float(score[order][min(np.searchsorted(mass, 1.0 - self.alpha - 1e-12), len(score) - 1)])
        worst = np.sort(np.array([score[idx == j].max() for j in range(k)]))
        self.q_life = float(worst[min(k, int(math.ceil((k + 1) * (1.0 - self.alpha) - 1e-9))) - 1])
        self.engines = k
        return self.q

    def predict(self, X: np.ndarray, whole_life: bool = False) -> RULInterval:
        p = np.maximum(self.model.predict(X), 0.0)
        half = (self.q_life if whole_life else self.q) * self._scale(p, X)
        return RULInterval(p, np.maximum(p - half, 0.0), p + half)


def coverage_by_engine(r: RULInterval, y: np.ndarray, groups: Sequence) -> Dict[str, float]:
    """one_check: mean over engines of the share of its samples inside. whole_life: share of engines with ALL inside."""
    g, inside = np.asarray(groups), (y >= r.lower) & (y <= r.upper)
    per = np.array([inside[g == k].mean() for k in np.unique(g)])
    return {"engines": int(len(per)), "one_check": float(per.mean()), "whole_life": float((per == 1.0).mean()), "worst_engine": float(per.min())}


def split_groups(groups: Sequence, fractions=(0.6, 0.2, 0.2), seed: int = 0):
    """Disjoint train / calibration / test group ids (whole trajectories)."""
    ids = np.array(sorted(set(groups)))
    rng = np.random.default_rng(seed)
    rng.shuffle(ids)
    a = int(len(ids) * fractions[0])
    b = a + int(len(ids) * fractions[1])
    return set(ids[:a]), set(ids[a:b]), set(ids[b:])
