"""
Cheap anomaly scorers over calibrated feature vectors (backlog W1).

All share ``fit(Z)`` / ``score(Z)`` (rows = samples) so the bake-off, the runtime and the tests use one
interface.  ``FlyBloomScorer`` is our own minimal implementation of the published fly expand-and-sparsify
novelty idea (Dasgupta et al., Science 2017; Fly Bloom Filter, KDD 2021).  Third-party fly code is not
imported: rithram/fbfc is MIT, clembarr/ffbf has no licence (decision D35).
"""

from __future__ import annotations

import numpy as np
from sklearn.covariance import LedoitWolf

from backend.ml.flyhash_novelty import FlyHashEncoder


class FlyBloomScorer:
    """FlyHash code + frequency memory of nominal activations; score = 1 - mean familiarity."""

    name = "fly_bloom"

    def __init__(self, dim: int, expansion: int = 20, fan_in: int = 6, sparsity: float = 0.05,
                 f0: float = 0.05, seed: int = 7) -> None:
        self.enc = FlyHashEncoder(dim, expansion, fan_in, sparsity, seed)
        self.f0 = f0
        self.freq: np.ndarray | None = None

    def fit(self, Z: np.ndarray) -> "FlyBloomScorer":
        self.freq = np.array([self.enc.encode(z) for z in Z]).mean(0)
        return self

    def merge(self, other: "FlyBloomScorer", w_self: float, w_other: float) -> "FlyBloomScorer":
        """Federated colony merge (backlog W12): weighted mean of frequency memories, no raw data moved."""
        if self.freq is None or other.freq is None:
            raise ValueError("both scorers must be fitted")
        self.freq = (w_self * self.freq + w_other * other.freq) / (w_self + w_other)
        return self

    def score(self, Z: np.ndarray) -> np.ndarray:
        assert self.freq is not None, "fit() first"
        out = np.empty(len(Z))
        for i, z in enumerate(Z):
            fam = np.minimum(1.0, self.freq[self.enc.encode(z)] / self.f0)
            out[i] = 1.0 - fam.mean()
        return out


class FlyMagnitudeScorer(FlyBloomScorer):
    """Magnitude-aware fly scorer, the one the runtime uses (D83). Winner-take-all keeps the same units when a
    deviation grows, so FlyBloomScorer cannot tell a small deviation from a large one of the same pattern. Here the
    features are first decorrelated on nominal data (whitening), then joined by constant reference inputs: a small
    deviation loses the competition to the reference, a large one wins it. Same published interface name."""

    BIAS = 4.0                                   # reference level in nominal sigmas, chosen on development tails only

    def __init__(self, dim: int, expansion: int = 20, fan_in: int = 6, sparsity: float = 0.05,
                 f0: float = 0.05, seed: int = 7) -> None:
        super().__init__(2 * dim, expansion, fan_in, sparsity, f0, seed)
        self.whitening: tuple[np.ndarray, np.ndarray] | None = None      # (mean, symmetric inverse square root)

    def _inputs(self, Z: np.ndarray) -> np.ndarray:
        assert self.whitening is not None, "fit() first"
        mu, W = self.whitening
        X = (Z - mu) @ W
        return np.hstack([X, np.full_like(X, self.BIAS)])

    def fit(self, Z: np.ndarray, whitening: tuple[np.ndarray, np.ndarray] | None = None) -> "FlyMagnitudeScorer":
        """whitening: reuse another scorer's transform, so their frequency memories can be merged."""
        if whitening is None:
            lw = LedoitWolf().fit(Z)
            val, vec = np.linalg.eigh(lw.covariance_)
            whitening = (lw.location_, (vec / np.sqrt(val)) @ vec.T)
        self.whitening = whitening
        super().fit(self._inputs(Z))
        return self

    def merge(self, other: "FlyMagnitudeScorer", w_self: float, w_other: float) -> "FlyMagnitudeScorer":
        if self.whitening is None or other.whitening is None or not all(
                np.allclose(a, b) for a, b in zip(self.whitening, other.whitening)):
            raise ValueError("frequency memories can only be merged when both scorers share one whitening")
        super().merge(other, w_self, w_other)
        return self

    def score(self, Z: np.ndarray) -> np.ndarray:
        return super().score(self._inputs(Z))


class Mahalanobis:
    name = "mahalanobis"

    def fit(self, Z: np.ndarray) -> "Mahalanobis":
        # Ledoit-Wolf shrinkage toward a scaled identity: the calibration run covers few operating conditions, and
        # an unshrunk inverse amplifies directions that barely varied there (nominal false alarms, PROGRESS M3-04)
        lw = LedoitWolf().fit(Z)
        self.mu = lw.location_
        self.P = lw.precision_
        return self

    def score(self, Z: np.ndarray) -> np.ndarray:
        d = Z - self.mu
        return np.sqrt(np.einsum("ij,jk,ik->i", d, self.P, d))


class MaxAbsZ:
    name = "max_abs_z"

    def fit(self, Z: np.ndarray) -> "MaxAbsZ":
        return self

    def score(self, Z: np.ndarray) -> np.ndarray:
        return np.abs(Z).max(1)
