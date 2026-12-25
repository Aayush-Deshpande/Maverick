"""
ResidualDetector -- calibrated-residual detector with split-conformal thresholds and a persistence gate
(backlog W1, decisions D31/D36).

Pipeline per frame:  Frame -> TailCalibration.z -> 13 features -> {fly_bloom, mahalanobis, max_abs_z}
scores -> per-scorer conformal threshold -> alarm if ANY scorer exceeds its threshold ("raw alarm") ->
PersistenceGate (k of the last n frames) -> confirmed alarm.  Evidence = the top |z| channels, so every
alarm is explainable without a model.

Two side channels never feed the alarm above: the two-sided CUSUM slow-drift channel (M3-02) and the
autoencoder novelty channel with an EVT threshold (M3-04, backend/detect/autoencoder.py), which has its own
persistence gate. On a nominal hour the novelty channel still fires on the diesels (PROGRESS M3-04), so it is
reported as evidence only until the M3-08 evaluation harness shows it adds detection without false alarms.

Thresholds are split-conformal quantiles of scores on held-out NOMINAL calibration frames: for a
per-scorer target false-alarm rate ``alpha`` the raw false-alarm rate on exchangeable nominal frames is
<= alpha (finite-sample quantile ceil((n+1)(1-alpha))/n).  This is a guarantee about nominal frames of the
same tail and distribution only; it is not a guarantee against distribution shift.
"""

from __future__ import annotations

import math
from collections import deque
from dataclasses import dataclass
from typing import Deque, Dict, List, Optional, Sequence

import numpy as np

from backend.core.frame import Frame
from backend.detect.autoencoder import AutoencoderScorer
from backend.detect.calibration import Z_CLIP, TailCalibration
from backend.detect.cusum import TwoSidedCusum, load_detect_config
from backend.detect.scorers import FlyMagnitudeScorer, MaxAbsZ, Mahalanobis


@dataclass
class DetectionResult:
    t: float
    scores: Dict[str, float]
    ratios: Dict[str, float]           # score / threshold (>1 means over)
    raw_alarm: bool
    confirmed: bool
    top_channels: List[tuple]          # [(channel, z)] largest |z| first
    evidence_class: str = "SIMULATION"  # set by the caller's source; PLANT frames -> SIMULATION
    # M3-02 slow-drift channel (two-sided CUSUM), kept apart from the per-frame alarm: {stat, ratio, alarm, top}
    drift: Optional[Dict[str, object]] = None
    # M3-04 autoencoder novelty channel (EVT threshold, own persistence gate): {score, ratio, raw, alarm}
    novelty: Optional[Dict[str, object]] = None
    # unclipped residual z-vector in calibration channel order (input of the M3-05 isolator)
    z_raw: Optional[np.ndarray] = None
    channel_names: Optional[List[str]] = None   # names of z_raw entries (published as the state message residuals)

    @property
    def score(self) -> float:
        return float(self.scores.get("mahalanobis", max(self.scores.values()) if self.scores else 0.0))

    @property
    def threshold(self) -> float:
        m_score = self.scores.get("mahalanobis", 0.0)
        m_ratio = self.ratios.get("mahalanobis", 1.0)
        if m_ratio > 0:
            return float(m_score / m_ratio)
        return 1.0

    @property
    def alarm(self) -> bool:
        return self.raw_alarm


class PersistenceGate:
    """Confirm only when >= k of the last n raw alarms fired (edge downlink gate, D34)."""

    def __init__(self, k: int = 3, n: int = 5) -> None:
        if not 1 <= k <= n:
            raise ValueError("need 1 <= k <= n")
        self.k, self.n = k, n
        self._buf: Deque[bool] = deque(maxlen=n)

    def update(self, raw: bool) -> bool:
        self._buf.append(bool(raw))
        return sum(self._buf) >= self.k

    def reset(self) -> None:
        self._buf.clear()


