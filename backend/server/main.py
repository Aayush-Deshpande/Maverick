"""
FastAPI Real-Time Telemetry & Control Server
Rotax 912 iS MALE UAV Digital Twin — Laptop Backend Server
DRDO / iDEX Problem Statement ID: 26054

Exposes REST APIs and 20 Hz WebSockets for:
- Mobile Phone / Vercel Web Controller
- Blender 3D Digital Twin Visualization Client
"""

import asyncio
import time
import base64
import json
import logging
import os
import sys
import uuid
from pathlib import Path
from dataclasses import asdict
from typing import Any, Dict, Set, List, Optional
from contextlib import asynccontextmanager

# Forces UTF-8 stdout/stderr regardless of the launching console's code page. On Windows,
# a plain cmd.exe (the default if this is run directly rather than through
# launch_backend_server.bat, which sets PYTHONUTF8=1 before this module is even imported)
# resolves sys.stdout to the legacy ANSI code page (cp1252 on this machine) instead of
# UTF-8. Any print()/log of a non-ASCII character anywhere in the process (a manual title,
# an AI-generated reply with an em dash or checkmark - confirmed to occur in practice)
# then raises an uncaught UnicodeEncodeError. A bare print() lets that exception propagate;
# critically, that includes the one inside LocalKnowledgeStore's document-loading loop,
# which runs synchronously during EngineStateService.__init__() inside FastAPI's startup
# lifespan - crashing the entire server, telemetry included, before it ever binds a socket.
for _stream in (sys.stdout, sys.stderr):
    if _stream is not None and hasattr(_stream, "reconfigure"):
        _stream.reconfigure(encoding="utf-8", errors="backslashreplace")

try:
    if "PYTEST_CURRENT_TEST" not in os.environ:
        from dotenv import load_dotenv
        _env_path = Path(__file__).resolve().parent.parent.parent / ".env"
        load_dotenv(dotenv_path=_env_path)
except ImportError:
    pass

from fastapi import Depends, FastAPI, WebSocket, WebSocketDisconnect, HTTPException, UploadFile, File, Form
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware

from pydantic import BaseModel, ValidationError

from backend.server.schemas import (
    UnifiedTelemetryState,
    ControlCommand,
    ServerHealthResponse,
    VoiceConverseResponse,
)
from backend.server.engine_service import EngineStateService
import backend.server.api_v1 as api_v1_module
from backend.runtime.hub import load_runtime_settings
from backend.server.legacy_adapter import legacy_command, legacy_state
from backend.server.security import (check_command, client_key, command_guard, cors_origins, finish_command,
                                     token_from)
from backend.server.engine_api import router as engine_router
from backend.server.api_v1 import router as v1_router  # card M0-06: /api/v1 + /ws/v1
from backend.telemetry.replay_engine import ReplayEngine
from backend.agent.llm_engine import LocalLLMEngine
from backend.voice.stt_engine import LocalWhisperSTT
from backend.voice.tts_engine import LocalKokoroTTS
from backend.voice.thinking_stream import THINKING_STREAM


class AIAskRequest(BaseModel):
    query: str
    session_id: Optional[str] = None


class VoiceResetRequest(BaseModel):
    session_id: str


class MaintenanceSignoffRequest(BaseModel):
    inspector: str


class FlightCommandRequest(BaseModel):
    text: str

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger("DigitalTwinServer")

# Client connection pools
active_web_sockets: Set[WebSocket] = set()
active_blender_sockets: Set[WebSocket] = set()

