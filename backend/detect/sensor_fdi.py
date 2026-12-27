"""Sensor validation: fault detection and isolation for the sensors themselves (card M3-03, idea text section 6,
PS C "sensor drift/failure").

Per channel, every frame, from the measured Frame only:
  DROPOUT       the reading is missing (S05)
  OUT_OF_RANGE  outside the sender's measuring range (S06)
  RATE_SPIKE    a jump faster than the physical process can move (open thermocouple, ADC glitch)
  FROZEN        window variance far below the sender's own noise (S01 stuck). A recorder that rounds makes healthy readings
                stand still too, so the check learns from healthy frames how long each reading of THIS engine stays
                still (learn). A still reading is then frozen when it lasts much longer than that, or when the twin's
                expected value has moved away while the reading has not (expect)
  NOISY         successive-difference variance far above the sender's noise (S04), or, once an hour or more of healthy
                record is learned, twice the largest noise seen there. Per-cylinder channels (cht_N,
                egt_N) are tested as the reading minus the mean of the other cylinders: a load step moves every
                cylinder together and cancels, one sender's own noise does not
  LANE_DISAGREE lane A and lane B differ by more than the lane tolerance (S07)
A failed channel is quarantined: detection, the observer and status stop using it, and the runtime publishes the
observer's estimate in its place with quality VIRTUAL. Automatic quarantines recover after a run of clean frames;
operator quarantines stay until cleared. Bias and slow drift (S02/S03) move a channel the way a real fault does, so
one sensor alone cannot tell them apart: they are left to the diagnosis (hypotheses "sensor" vs "process", M3-05),
never silently quarantined - a real failure must not be hidden (lesson of the legacy validator, M2-02).
Sender noise comes from configs/physics sensors (the same datasheet figures the simulator uses); ranges, rates and
windows from configs/detect.json fdi.
"""
from __future__ import annotations

import time
from collections import deque
from dataclasses import dataclass, field
from typing import Any, Deque, Dict, Iterable, List, Optional, Set

from backend.detect.cusum import LONG_RECORD_S, load_detect_config
from backend.sim.params import physics_values

MAD_TO_SIGMA = 0.6745          # median |x| of a unit normal
SQRT6 = 6 ** 0.5               # sigma of a second difference of white noise = sqrt(6) sigma
ROUNDING_FLIP = 2.0 / MAD_TO_SIGMA / SQRT6 * 1.001     # largest estimate a rounded reading gives by flipping between two steps (second difference 2 steps)


@dataclass
class ChannelVerdict:
    channel: str
    fault: str
    detail: str


@dataclass
class FdiReport:
    failed: List[str]
    verdicts: List[ChannelVerdict]
    latency_ms: float
    quarantined: List[str] = field(default_factory=list)

    @property
    def all_valid(self) -> bool:
        return not self.quarantined

    def to_dict(self) -> Dict[str, Any]:
        return {"all_sensors_valid": self.all_valid, "failed_channels": list(self.quarantined),
                "new_faults": [{"channel": v.channel, "fault": v.fault, "detail": v.detail} for v in self.verdicts],
                "latency_ms": round(self.latency_ms, 3),
                "advisory": (f"{len(self.quarantined)} sensor(s) quarantined: {', '.join(self.quarantined)}"
                             if self.quarantined else None)}


def rounding_step(values: List[float]) -> float:
    """Smallest difference between two values of a record: the recorder's rounding step; practically zero for an unrounded reading."""
    seen = sorted({round(v, 9) for v in values})
    return min((b - a for a, b in zip(seen, seen[1:])), default=0.0)


def frame_channels(frame: Any) -> Dict[str, Optional[float]]:
    out: Dict[str, Optional[float]] = {}
    for name in ("rpm", "prop_rpm", "map_kpa", "coolant_t", "oil_p", "oil_t", "fuel_flow", "fuel_p", "rail_p",
                 "gearbox_t", "bus_v"):
        if hasattr(frame, name):
            out[name] = getattr(frame, name)
    for prefix in ("cht", "egt"):
        for i, v in enumerate(getattr(frame, prefix, []) or [], start=1):
            out[f"{prefix}_{i}"] = v
    return out


