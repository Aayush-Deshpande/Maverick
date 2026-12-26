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


def drift_allowance(Z: np.ndarray, k: float, block: int = BLOCK_S) -> np.ndarray:
    """Allowance per channel from healthy held-out residuals, one row per second-equivalent frame in time order."""
    n = len(Z) // block
    if n < MIN_BLOCKS:
        return np.full(Z.shape[1], float(k))
    means = np.abs(Z[: n * block].reshape(n, block, -1).mean(1))
    event = np.convolve(means.max(1) > WANDER_LIMIT, np.ones(3), "same") > 0        # and its neighbours: it rarely fits one block
    calm = means[~event]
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
