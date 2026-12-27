"""Gemini with several keys: use the next key when one cannot answer, and say plainly when none can.

GEMINI_API_KEY holds one key, or several separated by commas. The pool stays on one key until it fails:
  429 daily quota       that key rests until midnight Pacific time, when Google resets daily quotas
  429 per-minute limit  that key rests for the time Google asks for, else COOLDOWN_S
  401 / 403 / bad key   that key rests for REJECTED_S (a replaced or unblocked key comes back without a restart)
  5xx, timeout          the next key is tried at once; this one rests for BLIP_S
  other errors          our request is wrong: another key would fail too, so none is tried
A resting key is never called. With every key resting the pool raises GeminiUnavailable without touching the network, and
the copilot answers from its deterministic rules. Keys are never logged or returned: only their position is.
Error codes and reset time: https://aistudio.google.com/docs/rate-limits and .../docs/api-errors (27 Dec 2026).
"""
from __future__ import annotations

import datetime as dt
import logging
import re
import threading
import time
from typing import Any, Callable, Dict, Iterator, List, Optional
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

logger = logging.getLogger("anumaan.gemini")

CALL_TIMEOUT_S = 15.0        # one request to Google
DEADLINE_S = 25.0            # all attempts for one request together
COOLDOWN_S = 60.0            # per-minute limits, when Google gives no waiting time
BLIP_S = 10.0
API_VERSION = "v1beta"        # google-genai 3.x asks v1 by default, which does not offer the "-latest" model names
REJECTED_S = 3600.0
NO_TIMEZONE_S = 3600.0       # daily quota on a machine without time zone data: look again every hour

_TEXT = {
    "quota": "The AI writer has reached its free limit for now. This answer comes directly from the live engine data.",
    "rejected": "The AI writer is not set up correctly on the server. This answer comes directly from the live engine data.",
    "busy": "Many people are asking right now. This answer comes directly from the live engine data.",
    "unavailable": "The AI writer cannot be reached right now. This answer comes directly from the live engine data.",
}


def notice(code: str, retry_at: Optional[float] = None) -> Dict[str, Any]:
    """What the screen tells the operator; retry_at is Unix time, None when unknown."""
    return {"code": code, "text": _TEXT[code], "retry_at": retry_at}


class GeminiUnavailable(RuntimeError):
    def __init__(self, code: str, retry_at: Optional[float] = None) -> None:
        super().__init__(f"Gemini unavailable ({code})")
        self.notice = notice(code, retry_at)


def parse_keys(raw: str) -> List[str]:
    keys = [k.strip(" \"'") for k in re.split(r"[,;\s]+", raw)]
    return list(dict.fromkeys(k for k in keys if k))


def _values(node: Any, name: str) -> Iterator[str]:
    if isinstance(node, dict):
        for k, v in node.items():
            if k == name and isinstance(v, str):
                yield v
            else:
                yield from _values(v, name)
    elif isinstance(node, list):
        for v in node:
            yield from _values(v, name)


def next_quota_reset(now: float) -> float:
    try:
        pacific = ZoneInfo("America/Los_Angeles")
    except ZoneInfoNotFoundError:
        return now + NO_TIMEZONE_S
    day = dt.datetime.fromtimestamp(now, pacific).date() + dt.timedelta(days=1)
    return dt.datetime.combine(day, dt.time(), pacific).timestamp()


def classify(exc: Exception, now: float) -> Optional[tuple]:
    """(reason, rest until) for a failure another key may not have; None when the request itself is wrong."""
    code = getattr(exc, "code", None)
    if not isinstance(code, int):                                      # no HTTP answer: timeout, connection
        return "unavailable", now + BLIP_S
    details = getattr(exc, "details", None)
    if code == 429:
        if any("perday" in q.lower() for q in _values(details, "quotaId")):
            return "quota", next_quota_reset(now)
        waits = [float(m.group(1)) for v in _values(details, "retryDelay") if (m := re.fullmatch(r"([\d.]+)s", v))]
        return "quota", now + (max(waits) if waits else COOLDOWN_S)
    if code in (401, 402, 403) or "API_KEY_INVALID" in _values(details, "reason"):
        return "rejected", now + REJECTED_S
    if code == 408 or code >= 500:
        return "unavailable", now + BLIP_S
    return None


def _google_client(key: str) -> Any:
    from google import genai
    from google.genai import types
    # one attempt: the pool decides what happens next, the library's own retries would hold the operator up
    return genai.Client(api_key=key, http_options=types.HttpOptions(
        api_version=API_VERSION, timeout=int(CALL_TIMEOUT_S * 1000), retry_options=types.HttpRetryOptions(attempts=1)))


class GeminiPool:
    """Stands in for genai.Client: `pool.models.generate_content(...)` and `generate_content_stream(...)`."""

    def __init__(self, keys: List[str], client: Callable[[str], Any] = _google_client,
                 clock: Callable[[], float] = time.time) -> None:
        if not keys:
            raise ValueError("no Gemini key")
        self._clients = [client(k) for k in keys]
        self._rest_until = [0.0] * len(keys)
        self._reason = [""] * len(keys)
        self._current = 0
        self._clock = clock
        self._lock = threading.Lock()

    @property
    def models(self) -> "GeminiPool":
        return self

    def status(self) -> Dict[str, int]:
        now = self._clock()
        with self._lock:
            return {"total": len(self._clients), "ready": sum(t <= now for t in self._rest_until)}

    def _pick(self, tried: set) -> Optional[int]:
        now, n = self._clock(), len(self._clients)
        with self._lock:
            for i in ((self._current + k) % n for k in range(n)):
                if i not in tried and self._rest_until[i] <= now:
                    self._current = i
                    return i
        return None

    def _unavailable(self) -> GeminiUnavailable:
        with self._lock:
            first = min(range(len(self._clients)), key=lambda i: self._rest_until[i])
            reasons = set(self._reason)
            code = "quota" if "quota" in reasons else "unavailable" if "unavailable" in reasons else "rejected"
            return GeminiUnavailable(code, self._rest_until[first] if code == "quota" else None)

    def _run(self, call: Callable[[Any], Any]) -> Any:
        start, tried = self._clock(), set()
        while self._clock() - start < DEADLINE_S:
            i = self._pick(tried)
            if i is None:
                break
            tried.add(i)
            try:
                return call(self._clients[i].models)
            except Exception as exc:
                verdict = classify(exc, self._clock())
                label = f"{type(exc).__name__} {getattr(exc, 'code', '')} {getattr(exc, 'status', '')}".strip()
                if verdict is None:
                    logger.error("[Gemini] request refused: %s", label)
                    raise GeminiUnavailable("unavailable") from exc
                reason, until = verdict
                with self._lock:
                    self._reason[i], self._rest_until[i] = reason, until
                logger.warning("[Gemini] key %d of %d rests %.0f s: %s (%s)",
                               i + 1, len(self._clients), until - self._clock(), reason, label)
        raise self._unavailable()

    def generate_content(self, **kwargs: Any) -> Any:
        return self._run(lambda models: models.generate_content(**kwargs))

    def generate_content_stream(self, **kwargs: Any) -> Iterator[Any]:
        def first(models: Any) -> tuple:                                # another key only before any text was shown
            stream = iter(models.generate_content_stream(**kwargs))
            return next(stream, None), stream
        head, rest = self._run(first)
        if head is not None:
            yield head
        yield from rest
