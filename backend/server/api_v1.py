"""API v1 (card M0-06; DECISIONS D3, D7; P Part 4 Steps 0.5 and 0.8).

REST under /api/v1 and ONE WebSocket per client at /ws/v1. A client sends {"subscribe": "<engine_id>"} (or a list,
or "fleet") and receives StateMessage JSON for its engines. Every surface (console, 3D, Blender app, phone, voice)
injects and clears faults through the same FaultManager per engine, so a fault injected anywhere appears in every
client's next message.

Broadcast: one asyncio task builds each engine's message once per new tick and puts it into a per-client queue of
size 1 (latest only: an unread older message is dropped and counted), with a send timeout so a slow client never
delays the others (T-WS-1). This module never simulates: it reads RuntimeHub.latest (the hub owns the clock).
"""
from __future__ import annotations

import asyncio
import contextlib
import contextvars
import json
import threading
import time
import uuid
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Literal, Optional, Set, Tuple

from fastapi import APIRouter, Depends, HTTPException, Query, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, ConfigDict, Field

from backend.server import data_guard
from backend.server.speed import SpeedMeter
from backend.faults.manager import FaultManager, RuntimeAdapter
from backend.sim.maps import maps_for
from backend.faults.registry import FaultRejected, load_fault_registry
from backend.physics.engine_config import load_engine_config
from backend.maintenance.work_orders import WorkOrderStore
from backend.mission.executive import list_missions
from backend.recording.recorder import list_recordings, read_states, recordings_dir
from backend.recording.replay import compare
from backend.runtime.live_runtime import EngineOwnsControls
from backend.runtime.hub import load_runtime_settings
from backend.reports.sortie_report import write_report
from backend.server.security import COMMAND_LOG, command_guard
from backend.server.state_builder import build_state

ROOT = Path(__file__).resolve().parents[2]
router = APIRouter()

# Fail fast: an invalid fault registry stops the server at import (T-CFG-1).
REGISTRY = load_fault_registry()

SEND_TIMEOUT_S = 2.0
BROADCAST_POLL_S = 0.02
FOCUS_RESET_IDLE_S = float(load_runtime_settings()["focus_reset_idle_s"])


# ---------------------------------------------------------------------------------------------------------------
# Per-engine services: fault manager + message sequencing
# ---------------------------------------------------------------------------------------------------------------

@dataclass
class EngineChannel:
    engine_id: str
    manager: FaultManager
    seq: int = 0
    last_t: Optional[float] = None
    last_link: Optional[Tuple[str, Optional[int]]] = None                # live link: (state, whole seconds of silence) last sent
    speed: SpeedMeter = field(default_factory=SpeedMeter)      # measured, never the configured value (M5-03, D80)
    last_message: Optional[str] = None
    pending_events: List[Any] = field(default_factory=list)
    highlight_hold: Set[Any] = field(default_factory=set)      # 3D highlight hysteresis state (state_builder)


class Services:
    def __init__(self, hub: Any, work_orders: Optional[WorkOrderStore] = None):
        self.hub = hub
        self.channels: Dict[str, EngineChannel] = {}
        self._lock = threading.Lock()
        self.work_orders = work_orders or WorkOrderStore()      # one store per simulation owner (var/maintenance)
        if not getattr(hub, "lazy", False):                     # a session hub hands its clones their own store
            for rt in hub.runtimes.values():
                rt.work_orders = self.work_orders

    def resumed(self) -> None:
        """A private simulation goes on after a pause: measure its speed from now."""
        with self._lock:
            for ch in self.channels.values():
                ch.speed = SpeedMeter()

    def channel(self, engine_id: str) -> EngineChannel:
        with self._lock:
            if engine_id not in self.channels:
                if engine_id not in self.hub.runtimes:
                    raise HTTPException(404, f"unknown engine {engine_id!r}; have {sorted(self.hub.runtimes)}")
                rt = self.hub.runtimes[engine_id]
                ch = EngineChannel(engine_id, manager=None)  # type: ignore[arg-type]
                ch.manager = FaultManager(REGISTRY, rt.cfg, RuntimeAdapter(rt), on_event=ch.pending_events.append)
                self.channels[engine_id] = ch
            return self.channels[engine_id]

    def build_message(self, engine_id: str) -> Optional[str]:
        """Build the next message if the engine produced a new tick; None otherwise."""
        ch = self.channel(engine_id)
        tick = self.hub.latest.get(engine_id)
        if tick is None:
            return None
        link = getattr(tick, "link", None)                         # a quiet bus is news although the engine's clock stands
        link_now = None if link is None else (link["state"], None if link["age_s"] is None else int(link["age_s"]))
        if tick.frame.t == ch.last_t and link_now == ch.last_link:
            return None
        ch.last_link = link_now
        now = time.perf_counter()
        ch.speed.update(tick.frame.t, now)
        ch.last_t = tick.frame.t
        ch.seq += 1
        events, ch.pending_events[:] = list(ch.pending_events), []
        lv = getattr(self.hub.runtimes.get(engine_id), "levers", None)
        levers = None if lv is None else {"throttle": tick.frame.throttle, "throttle_target": lv.throttle_target,
                                          "altitude_target_ft": lv.altitude_target, "oat_target_c": lv.oat_target}
        msg = build_state(tick, ch.seq, registry=REGISTRY, active_faults=ch.manager.active(), fault_events=events,
                          rate_hz_actual=None if ch.speed.rate_hz is None else round(ch.speed.rate_hz, 2), levers=levers,
                          time_scale=None if ch.speed.time_scale is None else round(ch.speed.time_scale, 2),
                          maintenance=self.work_orders.open_orders(engine_id), highlight_hold=ch.highlight_hold)
        ch.last_message = msg.model_dump_json()
        rec = getattr(self.hub.runtimes.get(engine_id), "recorder", None)
        if rec is not None:
            rec.add_state(ch.last_message)                       # M5-04: what the operator saw, for replay
        return ch.last_message


_services: Optional[Services] = None
SESSION: contextvars.ContextVar[Optional[str]] = contextvars.ContextVar("anumaan_session", default=None)
_SESSIONS: Optional[Any] = None                                  # backend.runtime.sessions.SessionRegistry


