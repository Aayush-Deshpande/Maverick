"""Bayesian fault isolation on residual signatures (card M3-05, idea text I-05, P Part 0 rule 4).

Evidence: the detector's unclipped residual z-vector (backend/detect/calibration.py; measured minus the nominal
model, per tail), exponentially averaged over window_frames. Hypotheses:
  - NOMINAL: zbar ~ N(0, v I)
  - process fault f at location l: zbar ~ N(s * m_f,l, v I), severity s ~ U[0, S]. m_f,l is the CALIBRATED
    signature (configs/diagnose/signatures/<engine>.json, measured at severity 1); cylinder faults are measured
    at one cylinder and the cylinder channels are permuted for the others;
  - sensor fault on channel c (S02 bias / S03 drift that the one-channel FDI checks cannot see): only channel c
    moves, zbar ~ N(b e_c, v I), b ~ U[-B, B]. A process fault moves its physically coupled channels together, so
    the two are told apart by the other channels, not by the size of the offset. Bias and drift have the same
    pattern; they are told apart by time: an offset that keeps growing at a steady rate over the drift_trend window
    is reported as the drift (S03), one that ramps in and holds as the bias (S02).
The severity is integrated out in closed form (Gaussian x uniform -> normal CDF difference), which also gives the
Occam penalty: a hypothesis that could explain anything pays for it. Priors come from the FMECA occurrence of the
fault's mode (docs/reliability/fmeca.json, mapping in configs/diagnose/isolation.json). Posterior over all
hypotheses = softmax(log prior + log marginal likelihood). Signatures closer than the ambiguity cosine form one
ambiguity group (they cannot be separated by these channels; the report says so instead of guessing).
A real engine differs from its twin a little on every healthy flight, and several readings then move together. When the
detector has seen enough separate healthy flights (healthy_covariance) that spread C is part of the noise: zbar ~ N(mean,
v I + C). A pattern that healthy flights show as well is then weak evidence. Without such a record C = 0.
Reads only the residual vector: no plant truth, no injected-fault list (tests/test_no_truth_leak.py).
"""
from __future__ import annotations

import json
import math
from collections import deque
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Sequence

import numpy as np
from scipy.special import ndtr

from backend.sim.source import registry          # cached registry: the schema check runs once

ROOT = Path(__file__).resolve().parents[2]
SIGNATURES = ROOT / "configs" / "diagnose" / "signatures"
SETTINGS = ROOT / "configs" / "diagnose" / "isolation.json"
FMECA = ROOT / "docs" / "reliability" / "fmeca.json"
NOMINAL = "NOMINAL"
LONE_SENSOR_HEADROOM = 1.2          # the lifted bound sits this far above the offset it has to contain
SENSOR_FAULT_ID = "S02"            # a single-channel offset; a steadily growing one is relabelled (drift_trend)


def _v(d: Dict, k: str):
    return d[k]["value"]


@dataclass
class IsolationHypothesis:
    fault_id: Optional[str]
    name: str
    kind: str                          # NOMINAL | PROCESS | SENSOR
    posterior: float
    cylinder: Optional[int] = None
    channel: Optional[str] = None
    severity: Optional[float] = None   # MAP severity relative to the signature (1 = calibrated severity 1)
    group: Optional[str] = None        # ambiguity group id (hypotheses that cannot be told apart)
    supporting: List[tuple] = field(default_factory=list)       # (channel, z) agreeing with the signature
    contradicting: List[tuple] = field(default_factory=list)    # (channel, z) the signature predicts but is absent

    def to_dict(self) -> Dict:
        return {"fault_id": self.fault_id, "name": self.name, "kind": self.kind, "posterior": round(self.posterior, 4),
                "cylinder": self.cylinder, "channel": self.channel,
                "severity": None if self.severity is None else round(self.severity, 3), "group": self.group,
                "supporting": [{"channel": c, "z": round(z, 2)} for c, z in self.supporting],
                "contradicting": [{"channel": c, "z": round(z, 2)} for c, z in self.contradicting]}