# Historical mission replay (PRD F12) — stateless aside from its own internal per-mission
# caches, so a single process-lifetime instance is fine; no state_lock needed since it never
# touches EngineStateService's live sortie state.
_replay_engine = ReplayEngine()
_BOOT_SORTIE_ID = f"SORTIE-SRV-{time.strftime('%Y%m%d-%H%M%S')}"   # same format as EngineStateService


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Warms the RuntimeHub (the single simulation owner, D52) and starts the async broadcast loop.

    The legacy EngineStateService is NOT built here: it carried its own physics model, detection pipeline, knowledge
    graph and AI warm-up threads, which pushed boot memory past the 512 MB Render free plan. The legacy endpoints
    that still need it (/api/debrief, /api/cbm, /api/ai, /api/voice) build it on first use via get_instance().
    """

    # Warm the multi-engine RuntimeHub (backs /api/engines/*) here instead of letting it be
    # created lazily on the first request to that router. Each engine profile needs ~900
    # ticks of synchronous physics calibration before its buffer has data, and on a
    # throttled host (e.g. Render free tier) that can take long enough that a client polling
    # /api/engines/{id}/state right after boot sees a sustained run of 503s. Starting it here
    # means the clock starts at process boot, not at the mercy of whichever request happens
    # to hit engine_api.get_hub() first. Skipped under pytest (same guard as the AI/voice
    # warm-up threads in EngineStateService.__init__) -- the 5-engine calibration thread would
    # otherwise burn CPU throughout every test module that spins up a TestClient, contending
    # with the very 20 Hz tick loop several timing-sensitive tests poll against.
    if "PYTEST_CURRENT_TEST" not in os.environ:
        from backend.server.engine_api import get_hub
        get_hub()

    # Start background broadcaster task
    broadcast_task = asyncio.create_task(broadcast_telemetry_loop())
    yield
    broadcast_task.cancel()
    try:
        await broadcast_task
    except asyncio.CancelledError:
        pass
    logger.info("[Server] Shutdown complete.")


app = FastAPI(
    title="Rotax 912 iS MALE UAV Digital Twin Server",
    description="Authoritative real-time telemetry, physics, ML fault isolation, and diagnostic server (DRDO PS-26054)",
    version="2.0.0",
    lifespan=lifespan
)

app.include_router(engine_router)
app.include_router(v1_router)

_REPO_ROOT = Path(__file__).resolve().parents[2]
_THREEJS_TWIN = _REPO_ROOT / "apps" / "threejs_twin"


@app.get("/app", include_in_schema=False)
def serve_threejs_twin():
    """Serve the 3D digital twin (redirects to the modern R3F 3D twin, or legacy threejs if present)."""
    if _THREEJS_TWIN.exists():
        return RedirectResponse("/apps/threejs_twin/")
    return RedirectResponse("/#twin")


if _THREEJS_TWIN.exists():
    app.mount("/apps/threejs_twin", StaticFiles(directory=_THREEJS_TWIN, html=True), name="threejs-twin-assets")

# compressed engine models (D49): the synced frontend copy, else the committed canonical folder, so the 3D twin
# page always loads the same Draco files as the console viewer (never the 80 MB uncompressed exports)
_MODELS_DIR = _REPO_ROOT / "frontend" / "public" / "models"
if not any(_MODELS_DIR.glob("*.glb")):
    _MODELS_DIR = _REPO_ROOT / "assets" / "web" / "engines"
if _MODELS_DIR.exists():
    app.mount("/models", StaticFiles(directory=_MODELS_DIR), name="static-models")

_DRACO_DIR = _REPO_ROOT / "frontend" / "public" / "draco"
if _DRACO_DIR.exists():
    app.mount("/draco", StaticFiles(directory=_DRACO_DIR), name="static-draco")

_IMAGES_DIR = _REPO_ROOT / "frontend" / "public" / "images"
if _IMAGES_DIR.exists():
    app.mount("/images", StaticFiles(directory=_IMAGES_DIR), name="static-images")

# CORS (D52): origins from ANUMAAN_CORS_ORIGINS (comma-separated), else the local dev origins in
# configs/runtime.json. Never "*".
_CORS_ORIGINS = cors_origins()
app.add_middleware(
    CORSMiddleware,
    allow_origins=_CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


async def broadcast_telemetry_loop():
    """Broadcasts unified 20 Hz state frames to all connected Web & Blender clients."""
    while True:
        try:
            # every client gets the v1 runtime in the legacy shape (M0-08); M0-10 moves them to /ws/v1
            state = legacy_state() if (active_web_sockets or active_blender_sockets) else None
            state_json = json.dumps(state) if state is not None else None
            blender_json = state_json

            # 1. Broadcast to Web/Mobile clients
            if active_web_sockets and state_json is not None:
                dead_sockets = set()
                for ws in list(active_web_sockets):
                    try:
                        await ws.send_text(state_json)
                    except Exception:
                        dead_sockets.add(ws)
                active_web_sockets.difference_update(dead_sockets)

            # 2. Broadcast to Blender clients
            if active_blender_sockets and blender_json is not None:
                dead_blender = set()
                for ws in list(active_blender_sockets):
                    try:
                        await ws.send_text(blender_json)
                    except Exception:
                        dead_blender.add(ws)
                active_blender_sockets.difference_update(dead_blender)

        except Exception as e:
            logger.error(f"[Broadcaster] Exception in broadcast loop: {e}")

        await asyncio.sleep(0.05)  # 20 Hz broadcast cycle, matching the engine's 20 Hz tick rate


# ──────────────────────────────────────────────────────────────────────────────
# REST Endpoints
# ──────────────────────────────────────────────────────────────────────────────

@app.get("/")
def root():
    return {
        "service": "Rotax 912 iS MALE UAV Digital Twin Server",
        "drdo_ps_id": "26054",
        "status": "ONLINE",
        "endpoints": {
            "health": "/api/health",
            "state": "/api/state",
            "control": "/api/control",
            "ws_telemetry": "/ws/telemetry",
            "ws_blender": "/ws/blender",
            "ai_ask": "/api/ai/ask",
            "voice_converse": "/api/voice/converse",
            "voice_status": "/api/voice/status",
            "debrief": "/api/debrief",
            "cbm_fleet": "/api/cbm/fleet",
            "cbm_regions": "/api/cbm/regions",
            "cbm_maintenance": "/api/cbm/maintenance",
            "cbm_maintenance_signoff": "/api/cbm/maintenance/{action_id}/signoff",
            "copilot_flight_command": "/api/copilot/flight-command",
            "replay_manifests": "/api/replay/manifests",
            "replay_manifest": "/api/replay/{mission_id}/manifest",
            "replay_frame": "/api/replay/{mission_id}/frame?time_sec=..."
        }
    }


@app.get("/health")
def root_liveness() -> Dict[str, Any]:
    """Root container liveness probe (M8-01, T-OPS-1)."""
    return {
        "status": "UP",
        "ready": api_v1_module.services() is not None,
        "service": "ANUMAAN Digital Twin Server",
        "loop_frequency_hz": load_runtime_settings()["tick_rate_hz"]
    }


@app.get("/ready")
def root_readiness() -> Dict[str, Any]:
    """Root container readiness probe (M8-01, T-OPS-1, D74): 503 until every engine runtime is calibrated."""
    return api_v1_module.readiness()


@app.get("/api/health", response_model=ServerHealthResponse)
def get_health():
    service = EngineStateService._instance         # never build the legacy service just to answer a health probe
    # engine fields come from the v1 runtime (M0-08b); null until the hub has a tick or a state machine (M1-12)
    state = legacy_state() if api_v1_module._services is not None else None
    return ServerHealthResponse(
        status="ONLINE",
        sortie_id=service.sortie_id if service is not None else _BOOT_SORTIE_ID,
        is_engine_running=None,
        active_fault_id=None if state is None else state["active_commanded_fault_id"],
        loop_frequency_hz=load_runtime_settings()["tick_rate_hz"],
        connected_web_clients=len(active_web_sockets),
        connected_blender_clients=len(active_blender_sockets),
    )


@app.get("/api/state")
def get_current_state():
    """DEPRECATED (use /api/v1). Legacy-shaped snapshot of the v1 runtime (card M0-08); nulls, never defaults."""
    state = legacy_state()
    if state is None:
        raise HTTPException(503, {"code": "CALIBRATING", "message": "the engine has no tick yet"})
    return state


@app.post("/api/control")
def post_control_command(cmd: ControlCommand, entry: Dict[str, Any] = Depends(command_guard)):
    """DEPRECATED (use /api/v1). Runs a legacy command on the v1 runtime; 422 with a reason when it cannot."""
    entry.update(source="legacy", request_id=None)
    return legacy_command(cmd)


@app.post("/api/debrief")
def export_cbm_debrief():
    """Triggers CBM post-flight debrief generation. Routed through handle_command() (same as
    the equivalent ControlCommand("EXPORT_DEBRIEF") path from the WebSocket/mobile controller)
    rather than calling service.export_debrief() directly, so this is covered by state_lock
    like every other mutation of the mission graph — export_debrief() itself is not safe to
    call unlocked, since it reads/mutates the same graph structures the 20 Hz tick writes to."""
    service = EngineStateService.get_instance()
    result = service.handle_command(ControlCommand(action="EXPORT_DEBRIEF"))
    return {"status": result.get("status", "SUCCESS"), "report_path": result.get("report_path")}


@app.get("/api/cbm/fleet")
def get_fleet_cbm_summary():
    """
    Fleet-wide Condition-Based Maintenance summary (doc01 §3 Pillar 4). Backed by
    MissionKnowledgeGraph's persist_path (data/graph_db/fleet_graph.json), so this reflects
    every sortie ever recorded — including sorties from before the current server process
    started — not just the currently-active one.
    """
    service = EngineStateService.get_instance()
    with service.state_lock:
        return service.graph.get_cbm_summary()


@app.get("/api/cbm/regions")
def get_region_comparison():
    """
    Cross-theater wear/anomaly comparison (e.g. Ladakh vs Thar Desert), aggregated across
    every persisted sortie in each region — grounds the PS-26054 "what-if environmental CBM"
    pillar in real cross-sortie history rather than a single in-memory session.
    """
    service = EngineStateService.get_instance()
    with service.state_lock:
        return service.graph.get_region_comparison()


@app.get("/api/replay/manifests")
def list_replay_manifests():
    """Lists every recorded sortie available to replay (PRD F12), newest first."""
    return {"manifests": _replay_engine.list_manifests()}


@app.get("/api/replay/{mission_id}/manifest")
def get_replay_manifest(mission_id: str):
    """Full manifest for one sortie, including event markers for the scrubber timeline."""
    manifest = _replay_engine.get_manifest(mission_id)
    if manifest is None:
        raise HTTPException(status_code=404, detail=f"Unknown mission_id: {mission_id}")
    return manifest


@app.get("/api/replay/{mission_id}/frame")
def get_replay_frame(mission_id: str, time_sec: float):
    """Exact telemetry snapshot at-or-before `time_sec` for scrubbing/seeking."""
    frame = _replay_engine.get_frame(mission_id, time_sec)
    if frame is None:
        raise HTTPException(status_code=404, detail=f"No telemetry for mission_id: {mission_id}")
    return frame


@app.post("/api/copilot/flight-command")
def post_flight_command(body: FlightCommandRequest):
    """
    Natural-language tactical maneuver intent (PRD F10) — parses `text` into one of the six
    canonical flight-vector intents (final_tasks/01_DYNAMIC_TACTICAL_SIMULATION_AND_AUTOGCAS.md
    §5) and enqueues it for the running standalone_canyon_flight_app.py Blender process to pick
    up on its next command-poll tick. Does not touch EngineStateService/state_lock at all — the
    canyon flight sim is a separate process with its own FlightState, not the engine digital
    twin this server otherwise models, so this is intentionally the one endpoint in this file
    with no shared-state locking concern.
    """
    from backend.agent.flight_intent import handle_flight_command_text
    result = handle_flight_command_text(body.text)
    if result["status"] == "UNRECOGNIZED":
        raise HTTPException(status_code=422, detail=result["message"])
    return result


@app.get("/api/cbm/maintenance")
def list_maintenance_work_orders(status: Optional[str] = None):
    """Lists maintenance work orders (optionally filtered by ?status=OPEN or SIGNED_OFF),
    newest first — the ground-crew queue view backing sign-off."""
    service = EngineStateService.get_instance()
    with service.state_lock:
        return {"work_orders": service.graph.get_work_orders(status=status)}


@app.post("/api/cbm/maintenance/{action_id}/signoff")
def signoff_maintenance_action(action_id: str, body: MaintenanceSignoffRequest):
    """Closes a maintenance work order. A work order can only ever be signed off once —
    re-signing an already-closed order returns 409, not a silent no-op, so a ground crew
    can't accidentally paper over a real double-approval process error."""
    service = EngineStateService.get_instance()
    with service.state_lock:
        try:
            node = service.graph.sign_off_action(action_id, inspector=body.inspector)
        except ValueError as e:
            raise HTTPException(status_code=409, detail=str(e))
        if node is None:
            raise HTTPException(status_code=404, detail=f"Unknown maintenance action_id: {action_id}")
        return asdict(node)


