"""What can honestly be said about finishing the mission (DECISIONS_2 D97).

1. Chance that no engine limit is reached before the end: Monte Carlo over the twin's time-to-limit predictions. It reacts
   to every fault that moves a reading toward a limit, and it is evidence from this engine.
2. Chance of no power loss: 1 multiplied by exp(-rate x hours), only when a published rate for this kind of engine exists
   (configs/reliability.json). Without one it is None, with the reason. Until Dec 2026 invented part failure rates filled
   this place.
3. Parts under extra stress: from the suspected faults and the physical path of each fault, never from the injected list.
"""
from __future__ import annotations

import json
import math
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, List, Optional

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
    def __init__(self, ignition_mode: str, seed: int = 0) -> None:
        self.rate = settings()["power_loss_rate_per_h"][ignition_mode]
        self._mc = MissionReliabilityEngine(components=[], seed=seed)

    def assess(self, profile: MissionProfile, crossings: List[Dict[str, Any]], stressed: List[Dict[str, Any]], n_trials: int) -> Dict[str, Any]:
        mc = self._mc.simulate_with_limits(profile, n_trials=n_trials, limit_crossings=crossings)
        rate: Optional[float] = self.rate["value"]
        survival = None if rate is None else mc["reliability"] * math.exp(-rate * profile.total_hours)
        limiting = mc["limiting_component"] or (stressed[0]["part"] if stressed else None)
        return {"no_limit_probability": mc["reliability"], "ci_lower": mc["ci_lower"], "ci_upper": mc["ci_upper"], "n_trials": mc["n_trials"],
                "method": "Monte Carlo over the predicted times to each engine limit",
                "mission_reliability": None if survival is None else round(survival, 5),
                "mission_reliability_source": self.rate["ref"],
                "limiting_component": limiting, "stressed_parts": stressed, "failure_attribution": mc["failure_attribution"],
                "failure_phase_distribution": mc["failure_phase_distribution"], "median_abort_hours": mc["median_abort_hours"],
                "mission_hours": mc["mission_hours"], "mission_profile": profile.name}
