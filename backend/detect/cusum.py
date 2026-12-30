"""Two-sided CUSUM on the calibrated residual z-scores (card M3-02, P Part 4 M3, idea text section 6).

Per channel c, every frame:
  g+_c = max(0, g+_c + (z_c - k_c) dt)        g-_c = max(0, g-_c + (-z_c - k_c) dt)        (dt in seconds)
The statistic is max over channels of max(g+, g-). k (allowance, in sigmas) sets the smallest shift worth
accumulating: a sustained shift of 2k sigma is detected fastest. A slow drift that never crosses a one-frame
threshold (wear, fouling) still accumulates here - this is the step from threshold-based to predictive monitoring.
The alarm threshold h is set by the caller from nominal frames (ResidualDetector: conformal quantile on the held-out
nominal run; CUSUM values are autocorrelated, so the alpha there is approximate, not a guarantee).

A real engine wanders slowly while healthy, which the textbook CUSUM (independent noise) reads as a fault. The allowance
k_c must be half the smallest shift worth finding, and no shift smaller than the healthy wander is. drift_allowance
therefore adds, per channel, the largest five-minute mean of the healthy held-out residual (records of ten blocks or
more; blocks in which any channel is beyond WANDER_LIMIT are left out with their neighbours, because one abnormal event would otherwise raise
the allowance above anything the clipped residual can reach and switch the detector off; a short ground run-up says nothing about wander and keeps the textbook k). The sums are capped at CAP_FACTOR times
the threshold, so the alarm ends soon after the shift does.
A record of several separate flights says more: every flight has its own small offsets (weather, fuel, sensors), and the
end of the last one does not show them. flight_drift_level takes residuals of flights the calibration was NOT fitted on
(detector.unseen_flights): the allowance covers FLIGHT_SHARE of their five-minute means, and the level is set so
that these flights hold no more drift events than the target rate allows.
A channel whose z is 0 (shielded / unmeasured) adds nothing and its sums decay by k per frame.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List, Sequence, Tuple, Union

import numpy as np

ROOT = Path(__file__).resolve().parents[2]


def load_detect_config() -> Dict:
    return json.loads((ROOT / "configs" / "detect.json").read_text(encoding="utf-8"))


LONG_RECORD_S = 3600.0         # from an hour of healthy record on, the engine's own behaviour replaces textbook values
BLOCK_S = 300                 # five-minute means: longer than sensor noise, shorter than a developing fault
MIN_BLOCKS = 10
WANDER_LIMIT = 6.0            # a five-minute mean beyond this is an event, not wander (the calibration's outlier limit)
H_MIN = 5.0                   # smallest decision interval, in sigma-seconds (Montgomery, ch. 9: h = 5 with k = 0.5)
CAP_FACTOR = 2.0
FLIGHT_GAP_S = 1800.0         # a longer pause between readings starts another flight; a shorter one is a dropout
MIN_FLIGHTS = 4               # fewer flights do not show how days differ
FLIGHT_SHARE = 0.95           # chosen on NASA ACES calibration days 080-088 only, each flight left out in turn


def flight_slices(t: Sequence[float]) -> List[Tuple[int, int]]:
    """(start, end) index of every flight in a record: a long pause, or a clock that starts again, separates two."""
    step = np.diff(np.asarray(t, dtype=float))
    cuts = [0, *(np.flatnonzero((step > FLIGHT_GAP_S) | (step < 0)) + 1).tolist(), len(t)]
    return list(zip(cuts[:-1], cuts[1:]))


def block_means(Z: np.ndarray, block: int) -> np.ndarray:
    """Mean of each complete block without abnormal events: blocks beyond WANDER_LIMIT go, with their neighbours."""
    n = len(Z) // block
    if n == 0:
        return np.empty((0, Z.shape[1]))
    means = Z[: n * block].reshape(n, block, -1).mean(1)
    event = np.convolve(np.abs(means).max(1) > WANDER_LIMIT, np.ones(3), "full")[1:-1] > 0       # an event rarely fits one block
    return means[~event]


def drift_allowance(Z: np.ndarray, k: float, block: int = BLOCK_S) -> np.ndarray:
    """Allowance per channel from healthy held-out residuals, one row per second-equivalent frame in time order."""
    n = len(Z) // block
    if n < MIN_BLOCKS:
        return np.full(Z.shape[1], float(k))
    calm = np.abs(block_means(Z, block))
    return k + (calm.max(0) if len(calm) else np.zeros(Z.shape[1]))


class TwoSidedCusum:
    name = "cusum"

    def __init__(self, n_channels: int, k: Union[float, np.ndarray], cap: float = np.inf) -> None:
        self.k = np.broadcast_to(np.asarray(k, dtype=float), (n_channels,)).copy()
        self.cap = float(cap)
        self.pos = np.zeros(n_channels)
        self.neg = np.zeros(n_channels)

    def update(self, z: np.ndarray, dt: float = 1.0) -> float:
        z = np.asarray(z, dtype=float)
        self.pos = np.clip(self.pos + (z - self.k) * dt, 0.0, self.cap)
        self.neg = np.clip(self.neg - (z + self.k) * dt, 0.0, self.cap)
        return float(max(self.pos.max(initial=0.0), self.neg.max(initial=0.0)))

    def run(self, Z: np.ndarray, dt: float = 1.0) -> np.ndarray:
        """Statistic for each row of Z, from a reset state (calibration)."""
        self.reset()
        out = np.array([self.update(z, dt) for z in Z])
        self.reset()
        return out

    def top(self, names: Sequence[str], n: int = 3) -> List[Tuple[str, float]]:
        """Channels with the largest accumulated drift, signed (+ up, - down)."""
        signed = np.where(self.pos >= self.neg, self.pos, -self.neg)
        order = np.argsort(-np.abs(signed))[:n]
        return [(names[i], float(signed[i])) for i in order if signed[i] != 0.0]

    def reset(self) -> None:
        self.pos[:] = 0.0
        self.neg[:] = 0.0


def flight_drift_level(flights: Sequence[np.ndarray], k: float, dt: float, per_hour: float, alpha: float,
                       join_s: float = 60.0) -> Tuple[np.ndarray, float]:
    """(allowance per channel, alarm level) from the clipped residuals of healthy flights unseen by the calibration."""
    calm = np.abs(np.vstack([block_means(z, max(1, round(BLOCK_S / dt))) for z in flights]))
    allowance = k + (np.quantile(calm, FLIGHT_SHARE, axis=0) if len(calm) else np.zeros(flights[0].shape[1]))
    stats = [TwoSidedCusum(len(allowance), allowance).run(z, dt) for z in flights]
    pooled = np.sort(np.concatenate(stats))
    allowed = int(per_hour * len(pooled) * dt / 3600.0)

    def events(level: float) -> int:
        at = [np.flatnonzero(s > level) * dt for s in stats]
        return sum(1 + int((np.diff(a) > join_s).sum()) for a in at if len(a))

    lo, hi = min(len(pooled) - 1, int(np.ceil((len(pooled) + 1) * (1.0 - alpha))) - 1), len(pooled) - 1
    while lo < hi:                                           # the lowest level, at least the share-of-time one
        mid = (lo + hi) // 2
        lo, hi = (lo, mid) if events(pooled[mid]) <= allowed else (mid + 1, hi)
    return allowance, max(float(pooled[hi]), H_MIN)
