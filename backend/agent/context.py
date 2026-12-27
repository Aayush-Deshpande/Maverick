"""What the copilot knows at the moment of a message: one compact picture of the whole engine (D120).

Read from what the operator's screen shows (the last state message) and from what the runtime already keeps (an hour of readings,
the event log). Building it takes milliseconds, no model and no stored copy. Injected faults never enter it, neither from
the state nor from the event log: the copilot knows what the twin DETECTED, as it would on a real engine.
"""
from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, List, Optional

ROOT = Path(__file__).resolve().parents[2]
TRUTH_KEYS = ("active_faults", "events_since", "seq", "schema_version", "highlights", "virtual_sensors", "wall_time_iso")
TRUTH_EVENTS = ("FAULT_INJECTED", "FAULT_CLEARED")
BACK_MIN = (5, 15, 60)              # how long ago the earlier readings are taken from
MAX_EVENTS = 12
MAX_ORDERS = 4
NOT_KNOWN = ["fuel on board and how long it lasts", "weight", "weather ahead"]      # operators ask for these; nothing measures them
WORTH_NAMING = 0.1
MOVED_SIGMA = 3.0                    # a residual this large is worth mentioning


@lru_cache(maxsize=1)
def channel_names() -> Dict[str, str]:
    return json.loads((ROOT / "configs" / "ui" / "labels_en.json").read_text(encoding="utf-8"))["channels"]


@lru_cache(maxsize=1)
def confident_from() -> float:
    """The probability from which the status, too, takes a hypothesis for a diagnosis."""
    return float(json.loads((ROOT / "configs" / "status.json").read_text(encoding="utf-8"))["hypothesis_posterior_min"]["value"])


def label(channel: str) -> str:
    names = channel_names()
    if channel in names:
        return names[channel]
    base, _, n = channel.replace("[", "_").rstrip("]").rpartition("_")
    return names.get(f"{base}_{{n}}", channel).replace("{n}", n)


@lru_cache(maxsize=1)
def _channel_words() -> "re.Pattern[str]":
    bases = {re.split(r"[\[_]?\{", n)[0] for n in channel_names()}
    return re.compile(r"\b(?:" + "|".join(sorted(map(re.escape, bases), key=len, reverse=True)) + r")(?:\[\d+\]|_\d+)?(?![\w\[])")


def plain(text: Optional[str]) -> Optional[str]:
    """Internal reading names replaced by what people call them: oil_p -> oil pressure."""
    if text is None:
        return None
    text = _channel_words().sub(lambda m: label(m.group()).lower() if label(m.group()) != m.group() else m.group(), text)
    return text[:1].upper() + text[1:]


def compact(v: Any) -> Any:
    """Rounded, without empty fields: they cost tokens and say nothing."""
    if isinstance(v, bool):
        return v
    if isinstance(v, float):
        short = round(v, 2 if abs(v) < 10 else 1 if abs(v) < 1000 else 0)
        return int(short) if short == int(short) else short
    if isinstance(v, dict):
        return {k: c for k, x in v.items() if (c := compact(x)) not in (None, {}, [], "")}
    return [compact(x) for x in v] if isinstance(v, (list, tuple)) else v


def filled(text: Optional[str], cylinder: Optional[int] = None, channel: Optional[str] = None) -> Optional[str]:
    """Registry texts name the place as {channel} or {cyl}: put in the one that was diagnosed."""
    return text and text.replace("{channel}", label(channel).lower() if channel else "the affected reading").replace("{cyl}", str(cylinder or "(any)"))


def _pick(d: Optional[Dict[str, Any]], *keys: str) -> Dict[str, Any]:
    return {k: d[k] for k in keys if d and d.get(k) is not None}