# ──────────────────────────────────────────────────────────────────────────────
# Local AI (pluggable LLM RAG reasoning layer -- see backend/agent/llm_engine.py) Endpoints
#
# All three routes are blocking/GPU-bound and are offloaded via asyncio.to_thread
# so they never stall this process's event loop — which also runs
# broadcast_telemetry_loop() and would otherwise freeze 20 Hz telemetry for every
# connected client for the entire duration of an LLM call (several seconds).
# ──────────────────────────────────────────────────────────────────────────────

@app.get("/api/ai/status")
def get_ai_status():
    """Reports whether the configured local LLM provider (ANUMAAN_LLM_PROVIDER; DISABLED
    by default) is loaded, loading, or unavailable."""
    return LocalLLMEngine.get_instance().status_payload()


@app.post("/api/ai/warmup")
async def warmup_ai_engine():
    """Explicitly triggers the (slow, one-time) LLM load, instead of waiting for a fault. A
    no-op if no provider is configured (the default)."""
    engine = LocalLLMEngine.get_instance()
    ok = await asyncio.to_thread(engine.ensure_loaded)
    return {"status": "SUCCESS" if ok else "ERROR", **engine.status_payload()}


def _v1_copilot(question: str, spoken: bool = False) -> Dict[str, Any]:
    """The Tactical GCS copilot (text and voice) on the ONE copilot agent (D45, /api/v1/copilot/ask): read-only
    tools over the live state of the shared focus engine, never the injected-fault list. The old MissionCopilot
    answered from scripted text keyed on the commanded fault and invented readings when one was missing; it is no
    longer on this path. Guardrails (jailbreak, unsafe command, off-topic) run first."""
    from backend.agent.copilot import guardrail_denial
    from backend.agent.orchestrator import answer, configured_provider
    from backend.agent.tools import CopilotTools, ServicesSource
    from backend.server.legacy_adapter import focus_engine
    denial = guardrail_denial(question)
    if denial:
        return {"status": "GUARDRAIL_BLOCKED", "response": denial, "citations": [], "tools": [], "provider": "guardrail"}
    engine_id = focus_engine()
    svc = api_v1_module.services()
    res = answer(CopilotTools(ServicesSource(svc, api_v1_module.REGISTRY)), engine_id, question, configured_provider())
    sections = {s["key"]: s for s in res["sections"]}
    if spoken:                                      # a spoken reply: the situation and what to do, plain sentences
        text = " ".join(sections[k]["text"].strip() for k in ("what", "mitigation") if sections.get(k, {}).get("text"))
    else:
        text = "\n\n".join(f"**{s['title']}**\n{s['text']}" for s in res["sections"] if s["text"])
    return {"status": "SUCCESS", "response": text, "engine_id": engine_id,
            "citations": [sections["sources"]["text"]] if sections.get("sources", {}).get("text") else [],
            "tools": [f"tool:{c.get('name')}" for c in res.get("tool_calls") or [] if c.get("name")],
            "provider": res.get("provider"), "mode": res.get("mode"), "sections": res["sections"]}


