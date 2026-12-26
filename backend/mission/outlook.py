"""What can honestly be said about finishing the mission (DECISIONS_2 D97).

1. Chance that no engine limit is reached before the end: Monte Carlo over the twin's time-to-limit predictions. It reacts
   to every fault that moves a reading toward a limit, and it is evidence from this engine.
2. Chance of no power loss: exp(-rate x hours) from the published in-flight failure rate of this engine's manufacturer
   (configs/reliability.json), with the 95 % Poisson range of the number of events behind it. It is a fleet average for a
   healthy engine: None when no rate is published, and None while a fault is suspected or a limit is being approached,
   because the average then no longer describes this engine.
3. Parts under extra stress: from the suspected faults and the physical path of each fault, never from the injected list.
"""
from __future__ import annotations

import json
import math
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, List, Optional

from scipy.stats import chi2

from backend.mission.reliability import MissionProfile, MissionReliabilityEngine

ROOT = Path(__file__).resolve().parents[2]


@lru_cache(maxsize=1)
def settings() -> Dict[str, Any]:
    return json.loads((ROOT / "configs" / "reliability.json").read_text(encoding="utf-8"))


def stressed_parts(hypotheses: List[Dict[str, Any]], n_cyl: int, posterior_min: float) -> List[Dict[str, Any]]:
    """Parts loaded by each suspected engine fault, most certain fault first."""
    table, out, seen = settings()["stressed_parts"]["value"], [], set()
    for h in sorted(hypotheses, key=lambda x: -x["posterior"]):
        row = table.get(h.get("fault_id"))
        if h["kind"] != "PROCESS" or h["posterior"] < posterior_min or row is None:
            continue
        for p in row["parts"]:
            if p.endswith("*"):
                names = [p[:-1] + str(i + 1) for i in range(n_cyl)]
            elif "{cyl}" in p:
                names = [p.format(cyl=h["cylinder"])] if h.get("cylinder") else [p.replace("_{cyl}", "")]
            else:
                names = [p]
            for name in names:
                if name not in seen:
                    seen.add(name)
                    out.append({"part": name, "fault_id": h["fault_id"], "mechanism": row["mechanism"],
                                "posterior": round(h["posterior"], 3), "severity": h.get("severity")})
    return out


class MissionOutlook:
    def __init__(self, manufacturer: str, seed: int = 0) -> None:
        self.rate: Optional[Dict[str, Any]] = settings()["power_loss_rate"].get(manufacturer)
        self._mc = MissionReliabilityEngine(components=[], seed=seed)

    def assess(self, profile: MissionProfile, crossings: List[Dict[str, Any]], stressed: List[Dict[str, Any]], n_trials: int) -> Dict[str, Any]:
        mc = self._mc.simulate_with_limits(profile, n_trials=n_trials, limit_crossings=crossings)
        survival, low, high, basis = self._survival(profile.total_hours, crossings, stressed)
        limiting = mc["limiting_component"] or (stressed[0]["part"] if stressed else None)
        return {"no_limit_probability": mc["reliability"], "ci_lower": mc["ci_lower"], "ci_upper": mc["ci_upper"], "n_trials": mc["n_trials"],
                "method": "Monte Carlo over the predicted times to each engine limit",
                "mission_reliability": survival, "mission_reliability_low": low, "mission_reliability_high": high,
                "mission_reliability_basis": basis,
                "limiting_component": limiting, "stressed_parts": stressed, "failure_attribution": mc["failure_attribution"],
                "failure_phase_distribution": mc["failure_phase_distribution"], "median_abort_hours": mc["median_abort_hours"],
                "mission_hours": mc["mission_hours"], "mission_profile": profile.name}

    def _survival(self, hours: float, crossings: List[Dict[str, Any]], stressed: List[Dict[str, Any]]):
        """(chance of no power loss, low, high, what it rests on)."""
        if self.rate is None:
            return None, None, None, settings()["no_rate_ref"]
        if stressed or crossings:
            return None, None, None, "A fault is suspected or a limit is being approached: a fleet average no longer describes this engine."
        n, rate = self.rate["events"], self.rate["per_hour"]["value"]
        flown = n / rate                                              # hours behind the published rate
        lo, hi = chi2.ppf(0.025, 2 * n) / 2 / flown, chi2.ppf(0.975, 2 * n + 2) / 2 / flown
        return (*(round(math.exp(-r * hours), 5) for r in (rate, hi, lo)), self.rate["per_hour"]["ref"] + " " + self.rate["population"])