def base_services() -> Services:
    """The base hub's services: the one shared simulation, or (session mode) the calibrated templates."""
    global _services
    if _services is None:
        from backend.runtime.singleton import get_hub  # the single hub (one simulation owner)
        _services = Services(get_hub())
    return _services


def session_registry() -> Any:
    global _SESSIONS
    if _SESSIONS is None:
        from backend.runtime.sessions import SessionRegistry
        _SESSIONS = SessionRegistry(base_services().hub, lambda hub, store: Services(hub, store))
    return _SESSIONS


def services_for(session_id: Optional[str]) -> Services:
    """Shared mode: the one simulation. Session mode: the caller's private simulation (Phase 4)."""
    from backend.runtime.sessions import AtCapacity, isolation
    if isolation() == "shared":
        return base_services()
    if not session_id:
        raise HTTPException(400, {"code": "SESSION_REQUIRED",
                                  "message": "this server gives every visitor a private simulation: send the "
                                             "X-ANUMAAN-Session header (the web app does this for you)"})
    try:
        return session_registry().get(session_id)
    except ValueError:
        raise HTTPException(400, {"code": "BAD_SESSION", "message": "session id must be 8-64 letters, digits, - or _"}) from None
    except AtCapacity as exc:
        raise HTTPException(503, {"code": "AT_CAPACITY", "message": str(exc)}) from None


def in_common_simulation(session_id: Optional[str]) -> bool:
    """Session mode with every private slot taken: this visitor shares one simulation with the other late visitors."""
    return _SESSIONS is not None and session_id in _SESSIONS.overflow


def services() -> Services:
    return services_for(SESSION.get())


# ---------------------------------------------------------------------------------------------------------------
# REST
# ---------------------------------------------------------------------------------------------------------------

class FaultRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    fault_id: str = Field(description="F01..F37 or S01..S07 (configs/faults.json)")
    cylinder: Optional[int] = None
    channel: Optional[str] = None
    severity: Optional[float] = None
    ramp_s: Optional[float] = None
    source: str = "api"
    request_id: Optional[str] = None


class LeverRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    throttle_pct: Optional[float] = Field(default=None, ge=0, le=100)
    altitude_ft: Optional[float] = Field(default=None, ge=-1000, le=40000)
    oat_c: Optional[float] = Field(default=None, ge=-60, le=60)
    lat: Optional[float] = Field(default=None, ge=-90, le=90)        # aircraft position (glide, divert); both or none
    lon: Optional[float] = Field(default=None, ge=-180, le=180)


class AlertCommand(BaseModel):
    model_config = ConfigDict(extra="forbid")
    alert_id: Optional[str] = Field(default=None, max_length=200, description="omit to acknowledge every alert")
    duration_s: Optional[float] = Field(default=None, gt=0, le=86400)


class RecordingCommand(BaseModel):
    model_config = ConfigDict(extra="forbid")
    action: Literal["START", "STOP"]


class MissionCommand(BaseModel):
    model_config = ConfigDict(extra="forbid")
    action: Literal["START", "ABORT"]
    mission_id: Optional[str] = Field(default=None, min_length=1, max_length=80, pattern=r"^[a-z0-9_]+$")


class WorkOrderCommand(BaseModel):
    model_config = ConfigDict(extra="forbid")
    to: Literal["IN_WORK", "SIGNED_OFF"]
    by: Optional[str] = Field(default=None, min_length=1, max_length=80, description="person signing (needed to sign off)")
    note: Optional[str] = Field(default=None, max_length=500)


class EngineCommand(BaseModel):
    model_config = ConfigDict(extra="forbid")
    command: Literal["START", "STOP", "RESET"]


class SourceRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    data_source: Literal["DIRECT", "CAN"]


class FocusRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    engine_id: str = Field(min_length=1, max_length=64)


class CanSpoofRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    kind: Literal["UNKNOWN_ID", "SEQUENCE_GAP", "OUT_OF_RANGE"] = "UNKNOWN_ID"


class GeoPoint(BaseModel):
    model_config = ConfigDict(extra="forbid")
    lat: float = Field(ge=-90.0, le=90.0)
    lon: float = Field(ge=-180.0, le=180.0)
    altitude_ft: Optional[float] = Field(default=None, ge=-1000.0, le=36000.0)


class RouteRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    engine_id: str
    start: GeoPoint
    goal: GeoPoint
    isa_dev_c: float = Field(default=0.0, ge=-40.0, le=40.0)
    power_factor: Optional[float] = Field(default=None, ge=0.0, le=1.0)   # None: from the engine's measured frame


class GlideRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    position: GeoPoint
    headwind_kt: float = Field(default=0.0, ge=-100.0, le=100.0)
    isa_dev_c: float = Field(default=0.0, ge=-40.0, le=40.0)
    footprint: bool = True


class DivertRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    engine_id: str
    position: GeoPoint
    airfield_id: str = Field(min_length=1, max_length=16)
    headwind_kt: float = Field(default=0.0, ge=-100.0, le=100.0)
    isa_dev_c: float = Field(default=0.0, ge=-40.0, le=40.0)
    power_factor: Optional[float] = Field(default=None, ge=0.0, le=1.0)


def _reject(exc: FaultRejected) -> HTTPException:
    return HTTPException(status_code=422, detail={"code": "FAULT_REJECTED", "message": str(exc)})


@router.get("/api/v1/engines")
def v1_engines() -> Dict[str, Any]:
    hub = services().hub
    out = []
    for engine_id, rt in hub.runtimes.items():
        cfg = rt.cfg
        out.append({"engine_id": engine_id, "display_name": cfg.display_name, "manufacturer": cfg.manufacturer,
                    "ignition_mode": cfg.ignition_mode, "induction": cfg.induction, "fuel_system": cfg.fuel_system,
                    "cylinders": cfg.cylinder_count, "ready": bool(getattr(rt, "ready", False))})
    rt_cfg = json.loads((ROOT / "configs" / "runtime.json").read_text(encoding="utf-8"))
    default = rt_cfg.get("default_engine_id")
    live = next((e for e in hub.runtimes if hub.runtimes[e].data_source == "LIVE"), None) if not getattr(hub, "lazy", False) else None
    return {"engines": out, "default_engine_id": live or (default if default in hub.runtimes else None)}