class SensorFDI:
    def __init__(self, engine_id: str) -> None:
        c = load_detect_config()["fdi"]
        self.kinds: Dict[str, str] = c["kinds"]
        self.range = {k: v for k, v in c["range"].items() if k != "ref"}
        self.rate = {k: v for k, v in c["max_rate_per_s"].items() if k != "ref"}
        self.freeze_n = int(c["freeze_window"]["value"])
        self.freeze_frac = float(c["freeze_var_fraction"]["value"])
        self.noise_n = int(c["noise_window"]["value"])
        self.noise_factor = float(c["noise_var_factor"]["value"])
        self.still_margin = float(c["still_margin"]["value"])
        self.noise_margin = float(c["noise_margin"]["value"])
        self.moved_sigma = float(c["still_moved_sigma"]["value"])
        self.gap_s = float(c["gap_reset_s"]["value"])
        self.lane_sigma = float(c["lane_sigma"]["value"])
        self.recover_n = int(c["recover_frames"]["value"])
        self.noise = physics_values(engine_id, "sensors")
        self._hist: Dict[str, Deque[float]] = {}
        self._nhist: Dict[str, Deque[float]] = {}  # noise-test series (common mode removed for cylinder groups)
        self._prev: Dict[str, tuple] = {}
        self._auto: Dict[str, int] = {}          # channel -> clean frames since quarantine
        self._manual: Set[str] = set()
        self.longest_still: Dict[str, float] = {}     # s, per channel, on this engine's healthy record (learn)
        self.healthy_noise: Dict[str, float] = {}     # largest noise estimate per channel on that record (records of an hour or more)
        self.healthy_step: Dict[str, float] = {}      # rounding step of the recorder per channel (0: not rounded), from the same record
        self._noise_seen: Dict[str, float] = {}
        self._still_since: Dict[str, float] = {}
        self._expected: Dict[str, tuple] = {}         # channel -> (expected value, its residual sigma), from the twin
        self._expected_then: Dict[str, float] = {}    # expected value when the reading came to a stand
        self._moved: Dict[str, int] = {}              # frames in a row in which the expected value was far from then

    # -- sender model ---------------------------------------------------------------------------------------
    def kind(self, channel: str) -> Optional[str]:
        return self.kinds.get(channel.rsplit("_", 1)[0] if channel[-1:].isdigit() else channel)

    def sigma(self, channel: str, value: float) -> float:
        k, n = self.kind(channel), self.noise
        if k in ("temperature", "egt"):
            return n["noise_temperature_c"]
        if k in ("pressure_bar", "rail_bar", "pressure_kpa"):
            s = n["noise_pressure_rel"] * abs(value)
            return max(s, n.get("noise_pressure_floor_bar", 0.0)) if channel == "oil_p" else s
        if k == "speed":
            return n["noise_rpm"]
        if k == "flow":
            return n["noise_flow_rel"] * abs(value)
        if k == "voltage":
            return n["noise_electrical_rel"] * abs(value)
        return 0.0

    # -- operator -------------------------------------------------------------------------------------------
    def quarantine(self, channel: str) -> None:
        self._manual.add(channel.lower())

    def reset(self) -> None:
        self._hist.clear()
        self._nhist.clear()
        self._prev.clear()
        self._auto.clear()
        self._manual.clear()
        self._still_since.clear()
        self._expected.clear()
        self._expected_then.clear()
        self._moved.clear()

    # -- this engine's own healthy record --------------------------------------------------------------------
    def learn(self, frames: Iterable[Any]) -> None:
        """Longest time each reading stands still on healthy frames (time order; a gap in time ends a stand-still)."""
        probe = SensorFDI.__new__(SensorFDI)
        probe.__dict__.update({**self.__dict__, "_hist": {}, "_nhist": {}, "_prev": {}, "_auto": {}, "_manual": set(),
                               "longest_still": {}, "healthy_noise": {}, "_noise_seen": {}, "_still_since": {}, "_expected": {}, "_expected_then": {}, "_moved": {}})
        longest: Dict[str, float] = {}
        first = last = None
        series: Dict[str, List[float]] = {}
        for f in frames:
            for ch, v in frame_channels(f).items():
                if v is not None:
                    series.setdefault(ch, []).append(float(v))
            first, last = float(f.t) if first is None else first, float(f.t)
            probe.validate(f)
            for ch, t0 in probe._still_since.items():
                longest[ch] = max(longest.get(ch, 0.0), float(f.t) - t0)
        self.longest_still = longest
        self.healthy_step = {ch: rounding_step(v) for ch, v in series.items()}
        # a short ground run-up is mostly lever steps and says little about a sender's noise: keep the datasheet figure
        self.healthy_noise = dict(probe._noise_seen) if first is not None and last - first >= LONG_RECORD_S else {}

    def expect(self, calibration: Any) -> None:
        """The twin's expected readings for the frame just scored, for the next frame's check."""
        if calibration.last_pred is None:
            return
        self._expected = {c: (float(p), float(s)) for c, p, s in
                          zip(calibration.channel_names(), calibration.last_pred, calibration.sigma) if p == p}

    # -- one frame ------------------------------------------------------------------------------------------
    def validate(self, frame: Any) -> FdiReport:
        t0 = time.perf_counter()
        t = float(frame.t)
        verdicts: List[ChannelVerdict] = []
        lane_b = getattr(frame, "lane_b", {}) or {}
        channels = frame_channels(frame)
        for ch, v in channels.items():
            k = self.kind(ch)
            if k is None:
                continue
            fault = self._check(ch, k, v, t, lane_b.get(ch), self._differential(ch, v, channels))
            if fault:
                verdicts.append(ChannelVerdict(ch, fault[0], fault[1]))
        # a disturbance that moves several channels together is the process (transient, limit cycle), not a sender
        if sum(1 for x in verdicts if x.fault == "NOISY") >= 2:
            verdicts = [x for x in verdicts if x.fault != "NOISY"]
        bad = {x.channel for x in verdicts}
        for ch in bad:
            self._auto[ch] = 0
        for ch in [c for c in self._auto if c not in bad]:
            self._auto[ch] += 1
            if self._auto[ch] >= self.recover_n:
                del self._auto[ch]                                         # trusted again after clean frames
        quarantined = sorted(set(self._auto) | self._manual)
        return FdiReport([x.channel for x in verdicts], verdicts, (time.perf_counter() - t0) * 1000.0, quarantined)

    @staticmethod
    def _differential(ch: str, v: Optional[float], channels: Dict[str, Optional[float]]):
        """(reading - mean of the other cylinders, noise scale of that difference), or None outside a full group."""
        prefix = ch.rsplit("_", 1)[0]
        if v is None or prefix not in ("cht", "egt"):
            return None
        others = [x for c, x in channels.items() if c != ch and c.rsplit("_", 1)[0] == prefix]
        if not others or any(x is None for x in others):
            return None
        return v - sum(others) / len(others), (1.0 + 1.0 / len(others)) ** 0.5

    def _move(self, ch: str) -> None:
        self._still_since.pop(ch, None)
        self._expected_then.pop(ch, None)
        self._moved.pop(ch, None)

    def _still(self, ch: str, t: float) -> Optional[str]:
        """The reading stands still. Reason to call it frozen, or None while that is normal for this engine."""
        since = self._still_since.setdefault(ch, t)
        usual = self.longest_still.get(ch)
        if usual is None:
            return f"{ch} has not moved for {self.freeze_n} frames, never seen on this engine's healthy record"
        if t - since > self.still_margin * usual:
            return f"{ch} has not moved for {t - since:.0f} s, longest on this engine's healthy record {usual:.0f} s"
        if ch in self._expected:
            now, sigma = self._expected[ch]
            then = self._expected_then.setdefault(ch, now)
            self._moved[ch] = self._moved.get(ch, 0) + 1 if abs(now - then) > self.moved_sigma * sigma else 0
            if self._moved[ch] >= self.freeze_n:            # a real reading follows within a few frames
                return f"{ch} has not moved while its expected value went from {then:.4g} to {now:.4g}"
        return None

    def _check(self, ch: str, k: str, v: Optional[float], t: float, lane_b: Optional[float], diff=None):
        hist = self._hist.setdefault(ch, deque(maxlen=max(self.freeze_n, self.noise_n)))
        prev = self._prev.get(ch)
        if v is None:
            if prev is not None:
                return "DROPOUT", f"{ch}: no reading"
            return None
        if prev is not None and t - prev[0] > self.gap_s:    # a gap in the record: start over, nothing is known about it
            hist.clear()
            self._nhist.pop(ch, None)
            self._move(ch)
            prev = None
        self._prev[ch] = (t, v)
        lo, hi = self.range[k]
        if not lo <= v <= hi:
            return "OUT_OF_RANGE", f"{ch} {v:.3g} outside the sender range [{lo}, {hi}]"
        if prev is not None and t > prev[0]:
            rate = abs(v - prev[1]) / (t - prev[0])
            if rate > self.rate[k]:
                hist.clear()
                self._nhist.pop(ch, None)
                self._move(ch)
                return "RATE_SPIKE", f"{ch} moved {rate:.3g}/s (physical max {self.rate[k]}/s)"
        if lane_b is not None:
            s = self.sigma(ch, v)
            if s > 0 and abs(v - lane_b) > self.lane_sigma * s:
                return "LANE_DISAGREE", f"{ch} lane A {v:.4g} vs lane B {lane_b:.4g}"
        hist.append(v)
        s = self.sigma(ch, v)
        if s <= 0:
            return None
        if len(hist) >= self.freeze_n:
            w = list(hist)[-self.freeze_n:]
            m = sum(w) / len(w)
            if sum((x - m) ** 2 for x in w) / len(w) < self.freeze_frac * s * s:
                verdict = self._still(ch, t)
                if verdict:
                    return "FROZEN", verdict
            else:
                self._move(ch)
        nhist = self._nhist.setdefault(ch, deque(maxlen=self.noise_n))
        nhist.append(v if diff is None else diff[0])
        s_n = s if diff is None else s * diff[1]
        if len(nhist) >= self.noise_n:
            w = list(nhist)
            d2 = sorted(abs(c - 2 * b + a) for a, b, c in zip(w, w[1:], w[2:]))   # cancels ramps
            sigma_est = d2[len(d2) // 2] / MAD_TO_SIGMA / SQRT6     # robust: one throttle step does not count
            self._noise_seen[ch] = max(self._noise_seen.get(ch, 0.0), sigma_est)
            if sigma_est > max(self.noise_factor ** 0.5 * s_n, self.noise_margin * self.healthy_noise.get(ch, 0.0), ROUNDING_FLIP * self.healthy_step.get(ch, 0.0)):
                return "NOISY", f"{ch} noise far above the sender's {s:.3g}"
        return None