@app.post("/api/ai/ask")
async def ask_ai_copilot(req: AIAskRequest):
    """Free-text copilot query from the Tactical GCS: the v1 copilot agent on the focus engine (see _v1_copilot)."""
    _copilot_state()                                # 503 while calibrating
    return await asyncio.to_thread(_v1_copilot, req.query)


# ──────────────────────────────────────────────────────────────────────────────
# Voice Interface Endpoints (STT -> Mission Copilot -> TTS)
#
# Same offload rationale as the /api/ai/* routes above: whisper.cpp transcription,
# LLM generation, and Kokoro synthesis are all blocking, CPU/GPU-bound calls that
# would otherwise stall broadcast_telemetry_loop() for every connected client for
# the duration of a voice turn (can be several seconds end-to-end).
# ──────────────────────────────────────────────────────────────────────────────

@app.get("/api/voice/status")
def get_voice_status():
    """Reports whether the local STT (whisper.cpp), TTS (Kokoro), and LLM engines
    are loaded. The LLM is included here even though it's also covered by /api/ai/status
    because a voice turn is unusable — falls back to templated answers — without it."""
    return {
        "stt": LocalWhisperSTT.get_instance().status_payload(),
        "tts": LocalKokoroTTS.get_instance().status_payload(),
        "llm": LocalLLMEngine.get_instance().status_payload(),
    }