@router.get("/api/v1/engines/{engine_id}/config")
def v1_engine_config(engine_id: str) -> Dict[str, Any]:
    services().channel(engine_id)
    return load_engine_config(engine_id).to_dict()


@router.get("/api/v1/engines/{engine_id}/maps")
def v1_engine_maps(engine_id: str) -> Dict[str, Any]:
    """Performance maps of the calibrated plant (backend/sim/maps.py; evidence SIMULATION)."""
    services().channel(engine_id)
    return maps_for(load_engine_config(engine_id))


@router.get("/api/v1/faults")
def v1_faults(engine: Optional[str] = None) -> Dict[str, Any]:
    if engine is None:
        return {"faults": [f.raw for f in REGISTRY.all()]}
    cfg = load_engine_config(engine) if engine in services().hub.runtimes else None
    if cfg is None:
        raise HTTPException(404, f"unknown engine {engine!r}")
    return {"engine_id": engine, "faults": [f.raw for f in REGISTRY.applicable(cfg)]}


@router.get("/api/v1/engines/{engine_id}/faults")
def v1_active_faults(engine_id: str) -> Dict[str, Any]:
    ch = services().channel(engine_id)
    return {"engine_id": engine_id, "active": [f.to_dict() for f in ch.manager.active()]}


@router.post("/api/v1/engines/{engine_id}/faults")
def v1_inject(engine_id: str, body: FaultRequest, cmd: Dict[str, Any] = Depends(command_guard)) -> Dict[str, Any]:
    cmd.update(request_id=body.request_id, source=body.source)
    ch = services().channel(engine_id)
    try:
        f = ch.manager.inject(body.fault_id, cylinder=body.cylinder, channel=body.channel, severity=body.severity,
                              ramp_s=body.ramp_s, source=body.source, request_id=body.request_id)
    except FaultRejected as exc:
        raise _reject(exc) from None
    return {"engine_id": engine_id, "fault": f.to_dict()}


@router.delete("/api/v1/engines/{engine_id}/faults/{fault_uuid}")
def v1_clear_one(engine_id: str, fault_uuid: str, source: str = "api",
                 cmd: Dict[str, Any] = Depends(command_guard)) -> Dict[str, Any]:
    cmd.update(source=source)
    ch = services().channel(engine_id)
    try:
        cleared = ch.manager.clear(fault_uuid, source=source)
    except FaultRejected as exc:
        raise HTTPException(404, {"code": "NOT_FOUND", "message": str(exc)}) from None
    return {"engine_id": engine_id, "cleared": [f.to_dict() for f in cleared]}


@router.delete("/api/v1/engines/{engine_id}/faults")
def v1_clear_all(engine_id: str, source: str = "api", cmd: Dict[str, Any] = Depends(command_guard)) -> Dict[str, Any]:
    cmd.update(source=source)
    ch = services().channel(engine_id)
    return {"engine_id": engine_id, "cleared": [f.to_dict() for f in ch.manager.clear(source=source)]}


@router.post("/api/v1/engines/{engine_id}/levers")
def v1_levers(engine_id: str, body: LeverRequest, cmd: Dict[str, Any] = Depends(command_guard)) -> Dict[str, Any]:
    services().channel(engine_id)
    rt = services().hub.runtimes[engine_id]
    kw = {}
    if body.throttle_pct is not None:
        kw["throttle"] = body.throttle_pct
    if body.altitude_ft is not None:
        kw["altitude_ft"] = body.altitude_ft
    if body.oat_c is not None:
        kw["oat_c"] = body.oat_c
    if (body.lat is None) != (body.lon is None):
        raise HTTPException(422, {"code": "LEVER_REJECTED", "message": "lat and lon must be given together"})
    if body.lat is not None:
        kw.update(lat=body.lat, lon=body.lon)
    return {"engine_id": engine_id, "targets": rt.set_levers(**kw)}


@router.post("/api/v1/engines/{engine_id}/engine")
def v1_engine_command(engine_id: str, body: EngineCommand, cmd: Dict[str, Any] = Depends(command_guard)) -> Dict[str, Any]:
    """Engine state machine (M1-12): START (crank), STOP (fuel off), RESET (after a failure, R 19.4)."""
    services().channel(engine_id)
    return {"engine_id": engine_id, **services().hub.runtimes[engine_id].engine_command(body.command)}


@router.post("/api/v1/engines/{engine_id}/status/acknowledge")
def v1_status_ack(engine_id: str, cmd: Dict[str, Any] = Depends(command_guard)) -> Dict[str, Any]:
    """Acknowledge a latched NO-GO; it clears once its cause has also cleared (P Step 2.2)."""
    services().channel(engine_id)
    services().hub.runtimes[engine_id].status_evaluator.acknowledge()
    return {"engine_id": engine_id, "acknowledged": True}


@router.post("/api/v1/engines/{engine_id}/alerts/acknowledge")
def v1_alert_ack(engine_id: str, body: AlertCommand, cmd: Dict[str, Any] = Depends(command_guard)) -> Dict[str, Any]:
    services().channel(engine_id)
    rt = services().hub.runtimes[engine_id]
    try:
        ids = rt.alert_manager.acknowledge(body.alert_id)
    except KeyError:
        raise HTTPException(404, {"code": "NO_SUCH_ALERT", "message": f"no alert {body.alert_id!r}"}) from None
    if any(a.level == "NO-GO" for a in rt.alert_manager.alerts.values()) or body.alert_id is None:
        rt.status_evaluator.acknowledge()                     # acknowledging the warning also releases the latch
    return {"engine_id": engine_id, "acknowledged": ids}


@router.post("/api/v1/engines/{engine_id}/recording")
def v1_recording(engine_id: str, body: RecordingCommand, cmd: Dict[str, Any] = Depends(command_guard)) -> Dict[str, Any]:
    services().channel(engine_id)
    rt = services().hub.runtimes[engine_id]
    return {"engine_id": engine_id, "recording": rt.start_recording() if body.action == "START" else rt.stop_recording()}


@router.get("/api/v1/recordings")
def v1_recordings() -> Dict[str, Any]:
    from backend.recording.replay_view import summary
    recs = list_recordings()
    return {"recordings": recs, "manifests": [summary(m) for m in recs if "error" not in m]}


