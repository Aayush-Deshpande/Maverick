"""Never a bill (D117): the server counts the data it sends and stops serving long before the free monthly allowance ends.

Oracle gives 10 TB of outbound data a month and charges for more
(https://docs.oracle.com/en-us/iaas/Content/FreeTier/freetier_topic-Always_Free_Resources.htm, read 27 Dec 2026).
ANUMAAN_MONTHLY_DATA_LIMIT_GB (deploy/oracle/compose.yml) switches the guard on. It reads the operating system's own
counter of bytes sent by this container, so every answer is counted, whatever produced it. The month's total is kept in
var/, so a restart does not forget it. At the limit every request gets a short 503, open sockets are closed, and the web
app moves to the fallback server by itself (D114). A total that cannot be read counts as used up: better offline than billed.
"""
from __future__ import annotations

import json
import logging
import os
import threading
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Dict, Optional

from backend.runtime.paths import var_path

logger = logging.getLogger("anumaan.data")
LIMIT_ENV = "ANUMAAN_MONTHLY_DATA_LIMIT_GB"
COUNTERS = Path("/proc/net/dev")                  # Linux: one line per network interface, the 9th number is bytes sent
SENT_FIELD = 8
CHECK_S = 10.0
GB = 1e9
LOCAL = ("127.0.0.1", "::1")                      # the container's own health check: never leaves the machine


def bytes_sent() -> int:
    """Bytes sent on every interface except loopback since the container started."""
    total = 0
    for line in COUNTERS.read_text(encoding="ascii").splitlines()[2:]:
        name, numbers = line.split(":", 1)
        if name.strip() != "lo":
            total += int(numbers.split()[SENT_FIELD])
    return total


def this_month() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m")


class DataGuard:
    def __init__(self, limit_gb: float, file: Path, counter: Callable[[], int] = bytes_sent, month: Callable[[], str] = this_month) -> None:
        if not limit_gb > 0:
            raise ValueError(f"{LIMIT_ENV} must be a number above 0, got {limit_gb!r}")
        self.limit = limit_gb * GB
        self.file, self._counter, self._month = file, counter, month
        self._last = 0                            # a new container counts from zero, so everything on it is new
        self.month, self.sent = month(), 0.0
        self._thread: Optional[threading.Thread] = None
        if file.exists():
            try:
                kept = json.loads(file.read_text(encoding="utf-8"))
                if kept["month"] == self.month:
                    self.sent = float(kept["bytes"])
            except (ValueError, KeyError, TypeError, OSError) as exc:
                logger.error("cannot read %s (%s): serving stays off until next month or until the file is corrected", file, exc)
                self.sent = self.limit
        self.check()

    @property
    def used_up(self) -> bool:
        return self.sent >= self.limit

    def check(self) -> None:
        now, month = self._counter(), self._month()
        if month != self.month:
            self.month, self.sent = month, 0.0
        self.sent += now - self._last if now >= self._last else now
        self._last = now
        tmp = self.file.with_suffix(".tmp")
        tmp.write_text(json.dumps({"month": self.month, "bytes": self.sent}), encoding="utf-8")
        os.replace(tmp, self.file)

    def start(self) -> None:
        def loop() -> None:
            warned = False
            while True:
                time.sleep(CHECK_S)
                try:
                    self.check()
                except Exception:                 # never let the count die silently: no count means no serving
                    logger.exception("the data count failed: serving stops")
                    self.sent = max(self.sent, self.limit)
                if self.used_up and not warned:
                    logger.error("monthly data limit reached (%.0f GB): no more visitors until next month", self.limit / GB)
                warned = self.used_up

        if self._thread is None:
            self._thread = threading.Thread(target=loop, daemon=True, name="data-guard")
            self._thread.start()

    def summary(self) -> Dict[str, Any]:
        return {"month": self.month, "sent_gb": round(self.sent / GB, 2), "limit_gb": self.limit / GB}


GUARD: Optional[DataGuard] = None                 # None: no limit configured (laptop, LAN, tests)


def start_guard() -> None:
    global GUARD
    raw = os.environ.get(LIMIT_ENV, "").strip()
    if raw and GUARD is None:
        GUARD = DataGuard(float(raw), var_path("server") / "data_sent.json")
        GUARD.start()


def used_up() -> bool:
    return GUARD is not None and GUARD.used_up


class DataGuardMiddleware:
    def __init__(self, app: Any) -> None:
        self.app = app

    async def __call__(self, scope: Dict[str, Any], receive: Any, send: Any) -> None:
        if scope["type"] not in ("http", "websocket") or not used_up() or (scope.get("client") or ("",))[0] in LOCAL:
            await self.app(scope, receive, send)
        elif scope["type"] == "websocket":
            await receive()                       # "connect": closing before accepting refuses the connection
            await send({"type": "websocket.close", "code": 1013})
        else:
            await send({"type": "http.response.start", "status": 503, "headers": [(b"content-type", b"application/json")]})
            await send({"type": "http.response.body", "body": b'{"detail":{"code":"DATA_LIMIT","message":"monthly data limit reached"}}'})