def _log_marginal(z: np.ndarray, m: np.ndarray, var: float, lo: float, hi: float) -> tuple[float, float]:
    """log of (1/(hi-lo)) * integral_lo^hi N(z; s m, var I) ds (constants common to all hypotheses dropped),
    and the MAP amplitude clipped to [lo, hi]."""
    a = float(m @ m) / var
    c = float(z @ z) / var
    if a <= 1e-12:
        return -0.5 * c, 0.0
    b = float(z @ m) / var
    s_hat = b / a
    ra = math.sqrt(a)
    mass = float(ndtr(ra * (hi - s_hat)) - ndtr(ra * (lo - s_hat)))
    log_int = -0.5 * (c - b * b / a) + 0.5 * math.log(2 * math.pi / a) + math.log(max(mass, 1e-300))
    return log_int - math.log(hi - lo), min(max(s_hat, lo), hi)


class BayesianIsolator:
    def __init__(self, engine_id: str, channels: Sequence[str], healthy_cov: Optional[np.ndarray] = None) -> None:
        self.engine_id = engine_id
        self.channels = list(channels)
        cfg = json.loads(SETTINGS.read_text(encoding="utf-8"))
        self.var = float(_v(cfg, "residual_var"))
        # W with W'W = inverse of (v I + C): whitened vectors have unit variance
        self.whiten = None if healthy_cov is None else np.linalg.inv(np.linalg.cholesky(self.var * np.eye(len(self.channels)) + healthy_cov))
        self.s_max = float(_v(cfg, "severity_max"))
        self.b_max = float(_v(cfg, "sensor_bias_max_z"))
        self.corroborate_z = float(_v(cfg, "hazard_corroboration_z"))
        self.cos_amb = float(_v(cfg, "ambiguity_cosine"))
        self.top_k = int(_v(cfg, "top_k"))
        self.min_post = float(_v(cfg, "min_posterior"))
        self.alpha = 1.0 / float(_v(cfg, "window_frames"))
        self.trend = _v(cfg, "drift_trend")
        self.offset_hist: Dict[str, deque] = {}           # sensor hypothesis -> (t, least-squares offset) history
        fm_map, default_occ = _v(cfg, "fmeca_map"), float(_v(cfg, "default_occurrence"))
        occ = {m["mode_id"]: float(m["occurrence"]) for m in json.loads(FMECA.read_text(encoding="utf-8"))["modes"]}
        reg = registry()
        self.names: Dict[str, str] = {}
        self.hazards = {f.id for f in reg.all() if f.raw.get("immediate_no_go")}
        sig_path = SIGNATURES / f"{engine_id}.json"
        sig = json.loads(sig_path.read_text(encoding="utf-8")) if sig_path.exists() else {"faults": {}, "channels": []}
        self.available = sig_path.exists()
        n_cyl = sum(1 for c in self.channels if c.startswith("cht_"))
        loc = int(sig.get("location_cylinder", 1))
        index = {c: i for i, c in enumerate(self.channels)}
        # hypothesis table: (fault_id, kind, cylinder, channel, mean vector, log prior)
        self.hyp: List[tuple] = []
        for fid, entry in sig["faults"].items():
            spec = reg.get(fid)
            self.names[fid] = spec.name
            # a held fault changes its face as the engine heats up, slows or saturates: every distinct pattern is a phase
            # of ONE hypothesis and shares its prior; posterior() adds them back together
            phases = [entry["z"], *entry.get("phases", [])]
            prior = math.log(occ.get(fm_map.get(fid) or "", default_occ)) - math.log(len(phases))
            for zv in phases:
                base = np.zeros(len(self.channels))
                for ch, val in zip(sig["channels"], zv):
                    if ch in index:
                        base[index[ch]] = val
                if entry["scope"] == "CYLINDER":
                    for k in range(1, n_cyl + 1):
                        self.hyp.append((fid, "PROCESS", k, None, self._move_cylinder(base, loc, k, n_cyl),
                                         prior - math.log(n_cyl)))
                else:
                    self.hyp.append((fid, "PROCESS", None, None, base, prior))
        self.one_channel = self._one_channel_faults()
        s_prior = math.log(occ.get(fm_map.get(SENSOR_FAULT_ID) or "", default_occ)) - math.log(max(len(self.channels), 1))
        self.names[SENSOR_FAULT_ID] = reg.get(SENSOR_FAULT_ID).name
        self.names[self.trend["fault_id"]] = reg.get(self.trend["fault_id"]).name
        shared = _v(cfg, "shared_sensors")                  # sensor name -> prefix of the channels it feeds (D61)
        grouped = {ch for ch in self.channels for p in shared.values() if ch.startswith(p)}
        for i, ch in enumerate(self.channels):
            if ch in grouped:
                continue
            e = np.zeros(len(self.channels))
            e[i] = 1.0
            self.hyp.append((SENSOR_FAULT_ID, "SENSOR", None, ch, e, s_prior))
        self.sensor_groups: Dict[str, List[int]] = {}
        for sensor, prefix in shared.items():                # one hypothesis: all of that sensor's channels shift
            idx = [i for i, ch in enumerate(self.channels) if ch.startswith(prefix)]
            if idx:
                self.sensor_groups[sensor] = idx
                e = np.zeros(len(self.channels))
                e[idx] = 1.0 / math.sqrt(len(idx))
                self.hyp.append((SENSOR_FAULT_ID, "SENSOR", None, sensor, e, s_prior))
        best_prior = max((h[5] for h in self.hyp), default=0.0)
        self.nominal_prior = best_prior + float(_v(cfg, "nominal_log_odds"))
        self.groups = self._ambiguity_groups()
        self.zbar: Optional[np.ndarray] = None

    @staticmethod
    def _move_cylinder(v: np.ndarray, src: int, dst: int, n: int) -> np.ndarray:
        """Signature measured at cylinder src -> the same fault at cylinder dst (swap both cylinder blocks)."""
        out = v.copy()
        for block in (0, n):
            a, b = block + src - 1, block + dst - 1
            out[a], out[b] = v[b], v[a]
        return out

    def _one_channel_faults(self) -> Dict[str, str]:
        """Fault -> its channel, for faults whose every pattern moves that channel and leaves all others within
        hazard_corroboration_z."""
        found: Dict[str, set] = {}
        for fid, _kind, _cyl, _ch, m, _prior in self.hyp:
            i = int(np.argmax(np.abs(m)))
            rest = float(np.max(np.abs(np.delete(m, i)), initial=0.0))
            clear = rest <= self.corroborate_z < abs(float(m[i]))
            found.setdefault(fid, set()).add(self.channels[i] if clear else None)
        return {fid: next(iter(chs)) for fid, chs in found.items() if len(chs) == 1 and None not in chs}

    def _ambiguity_groups(self) -> List[str]:
        """Group id per hypothesis: collinear signatures (|cos| >= ambiguity cosine) share the first one's id."""
        ids: List[str] = []
        units = [h[4] / max(np.linalg.norm(h[4]), 1e-12) for h in self.hyp]
        for i, h in enumerate(self.hyp):
            gid = None
            for j in range(i):
                if float(units[i] @ units[j]) >= self.cos_amb:
                    gid = ids[j]
                    break
            ids.append(gid or f"G{i}")
        return ids

    def reset(self) -> None:
        self.zbar = None
        self.offset_hist.clear()

    def update(self, z: Sequence[float]) -> None:
        """Feed one frame's unclipped residual z-vector (in self.channels order); NaN = unmeasured (no evidence)."""
        z = np.nan_to_num(np.asarray(z, dtype=float), nan=0.0)
        self.zbar = z if self.zbar is None else self.zbar + self.alpha * (z - self.zbar)

    def posterior(self, coupling: Optional[np.ndarray] = None, t: Optional[float] = None) -> List[IsolationHypothesis]:
        """Ranked hypotheses (NOMINAL included) for the current averaged residual. coupling: the calibration's
        sensor_coupling for the latest frame (a biased INPUT sensor also moves the channels predicted from it);
        without it a sensor hypothesis moves its own channel only. t: simulated time of the frame, which enables
        the drift-vs-bias trend test (without it every sensor offset is reported as the bias)."""
        if self.zbar is None:
            return []
        out = self._rank(coupling, t)
        # a hazard fault grounds the aircraft at once, so one odd sensor is not enough evidence for it: when a single
        # sensor offset of any size leaves every other channel normal, the offset bound is lifted and it is ranked again
        if out[0].fault_id in self.hazards:
            wide = self._rank(coupling, t, lone_sensor=True)
            if wide[0].kind == "SENSOR":
                return wide
        # a fault known by one channel only (oil cooler blockage: the oil temperature) looks like that channel's sender. The
        # twin tells them apart: a wrong sender also shifts what is predicted FROM it, a real change does not
        lone = self.one_channel.get(out[0].fault_id or "")
        if lone is not None and self._sender_explains(coupling, lone):
            sender = self._rank(coupling, t, lone_sensor=True, without=out[0].fault_id)
            if sender[0].kind == "SENSOR" and sender[0].channel == lone:
                return sender
        return out

    def _sender_explains(self, coupling: Optional[np.ndarray], ch: str) -> bool:
        """One offset of ch's sender leaves every channel within hazard_corroboration_z, and the test means something: the
        offset should have moved another channel by twice that (without a coupling nothing is predicted from ch)."""
        i = self.channels.index(ch)
        m = np.eye(len(self.channels))[i] if coupling is None else coupling[:, i]
        shift = float(self.zbar @ m) / max(float(m @ m), 1e-12) * m
        if float(np.max(np.abs(self.zbar - shift))) > self.corroborate_z:
            return False
        return coupling is None or float(np.max(np.abs(np.delete(shift, i)))) > 2.0 * self.corroborate_z

    def _bias_bound(self, z: np.ndarray, m: np.ndarray) -> float:
        b = abs(float(z @ m)) / max(float(m @ m), 1e-12)
        rest = z - float(z @ m) / max(float(m @ m), 1e-12) * m
        return max(self.b_max, b * LONE_SENSOR_HEADROOM) if float(np.max(np.abs(rest))) <= self.corroborate_z else self.b_max

    def _rank(self, coupling: Optional[np.ndarray], t: Optional[float], lone_sensor: bool = False,
              without: Optional[str] = None) -> List[IsolationHypothesis]:
        z = self.zbar
        W = self.whiten
        zw, var = (z, self.var) if W is None else (W @ z, 1.0)
        logs = [self.nominal_prior - 0.5 * float(zw @ zw) / var]
        sev = [None]
        idx = {c: i for i, c in enumerate(self.channels)}
        for fid, kind, cyl, ch, m, prior in self.hyp:
            if kind == "SENSOR" and coupling is not None:
                m = self._coupled(coupling, idx, ch)
            if kind == "PROCESS":
                lo, hi = 0.0, self.s_max
            else:
                hi = self._bias_bound(z, m) if lone_sensor else self.b_max
                lo = -hi
            ll, s = _log_marginal(zw, m if W is None else W @ m, var, lo, hi) if fid != without else (-math.inf, None)
            logs.append(prior + ll)
            sev.append(s)
        logs = np.array(logs)
        p = np.exp(logs - logs.max())
        p /= p.sum()
        order = np.argsort(-p)
        total: Dict[tuple, float] = {}                   # phases of one fault (same id/cylinder/channel) add up
        for i in range(1, len(p)):
            h = self.hyp[i - 1]
            total[(h[0], h[2], h[3])] = total.get((h[0], h[2], h[3]), 0.0) + float(p[i])
        out: List[IsolationHypothesis] = []
        seen = set()
        for i in order:
            if len(out) > self.top_k:
                break
            if i == 0:
                if p[0] < self.min_post and out:
                    continue
                out.append(IsolationHypothesis(None, NOMINAL, "NOMINAL", float(p[0])))
                continue
            fid, kind, cyl, ch, m, _prior = self.hyp[i - 1]
            key = (fid, cyl, ch)
            if key in seen:
                continue
            seen.add(key)
            if total[key] < self.min_post and out:
                continue
            if kind == "SENSOR" and coupling is not None:
                m = self._coupled(coupling, idx, ch)
            if kind == "SENSOR" and self._is_drift(ch, z, m, t):
                fid = self.trend["fault_id"]
            out.append(IsolationHypothesis(fid, self.names.get(fid, fid), kind, total[key], cylinder=cyl, channel=ch,
                                           severity=sev[i], group=self.groups[i - 1],
                                           supporting=self._evidence(z, m, agree=True),
                                           contradicting=self._evidence(z, m, agree=False)))
        out.sort(key=lambda h: -h.posterior)
        return out

    def _is_drift(self, ch: str, z: np.ndarray, m: np.ndarray, t: Optional[float]) -> bool:
        """Record this sensor hypothesis's least-squares offset (unclipped, unlike the MAP severity) and test whether
        it grew steadily over every segment of the trend window."""
        if t is None:
            return False
        w, n = float(self.trend["window_s"]), int(self.trend["segments"])
        hist = self.offset_hist.setdefault(ch, deque())
        b = float(z @ m) / max(float(m @ m), 1e-12)
        hist.append((t, b))
        while len(hist) > 1 and hist[1][0] <= t - w:      # keep one sample at or before the window start
            hist.popleft()
        if not hist or hist[0][0] > t - w:
            return False                                 # not watched for a whole window yet
        ts = np.array([h[0] for h in hist])
        bs = np.array([h[1] for h in hist])
        edges = [np.interp(t - w + k * w / n, ts, bs) for k in range(n + 1)]
        sign = 1.0 if edges[-1] >= edges[0] else -1.0     # the offset's magnitude grows away from zero
        growth = [sign * (b1 - b0) for b0, b1 in zip(edges, edges[1:])]
        mean = sum(growth) / n
        return sign * edges[-1] > 0 and all(
            g >= float(self.trend["min_segment_growth_z"]) and g >= float(self.trend["uniformity"]) * mean for g in growth)

    def _coupled(self, coupling: np.ndarray, idx: Dict[str, int], ch: str) -> np.ndarray:
        """Sensor-offset signature through the calibration coupling: one channel, or a shared sensor's channels."""
        if ch in idx:
            return coupling[:, idx[ch]]
        cols = self.sensor_groups[ch]
        return coupling[:, cols].sum(axis=1) / math.sqrt(len(cols))

    def _evidence(self, z: np.ndarray, m: np.ndarray, agree: bool, k: int = 3) -> List[tuple]:
        """Channels that support the hypothesis (z along the signature) or contradict it (signature expects a
        clear move that is absent or opposite). Per-channel contribution = z_i * m_i / |m|."""
        norm = max(float(np.linalg.norm(m)), 1e-12)
        contrib = z * m / norm
        if agree:
            idx = [i for i in np.argsort(-contrib) if contrib[i] > 0][:k]
        else:
            expected = np.abs(m) / norm > 0.3
            idx = [i for i in np.argsort(contrib) if expected[i] and contrib[i] < 0.5 * abs(m[i]) / norm][:k]
        return [(self.channels[i], float(z[i])) for i in idx]