def _sortie_dir(sortie_id: str):
    d = recordings_dir() / sortie_id
    if not sortie_id.replace("-", "").replace("_", "").isalnum() or not (d / "meta.json").exists():
        raise HTTPException(404, {"code": "NO_SUCH_RECORDING", "message": f"no recording {sortie_id!r}"})
    return d


@router.get("/api/v1/recordings/{sortie_id}/manifest")
def v1_recording_manifest(sortie_id: str) -> Dict[str, Any]:
    """Replay scrubber (UX-02): duration and event markers (status changes, first confirmed detection, diagnoses)."""
    from backend.recording.replay_view import manifest
    return manifest(_sortie_dir(sortie_id))


@router.get("/api/v1/recordings/{sortie_id}/frame")
def v1_recording_frame(sortie_id: str, time_sec: float = Query(0.0, ge=0.0)) -> Dict[str, Any]:
    """Replay scrubber (UX-02): the recorded readings at mission time time_sec (no interpolation, null = not measured)."""
    from backend.recording.replay_view import frame_at
    f = frame_at(_sortie_dir(sortie_id), time_sec)
    if f is None:
        raise HTTPException(404, {"code": "NO_FRAMES", "message": f"recording {sortie_id!r} has no frames"})
    return f


@router.get("/api/v1/recordings/{sortie_id}/states")
def v1_recording_states(sortie_id: str, offset: int = Query(0, ge=0), limit: int = Query(200, ge=1, le=2000)) -> Dict[str, Any]:
    """Replay: the recorded state messages, page by page, flagged as replay (the UI shows a REPLAY badge)."""
    return {"sortie_id": sortie_id, "source": "REPLAY", "offset": offset,
            "states": read_states(_sortie_dir(sortie_id), offset, limit)}


@router.get("/api/v1/runtime/source")
def v1_get_source() -> Dict[str, Any]:
    """Get current telemetry source across the runtime hub (M7-02)."""
    hub = services().hub
    current_source = hub.runtimes[hub.selected].data_source if hub.selected in hub.runtimes else "DIRECT"
    rt_cfg = load_runtime_settings()
    return {
        "data_source": current_source,
        "available_sources": ["DIRECT", "CAN"],
        "live_engine": next((e for e in hub.engines if hub.runtimes[e].data_source == "LIVE"), None),
        "can_interface": rt_cfg.get("can_interface", "virtual"),
    }


@router.get("/api/v1/focus")
def v1_focus() -> Dict[str, Any]:
    """The engine every screen is showing (shared focus): web consoles, the Tactical GCS feed, phone and Blender."""
    return {"engine_id": services().hub.selected}


@router.put("/api/v1/focus")
def v1_set_focus(body: FocusRequest, cmd: Dict[str, Any] = Depends(command_guard)) -> Dict[str, Any]:
    """Select the shared focus engine: it gets the heavy diagnosis tier and every connected client follows it
    (pushed on /ws/v1 as {"type": "focus", "engine_id": ...})."""
    services().channel(body.engine_id)                   # 404 for an unknown engine
    services().hub.select(body.engine_id)
    return {"engine_id": body.engine_id}


@router.post("/api/v1/runtime/source")
def v1_set_source(body: SourceRequest, cmd: Dict[str, Any] = Depends(command_guard)) -> Dict[str, Any]:
    """Switch runtime telemetry source between DIRECT and CAN (M7-02)."""
    hub = services().hub
    hub.set_data_source_all(body.data_source)
    return {"data_source": body.data_source, "status": "SWITCHED"}


@router.post("/api/v1/engines/{engine_id}/live/learn")
def v1_live_learn(engine_id: str, cmd: Dict[str, Any] = Depends(command_guard)) -> Dict[str, Any]:
    """D104: learn what is normal for the engine on the bus again, from its next healthy frames."""
    services().channel(engine_id)
    rt = services().hub.runtimes[engine_id]
    if rt.data_source != "LIVE":
        raise HTTPException(409, {"code": "NOT_LIVE", "message": f"{engine_id} is not connected over a live link"})
    rt.learn()
    return {"engine_id": engine_id, "link": rt.link_state()}


@router.get("/api/v1/engines/{engine_id}/can")
def v1_engine_can(engine_id: str) -> Dict[str, Any]:
    """M7-02/04: is this engine's telemetry crossing the CAN bus (configs/runtime.json data_source), how much has
    been sent, and what the intrusion detector flagged (newest last)."""
    services().channel(engine_id)
    rt = services().hub.runtimes[engine_id]
    link = getattr(rt, "can_link", None)
    rt_cfg = load_runtime_settings()
    if link is None:
        return {
            "engine_id": engine_id,
            "data_source": rt.data_source,
            "can_interface": rt_cfg.get("can_interface", "virtual"),
            "bus": None
        }
    return {
        "engine_id": engine_id,
        "data_source": rt.data_source,
        "can_interface": rt_cfg.get("can_interface", "virtual"),
        "bus": {
            "messages_per_frame": len(link.db.messages),
            "bytes_sent": link.bytes_sent,
            "alerts": [vars(a) for a in link.alerts[-20:]],
            "alert_count": len(link.alerts),
            "recent_frames": getattr(link, "recent_frames", [])
        }
    }


@router.post("/api/v1/engines/{engine_id}/can/inject_spoof")
def v1_engine_can_inject_spoof(engine_id: str, body: CanSpoofRequest, cmd: Dict[str, Any] = Depends(command_guard)) -> Dict[str, Any]:
    """M7-04: Inject rogue CAN frame / sequence gap / out-of-range payload to demonstrate real-time CAN IDS threat detection."""
    services().channel(engine_id)
    rt = services().hub.runtimes[engine_id]
    if rt.data_source == "LIVE":
        raise EngineOwnsControls("This application only listens to a live engine: it never puts messages on its bus.")
    if rt.can_link is None:
        rt.set_data_source("CAN")
    sim_t = float(rt.buffer[-1].frame.t if rt.buffer else 0.0)
    alerts = rt.can_link.inject_spoof(body.kind, t_sec=sim_t)
    return {
        "engine_id": engine_id,
        "spoof_kind": body.kind,
        "alerts_generated": [vars(a) for a in alerts],
        "total_alerts": len(rt.can_link.alerts)
    }