@app.post("/api/voice/warmup")
async def warmup_voice_engines():
    """Explicitly triggers the (slow, one-time) STT + TTS + LLM model loads. The LLM is usually
    already loading in the background since server startup (see EngineStateService.__init__),
    so this mostly just waits on it rather than starting it cold."""
    stt = LocalWhisperSTT.get_instance()
    tts = LocalKokoroTTS.get_instance()
    llm = LocalLLMEngine.get_instance()
    stt_ok, tts_ok, llm_ok = await asyncio.gather(
        asyncio.to_thread(stt.ensure_loaded),
        asyncio.to_thread(tts.ensure_loaded),
        asyncio.to_thread(llm.ensure_loaded),
    )
    all_ok = stt_ok and tts_ok and llm_ok
    any_ok = stt_ok or tts_ok or llm_ok
    return {
        "status": "SUCCESS" if all_ok else "PARTIAL" if any_ok else "ERROR",
        "stt": stt.status_payload(),
        "tts": tts.status_payload(),
        "llm": llm.status_payload(),
    }


@app.post("/api/voice/reset")
def reset_voice_session(req: VoiceResetRequest):
    """Clears a conversation session's dialogue history (e.g. operator hit 'clear chat')."""
    service = EngineStateService._instance         # only the old copilot kept per-session voice history
    if service is not None:
        service.copilot.voice_conversations.reset(req.session_id)
    return {"status": "SUCCESS", "session_id": req.session_id}


