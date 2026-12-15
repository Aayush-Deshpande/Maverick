"""Replay view of a v1 recording for the Mission Replay scrubber (card UX-02, M5-05).

The scrubber shows one timeline with event markers and the dials at the scrubbed time. Everything comes from what
was recorded (var/recordings/<sortie>/): frames.jsonl.gz (the measured Frame at every tick) and timeline.jsonl (the
decision record of every tick: status level, confirmed detection, top hypotheses). Markers:
  STATUS      every change of the status level (GO / ADVISORY / CAUTION / NO-GO)
  DETECTION   the FIRST confirmed detection ("jump to first detection", UX-02)
  DIAGNOSIS   every new top hypothesis that reaches the confident posterior (configs/status.json)
Nothing is interpolated or filled in: a dial whose channel was not measured is null (the UI shows --).
"""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from backend.recording.recorder import _lines, read_timeline

ROOT = Path(__file__).resolve().parents[2]
CONFIDENT = float(json.loads((ROOT / "configs" / "status.json").read_text(encoding="utf-8"))
                  ["hypothesis_posterior_min"]["value"])
SEVERITY = {"GO": "INFO", "ADVISORY": "ADVISORY", "CAUTION": "CAUTION", "NO-GO": "CRITICAL", "ENGINE OFF": "INFO"}


def _dials(frame: Dict[str, Any]) -> Dict[str, Optional[float]]:
    """Scrubber dial keys from a recorded Frame. AGL and airspeed in KIAS are not measured: null."""
    cht = [c for c in frame.get("cht") or [] if c is not None]
    return {"ALTITUDE_FT": frame.get("alt"), "AGL_M": None, "AIRSPEED_KIAS": None, "TAS_KT": frame.get("tas"),
            "ENGINE_RPM": frame.get("rpm"), "CHT_C": max(cht) if cht else None, "OIL_PRESS_BAR": frame.get("oil_p"),
            "OIL_TEMP_C": frame.get("oil_t"), "MAP_KPA": frame.get("map_kpa"), "FUEL_FLOW_KGH": frame.get("fuel_flow"),
            "BUS_V": frame.get("bus_v"), "PHASE": frame.get("phase")}


@lru_cache(maxsize=8)
def _load(sortie_dir: str, mtime: float) -> Tuple[Dict[str, Any], List[float], List[Dict[str, Any]], List[Dict[str, Any]]]:
    d = Path(sortie_dir)
    meta = json.loads((d / "meta.json").read_text(encoding="utf-8"))
    frames = [json.loads(line) for line in _lines(d / "frames.jsonl.gz")]
    times = [float(f["t"]) for f in frames]
    return meta, times, frames, read_timeline(d)


def _cached(sortie_dir: Path):
    return _load(str(sortie_dir), (sortie_dir / "meta.json").stat().st_mtime)


def markers(timeline: List[Dict[str, Any]], t0: float) -> List[Dict[str, Any]]:
    out: List[Dict[str, Any]] = []
    level, detected, diagnosed = None, False, None
    for e in timeline:
        t = float(e["t"])
        if e.get("level") != level and e.get("level") is not None:
            if level is not None:
                out.append({"mission_elapsed_sec": round(t - t0, 3), "event_type": "STATUS",
                            "severity": SEVERITY.get(e["level"], "INFO"), "title": f"Status {e['level']}",
                            "detail": "; ".join(e.get("reasons") or []) or f"status changed from {level}"})
            level = e["level"]
        if e.get("confirmed") and not detected:
            detected = True
            out.append({"mission_elapsed_sec": round(t - t0, 3), "event_type": "DETECTION", "severity": "CAUTION",
                        "title": "First confirmed detection", "detail": "residual detector confirmed an anomaly"})
        top = (e.get("hypotheses") or [None])[0]
        if top and top[3] >= CONFIDENT and top[0] != diagnosed:
            diagnosed = top[0]
            where = f" cylinder {top[1]}" if top[1] else (f" {top[2]}" if top[2] else "")
            out.append({"mission_elapsed_sec": round(t - t0, 3), "event_type": "DIAGNOSIS", "severity": "CAUTION",
                        "title": f"Diagnosis {top[0]}{where}", "detail": f"posterior {top[3]:.2f}"})
    return out


def manifest(sortie_dir: Path) -> Dict[str, Any]:
    meta, times, _, timeline = _cached(sortie_dir)
    t0 = times[0] if times else float(meta.get("start_sim_t") or 0.0)
    total = (times[-1] - t0) if times else 0.0
    return {"mission_id": meta["sortie_id"], "sortie_id": meta["sortie_id"], "engine_id": meta.get("engine_id"),
            "region": meta.get("mission_id"), "total_duration_sec": round(total, 3), "has_telemetry": bool(times),
            "event_markers": markers(timeline, t0), "evidence_class": meta.get("evidence_class"),
            "integrity": meta.get("integrity")}


def frame_at(sortie_dir: Path, time_sec: float) -> Optional[Dict[str, Any]]:
    """The recorded frame at or just before mission time `time_sec` (no interpolation)."""
    _, times, frames, _ = _cached(sortie_dir)
    if not frames:
        return None
    target = times[0] + max(0.0, time_sec)
    lo, hi = 0, len(times) - 1
    while lo < hi:                                     # last frame with t <= target
        mid = (lo + hi + 1) // 2
        lo, hi = (mid, hi) if times[mid] <= target else (lo, mid - 1)
    out = _dials(frames[lo])
    out["mission_elapsed_sec"] = round(times[lo] - times[0], 3)
    return out


def summary(meta: Dict[str, Any]) -> Dict[str, Any]:
    """A recordings-list row in the scrubber's manifest-summary shape."""
    start, stop = meta.get("start_sim_t"), meta.get("stop_sim_t")
    return {"mission_id": meta.get("sortie_id"), "sortie_id": meta.get("sortie_id"), "name": meta.get("sortie_id"),
            "uav_tail_number": meta.get("tail_id"), "region": meta.get("engine_id"),
            "status": "COMPLETE" if stop is not None else "RECORDING", "start_time": meta.get("start_wall"),
            "end_time": meta.get("stop_wall"),
            "duration_hours": round((stop - start) / 3600.0, 3) if start is not None and stop is not None else None,
            "has_telemetry": (meta.get("frames") or 0) > 0}