@router.get("/api/v1/health")
def v1_health() -> Dict[str, Any]:
    """Container / cluster health probe (M8-01, T-OPS-1)."""
    hub = services().hub
    return {
        "status": "UP",
        "ready": True,
        "engines": len(hub.engines),
        "tick_rate_hz": hub.tick_rate_hz,
        "tick_count": hub.tick_count
    }


@router.get("/api/v1/ready")
def v1_ready() -> Dict[str, Any]:
    """Container / cluster readiness probe (M8-01, T-OPS-1, D74): 503 until every engine runtime is calibrated."""
    return readiness()


def readiness() -> Dict[str, Any]:
    """D74: ready only when all runtimes have calibrated (the hub boots in the background at server start)."""
    hub = base_services().hub
    done = sum(1 for r in hub.runtimes.values() if getattr(r, "ready", False))
    if done < len(hub.runtimes):
        raise HTTPException(503, f"Calibrating engine runtimes: {done}/{len(hub.runtimes)} ready")
    return {"ready": True, "selected_engine": hub.selected, "total_engines": len(hub.engines)}


@router.get("/api/v1/recordings/{sortie_id}/verify")
def v1_recording_verify(sortie_id: str) -> Dict[str, Any]:
    """M7-04 / T-CAN-3: recompute the Merkle root of the recorded frames and compare it with the sealed root."""
    from backend.recording.recorder import verify_sortie
    return verify_sortie(_sortie_dir(sortie_id))


@router.get("/api/v1/recordings/{sortie_id}/report", response_class=HTMLResponse)
def v1_recording_report(sortie_id: str) -> HTMLResponse:
    """Sortie health report (M5-06), generated from the recording on first request."""
    d = _sortie_dir(sortie_id)
    path = d / "report.html"
    if not path.exists():
        path = write_report(d)
    return HTMLResponse(path.read_text(encoding="utf-8"))


@router.post("/api/v1/recordings/{sortie_id}/reanalyse")
def v1_recording_reanalyse(sortie_id: str, cmd: Dict[str, Any] = Depends(command_guard)) -> Dict[str, Any]:
    d = _sortie_dir(sortie_id)
    return compare(d, json.loads((d / "meta.json").read_text(encoding="utf-8")))


@router.get("/api/v1/missions")
def v1_missions() -> Dict[str, Any]:
    return {"missions": list_missions()}


@router.post("/api/v1/engines/{engine_id}/mission")
def v1_mission(engine_id: str, body: MissionCommand, cmd: Dict[str, Any] = Depends(command_guard)) -> Dict[str, Any]:
    services().channel(engine_id)
    rt = services().hub.runtimes[engine_id]
    if body.action == "ABORT":
        return {"engine_id": engine_id, "mission": rt.abort_mission()}
    if not body.mission_id:
        raise HTTPException(422, {"code": "MISSION_REJECTED", "message": "START needs mission_id"})
    try:
        return {"engine_id": engine_id, "mission": rt.start_mission(body.mission_id)}
    except KeyError:
        raise HTTPException(404, {"code": "NO_SUCH_MISSION", "message": f"no mission {body.mission_id!r}"}) from None
    except ValueError as e:
        raise HTTPException(422, {"code": "MISSION_REJECTED", "message": str(e)}) from None


@router.get("/api/v1/engines/{engine_id}/work_orders")
def v1_work_orders(engine_id: str, status: Optional[Literal["OPEN", "IN_WORK", "SIGNED_OFF"]] = None) -> Dict[str, Any]:
    services().channel(engine_id)
    return {"engine_id": engine_id, "work_orders": services().work_orders.list(engine_id, status)}


@router.post("/api/v1/work_orders/{wo_id}/transition")
def v1_work_order_transition(wo_id: str, body: WorkOrderCommand, cmd: Dict[str, Any] = Depends(command_guard)) -> Dict[str, Any]:
    store = services().work_orders
    try:
        wo = store.transition(wo_id, body.to, body.by, body.note)
    except KeyError:
        raise HTTPException(404, {"code": "NO_SUCH_WORK_ORDER", "message": f"no work order {wo_id!r}"}) from None
    except ValueError as e:
        raise HTTPException(409, {"code": "TRANSITION_REJECTED", "message": str(e)}) from None
    repaired = 0
    rt = services().hub.runtimes.get(wo["engine_id"])
    if body.to == "SIGNED_OFF" and rt is not None and wo["fault_id"]:
        # simulated repair of the signed-off fault: through the fault manager (events, active list), then the runtime
        # removes anything injected directly and restarts inference on the repaired engine
        ch = services().channel(wo["engine_id"])
        for f in [f for f in ch.manager.active() if f.fault_id == wo["fault_id"]]:
            repaired += len(ch.manager.clear(f.uuid, source="maintenance"))
        repaired += rt.complete_repair(wo["fault_id"])
    return {"work_order": wo, "repaired_plant_faults": repaired, "events": store.events(wo_id)}


@router.post("/api/v1/engines/{engine_id}/alerts/shelve")
def v1_alert_shelve(engine_id: str, body: AlertCommand, cmd: Dict[str, Any] = Depends(command_guard)) -> Dict[str, Any]:
    services().channel(engine_id)
    rt = services().hub.runtimes[engine_id]
    if not body.alert_id or body.duration_s is None:
        raise HTTPException(422, {"code": "SHELVE_REJECTED", "message": "shelve needs alert_id and duration_s"})
    try:
        a = rt.alert_manager.shelve(body.alert_id, rt.source.now(), body.duration_s)
    except KeyError:
        raise HTTPException(404, {"code": "NO_SUCH_ALERT", "message": f"no alert {body.alert_id!r}"}) from None
    except ValueError as exc:
        raise HTTPException(422, {"code": "SHELVE_REJECTED", "message": str(exc)}) from None
    return {"engine_id": engine_id, "alert": a.to_dict()}


@router.get("/api/v1/commands")
def v1_commands(limit: int = 100) -> Dict[str, Any]:
    """Recent command log (D52): who sent what, with request_id and result. Newest last."""
    items = list(COMMAND_LOG)[-max(1, limit):]
    return {"commands": items}


