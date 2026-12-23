"""Detectors compared in this study. All learn from healthy data only: fit(Z), score(Z) (higher = less familiar).

Fly = expand to 20x units with sparse random fan-in 6, keep the top 5 % (k-winners-take-all), remember how often each
unit was active on healthy data (Dasgupta 2017, 2018). ``Fly()`` reproduces backend/detect/scorers.py FlyBloomScorer.
Options under test: bias (constant reference inputs, so the winners depend on the size of the deviation), levels
(each input becomes a bank of level cells), whiten (decorrelate first, as in the antennal lobe).
"""
import numpy as np
from sklearn.covariance import LedoitWolf
from sklearn.ensemble import IsolationForest
from sklearn.neighbors import NearestNeighbors

from backend.ml.flyhash_novelty import FlyHashEncoder


class Fly:
    def __init__(self, whiten=False, bias=0.0, levels=False, expansion=20, fan_in=6, sparsity=0.05, f0=0.05, seed=7):
        self.o = (whiten, bias, levels)
        self.p = (expansion, fan_in, sparsity, seed)
        self.f0 = f0

    def _in(self, Z):
        whiten, bias, levels = self.o
        X = (Z - self.mu) @ self.W if whiten else Z
        if levels:                                   # Gaussian level cells, wider apart far from normal
            c = np.array([-12, -8, -5.5, -3.5, -2, -1, 0, 1, 2, 3.5, 5.5, 8, 12.0])
            w = np.array([4, 3, 2.25, 1.75, 1.25, 1, 1, 1, 1.25, 1.75, 2.25, 3, 4.0])
            X = np.exp(-0.5 * ((np.clip(X, -12, 12)[:, :, None] - c) / w) ** 2).reshape(len(X), -1)
        if bias:
            X = np.hstack([X, np.full((len(X), X.shape[1]), bias)])
        return X

    def _codes(self, Z):
        Y = self._in(Z) @ self.M.T
        idx = np.argpartition(-Y, self.k - 1, axis=1)[:, : self.k]
        return idx

    def fit(self, Z):
        if self.o[0]:
            lw = LedoitWolf().fit(Z)
            v, U = np.linalg.eigh(lw.covariance_)
            self.mu, self.W = lw.location_, U @ np.diag(v ** -0.5) @ U.T      # symmetric: keeps each channel's meaning
        d = self._in(Z[:1]).shape[1]
        ex, fan, sp, seed = self.p
        enc = FlyHashEncoder(d, ex, fan, sp, seed)
        self.M = np.column_stack([enc.projection.project(e) for e in np.eye(d)])
        self.k = enc._k
        self.freq = np.bincount(self._codes(Z).ravel(), minlength=enc.output_dim) / len(Z)
        return self

    def score(self, Z):
        return 1.0 - np.minimum(1.0, self.freq[self._codes(Z)] / self.f0).mean(1)


class Mahalanobis:
    def fit(self, Z):
        lw = LedoitWolf().fit(Z)
        self.mu, self.P = lw.location_, lw.precision_
        return self

    def score(self, Z):
        d = Z - self.mu
        return np.sqrt(np.einsum("ij,jk,ik->i", d, self.P, d))


class MaxZ:
    def fit(self, Z):
        self.mu, self.sd = Z.mean(0), Z.std(0) + 1e-9
        return self

    def score(self, Z):
        return np.abs((Z - self.mu) / self.sd).max(1)


class KNN:
    def fit(self, Z):
        self.mu, self.sd = Z.mean(0), Z.std(0) + 1e-9
        self.nn = NearestNeighbors(n_neighbors=5).fit((Z - self.mu) / self.sd)
        return self

    def score(self, Z):
        return self.nn.kneighbors((Z - self.mu) / self.sd)[0].mean(1)


class Forest:
    def fit(self, Z):
        self.m = IsolationForest(n_estimators=200, random_state=0).fit(Z)
        return self

    def score(self, Z):
        return -self.m.score_samples(Z)


STANDARD = {"Mahalanobis": Mahalanobis, "kNN": KNN, "max |z|": MaxZ, "Isolation Forest": Forest}
FLY = {"FlyHash (today)": {}, "Fly + bias": dict(bias=1.0), "Fly + levels": dict(levels=True), "Fly + whiten": dict(whiten=True),
       "Fly + whiten + bias": dict(whiten=True, bias=1.0), "Fly + whiten + levels": dict(whiten=True, levels=True),
       "Fly + bias 2": dict(bias=2.0), "Fly + whiten + bias 2": dict(whiten=True, bias=2.0),
       "Fly + whiten + levels, 100x": dict(whiten=True, levels=True, expansion=100, sparsity=0.01, f0=0.01),
       "Fly + whiten + bias 3": dict(whiten=True, bias=3.0), "Fly + whiten + bias 4": dict(whiten=True, bias=4.0),
       "Fly + whiten + bias 2, 100x": dict(whiten=True, bias=2.0, expansion=100),
       "Fly + whiten + bias 3, 100x": dict(whiten=True, bias=3.0, expansion=100)}


def auroc(neg, pos):
    from scipy.stats import rankdata
    r = rankdata(np.concatenate([neg, pos]))
    return (r[len(neg):].sum() - len(pos) * (len(pos) + 1) / 2) / (len(neg) * len(pos))


def tpr_at(neg, pos, fpr=0.01):
    """Share of fault samples above the threshold that at most ``fpr`` of healthy samples exceed (ties count as below)."""
    return float((pos > np.sort(neg)[int(np.ceil((1 - fpr) * len(neg))) - 1]).mean())


def conformal(s, alpha=0.01):
    k = int(np.ceil((len(s) + 1) * (1 - alpha)))
    return float(np.sort(s)[min(k, len(s)) - 1])


def confirmed(over, k=3, n=5):
    """3-of-5 persistence gate, as in the runtime."""
    c = np.convolve(over.astype(int), np.ones(n, int))[: len(over)]
    return c >= k