def _take_off(limit: Optional[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    return {"up_to": limit.get("max"), "for_at_most_minutes": limit["max_s"] / 60} if limit and limit.get("max_s") else None


def readings_now(state: Dict[str, Any], limits: Dict[str, Any]) -> Dict[str, Any]:
    out = {}
    for ch, r in (state.get("readings") or {}).items():
        lim = limits.get(ch) or limits.get(ch.split("[")[0]) or {}
        item = {"now": r.get("value") if r.get("value") is not None else "NO DATA", "unit": r.get("unit"),
                "min": lim.get("warning_low"), "max": lim.get("warning_high"), "normal": lim.get("normal"),
                "take_off_only": _take_off(lim.get("time_limited")), "limits_by_speed": lim.get("rpm_rule"), "about_the_limit": lim.get("note")}
        if r.get("quality") not in (None, "OK"):
            item["quality"] = r["quality"]
        out[label(ch)] = item
    return out


def readings_before(trends: Any, minutes: tuple = BACK_MIN) -> Dict[str, Any]:
    """Readings some minutes ago, from the samples the trend calculation keeps for an hour."""
    samples = list(trends.samples) if trends is not None else []
    if not samples:
        return {}
    now, out = samples[-1][0], {}
    for m in minutes:
        old = [s for s in samples if s[0] <= now - 60 * m]
        if old:
            out[f"{m} min ago"] = {label(n): float(v) for n, v in zip(trends.names, old[-1][2]) if v == v}
    return out


def events(runtime: Any, now_s: float) -> List[Dict[str, Any]]:
    seen = [e for e in list(getattr(runtime, "events", None) or []) if e.get("kind") not in TRUTH_EVENTS]
    return [{"min_ago": round((now_s - e["t"]) / 60, 1), "level": e["level"], "what": plain(e["title"])} for e in seen[-MAX_EVENTS:]]


def snapshot(state: Dict[str, Any], config: Dict[str, Any], runtime: Any = None, others: Optional[Dict[str, Any]] = None,
             knowledge: Any = None) -> Dict[str, Any]:
    """The picture for one engine. config: its configs/engines entry. others: status level of the other engines.
    knowledge: fault id -> registry entry (mechanism, mitigation, maintenance)."""
    limits = config.get("limits") or {}
    s = {k: v for k, v in state.items() if k not in TRUTH_KEYS}
    now, prog, rel, glide = s.get("sim_time_s") or 0.0, s.get("prognostics") or {}, s.get("reliability") or {}, s.get("glide") or {}
    diagnosis, unsure = [], {}
    for h in (s.get("hypotheses") or [])[:3]:
        if not h.get("fault_id"):
            continue
        if (h.get("posterior") or 0) < confident_from():                 # a guess is not a diagnosis, and must not read like one
            if (h.get("posterior") or 0) >= WORTH_NAMING:
                unsure[h["name"]] = h["posterior"]
            continue
        entry = {**_pick(h, "fault_id", "name", "kind", "cylinder", "channel"), "size_compared_to_a_full_fault": h.get("severity"), "probability": h.get("posterior"),
                 "evidence_for": [label(e["channel"]) for e in (h.get("supporting") or [])[:4] if e.get("channel")],
                 "evidence_against": [label(e["channel"]) for e in (h.get("contradicting") or [])[:3] if e.get("channel")]}
        if knowledge is not None and not diagnosis:                # the leading one, with what to do about it
            k = knowledge(h["fault_id"]) or {}
            place = (h.get("cylinder"), h.get("channel"))
            entry.update({"mechanism": filled(k.get("physics_explanation"), *place), "ata_chapter": k.get("ata_chapter"),
                          "in_flight": filled((k.get("mitigation_inflight") or {}).get("text"), *place),
                          "maintenance": filled((k.get("maintenance_action") or {}).get("text"), *place)})
        diagnosis.append(entry)
    away = {label(c): z for c, z in (s.get("residuals") or {}).items() if z is not None and abs(z) >= MOVED_SIGMA}
    worn = [_pick(p, "part", "rate") for p in prog.get("life_use") or [] if (p.get("rate") or 0) > 1.05]
    orders = [o for o in s.get("maintenance") or [] if o.get("status") != "SIGNED_OFF"]
    second = s.get("second_opinion") or {}
    return compact({
        "engine": config.get("display_name") or s.get("engine_id"), "engine_id": s.get("engine_id"), "engine_state": s.get("engine_state"), "data": s.get("evidence_class"), "engine_minutes": now / 60,
        "status": {"level": (s.get("status") or {}).get("level"), "reasons": [plain(r.get("text")) for r in (s.get("status") or {}).get("reasons") or []]},
        "alerts": [{**_pick(a, "level", "acknowledged"), "what": plain(a.get("title") or a.get("text"))} for a in (s.get("alerts") or [])[:6]],
        "diagnosis": diagnosis or "none: no fault is confirmed", "unconfirmed_guesses_with_probability": unsure,
        "second_opinion": {"from": "memory of earlier faults", "knows_this_pattern": second.get("familiar"),
                           "agrees_with_diagnosis": second.get("agrees"), "best_match": (second.get("matches") or [{}])[0].get("name")} if second else None,
        "readings": readings_now(s, limits), "earlier": readings_before(getattr(runtime, "trends", None)),
        "away_from_healthy_model_in_noise_widths": away,
        "controls": s.get("levers"), "flight": s.get("environment"), "timing": s.get("timing"),
        "time_to_limit": [{"reading": label(t["channel"]), "limit": t.get("limit"), "minutes": (t.get("time_to_limit_s") or 0) / 60,
                           "from": (t.get("low_s") or 0) / 60, "to": (t.get("high_s") or 0) / 60} for t in prog.get("time_to_limit") or []],
        "wear_life_h": _pick(prog.get("rul"), "rul_h", "rul_lower_h", "rul_upper_h", "reason"),
        "wearing_faster_than_normal": worn,
        "mission": s.get("mission"), "chance_of_no_limit_before_mission_end": rel.get("no_limit_probability"),
        "glide_if_engine_stops": {**_pick(glide, "still_air_range_km", "time_aloft_min", "reachable_count"),
                                  "best_airfield": (glide.get("recommended_diversion") or {}).get("name")} if glide else None,
        "open_work_orders": [{**_pick(o, "id", "status"), "title": plain(o.get("title")), "action": plain(o.get("action"))} for o in orders[:MAX_ORDERS]], "open_work_orders_total": len(orders),
        "not_known": NOT_KNOWN, "live_link": s.get("link"), "events": events(runtime, now),
        "other_engines": others,
    })