@app.post("/api/voice/converse", response_model=VoiceConverseResponse)
async def voice_converse(
    audio: UploadFile = File(...),
    session_id: Optional[str] = Form(None),
    voice: Optional[str] = Form(None),
):
    """
    One full spoken turn: operator audio in, spoken Mission Copilot reply out.
    1. STT (whisper.cpp) transcribes the uploaded clip (any container ffmpeg can demux).
    2. The transcript is routed through the existing Mission Copilot RAG/diagnostic
       pipeline in conversational voice mode (guardrails, retrieval, deterministic
       grounding, multi-turn history) — same physics/ML ground truth as the text chat.
    3. TTS (Kokoro) synthesizes the reply to speech.
    """
    session_id = session_id or str(uuid.uuid4())
    stt = LocalWhisperSTT.get_instance()
    tts = LocalKokoroTTS.get_instance()

    audio_bytes = await audio.read()

    try:
        transcript = await asyncio.to_thread(stt.transcribe, audio_bytes)
    except Exception as e:
        logger.warning(f"[Voice] STT failed: {e}")
        return VoiceConverseResponse(
            status="ERROR", session_id=session_id,
            response="I couldn't process that audio. The speech recognition engine reported an error.",
        )

    # Belt-and-braces against a silent/noise-only clip: LocalWhisperSTT.transcribe() already
    # strips whisper's non-speech markers and returns "" for them, but this must never reach
    # ask_voice() — a phantom turn gets answered, spoken, and written into the session's
    # dialogue history, where it skews every following turn. Returning here happens before
    # ask_voice(), so nothing is recorded.
    if not transcript or len(transcript.strip()) < 2:
        return VoiceConverseResponse(
            status="EMPTY_AUDIO", session_id=session_id,
            response="I didn't catch that. Could you try again?",
        )

    _copilot_state()                                # 503 while calibrating
    THINKING_STREAM.start(session_id)
    try:
        result = await asyncio.to_thread(_v1_copilot, transcript, True)
        THINKING_STREAM.append(session_id, result["response"])
    finally:
        THINKING_STREAM.finish(session_id)

    audio_base64 = None
    try:
        reply_audio = await asyncio.to_thread(tts.synthesize, result["response"], voice)
        audio_base64 = base64.b64encode(reply_audio).decode("ascii")
    except Exception as e:
        logger.warning(f"[Voice] TTS failed: {e}")

    return VoiceConverseResponse(
        status=result["status"],
        session_id=session_id,
        transcript=transcript,
        response=result["response"],
        audio_base64=audio_base64,
        citations=result.get("citations", []),
        active_fault=result.get("active_fault"),
    )


@app.get("/api/voice/thinking/{session_id}")
def get_voice_thinking(session_id: str):
    """
    Live preview of the reply currently being generated for a session's in-flight
    /api/voice/converse turn — polled by the frontend (every few hundred ms while the mic
    is in "processing" state) to show the answer being composed, instead of a silent wait.
    `done` is true once generation for that turn has finished (or if there was never an
    in-flight turn for this session_id at all — an unknown id just reads as already-done).
    """
    text, done = THINKING_STREAM.read(session_id)
    return {"text": text, "done": done}


