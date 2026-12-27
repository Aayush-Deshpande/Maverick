"""The answer when no language model can write it (none configured, quota used up, no connection).

It finds out what the question is about by meaning, with the same small model that searches the manuals, and says that part
of the live picture in plain words. Everything it says is in the picture or in the fault registry.
"""
from __future__ import annotations

from functools import lru_cache
from typing import Any, Dict, Optional, Sequence, Tuple

import numpy as np

ABOUT = {
    "status": ("how is the engine doing", "what is going on", "is everything okay", "give me the engine status", "what is wrong"),
    "why": ("why is this happening", "what is the cause", "explain the fault", "how sure are you about the diagnosis",
            "could it be a broken sensor"),
    "act": ("what should I do now", "what do I do about it", "can I continue flying", "should I land", "emergency procedure in flight"),
    "fix": ("how do I repair it", "what maintenance is needed", "open work orders", "which part must be replaced"),
    "ahead": ("how long do I have", "when does it reach the limit", "can I finish the mission", "remaining useful life of the engine"),
    "glide": ("where can I land if the engine stops", "how far can I glide", "nearest airfield"),
    "works": ("how do you detect a fault", "how does this system work", "how is the diagnosis calculated", "can I trust this software"),
    "changed": ("what changed in the last minutes", "what happened before", "show the recent events"),
}
SURE = 0.35                      # weaker than this, the question is not about one of these
READING = 0.5                    # one reading is meant
PASSAGE = 0.45
EXCERPT = 420
SAY_WHAT = "I can tell you about the engine, its status and faults, the mission, or what the manuals say. What do you need?"


def _num(v: Any) -> str:
    return f"{v:g}" if isinstance(v, (int, float)) else str(v)


@lru_cache(maxsize=1)
def _topics() -> tuple:
    from backend.knowledge.index import knowledge
    names = [n for n, examples in ABOUT.items() for _ in examples]
    return names, np.array([knowledge().encode(x) for examples in ABOUT.values() for x in examples])


def _topic(question: str) -> tuple:
    from backend.knowledge.index import knowledge
    names, vectors = _topics()
    scores = vectors @ knowledge().encode(question)
    best = int(scores.argmax())
    return names[best], float(scores[best])


def _reading(question: str, readings: Dict[str, Any]) -> Tuple[Optional[str], float]:
    from backend.knowledge.index import knowledge
    if not readings:
        return None, 0.0
    q, names = knowledge().encode(question), list(readings)
    scores = [float(knowledge().encode(n) @ q) for n in names]
    best = int(np.argmax(scores))
    return (names[best], scores[best]) if scores[best] >= READING else (None, 0.0)