class ResidualDetector:
    def __init__(self, calibration: TailCalibration, scorers: Sequence, thresholds: Dict[str, float],
                 alpha: float, gate: PersistenceGate | None = None, cusum: TwoSidedCusum | None = None,
                 novelty: AutoencoderScorer | None = None) -> None:
        self.cal = calibration
        self.cusum = cusum                       # M3-02: slow-drift accumulator (None on old saved detectors)
        self.novelty = novelty                   # M3-04: autoencoder novelty scorer (None on old saved detectors)
        self.novelty_gate = PersistenceGate(gate.k, gate.n) if gate is not None else PersistenceGate()
        self.scorers = {s.name: s for s in scorers}
        self.thresholds = dict(thresholds)
        self.alpha = alpha
        self.gate = gate or PersistenceGate()

    # ---- training ------------------------------------------------------------------------
    @classmethod
    def calibrate(cls, nominal_frames: Sequence[Frame], alpha: float = 0.01,
                  holdout_frac: float = 0.3, gate: PersistenceGate | None = None) -> "ResidualDetector":
        """Fit tail calibration + scorers on the first (1-holdout) of the nominal frames (in order) and
        conformal thresholds on the rest.  Frames must be nominal -- the caller certifies that (e.g. first
        flight-line run-up, or plant frames with no injected fault); nothing here can check it."""
        frames = list(nominal_frames)
        cut = int(len(frames) * (1.0 - holdout_frac))
        if cut < 50 or len(frames) - cut < int(math.ceil(1.0 / alpha)):
            raise ValueError(f"need >= 50 fit frames and >= {int(math.ceil(1.0 / alpha))} holdout frames "
                             f"for alpha={alpha}; got {len(frames)} total")
        cal = TailCalibration.fit(frames[:cut])
        Ztr = np.vstack([cal.features(cal.z(f)) for f in frames[:cut]])
        raw_ho = np.vstack([cal.z(f) for f in frames[cut:]])           # once, in time order (stateful reference)
        Zho = np.vstack([cal.features(z) for z in raw_ho])
        scorers = [FlyMagnitudeScorer(Ztr.shape[1]).fit(Ztr), Mahalanobis().fit(Ztr), MaxAbsZ().fit(Ztr)]
        thr = {s.name: conformal_threshold(s.score(Zho), alpha) for s in scorers}
        dc = load_detect_config()
        cusum = TwoSidedCusum(len(cal.channel_names()), dc["cusum_k_sigma"]["value"])
        thr[cusum.name] = max(conformal_threshold(cusum.run(raw_ho), alpha), 1e-6)
        ae = AutoencoderScorer(dc["autoencoder"]).fit(Ztr)
        thr[ae.name] = ae.evt_threshold(ae.score(Zho), float(dc["autoencoder"]["evt_alpha"]["value"]))
        if gate is None:
            gate = PersistenceGate(int(dc["persistence_k"]["value"]), int(dc["persistence_n"]["value"]))
        return cls(cal, scorers, thr, alpha, gate, cusum, ae)

    # ---- inference -----------------------------------------------------------------------
    def score(self, frame: Frame, top_k: int = 3, shielded_channels: Sequence[str] | None = None) -> DetectionResult:
        z_raw = self.cal.z(frame, shielded_channels=shielded_channels, clip=False)   # stateful reference: once per frame
        z = np.clip(z_raw, -Z_CLIP, Z_CLIP)
        feat = self.cal.features(z)[None, :]
        scores = {n: float(s.score(feat)[0]) for n, s in self.scorers.items()}
        ratios = {n: scores[n] / max(self.thresholds[n], 1e-12) for n in scores}
        raw = any(r > 1.0 for r in ratios.values())
        names = self.cal.channel_names()
        order = np.argsort(-np.abs(z))[:top_k]
        drift = None
        if self.cusum is not None:
            stat = self.cusum.update(z)
            ratio = stat / max(self.thresholds[self.cusum.name], 1e-12)
            drift = {"stat": stat, "ratio": ratio, "alarm": ratio > 1.0, "top": self.cusum.top(names)}
        novelty = None
        if self.novelty is not None:
            s = float(self.novelty.score(feat)[0])
            ratio = s / max(self.thresholds[self.novelty.name], 1e-12)
            novelty = {"score": s, "ratio": ratio, "raw": ratio > 1.0, "alarm": self.novelty_gate.update(ratio > 1.0)}
        return DetectionResult(frame.t, scores, ratios, raw, self.gate.update(raw),
                               [(names[i], float(z[i])) for i in order], drift=drift, novelty=novelty, z_raw=z_raw,
                               channel_names=list(names))


def conformal_threshold(nominal_scores: np.ndarray, alpha: float) -> float:
    """Split-conformal upper quantile: ceil((n+1)(1-alpha))/n-th order statistic of nominal scores."""
    s = np.sort(np.asarray(nominal_scores, dtype=float))
    n = len(s)
    k = min(n, int(math.ceil((n + 1) * (1.0 - alpha))))
    return float(s[k - 1])
