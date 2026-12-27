"""Copilot endpoints (D120): one message in, the answer streamed back sentence by sentence.

POST /api/v1/copilot/chat answers with server-sent events, one JSON object each (backend/agent/converse.py says which).
The engine loop never waits for an answer: it is written in a worker thread, and at most limits.at_once at a time. Without a
model, or when the site's share of model calls is used up, the answer comes from the live data (backend/agent/backup.py).
Nothing of what is said is written to the log, only counts and times.
"""
from __future__ import annotations

import json
import logging
import threading
import time
from collections import Counter, deque
from typing import Any, AsyncIterator, Deque, Dict, Iterator, List, Optional

from fastapi import APIRouter, HTTPException, Request
from fastapi.concurrency import iterate_in_threadpool
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, ConfigDict, Field

from backend.agent.backup import backup_answer
from backend.agent.context import snapshot
from backend.agent.converse import converse
from backend.agent.gemini_pool import notice
from backend.agent.lookups import TOOLS, Lookups
from backend.agent.memory import memory
from backend.agent.providers import provider, settings
from backend.knowledge.index import knowledge
from backend.physics.engine_config import load_engine_config
from backend.server import api_v1
from backend.server.security import RateLimiter

logger = logging.getLogger("anumaan.copilot")
router = APIRouter()
_CFG = settings()
LIMITS = _CFG["limits"]
FIRST_LOOK = _CFG["documents"]
DAY_S = 86400.0
SAME_ADDRESS = 5                 # people behind one address (a classroom) before the address itself is limited
SHORT = 7                        # words: "why?", "and the oil?" need the conversation to be searched for

PER_MINUTE = RateLimiter(int(LIMITS["per_minute"]), 60.0)
PER_DAY = RateLimiter(int(LIMITS["per_day"]), DAY_S)
ADDRESS_PER_MINUTE = RateLimiter(SAME_ADDRESS * int(LIMITS["per_minute"]), 60.0)
MODEL_CALLS = RateLimiter(int(LIMITS["model_calls_per_day"]), DAY_S)
WRITING = threading.BoundedSemaphore(int(LIMITS["at_once"]))