def _terrain_tile():
    from backend.planning.performance import planning_config
    from backend.terrain.dem import TerrainUnavailable, load_tile
    try:
        return load_tile(planning_config()["dem"]["tile"])
    except TerrainUnavailable as e:
        raise HTTPException(503, {"code": "TERRAIN_UNAVAILABLE", "message": str(e)}) from None


@router.get("/api/v1/terrain/elevation")
def v1_terrain_elevation(lat: float = Query(ge=-90.0, le=90.0), lon: float = Query(ge=-180.0, le=180.0)) -> Dict[str, Any]:
    """Copernicus GLO-30 elevation (M5-07); 503 TERRAIN_UNAVAILABLE when the tile is not downloaded."""
    tile = _terrain_tile()
    if not tile.contains(lat, lon):
        raise HTTPException(422, {"code": "OUTSIDE_TERRAIN", "message": f"({lat}, {lon}) is outside {tile.name}",
                                  "bounds": tile.bounds})
    return {"lat": lat, "lon": lon, "elevation_m": round(tile.elevation_m(lat, lon), 1), "tile": tile.name,
            "source": "Copernicus GLO-30 DSM"}


@router.get("/api/v1/planning/airfields")
def v1_airfields() -> Dict[str, Any]:
    """Airfield presets for the route planner (configs/planning.json; public reference points, not for navigation)."""
    from backend.planning.performance import planning_config
    af = planning_config()["airfields"]
    return {"airfields": af["value"], "status": af["status"], "ref": af["ref"]}


@router.post("/api/v1/planning/route")
def v1_plan_route(body: RouteRequest) -> Dict[str, Any]:
    """Terrain route with engine-health feasibility (M5-08, T-MIS-6). Read-only: it commands nothing.
    Without power_factor the engine's latest MEASURED frame sets it (nominal model MAP/rpm ratio); an engine with no
    running frame gives 409 instead of an assumed healthy engine."""
    return _plan_route(body.engine_id, body.start, (body.goal.lat, body.goal.lon), body.power_factor, body.isa_dev_c)


def _power_factor(engine_id: str, given: Optional[float]) -> Tuple[float, Dict[str, Any]]:
    from backend.planning.performance import power_factor_for_frame
    if given is not None:
        return given, {"kind": "OPERATOR"}
    tick = services().hub.latest.get(engine_id)
    frame = None if tick is None else tick.frame
    pf, ratios = (None, {}) if frame is None or not frame.rpm else power_factor_for_frame(engine_id, frame)
    if pf is None:
        raise HTTPException(409, {"code": "NO_POWER_EVIDENCE", "message": f"{engine_id} has no running "
                                  "measured frame to estimate available power; pass power_factor explicitly"})
    return pf, {"kind": "MEASURED", "ratios": {k: round(v, 4) for k, v in ratios.items()}, "sim_time_s": frame.t}


def _plan_route(engine_id: str, start: GeoPoint, goal: Tuple[float, float], power_factor: Optional[float],
                isa_dev_c: float) -> Dict[str, Any]:
    services().channel(engine_id)
    tile = _terrain_tile()
    pf, source = _power_factor(engine_id, power_factor)
    if start.altitude_ft is None:
        raise HTTPException(422, {"code": "ROUTE_REJECTED", "message": "start.altitude_ft is required"})
    plan = _planner(tile.name).plan(engine_id, (start.lat, start.lon, start.altitude_ft), goal, pf, isa_dev_c)
    return {**plan.as_dict(), "power_factor_source": source, "terrain": tile.name, "evidence_class": "SIMULATION"}


def _optional_tile():
    """Terrain for glide checks: None (reported as such) when the tile is not downloaded, never a flat assumption."""
    try:
        return _terrain_tile()
    except HTTPException:
        return None


@router.post("/api/v1/planning/glide")
def v1_plan_glide(body: GlideRequest) -> Dict[str, Any]:
    """Engine-out glide from a position (M5-09, I-10): airfields ranked by arrival margin, each glide path checked
    against the DEM, and the terrain-limited reachability footprint. Independent of engine health (engine out)."""
    from backend.mission.glide import UAVGlidePolar
    if body.position.altitude_ft is None:
        raise HTTPException(422, {"code": "GLIDE_REJECTED", "message": "position.altitude_ft is required"})
    tile = _optional_tile()
    ga = UAVGlidePolar().assess_glide(body.position.altitude_ft, body.position.lat, body.position.lon,
                                      headwind_kt=body.headwind_kt, isa_dev_c=body.isa_dev_c, terrain=tile,
                                      footprint=body.footprint)
    return {**ga.as_dict(), "terrain": None if tile is None else tile.name}


@router.post("/api/v1/planning/divert")
def v1_plan_divert(body: DivertRequest) -> Dict[str, Any]:
    """Divert to one airfield (M5-09): the engine-out glide check to it, and a powered terrain route to it with the
    engine's present power factor. Either part reports why it is unavailable instead of failing the whole request."""
    from backend.mission.glide import UAVGlidePolar, configured_airfields
    services().channel(body.engine_id)
    fields = {a.id: a for a in configured_airfields()}
    if body.airfield_id not in fields:
        raise HTTPException(422, {"code": "UNKNOWN_AIRFIELD", "message": f"{body.airfield_id} is not configured"})
    if body.position.altitude_ft is None:
        raise HTTPException(422, {"code": "DIVERT_REJECTED", "message": "position.altitude_ft is required"})
    af = fields[body.airfield_id]
    tile = _optional_tile()
    glide = UAVGlidePolar().assess_glide(body.position.altitude_ft, body.position.lat, body.position.lon,
                                         headwind_kt=body.headwind_kt, isa_dev_c=body.isa_dev_c,
                                         airfields=[af], terrain=tile).airfields[0].as_dict()
    try:
        powered: Dict[str, Any] = _plan_route(body.engine_id, body.position, (af.lat, af.lon), body.power_factor,
                                              body.isa_dev_c)
    except HTTPException as e:
        powered = {"available": False, **(e.detail if isinstance(e.detail, dict) else {"message": str(e.detail)})}
    return {"airfield": {"id": af.id, "name": af.name, "lat": af.lat, "lon": af.lon, "elevation_ft": af.elevation_ft,
                         "ref": af.ref},
            "glide": glide, "powered_route": powered, "evidence_class": "SIMULATION"}


