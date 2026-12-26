"""How fast each part is being used up, from published material laws and the measured temperatures (DECISIONS_2 D97).

A rate compares the part's temperature now with the temperature the twin expects of the HEALTHY engine in the same flight
condition: 1 = normal, 2 = used up twice as fast. Climb, heat and altitude are in the expected value, so they do not count
as damage; a cooling fault does. Sums of rate x hours are equivalent hours since monitoring began. Nothing here claims an
absolute life: that needs a reference life nobody has published for these engines.
  oil       Arrhenius ageing                         oil temperature
  turbine   Larson-Miller creep, cast alloy 713C     turbine inlet temperature (engines with a turbo)
  head k    Coffin-Manson, one start-stop cycle      each cylinder's own head temperature above outside air
A rate below 1 is not credited while a fault is suspected (a dead cylinder cools the exhaust but saves nothing). Outside a
law's tested range, or without the reading, the answer is None (NO DATA). A quarantined sensor gives no evidence.
Constants and sources: configs/life_laws.json.
"""
from __future__ import annotations

import json
import math
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional

ROOT = Path(__file__).resolve().parents[2]
R_GAS = 8.314462              # J/(mol K)
KELVIN = 273.15
S_PER_H = 3600.0
MAX_STEP_S = 120.0            # a longer gap between frames is not flown time


@lru_cache(maxsize=1)
def laws() -> Dict[str, Any]:
    return json.loads((ROOT / "configs" / "life_laws.json").read_text(encoding="utf-8"))


def oil_rate(t_c: float, ref_c: float) -> float:
    ea = laws()["oil"]["activation_energy_j_mol"]["value"]
    return math.exp(ea / R_GAS * (1 / (ref_c + KELVIN) - 1 / (t_c + KELVIN)))


def turbine_rate(t_c: float, ref_c: float) -> Optional[float]:
    c = laws()["turbine"]
    lo, hi = c["valid_c"]["value"]
    if not (lo <= t_c <= hi and lo <= ref_c <= hi):
        return None
    p, s = c["larson_miller"]["value"], math.log10(c["stress_mpa"]["value"])
    lm = p["a0"] + p["a1"] * s + p["a2"] * s * s
    return 10 ** (lm / (ref_c + KELVIN) - lm / (t_c + KELVIN))


def head_cycles(swing_c: float) -> float:
    """Start-stop cycles to a crack in a test bar of head alloy that is heated by swing_c while held at both ends."""
    h = laws()["head"]
    p = h["coffin_manson"]["value"]
    amp = h["constraint"]["value"] * h["expansion_per_k"]["value"] * max(swing_c, 1.0) / 2
    lo, hi = 0.0, 30.0
    for _ in range(60):
        mid = (lo + hi) / 2
        strain = p["sf_mpa"] / p["e_mpa"] * 10 ** (mid * p["b"]) + p["ef"] * 10 ** (mid * p["c"])
        lo, hi = (mid, hi) if strain > amp else (lo, mid)
    return 10 ** lo / 2


class LifeUse:
    def __init__(self, n_cyl: int) -> None:
        self.parts: Dict[str, Dict[str, Any]] = {k: {"rate": None, "equivalent_h": 0.0, "observed_h": 0.0}
                                                 for k in ("oil", "turbine", *(f"cylinder_head_{i + 1}" for i in range(n_cyl)))}
        self.last_t: Optional[float] = None
        self.band = float(laws()["normal_band_sigma"]["value"])

    def reset(self, part: str) -> None:
        """The part was replaced."""
        self.parts[part].update(rate=None, equivalent_h=0.0, observed_h=0.0)

    def update(self, frame: Any, calibration: Any, tit: Any, quarantined: Iterable[str], fault_suspected: bool) -> None:
        """calibration: the tail calibration that has just scored this frame. tit: exhaust temperatures, outside air ->
        turbine inlet temperature (None on an engine without a turbo)."""
        dt = 0.0 if self.last_t is None else frame.t - self.last_t
        self.last_t = frame.t
        dt = dt if 0.0 < dt <= MAX_STEP_S else 0.0
        if calibration.last_pred is None or not frame.rpm or frame.engine_state not in (None, "RUNNING"):
            for s in self.parts.values():
                s["rate"] = None                         # a stopped engine is not being used
            return
        off = {q.lower() for q in quarantined}
        exp = {c: (float(p), float(s)) for c, p, s in zip(calibration.channel_names(), calibration.last_pred, calibration.sigma)}

        def pair(channel: str, value: Optional[float]):
            """(reading, healthy expectation), the same number twice when the reading is normal; None without evidence."""
            if value is None or channel in off or channel not in exp or exp[channel][0] != exp[channel][0]:
                return None
            ref, sigma = exp[channel]
            return (ref, ref) if abs(value - ref) <= self.band * sigma else (float(value), ref)

        rates: Dict[str, Optional[float]] = {}
        p = pair("oil_t", frame.oil_t)
        rates["oil"] = None if p is None else oil_rate(*p)
        egt = [pair(f"egt_{i + 1}", v) for i, v in enumerate(frame.egt)]
        rates["turbine"] = None
        if tit is not None and egt and None not in egt and frame.oat is not None:
            rates["turbine"] = turbine_rate(tit([a for a, _ in egt], frame.oat), tit([b for _, b in egt], frame.oat))
        for i, v in enumerate(frame.cht):
            p = pair(f"cht_{i + 1}", v)
            rates[f"cylinder_head_{i + 1}"] = (None if p is None or frame.oat is None else
                                               head_cycles(p[1] - frame.oat) / head_cycles(p[0] - frame.oat))
        for k, r in rates.items():
            if k not in self.parts:
                continue
            if r is not None and fault_suspected:
                r = max(r, 1.0)
            s = self.parts[k]
            s["rate"] = r
            if r is not None:
                s["equivalent_h"] += r * dt / S_PER_H
                s["observed_h"] += dt / S_PER_H

    def as_list(self) -> List[Dict[str, Any]]:
        """Fastest-used part first; parts without data last."""
        rows = [{"part": k, "rate": None if s["rate"] is None else round(s["rate"], 2), "equivalent_h": round(s["equivalent_h"], 3),
                 "observed_h": round(s["observed_h"], 3), "provisional": k.startswith("cylinder_head")} for k, s in self.parts.items()]
        return sorted(rows, key=lambda r: -(r["rate"] if r["rate"] is not None else -1.0))