class Stats:
    """Counts and times since the server started: /api/v1/copilot/status."""

    def __init__(self) -> None:
        self.count: Counter = Counter()
        self.first_words_s: Deque[float] = deque(maxlen=200)
        self._lock = threading.Lock()

    def add(self, done: Dict[str, Any], first_s: Optional[float], usage: Optional[Dict[str, int]]) -> None:
        with self._lock:
            self.count.update({"messages": 1, "model_calls": done["model_calls"], "answered_without_model": done["by"] == "data",
                               "sentences_held_back": done["held_back"], "provider_errors": done["error"] is not None,
                               "tokens_in": (usage or {}).get("in", 0), "tokens_out": (usage or {}).get("out", 0)})
            if first_s is not None:
                self.first_words_s.append(first_s)

    def summary(self) -> Dict[str, Any]:
        with self._lock:
            waits = sorted(self.first_words_s)
            return {**{k: int(v) for k, v in self.count.items()},
                    "first_words_s": {"half": round(waits[len(waits) // 2], 2), "slowest_tenth": round(waits[int(len(waits) * 0.9)], 2)} if waits else None}


STATS = Stats()


class ChatMessage(BaseModel):
    model_config = ConfigDict(extra="forbid")
    engine_id: str
    message: str = Field(min_length=1, max_length=500)
    conversation_id: str = Field(pattern=r"^[A-Za-z0-9_-]{1,64}$")
    spoken: bool = False                             # said by voice, and the answer will be read aloud


def warm_up() -> None:
    """Load the search model and the Gemini library at start, so that the first visitor does not wait. Asks the model nothing."""
    try:
        backup_answer("how is it", {})
        if provider() is not None and provider().name == "gemini":
            from google.genai import types  # noqa: F401
    except Exception:                                                 # the copilot reports it when it is used
        logger.exception("the copilot could not be prepared")


def _state(svc: Any, engine_id: str) -> Dict[str, Any]:
    msg = svc.build_message(engine_id) or svc.channel(engine_id).last_message
    if msg is None:
        raise HTTPException(503, {"code": "NOT_READY", "message": f"no live state for {engine_id} yet"})
    return json.loads(msg)


def _fault(fault_id: str) -> Optional[Dict[str, Any]]:
    return next((f.raw for f in api_v1.REGISTRY.all() if f.id == fault_id), None)


def _picture(svc: Any, engine_id: str) -> Dict[str, Any]:
    cfg = load_engine_config(engine_id).to_dict()
    others = {e: (json.loads(m).get("status") or {}).get("level") for e in svc.hub.engines
              if e != engine_id and (m := svc.channel(e).last_message)}
    return snapshot(_state(svc, engine_id), cfg, svc.hub.runtimes[engine_id], others, _fault)


def _first_look(message: str, live: Dict[str, Any], history: List[Any], engine_id: str) -> List[Dict[str, Any]]:
    """Passages for the message. A short follow-up ("why?") means little by itself, so it is also searched for together with what
    is diagnosed or, without a diagnosis, what was asked before; the better hits of both searches count, because the short one may be complete."""
    top, k = int(FIRST_LOOK["passages"]), knowledge()
    found = k.search(message, engine_id, top)
    if len(message.split()) > SHORT:
        return found
    diagnosed = [str(d.get("name")).replace("_", " ").lower() for d in live["diagnosis"][:1] if isinstance(d, dict)]
    more = k.search(". ".join([message] + (diagnosed or [q for q, _ in history[-1:]])), engine_id, top)
    best: Dict[Any, Dict[str, Any]] = {}
    for h in sorted(found + more, key=lambda h: -h["score"]):
        best.setdefault((h["document"], h["page"], h["section"], h["text"]), h)
    return list(best.values())[:top]


def _model() -> tuple:
    """(provider or None, notice or None): the model, as long as the site's daily share lasts."""
    p = provider()
    if p is not None and not MODEL_CALLS.allow("site"):
        return None, notice("quota")
    return p, None


def _answer(body: ChatMessage, svc: Any, live: Dict[str, Any], key: Any) -> Iterator[Dict[str, Any]]:
    start, first, waited = time.monotonic(), None, WRITING.acquire(timeout=float(LIMITS["wait_s"]))
    try:
        history, k = memory().history(key), knowledge()
        found = _first_look(body.message, live, history, body.engine_id)
        documents = [h for h in found if h["score"] >= FIRST_LOOK["min_score"]]
        model, told = _model() if waited else (None, notice("busy"))
        look = Lookups(body.engine_id, lambda q: k.search(q, body.engine_id), lambda e: _other(svc, e),
                       lambda: [f.raw for f in api_v1.REGISTRY.all()], getattr(svc.hub.runtimes[body.engine_id], "trends", None))
        for event in converse(body.message, live, model, history, documents, TOOLS, look, body.spoken,
                              lambda: backup_answer(body.message, live, found)):
            if event["type"] == "text" and first is None:
                first = time.monotonic() - start
            if event["type"] == "done":
                event["notice"] = event["notice"] or told
                for _ in range(event["model_calls"] - 1):          # the first call was counted before it was made
                    MODEL_CALLS.allow("site")
                memory().add(key, body.message, event["text"])
                STATS.add(event, first, getattr(model, "usage", None))
                logger.info("answer by %s: %d calls, first words after %s s, all %.1f s, %d held back, looked up %s%s", event["by"],
                            event["model_calls"], first and round(first, 1), time.monotonic() - start, event["held_back"], event["looked_up"],
                            f", {event['error']}" if event["error"] else "")
                event = {k: v for k, v in event.items() if k not in ("error", "held")}      # stay on the server
            yield event
    finally:
        if waited:
            WRITING.release()


def _other(svc: Any, engine_id: str) -> Dict[str, Any]:
    if engine_id not in svc.hub.engines:
        return {"error": f"no engine {engine_id!r}", "known": list(svc.hub.engines)}
    try:
        live = _picture(svc, engine_id)
    except HTTPException:
        return {"error": "this engine has no live data yet"}
    return {k: v for k, v in live.items() if k not in ("earlier", "other_engines")}


async def _events(answer: Iterator[Dict[str, Any]]) -> AsyncIterator[str]:
    try:
        async for event in iterate_in_threadpool(answer):
            yield f"data: {json.dumps(event, ensure_ascii=False)}\n\n"
    except Exception:
        logger.exception("the copilot failed")
        yield f"data: {json.dumps({'type': 'failed'})}\n\n"
    finally:
        answer.close()                                               # the page was closed or the operator interrupted: stop the model


@router.post("/api/v1/copilot/chat")
def v1_copilot_chat(body: ChatMessage, request: Request) -> StreamingResponse:
    """One message of a conversation, answered as text/event-stream."""
    svc = api_v1.services()
    svc.channel(body.engine_id)                                      # 404 for an unknown engine
    address = request.client.host if request.client else "unknown"
    visitor = api_v1.SESSION.get() or address
    if not (ADDRESS_PER_MINUTE.allow(address) and PER_MINUTE.allow(visitor)):
        raise HTTPException(429, {"code": "RATE_LIMITED", "message": "Too many messages in a short time. Wait a moment, then ask again."})
    if not PER_DAY.allow(visitor):
        raise HTTPException(429, {"code": "DAILY_LIMIT", "message": "You have reached today's number of messages. The copilot is back tomorrow."})
    answer = _answer(body, svc, _picture(svc, body.engine_id), (visitor, body.conversation_id))
    return StreamingResponse(_events(answer), media_type="text/event-stream", headers={"Cache-Control": "no-cache, no-transform", "X-Accel-Buffering": "no"})


@router.get("/api/v1/copilot/status")
def v1_copilot_status() -> Dict[str, Any]:
    """Which model writes the answers, what it can search, and counts since the start. No call to the model."""
    p, k = provider(), knowledge()
    pool = getattr(getattr(p, "client", None), "status", None)
    return {"model": None if p is None else {"provider": p.name, "name": p.model, "keys": pool() if callable(pool) else None},
            "documents": [{"name": d["name"], "edition": d["edition"], "full_text": d["text"]} for d in k.documents.values()],
            "passages": len(k.passages), "limits": {x: LIMITS[x] for x in ("per_minute", "per_day", "at_once")}, "since_start": STATS.summary()}