_PLANNERS: Dict[str, Any] = {}


def _planner(tile_name: str) -> Any:
    from backend.planning.planner import Planner
    from backend.terrain.dem import load_tile
    if tile_name not in _PLANNERS:
        _PLANNERS[tile_name] = Planner(load_tile(tile_name))
    return _PLANNERS[tile_name]


@router.get("/api/v1/ui/labels")
def v1_ui_labels(lang: str = Query(default="en", pattern="^[a-z]{2}$")) -> Dict[str, Any]:
    """Display names for the console (M6-06, P Part 6 X10): channels, components and plain status sentences."""
    path = ROOT / "configs" / "ui" / f"labels_{lang}.json"
    if not path.exists():
        raise HTTPException(404, {"code": "NO_LABELS", "message": f"no label file for language {lang!r}"})
    return json.loads(path.read_text(encoding="utf-8"))


class CopilotQuestion(BaseModel):
    model_config = ConfigDict(extra="forbid")
    engine_id: str
    question: str = Field(min_length=1, max_length=500)
    conversation_id: Optional[str] = Field(default=None, pattern=r"^[A-Za-z0-9_-]{1,64}$")   # one chat (memory key)


@router.post("/api/v1/copilot/ask")
def v1_copilot_ask(body: CopilotQuestion) -> Dict[str, Any]:
    """Copilot agent (Phase 8b, D45): the 7-section answer built from read-only tools over the live state message
    (what the screen shows). LLM optional (ANUMAAN_LLM_PROVIDER); without one the answer is deterministic."""
    from backend.agent.guardrails import guardrail_denial
    from backend.agent.orchestrator import answer, configured_provider
    from backend.agent.tools import CopilotTools, ServicesSource
    services().channel(body.engine_id)                         # 404 for an unknown engine
    denial = guardrail_denial(body.question)                   # jailbreak / unsafe command / off-topic: no tool runs
    if denial:
        return {"engine_id": body.engine_id, "question": body.question, "mode": "GUARDRAIL", "provider": "guardrail",
                "tool_calls": [], "sections": [{"key": "what", "title": "Request refused", "text": denial}]}
    from backend.agent.memory import memory
    key = None if body.conversation_id is None else (SESSION.get(), body.engine_id, body.conversation_id)
    out = answer(CopilotTools(ServicesSource(services(), REGISTRY)), body.engine_id, body.question,
                 configured_provider(), history=memory().history(key) if key else ())
    if key:                                                     # remember what the operator was told (what + action)
        s = {x["key"]: x["text"] for x in out["sections"]}
        memory().add(key, body.question, " ".join(filter(None, (s.get("what"), s.get("mitigation")))))
    return out


@router.get("/api/v1/copilot/status")
def v1_copilot_status() -> Dict[str, Any]:
    """Which language model (if any) phrases the copilot answers; the deterministic answer always works."""
    from backend.agent.llm_engine import LocalLLMEngine
    from backend.knowledge.manual_index import manual_index
    idx = manual_index()
    return {"deterministic": "AVAILABLE", "llm": LocalLLMEngine.get_instance().status_payload(),
            "manual_search": {"status": "AVAILABLE" if idx.docs else "UNAVAILABLE",
                              "documents": [d["title"] for d in idx.docs], "not_on_this_machine": idx.missing}}


@router.get("/api/v1/ui/tactical")
def v1_ui_tactical() -> Dict[str, Any]:
    """Tactical GCS display config (configs/ui/tactical.json) plus the confident-diagnosis posterior the status uses
    (configs/status.json), so the GCS shows the same diagnosis as every other screen."""
    cfg = json.loads((ROOT / "configs" / "ui" / "tactical.json").read_text(encoding="utf-8"))
    status = json.loads((ROOT / "configs" / "status.json").read_text(encoding="utf-8"))
    ranges = {}
    for name, f in LeverRequest.model_fields.items():             # the same bounds the lever endpoint validates
        lo = next((m.ge for m in f.metadata if getattr(m, "ge", None) is not None), None)
        hi = next((m.le for m in f.metadata if getattr(m, "le", None) is not None), None)
        ranges[name] = [lo, hi]
    return {**cfg, "hypothesis_posterior_min": float(status["hypothesis_posterior_min"]["value"]), "lever_ranges": ranges}


@router.get("/api/v1/ui/demo")
def v1_ui_demo() -> Dict[str, Any]:
    """The landing's "Run the demo" scenario (configs/ui/demo.json): which engine, view and fault the console opens
    with. The console injects it through the normal fault endpoint (source "demo")."""
    path = ROOT / "configs" / "ui" / "demo.json"
    if not path.exists():
        raise HTTPException(404, {"code": "NO_DEMO", "message": "no demo scenario configured"})
    return json.loads(path.read_text(encoding="utf-8"))


@router.get("/api/v1/engines/{engine_id}/components")
def v1_components(engine_id: str) -> Dict[str, Any]:
    """Component manifest for 3D viewers (M6-05): the web model URL and each component's exact GLB node names
    (configs/components/<engine>.json, generated from the master .blend export). Highlights in the state message
    name these component ids, so every viewer resolves parts the same way."""
    services().channel(engine_id)
    path = ROOT / "configs" / "components" / f"{engine_id}.json"
    if not path.exists():
        raise HTTPException(404, {"code": "NO_MANIFEST", "message": f"no component manifest for {engine_id}"})
    m = json.loads(path.read_text(encoding="utf-8"))
    return {"engine_id": engine_id,
            "model_url": "/models/" + Path(m["glb"]).name,          # web copy synced by scripts/assets (D49)
            "representative_geometry": m.get("representative_geometry"),
            "components": [{k: c.get(k) for k in ("component_id", "subsystem", "cylinder", "nodes")}
                           for c in m["components"]]}


@router.get("/api/v1/engines/{engine_id}/state")
def v1_state(engine_id: str) -> Any:
    ch = services().channel(engine_id)
    msg = services().build_message(engine_id) or ch.last_message
    if msg is None:
        raise HTTPException(503, {"code": "CALIBRATING", "message": f"{engine_id} has no tick yet"})
    return json.loads(msg)


# ---------------------------------------------------------------------------------------------------------------
# WebSocket fan-out
# ---------------------------------------------------------------------------------------------------------------

