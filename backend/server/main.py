"""ANUMAAN server (DRDO / iDEX PS-26054).

One process, one simulation owner (D52): the RuntimeHub in backend/runtime/singleton.py runs every engine runtime;
every client (web console, 3D twin, Tactical GCS, phone, Blender app) reads and commands it through /api/v1 and the
one WebSocket /ws/v1 (D3). The pre-v1 endpoints (/api/state, /api/control, /ws/telemetry, /ws/blender, /api/ai,
/api/voice, /api/cbm, /api/replay, /api/debrief, /api/engines) are retired: archive_tracked/legacy_server/ (Phase 3).
"""
import logging
import os
import threading
import sys
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any, Dict
from urllib.parse import parse_qs

# UTF-8 stdout/stderr whatever the launching console's code page: a non-ASCII character in a log line must never
# raise UnicodeEncodeError on a cp1252 Windows console.
for _stream in (sys.stdout, sys.stderr):
    if _stream is not None and hasattr(_stream, "reconfigure"):
        _stream.reconfigure(encoding="utf-8", errors="backslashreplace")

try:
    if "PYTEST_CURRENT_TEST" not in os.environ:
        from dotenv import load_dotenv
        load_dotenv(dotenv_path=Path(__file__).resolve().parents[2] / ".env")
except ImportError:
    pass

from fastapi import FastAPI                                          # noqa: E402
from fastapi.middleware.cors import CORSMiddleware                   # noqa: E402
from fastapi.responses import JSONResponse, RedirectResponse                       # noqa: E402
from fastapi.staticfiles import StaticFiles                          # noqa: E402

import backend.server.api_v1 as api_v1_module                       # noqa: E402
from backend.runtime.hub import load_runtime_settings                # noqa: E402
from backend.runtime.live_runtime import EngineOwnsControls, live_engine    # noqa: E402
from backend.server import data_guard  # noqa: E402
from backend.runtime.sessions import SESSION_HEADER                  # noqa: E402
from backend.server.api_v1 import router as v1_router                # noqa: E402
from backend.server.copilot_api import router as copilot_router, warm_up      # noqa: E402
from backend.server.security import cors_origins                     # noqa: E402

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger("anumaan.server")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Start the hub at process boot, so calibration runs while visitors are still on the landing page (D57).
    Skipped under pytest: tests build their own hub, and a 5-engine calibration thread would contend with them."""
    if "PYTEST_CURRENT_TEST" not in os.environ:
        from backend.runtime.sessions import isolation
        from backend.runtime.singleton import get_hub
        if live_engine(load_runtime_settings()) and isolation() != "shared":
            raise RuntimeError("a live engine needs ANUMAAN_ISOLATION=shared: private copies of one real engine make no sense")
        data_guard.start_guard()                         # D117: before anything is served
        get_hub()
        if isolation() == "session":                     # one ticker drives every private simulation (Phase 4)
            api_v1_module.session_registry().start()
        threading.Thread(target=warm_up, daemon=True, name="copilot-warm-up").start()
    yield
    logger.info("[Server] Shutdown complete.")


app = FastAPI(
    title="ANUMAAN multi-engine digital twin server",
    description="Engine runtimes, detection, diagnosis, prognostics and the copilot behind /api/v1 and /ws/v1",
    version="3.0.0",
    lifespan=lifespan,
)
app.include_router(v1_router)
app.include_router(copilot_router)


@app.exception_handler(EngineOwnsControls)
async def engine_owns_controls(_request: Any, exc: EngineOwnsControls) -> JSONResponse:
    return JSONResponse(status_code=409, content={"detail": {"code": "ENGINE_OWNS_CONTROLS", "message": str(exc)}})

_REPO_ROOT = Path(__file__).resolve().parents[2]


@app.get("/app", include_in_schema=False)
def serve_twin():
    """Old bookmark for the retired three.js page: the React Three Fiber twin."""
    return RedirectResponse("/#twin")


# compressed engine models (D49): the synced frontend copy, else the committed canonical folder
_MODELS_DIR = _REPO_ROOT / "frontend" / "public" / "models"
if not any(_MODELS_DIR.glob("*.glb")):
    _MODELS_DIR = _REPO_ROOT / "assets" / "web" / "engines"
if _MODELS_DIR.exists():
    app.mount("/models", StaticFiles(directory=_MODELS_DIR), name="static-models")
for _name in ("draco", "images"):
    _dir = _REPO_ROOT / "frontend" / "public" / _name
    if _dir.exists():
        app.mount(f"/{_name}", StaticFiles(directory=_dir), name=f"static-{_name}")

class SessionMiddleware:
    """Phase 4: which simulation a request belongs to (header X-ANUMAAN-Session, or ?session= where a header cannot be
    set: the WebSocket). Pure ASGI so the value reaches sync endpoints and socket handlers alike."""

    def __init__(self, app_: Any) -> None:
        self.app = app_

    async def __call__(self, scope: Dict[str, Any], receive: Any, send: Any) -> None:
        if scope["type"] in ("http", "websocket"):
            sid = dict(scope.get("headers") or []).get(SESSION_HEADER.lower().encode())
            if sid is None:
                sid = parse_qs((scope.get("query_string") or b"").decode()).get("session", [None])[0]
            token = api_v1_module.SESSION.set(sid.decode() if isinstance(sid, bytes) else sid)
            try:
                await self.app(scope, receive, send)
            finally:
                api_v1_module.SESSION.reset(token)
        else:
            await self.app(scope, receive, send)


app.add_middleware(SessionMiddleware)
app.add_middleware(data_guard.DataGuardMiddleware)      # inside CORS, so the web app can read the refusal

# CORS (D52): origins from ANUMAAN_CORS_ORIGINS (comma-separated), else the local dev origins in configs/runtime.json.
app.add_middleware(CORSMiddleware, allow_origins=cors_origins(), allow_credentials=True, allow_methods=["*"],
                   allow_headers=["*"])


@app.get("/")
def root() -> Dict[str, Any]:
    return {
        "service": "ANUMAAN multi-engine digital twin server",
        "drdo_ps_id": "26054",
        "status": "ONLINE",
        "endpoints": {"api": "/api/v1", "websocket": "/ws/v1", "health": "/health", "ready": "/ready",
                      "engines": "/api/v1/engines", "focus": "/api/v1/focus", "copilot": "/api/v1/copilot/chat",
                      "docs": "/docs"},
    }


@app.get("/api/health", include_in_schema=False)          # the live Render service was created with this health path
@app.get("/health")
def root_liveness() -> Dict[str, Any]:
    """Container liveness probe (M8-01, T-OPS-1): the simulation owner exists (calibration progress is /ready)."""
    return {"status": "UP", "ready": api_v1_module.base_services() is not None, "service": "ANUMAAN Digital Twin Server",
            "loop_frequency_hz": load_runtime_settings()["tick_rate_hz"],
            "data": None if data_guard.GUARD is None else data_guard.GUARD.summary()}


@app.get("/ready")
def root_readiness() -> Dict[str, Any]:
    """Container readiness probe (M8-01, T-OPS-1, D74): 503 until every engine runtime is calibrated."""
    return api_v1_module.readiness()
