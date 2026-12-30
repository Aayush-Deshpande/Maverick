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

A healthy record of an hour or more also sets the alarm EVENTS: 1 % of seconds would be 36 s of alarm in every hour, while
operators count alarms. event_threshold then raises each level until the held-out record has no more events than
false_alarms_per_hour allows.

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
from backend.detect.cusum import (BLOCK_S, CAP_FACTOR, H_MIN, LONG_RECORD_S, MIN_FLIGHTS, TwoSidedCusum, block_means, drift_allowance, flight_drift_level,
                                  flight_slices, load_detect_config)
from backend.detect.reference import MAX_GAP_S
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
        self._last_t: Optional[float] = None
        self.healthy_cov: Optional[np.ndarray] = None    # spread of healthy flights around the twin, for the isolator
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
        if gate is None:
            gate = PersistenceGate(int(dc["persistence_k"]["value"]), int(dc["persistence_n"]["value"]))
        dt = float(np.median(np.diff([f.t for f in frames])))              # the record may be thinned
        rate, join = float(dc["false_alarms_per_hour"]["value"]), float(dc["alarm_join_s"]["value"])
        for s in scorers:                                                  # a long record: limit alarm EVENTS, not seconds
            level = event_threshold(s.score(Zho), dt, gate, rate, join)
            thr[s.name] = max(thr[s.name], level or 0.0)
        z_ho = np.clip(raw_ho, -Z_CLIP, Z_CLIP)                            # scored the same way in service
        cusum = TwoSidedCusum(len(cal.channel_names()), drift_allowance(z_ho, dc["cusum_k_sigma"]["value"], max(1, round(BLOCK_S / dt))))
        thr[cusum.name] = max(conformal_threshold(cusum.run(z_ho, dt), alpha), H_MIN)
        unseen, healthy_cov = unseen_flights(frames), None
        if unseen and sum(map(len, unseen)) * dt >= LONG_RECORD_S:         # several flights: how healthy days really differ
            cusum.k, thr[cusum.name] = flight_drift_level(unseen, dc["cusum_k_sigma"]["value"], dt, rate, alpha, join)
            healthy_cov = healthy_covariance(unseen, max(1, round(BLOCK_S / dt)))
        cusum.cap = CAP_FACTOR * thr[cusum.name]
        ae = AutoencoderScorer(dc["autoencoder"]).fit(Ztr)
        thr[ae.name] = ae.evt_threshold(ae.score(Zho), float(dc["autoencoder"]["evt_alpha"]["value"]))
        det = cls(cal, scorers, thr, alpha, gate, cusum, ae)
        det.healthy_cov = healthy_cov
        return det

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
            gap = 1.0 if self._last_t is None else frame.t - self._last_t
            stat = self.cusum.update(z, gap if 0.0 < gap <= MAX_GAP_S else 1.0)
            self._last_t = frame.t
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


FOLDS = 5


def unseen_flights(frames: Sequence[Frame]) -> List[np.ndarray]:
    """Clipped residuals of every flight in the record, each scored by a calibration fitted without it (whole flights in
    FOLDS groups, so the cost stays at FOLDS extra fits). Empty when the record holds too few flights."""
    parts = [frames[a:b] for a, b in flight_slices([f.t for f in frames])]
    if len(parts) < MIN_FLIGHTS:
        return []
    folds, out = min(FOLDS, len(parts)), [np.empty(0)] * len(parts)
    for k in range(folds):
        cal = TailCalibration.fit([f for i, p in enumerate(parts) if i % folds != k for f in p])
        for i in range(k, len(parts), folds):
            cal.reference.last_t = None
            out[i] = np.vstack([cal.z(f) for f in parts[i]])
    return out


def healthy_covariance(flights: Sequence[np.ndarray], block: int) -> np.ndarray:
    """Second moment of the five-minute mean residuals of unseen healthy flights (abnormal blocks left out)."""
    means = np.vstack([block_means(z, block) for z in flights])
    return means.T @ means / max(len(means), 1)


def _gate_statistic(scores: np.ndarray, gate: PersistenceGate) -> np.ndarray:
    """k-th largest of the last n scores: the gate confirms exactly when this exceeds the threshold."""
    padded = np.r_[np.full(gate.n - 1, -np.inf), np.asarray(scores, dtype=float)]
    w = np.lib.stride_tricks.sliding_window_view(padded, gate.n)
    return np.partition(w, gate.n - gate.k, axis=1)[:, gate.n - gate.k]


def alarm_events(scores: np.ndarray, threshold: float, dt: float, gate: PersistenceGate, join_s: float = 60.0) -> int:
    """Number of separate confirmed alarms: confirmed frames less than join_s apart belong to one event."""
    at = np.flatnonzero(_gate_statistic(scores, gate) > threshold) * dt
    return 0 if len(at) == 0 else 1 + int((np.diff(at) > join_s).sum())


def event_threshold(scores: np.ndarray, dt: float, gate: PersistenceGate, per_hour: float, join_s: float = 60.0) -> Optional[float]:
    """Lowest level at which a healthy record has no more alarm events than per_hour allows (rounded down, so a record
    shorter than 1 / per_hour must be free of them). None for a record under an hour: it cannot speak about a rate."""
    seconds = len(scores) * dt
    if seconds < LONG_RECORD_S:
        return None
    allowed = int(per_hour * seconds / 3600.0)
    levels = np.unique(_gate_statistic(scores, gate))
    lo, hi = 0, len(levels) - 1                              # events(levels[-1]) = 0
    while lo < hi:
        mid = (lo + hi) // 2
        if alarm_events(scores, levels[mid], dt, gate, join_s) <= allowed:
            hi = mid
        else:
            lo = mid + 1
    return float(levels[hi])


def conformal_threshold(nominal_scores: np.ndarray, alpha: float) -> float:
    """Split-conformal upper quantile: ceil((n+1)(1-alpha))/n-th order statistic of nominal scores."""
    s = np.sort(np.asarray(nominal_scores, dtype=float))
    n = len(s)
    k = min(n, int(math.ceil((n + 1) * (1.0 - alpha))))
    return float(s[k - 1])