@dataclass
class Client:
    ws: WebSocket
    id: str
    session: Optional[str] = None                               # Phase 4: whose simulation this socket shows
    engines: Set[str] = field(default_factory=set)
    fleet: bool = False                                         # subscribed to every engine (fleet cards)
    pending: Dict[str, str] = field(default_factory=dict)      # engine_id -> newest unsent message
    ready: asyncio.Event = field(default_factory=asyncio.Event)
    dropped: int = 0

    def offer(self, message: str, engine_id: str) -> None:
        """Latest-only PER ENGINE: an unsent older message of the same engine is replaced and counted; other
        engines' messages are kept, so a fleet subscriber never starves the selected engine."""
        if engine_id in self.pending:
            self.dropped += 1
        self.pending[engine_id] = message
        self.ready.set()

    def take(self) -> List[str]:
        out = list(self.pending.values())
        self.pending.clear()
        self.ready.clear()
        return out


class Broadcaster:
    def __init__(self) -> None:
        self.clients: Dict[str, Client] = {}
        self._task: Optional[asyncio.Task] = None
        self._idle_since = 0.0

    def ensure_running(self) -> None:
        if self._task is None or self._task.done():
            self._task = asyncio.get_running_loop().create_task(self._run())

    async def _run(self) -> None:
        focus: Dict[int, str] = {}                       # per simulation
        while self.clients:
            if data_guard.used_up():                     # D117: open sockets are what sends most of the data
                for c in list(self.clients.values()):
                    with contextlib.suppress(Exception):
                        await c.ws.close(code=1013)
                self.clients.clear()
                break
            # group clients by the simulation they watch, not by their session id: in shared mode every browser sends
            # its own id but all share ONE simulation, and build_message consumes each new tick once per simulation
            groups: Dict[int, Tuple[Services, List[Client]]] = {}
            for c in list(self.clients.values()):
                try:
                    svc = services_for(c.session)
                except HTTPException:
                    continue
                groups.setdefault(id(svc), (svc, []))[1].append(c)
            for key, (svc, members) in groups.items():
                selected = svc.hub.selected
                if selected != focus.get(key):           # the focus moved (any client of this simulation)
                    focus[key] = selected
                    for c in members:
                        if c.engines:                    # after "subscribed"; a new subscriber gets it on subscribe
                            c.offer(focus_message(selected), FOCUS_KEY)
                wanted = set().union(*(c.engines for c in members))
                # watched engines tick at full rate (M0-07). A fleet subscriber watches only the focus engine closely:
                # the other cards refresh at the idle rate (configs/runtime.json idle_tick_divisor), so one open tab
                # never puts all five engines on 20 Hz and starves the loop
                svc.hub.set_active(set().union(*(c.engines for c in members if not c.fleet)))
                for engine_id in wanted:
                    try:
                        msg = svc.build_message(engine_id)
                    except HTTPException:
                        continue
                    if msg is None:
                        continue
                    for c in members:
                        if engine_id in c.engines:
                            c.offer(msg, engine_id)
            await asyncio.sleep(BROADCAST_POLL_S)
        if _services is not None:
            _services.hub.set_active(set())               # nobody watches: back to the idle rate
            self._idle_since = time.monotonic()
            asyncio.get_running_loop().create_task(self._return_focus_when_idle())

    async def _return_focus_when_idle(self) -> None:
        """Shared mode: after FOCUS_RESET_IDLE_S with no client at all, the next visitor opens on the default engine
        (a reload reconnects well inside the window and keeps the current pick)."""
        await asyncio.sleep(FOCUS_RESET_IDLE_S)
        if not self.clients and _services is not None and time.monotonic() - self._idle_since >= FOCUS_RESET_IDLE_S:
            _services.hub.return_to_default()


BROADCASTER = Broadcaster()
FOCUS_KEY = "__focus__"                                  # latest-only slot for focus messages in Client.pending


def focus_message(engine_id: str) -> str:
    return json.dumps({"type": "focus", "engine_id": engine_id})


@router.websocket("/ws/v1")
async def ws_v1(ws: WebSocket) -> None:
    await ws.accept()
    client = Client(ws=ws, id=uuid.uuid4().hex[:8], session=ws.query_params.get("session"))
    SESSION.set(client.session)                         # this handler's services() is the client's simulation
    try:
        services()
    except HTTPException as exc:                          # no session / at capacity: say why, then close
        await ws.send_json({"type": "error", **(exc.detail if isinstance(exc.detail, dict) else {"message": str(exc.detail)})})
        await ws.close(code=1013 if exc.status_code == 503 else 1008)
        return
    BROADCASTER.clients[client.id] = client
    BROADCASTER.ensure_running()

    async def sender() -> None:
        while True:
            await client.ready.wait()
            for message in client.take():
                try:
                    await asyncio.wait_for(ws.send_text(message), timeout=SEND_TIMEOUT_S)
                except asyncio.TimeoutError:
                    await ws.close(code=1008, reason="client too slow")
                    return

    send_task = asyncio.create_task(sender())
    try:
        while True:
            raw = await ws.receive_text()
            try:
                msg = json.loads(raw)
            except json.JSONDecodeError:
                await ws.send_json({"type": "error", "message": "send JSON like {\"subscribe\": \"<engine_id>\"} (ids from GET /api/v1/engines)"})
                continue
            sub = msg.get("subscribe")
            if sub is not None:
                hub = services().hub
                wanted = set(hub.runtimes) if sub == "fleet" else set(sub if isinstance(sub, list) else [sub])
                unknown = wanted - set(hub.runtimes)
                if unknown:
                    await ws.send_json({"type": "error", "message": f"unknown engines {sorted(unknown)}"})
                    continue
                client.engines = wanted
                client.fleet = sub == "fleet"
                for e in wanted:                       # snapshot on subscribe (R 19.3 resync)
                    ch = services().channel(e)
                    if ch.last_message:
                        client.offer(ch.last_message, e)
                await ws.send_json({"type": "subscribed", "engines": sorted(wanted), "common": in_common_simulation(client.session)})
                client.offer(focus_message(hub.selected), FOCUS_KEY)
    except WebSocketDisconnect:
        pass
    finally:
        send_task.cancel()
        BROADCASTER.clients.pop(client.id, None)