def _diagnosed(live: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    d = live.get("diagnosis")
    return d[0] if isinstance(d, list) and d else None


def _status(live: Dict[str, Any]) -> str:
    status, d = live.get("status") or {}, _diagnosed(live)
    reasons = " ".join((r if r.endswith(".") else r + ".") for r in status.get("reasons") or [])
    text = f"The status is {status.get('level') or 'unknown'}. {reasons or 'All readings are inside their limits.'}"
    return f"{text} The most likely cause is {_name(d)}, {_percent(d)}." if d else text


def _name(d: Dict[str, Any]) -> str:
    return str(d.get("name") or d.get("fault_id")).replace("_", " ").lower()


def _percent(d: Dict[str, Any]) -> str:
    return f"{100 * d['probability']:.0f} % likely" if isinstance(d.get("probability"), (int, float)) else "probability not known"


def _why(live: Dict[str, Any]) -> str:
    d = _diagnosed(live)
    if not d:
        return "No fault is diagnosed. The readings match the healthy engine model."
    evidence = ", ".join(d.get("evidence_for") or [])
    return f"It looks like {_name(d)}, {_percent(d)}. {d.get('mechanism') or ''}" + (f" The readings that point to it: {evidence}." if evidence else "")


def _act(live: Dict[str, Any]) -> str:
    d, level = _diagnosed(live), (live.get("status") or {}).get("level")
    if d and d.get("in_flight"):
        return f"Status {level}. {d['in_flight']}"
    return "Nothing to do: no fault is diagnosed and the status is GO." if level == "GO" else f"{_status(live)} Watch the readings named there."


def _fix(live: Dict[str, Any]) -> str:
    d, orders = _diagnosed(live), live.get("open_work_orders") or []
    text = f"For {_name(d)}: {d['maintenance']}" if d and d.get("maintenance") else "The diagnosis asks for no maintenance."
    return text + (" Open work orders: " + "; ".join(f"{o.get('id')} {o.get('title')}" for o in orders) + "." if orders else "")


def _ahead(live: Dict[str, Any]) -> str:
    parts = [f"{t['reading']} reaches its limit in about {_num(t['minutes'])} min (between {_num(t.get('from'))} and {_num(t.get('to'))})."
             for t in live.get("time_to_limit") or []] or ["No reading is heading for a limit."]
    life, chance = live.get("wear_life_h") or {}, live.get("chance_of_no_limit_before_mission_end")
    if chance is not None:
        parts.append(f"The chance of finishing the mission without reaching a limit is {100 * chance:.0f} %.")
    if life.get("rul_h") is not None:
        parts.append(f"Remaining engine life is about {_num(life['rul_h'])} h, between {_num(life.get('rul_lower_h'))} and {_num(life.get('rul_upper_h'))} h.")
    return " ".join(parts)


def _glide(live: Dict[str, Any]) -> str:
    g = live.get("glide_if_engine_stops") or {}
    if not g:
        return "The glide range is not available right now."
    return (f"If the engine stops now, you can glide about {_num(g.get('still_air_range_km'))} km and stay up for {_num(g.get('time_aloft_min'))} min. "
            + (f"The best airfield is {g['best_airfield']}." if g.get("best_airfield") else "No airfield is in reach."))


def _changed(live: Dict[str, Any]) -> str:
    seen = [f"{_num(e['min_ago'])} min ago: {e['what']}." for e in (live.get("events") or [])[-4:]]
    return " ".join(seen) if seen else "Nothing has happened since the engine was started."


def _one_reading(name: str, r: Dict[str, Any], live: Dict[str, Any]) -> str:
    low, high, normal = r.get("min"), r.get("max"), r.get("normal")
    limits = " and ".join(x for x in (f"at least {_num(low)}" if low is not None else "", f"at most {_num(high)}" if high is not None else "") if x)
    usual = f" Normal is {_num(normal[0])} to {_num(normal[1])}." if normal else ""
    then = next(((k, v[name]) for k, v in (live.get("earlier") or {}).items() if name in v), None)
    unit = r.get("unit") or ""
    return (f"{name} is {_num(r['now'])} {unit}." + (f" The limit is {limits} {unit}." if limits else "") + usual
            + (f" It was {_num(then[1])} {then[0]}." if then else ""))


def _passage(h: Dict[str, Any]) -> str:
    where = f"{h['document']}, page {h['page']}" + (f", section {h['section']}" if h.get("section") else "")
    text = " ".join(h["text"].split())
    return f"{where} is about this" + ("." if text.startswith("(") else f': "{text[:EXCERPT].rsplit(" ", 1)[0]} ..."')


def backup_answer(question: str, live: Dict[str, Any], documents: Sequence[Dict[str, Any]] = ()) -> str:
    topic, how_sure = _topic(question)
    reading, close = _reading(question, live.get("readings") or {})
    page = documents[0]["score"] if documents else 0.0
    if reading and close >= max(page, how_sure):
        return _one_reading(reading, live["readings"][reading], live)
    if documents and (topic == "works" or page >= max(PASSAGE, how_sure)):
        return _passage(documents[0])
    if how_sure < SURE or topic == "works":
        return SAY_WHAT
    say: Dict[str, Any] = {"status": _status, "why": _why, "act": _act, "fix": _fix, "ahead": _ahead, "glide": _glide, "changed": _changed}
    return say[topic](live).strip()



