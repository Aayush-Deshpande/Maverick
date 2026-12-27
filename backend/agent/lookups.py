"""What the model may look up while it answers, and the buttons it may offer (D120).

The live picture (context.py) goes with every message, so these are only for what is not in it. All of them read; an action
is only offered, the operator's click sends the normal command. None returns the injected-fault list.
"""
from __future__ import annotations

from typing import Any, Callable, Dict, List

from backend.agent.context import compact, filled, label

ACTIONS = {"start_recording": "Start recording", "stop_recording": "Stop recording", "acknowledge_alerts": "Acknowledge alerts"}
POINTS = 12                         # values of a reading over the asked time
_TEXT = {"type": "string"}


def _tool(name: str, description: str, required: List[str], **properties: Any) -> Dict[str, Any]:
    return {"name": name, "description": description, "parameters": {"type": "object", "properties": properties, "required": required}}


TOOLS = [
    _tool("search_documents", "Search the manuals, certificates and the documentation of this application. Use it when DOCUMENTS does not "
          "answer the question; describe what you look for in a few words of the subject.", ["query"], query=_TEXT),
    _tool("other_engine", "The live picture of another engine of the fleet.", ["engine_id"], engine_id=_TEXT),
    _tool("fault_information", "What a fault does to the engine, what to do in flight, the maintenance steps. Takes its id or name.",
          ["fault"], fault=_TEXT),
    _tool("reading_history", "How one reading of this engine went over the last minutes (up to 60).", ["reading", "minutes"],
          reading={"type": "string", "description": "the name as it is in LIVE"}, minutes={"type": "number"}),
    _tool("propose_action", "Show the operator a button for this action. Nothing happens until they press it.", ["action"],
          action={"type": "string", "enum": list(ACTIONS)}),
]


class Lookups:
    """engine: engine id -> live picture. faults: registry entries. trends: the reading history of this engine, or None."""

    def __init__(self, engine_id: str, search: Callable[[str], List[Dict[str, Any]]], engine: Callable[[str], Dict[str, Any]],
                 faults: Callable[[], List[Dict[str, Any]]], trends: Any) -> None:
        self.engine_id, self.search, self.engine, self.faults, self.trends = engine_id, search, engine, faults, trends

    def __call__(self, name: str, args: Dict[str, Any]) -> Dict[str, Any]:
        known = {t["name"] for t in TOOLS}
        if name not in known:
            return {"error": f"there is no tool {name!r}; use one of {sorted(known)}"}
        try:
            return getattr(self, name)(**args)
        except (TypeError, ValueError, KeyError) as exc:                  # the model filled the form in wrongly: tell it
            return {"error": f"{type(exc).__name__}: {exc}"}

    def search_documents(self, query: str) -> Dict[str, Any]:
        hits = self.search(str(query))
        return {"passages": hits} if hits else {"passages": [], "note": "nothing about this in the documents"}

    def other_engine(self, engine_id: str) -> Dict[str, Any]:
        return self.engine(str(engine_id))

    def fault_information(self, fault: str) -> Dict[str, Any]:
        def words(text: str) -> set:
            return set(text.lower().replace("_", " ").split())
        wanted = words(str(fault))
        found = next((f for f in self.faults() if f["id"].lower() in wanted or words(f["name"]) <= wanted or wanted == words(f["name"])), None)
        if found is None:                                                  # a loose match would describe another fault
            return {"error": f"no fault called {fault!r}", "known": {f["id"]: f["name"] for f in self.faults()}}
        return {"id": found["id"], "name": found["name"], "what_happens": filled(found.get("physics_explanation")),
                "in_flight": filled((found.get("mitigation_inflight") or {}).get("text")),
                "maintenance": filled((found.get("maintenance_action") or {}).get("text")), "ata_chapter": found.get("ata_chapter"),
                "status_when_fully_developed": found.get("status_at_full_severity")}

    def reading_history(self, reading: str, minutes: float) -> Dict[str, Any]:
        samples = list(self.trends.samples) if self.trends is not None else []
        names = [label(n) for n in self.trends.names] if samples else []
        column = next((i for i, n in enumerate(names) if n.lower() == str(reading).lower()), None)
        if column is None:
            return {"error": f"no history for {reading!r}", "known": names}
        now = samples[-1][0]
        within = [(s[0], float(s[2][column])) for s in samples if s[0] >= now - 60 * min(float(minutes), 60.0)]
        step = max(1, len(within) // POINTS)
        picked = within[::-1][::step][::-1]                                # always with the newest one
        return {"reading": names[column], "minutes_ago_and_value": [compact([(now - t) / 60, v]) for t, v in picked if v == v]}

    def propose_action(self, action: str) -> Dict[str, Any]:
        return {"action": action, "label": ACTIONS[action], "note": "the button is on their screen now; tell them in a few words that they can press it"}