# ──────────────────────────────────────────────────────────────────────────────
# WebSocket Endpoints
# ──────────────────────────────────────────────────────────────────────────────

def _copilot_state() -> Dict[str, Any]:
    """The copilot/voice context is the v1 runtime in the legacy shape (M0-08b); 503 while calibrating."""
    state = legacy_state()
    if state is None:
        raise HTTPException(503, {"code": "CALIBRATING", "message": "the engine has no tick yet"})
    return state


async def _ws_command(websocket: WebSocket, path: str, client: str, token: Optional[str], msg: Any) -> None:
    """One legacy command over a WebSocket: same token, rate limit, log and adapter as POST /api/control (D52)."""
    try:
        entry = check_command("WS", path, client, token)
    except HTTPException as exc:
        await websocket.send_text(json.dumps({"type": "ERROR", "status": exc.status_code, "detail": exc.detail}))
        return
    entry["source"] = "legacy"
    try:
        res = legacy_command(ControlCommand(**msg))
    except HTTPException as exc:
        finish_command(entry, f"{exc.status_code} {exc.detail}")
        await websocket.send_text(json.dumps({"type": "ERROR", "status": exc.status_code, "detail": exc.detail}))
        return
    except (TypeError, ValidationError) as exc:
        finish_command(entry, "422 invalid command")
        await websocket.send_text(json.dumps({"type": "ERROR", "status": 422, "message": str(exc)}))
        return
    finish_command(entry, "OK")
    await websocket.send_text(json.dumps({"type": "COMMAND_RESULT", **res}))


@app.websocket("/ws/telemetry")
async def websocket_telemetry_endpoint(websocket: WebSocket):
    """
    Bidirectional WebSocket for Mobile Phone / Vercel Web Controller.
    Receives 20 Hz state stream; accepts incoming control commands as JSON.
    """
    await websocket.accept()
    active_web_sockets.add(websocket)
    logger.info(f"[WebSocket] Mobile/Web client connected. Total web clients: {len(active_web_sockets)}")
    
    state = legacy_state()
    if state is not None:
        await websocket.send_text(json.dumps(state))
    token = token_from(websocket.headers, websocket.query_params)
    client = client_key(websocket.client.host if websocket.client else None, token)

    try:
        while True:
            data = await websocket.receive_text()
            try:
                msg = json.loads(data)
            except ValueError as exc:
                await websocket.send_text(json.dumps({"type": "ERROR", "status": 422, "message": str(exc)}))
                continue
            await _ws_command(websocket, "/ws/telemetry", client, token, msg)
    except WebSocketDisconnect:
        active_web_sockets.discard(websocket)
        logger.info(f"[WebSocket] Web client disconnected. Remaining: {len(active_web_sockets)}")
    except Exception as e:
        active_web_sockets.discard(websocket)
        logger.warning(f"[WebSocket] Client connection error: {e}")


@app.websocket("/ws/blender")
async def websocket_blender_endpoint(websocket: WebSocket):
    """
    High-speed WebSocket endpoint for Blender Standalone 3D Client.
    Pushes continuous 20 Hz state stream.
    """
    await websocket.accept()
    active_blender_sockets.add(websocket)
    logger.info(f"[WebSocket] Blender client connected! Total Blender clients: {len(active_blender_sockets)}")

    state = legacy_state()
    if state is not None:
        await websocket.send_text(json.dumps(state))
    token = token_from(websocket.headers, websocket.query_params)
    client = client_key(websocket.client.host if websocket.client else None, token)

    try:
        while True:
            # Blender might send heartbeat or control requests
            data = await websocket.receive_text()
            try:
                msg = json.loads(data)
            except ValueError as exc:
                await websocket.send_text(json.dumps({"type": "ERROR", "status": 422, "message": str(exc)}))
                continue
            if isinstance(msg, dict) and "action" in msg:
                await _ws_command(websocket, "/ws/blender", client, token, msg)
    except WebSocketDisconnect:
        active_blender_sockets.discard(websocket)
        logger.info(f"[WebSocket] Blender client disconnected. Remaining: {len(active_blender_sockets)}")
    except Exception as e:
        active_blender_sockets.discard(websocket)
        logger.warning(f"[WebSocket] Blender connection error: {e}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
