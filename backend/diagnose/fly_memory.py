"""Fault recognition by a fly-inspired associative memory: a SECOND OPINION beside the Bayesian isolator (D92).

The published fly circuit (Dasgupta, Stevens, Navlakha 2017, doi 10.1126/science.aam9868): inputs are divided by their
total, expanded by a sparse random projection, and only the most active few percent of the neurons fire. That set of
neurons is the "smell". Dividing by the total removes the size of a deviation, so a mild and a severe case of one
fault smell alike. (For DETECTION that is a weakness: see FlyMagnitudeScorer.)

One memory per fault and place (cylinder or sensor), the average of the tags it was taught:
  - it is born with a few recorded alarms per fault of its engine type (SIMULATION);
  - it learns one more example each time a technician signs off a repair (EngineRuntime.complete_repair), without
    retraining and without touching the memories of other faults;
  - when even the best match is weak it says so (familiar = False) instead of naming a fault.

It only advises. Status, alarms, highlights and work orders never read it. Reads only the residual vector: no plant
truth, no injected-fault list (tests/test_no_truth_leak.py).
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

import numpy as np

CONFIGS = Path(__file__).resolve().parents[2] / "configs" / "diagnose"
SETTINGS, LESSONS = CONFIGS / "fly_memory.json", CONFIGS / "fly_lessons"
LOW = "\0-"                                                    # marks the mirrored (reads low) memory of a sender
Key = Tuple[str, str, Optional[int], Optional[str]]          # fault id, kind, cylinder, channel


class FlyMemory:
    def __init__(self, isolator: Any, cfg: Optional[Dict[str, Any]] = None) -> None:
        c = {k: v["value"] for k, v in (cfg or json.loads(SETTINGS.read_text(encoding="utf-8"))).items() if isinstance(v, dict)}
        self.names = isolator.names
        self.familiar_min = float(c["familiar_similarity"])
        self.max_examples = int(c["max_examples"])
        self.top_k = int(c["top_k"])
        n_in, n_kc = 2 * len(isolator.channels), int(c["kenyon_cells"])
        rng = np.random.default_rng(int(c["wiring_seed"]))
        self.wiring = (rng.random((n_kc, n_in)) < float(c["connection_probability"])).astype(np.float32)
        self.active = max(1, int(round(n_kc * float(c["active_fraction"]))))
        self.memory: Dict[Key, np.ndarray] = {}
        self.count: Dict[Key, int] = {}
        self.learned = 0
        self._birth(isolator)

    def _birth(self, isolator: Any) -> None:
        """First lessons: recorded alarms of this engine type (configs/diagnose/fly_lessons). A cylinder fault was recorded
        at one cylinder and is taught for the others with the cylinder channels swapped, as the isolator does. A fault or
        sensor without a recording starts from the isolator's signature."""
        path = LESSONS / f"{isolator.engine_id}.json"
        data = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {"channels": [], "lessons": []}
        at = {c: i for i, c in enumerate(data["channels"])}
        order = [at.get(c) for c in isolator.channels]
        n_cyl = sum(1 for c in isolator.channels if c.startswith("cht_"))
        taught: Dict[Tuple[str, Optional[str]], List[np.ndarray]] = {}
        for item in data["lessons"]:
            rows = [np.array([0.0 if i is None else z[i] for i in order]) for z in item["z"]]
            taught.setdefault((item["fault_id"], item["channel"]), []).extend(rows)
        done = set()
        for fid, kind, cyl, ch, mean, _prior in isolator.hyp:
            key = (fid, kind, cyl, ch)
            if key in done or not np.any(mean):
                continue
            done.add(key)
            for z in taught.get((fid, ch), [mean]):
                if cyl is not None and (fid, ch) in taught:
                    z = isolator._move_cylinder(z, int(data["location_cylinder"]), cyl, n_cyl)
                self._add(key, z)
                if kind == "SENSOR":
                    self._add(key[:3] + (f"{ch}{LOW}",), -z)      # a sender can read low as well as high

    def tag(self, z: Sequence[float]) -> np.ndarray:
        z = np.nan_to_num(np.asarray(z, dtype=np.float32))
        x = np.r_[np.maximum(z, 0.0), np.maximum(-z, 0.0)]    # firing rates are positive: up and down get their own inputs
        total = float(x.sum())
        out = np.zeros(len(self.wiring), dtype=np.float32)
        if total > 0:
            out[np.argpartition(-(self.wiring @ (x / total)), self.active)[: self.active]] = 1.0
        return out

    def _add(self, key: Key, z: Sequence[float]) -> None:
        n = min(self.count.get(key, 0), self.max_examples - 1)     # old examples fade, so one bad lesson is not for ever
        self.memory[key] = (self.memory.get(key, 0.0) * n + self.tag(z)) / (n + 1)
        self.count[key] = n + 1

    def learn(self, key: Key, z: Sequence[float]) -> None:
        self._add(key, z)
        self.learned += 1

    def recall(self, z: Sequence[float]) -> List[Dict[str, Any]]:
        """Best matches first, one entry per fault and place, similarity 0..1 (cosine between tags)."""
        t = self.tag(z)
        norm = float(np.linalg.norm(t))
        if norm == 0.0:
            return []
        best: Dict[Key, float] = {}
        for (fid, kind, cyl, ch), m in self.memory.items():
            key = (fid, kind, cyl, ch.split(LOW)[0] if ch else ch)
            best[key] = max(best.get(key, 0.0), float(t @ m) / (float(np.linalg.norm(m)) * norm))
        ranked = sorted(best.items(), key=lambda kv: -kv[1])[: self.top_k]
        return [{"fault_id": k[0], "name": self.names.get(k[0], k[0]), "kind": k[1], "cylinder": k[2], "channel": k[3],
                 "similarity": round(s, 3)} for k, s in ranked]

    def opinion(self, z: Sequence[float], leading: Optional[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
        """What the memory says about this residual, and whether it agrees with the isolator's leading hypothesis."""
        matches = self.recall(z)
        if not matches:
            return None
        top, familiar = matches[0], matches[0]["similarity"] >= self.familiar_min
        agrees = None
        if familiar and leading and leading.get("fault_id"):
            same_place = top["channel"] == leading.get("channel") if top["kind"] == "SENSOR" else top["fault_id"] == leading["fault_id"]
            agrees = bool(top["kind"] == leading.get("kind") and same_place)
        return {"method": "fly-inspired associative memory", "familiar": familiar, "agrees": agrees, "matches": matches,
                "learned_examples": self.learned}
