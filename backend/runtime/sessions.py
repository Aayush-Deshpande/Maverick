"""Private simulations per visitor (Phase 4; Prasad 15 Dec: "on deployed site it would be different for each person";
devices joined through the operator's own server or tunnel share one).

ANUMAAN_ISOLATION (else configs/runtime.json sessions.default_isolation):
  shared   one simulation for every client (local laptop, LAN, tunnel): the base RuntimeHub, as before.
  session  each browser session gets its own simulation. A session id (header X-ANUMAAN-Session, or ?session= on the
           WebSocket) selects it; the phone pairing QR carries the id, so a visitor's own phone joins their session.

A session never recalibrates: its engine runtimes are deep copies of the base hub's calibrated runtimes, made the
first time the session touches that engine. Immutable heavy objects (engine config, RUL model bundle, glide polar)
are shared between copies, everything that changes while running is copied. One ticker thread drives every session;
the base hub does not tick in session mode (it only holds the calibrated templates). Sessions idle longer than
idle_evict_s are dropped, and a simulation nobody has watched for pause_after_s stands still until its visitor is back
(a closed tab must not cost CPU). Above max_sessions, visitors who left more than slot_free_after_s ago make room; if nobody
did, a new visitor is refused with a clear message or, with ANUMAAN_OVERFLOW=common, joins one simulation shared by all
late visitors: nobody slows the others down (the limit is set from measured CPU and memory: docs/verification/sessions_*).
"""
from __future__ import annotations

import copy
import os
import re
import shutil
import threading
import time
from collections.abc import Mapping
from typing import Any, Callable, Dict, Iterator, Optional, Set

from backend.runtime.engine_runtime import EngineRuntime, Tick
from backend.runtime.hub import CATCH_UP_TICKS, RuntimeHub, load_runtime_settings
from backend.runtime.paths import var_path

SESSION_HEADER = "X-ANUMAAN-Session"
MAX_LATE_VISITORS = 500                                  # ids remembered for the common simulation; the oldest goes first
SESSION_ID = re.compile(r"^[A-Za-z0-9_-]{8,64}$")        # client-generated (crypto.randomUUID); never a path piece
_SETTINGS = load_runtime_settings()["sessions"]


def isolation() -> str:
    mode = os.environ.get("ANUMAAN_ISOLATION", _SETTINGS["default_isolation"])
    if mode not in ("shared", "session"):
        raise ValueError(f"ANUMAAN_ISOLATION must be 'shared' or 'session', got {mode!r}")
    return mode


class AtCapacity(Exception):
    """Every session slot is in use."""


def clone_runtime(base: EngineRuntime, work_orders: Any) -> EngineRuntime:
    """A running copy of a calibrated runtime. Locks are new, the work-order store is the session's own, and the
    immutable heavy objects are shared instead of copied."""
    memo: Dict[int, Any] = {id(base._lock): threading.RLock(), id(base._heavy_lock): threading.Lock()}
    if getattr(base, "work_orders", None) is not None:
        memo[id(base.work_orders)] = work_orders
    for shared in (base.cfg, getattr(base, "glide_polar", None), getattr(getattr(base, "rul", None), "bundle", None),
                   getattr(getattr(base, "fly_memory", None), "wiring", None)):
        if shared is not None:
            memo[id(shared)] = shared
    rt = copy.deepcopy(base, memo)
    rt.lesson_book = None                                # a visitor's sign-offs are not kept (D118)
    rt.recorder = None                                   # a session starts without a recording
    rt.work_orders = work_orders
    return rt


class LazyRuntimes(Mapping):
    """engine_id -> runtime of one session. Indexing clones on first use; iterating or peeking (engine lists,
    readiness) reads the base runtime without cloning it."""

    def __init__(self, base: RuntimeHub, on_clone: Callable[[EngineRuntime], EngineRuntime]) -> None:
        self._base, self._on_clone = base, on_clone
        self.cloned: Dict[str, EngineRuntime] = {}
        self._lock = threading.Lock()

    def __getitem__(self, engine_id: str) -> EngineRuntime:
        with self._lock:
            if engine_id not in self.cloned:
                self.cloned[engine_id] = self._on_clone(self._base.runtimes[engine_id])   # KeyError: unknown engine
            return self.cloned[engine_id]

    def peek(self, engine_id: str) -> EngineRuntime:
        return self.cloned.get(engine_id) or self._base.runtimes[engine_id]

    def __contains__(self, engine_id: object) -> bool:
        return engine_id in self._base.runtimes

    def __iter__(self) -> Iterator[str]:
        return iter(self._base.runtimes)

    def __len__(self) -> int:
        return len(self._base.runtimes)

    def items(self):                                     # type: ignore[override]
        return [(e, self.peek(e)) for e in self]

    def values(self):                                    # type: ignore[override]
        return [self.peek(e) for e in self]


class SessionHub:
    """The RuntimeHub interface for one session (what Services and the API use)."""
    lazy = True

    def __init__(self, base: RuntimeHub, work_orders: Any) -> None:
        self.base = base
        self.engines = list(base.engines)
        self.runtimes = LazyRuntimes(base, lambda rt: clone_runtime(rt, work_orders))
        self.selected: str = base.default_engine           # every new visitor opens on the default engine
        self.active: Set[str] = set()
        self.latest: Dict[str, Tick] = {}
        self.tick_count = 0
        self.tick_rate_hz = base.tick_rate_hz
        self.idle_tick_divisor = base.idle_tick_divisor
        self.last_seen = time.monotonic()

    def select(self, engine_id: str, warm_heavy: bool = True) -> None:
        if engine_id not in self.runtimes:
            raise KeyError(engine_id)
        self.selected = engine_id
        if warm_heavy:
            threading.Thread(target=self._warm, args=(engine_id,), daemon=True).start()

    def _warm(self, engine_id: str) -> None:
        """The tier-1 readout is trained once, on the template; every visitor's copy takes it from there."""
        rt, template = self.runtimes[engine_id], self.base.runtimes[engine_id]
        if rt.heavy_ready:
            return
        template.ensure_heavy()
        if template.heavy_ready:
            with rt._lock:
                rt.reservoir, rt.heavy_ready = copy.deepcopy(template.reservoir), True

    def set_active(self, engines) -> None:
        self.active = {e for e in engines if e in self.runtimes}

    def set_data_source_all(self, source: str) -> None:
        for r in self.runtimes.cloned.values():
            r.set_data_source(source)

    def tick_all(self, force_all: bool = True) -> Dict[str, Tick]:
        """Tick this session's engines. The focus engine ticks every call; the session's other engines tick every
        idle_tick_divisor-th call even when subscribed (fleet cards), so a visitor costs about one engine of CPU."""
        out: Dict[str, Tick] = {}
        watched = self.active | {self.selected}
        for k, e in enumerate(self.engines):
            if e not in watched:
                continue
            idle_turn = (self.tick_count + k) % self.idle_tick_divisor == 0      # one after the other, as in RuntimeHub
            r = self.runtimes[e]                         # clone on first watch
            if not r.ready:
                continue
            if force_all or e == self.selected or idle_turn:
                out[e] = r.tick(heavy=e == self.selected)
            elif e in self.latest:
                out[e] = self.latest[e]
        self.latest = out
        self.tick_count += 1
        return out

    def state(self) -> Dict[str, Any]:
        return {"selected": self.selected, "tick": self.tick_count,
                "engines": [self.runtimes.peek(e).profile() for e in self.engines]}


class SessionRegistry:
    """Session id -> (SessionHub, Services). One ticker thread drives every live session."""

    def __init__(self, base: RuntimeHub, make_services: Callable[[SessionHub, str], Any],
                 max_sessions: Optional[int] = None, idle_evict_s: Optional[float] = None) -> None:
        self.base = base
        self._make_services = make_services
        self.max_sessions = int(max_sessions if max_sessions is not None
                                else os.environ.get("ANUMAAN_MAX_SESSIONS", _SETTINGS["max_sessions"]))
        self.idle_evict_s = float(idle_evict_s if idle_evict_s is not None else _SETTINGS["idle_evict_s"])
        self.overflow_mode = os.environ.get("ANUMAAN_OVERFLOW", _SETTINGS["overflow"])
        if self.overflow_mode not in ("refuse", "common"):
            raise ValueError(f"ANUMAAN_OVERFLOW must be 'refuse' or 'common', got {self.overflow_mode!r}")
        self.slot_free_after_s = float(_SETTINGS["slot_free_after_s"])
        self.overflow: Dict[str, float] = {}             # visitors in the common simulation -> last seen
        self._common: Any = None
        self.pause_after_s = float(_SETTINGS["pause_after_s"])
        self.sessions: Dict[str, Any] = {}               # id -> Services (its .hub is the SessionHub)
        self._lock = threading.Lock()
        self._thread: Optional[threading.Thread] = None
        self._stop = threading.Event()

    def get(self, session_id: str) -> Any:
        if not SESSION_ID.match(session_id or ""):
            raise ValueError("bad session id")
        with self._lock:
            svc = self.sessions.get(session_id)
            if svc is None:
                self._evict_idle()
                if session_id in self.overflow:          # stays there: a free slot must not swap the engine under them
                    return self._join_common(session_id)
                if len(self.sessions) >= self.max_sessions:
                    self._evict_idle(self.slot_free_after_s)
                if len(self.sessions) >= self.max_sessions:
                    if self.overflow_mode == "common":
                        return self._join_common(session_id)
                    raise AtCapacity(f"all {self.max_sessions} private simulations are in use; try again shortly")
                svc = self.sessions[session_id] = self._new(session_id)
            self._seen(svc)
            return svc

    def _seen(self, svc: Any) -> None:
        now = time.monotonic()
        if now - svc.hub.last_seen > self.pause_after_s:
            svc.resumed()                                # it stood still: the pause is not slowness
        svc.hub.last_seen = now

    def _new(self, folder_name: str) -> Any:
        from backend.maintenance.work_orders import WorkOrderStore
        folder = var_path("sessions") / folder_name
        folder.mkdir(parents=True, exist_ok=True)
        store = WorkOrderStore(folder / "maintenance.sqlite")
        return self._make_services(SessionHub(self.base, store), store)

    def _join_common(self, session_id: str) -> Any:
        if self._common is None:
            self._common = self._new("common")           # shorter than any session id, so no visitor can own the folder
        self._seen(self._common)
        self.overflow.pop(session_id, None)              # to the end: the first one is the longest away
        self.overflow[session_id] = time.monotonic()
        if len(self.overflow) > MAX_LATE_VISITORS:
            del self.overflow[next(iter(self.overflow))]
        return self._common

    @staticmethod
    def _close(svc: Any, folder_name: str) -> None:
        svc.work_orders.close()
        shutil.rmtree(var_path("sessions") / folder_name, ignore_errors=True)

    def _evict_idle(self, after_s: Optional[float] = None) -> None:
        now, limit = time.monotonic(), self.idle_evict_s if after_s is None else min(after_s, self.idle_evict_s)
        for sid in [s for s, svc in self.sessions.items() if now - svc.hub.last_seen > limit]:
            self.drop(sid, locked=True)
        for sid in [s for s, seen in self.overflow.items() if now - seen > self.idle_evict_s]:
            del self.overflow[sid]
        if self._common is not None and not self.overflow:
            self._close(self._common, "common")
            self._common = None

    def drop(self, session_id: str, locked: bool = False) -> None:
        def _drop() -> None:
            svc = self.sessions.pop(session_id, None)
            if svc is not None:
                self._close(svc, session_id)
        if locked:
            _drop()
        else:
            with self._lock:
                _drop()

    def tick_all(self) -> None:
        with self._lock:
            now = time.monotonic()                       # an open socket or a request keeps last_seen fresh
            everyone = list(self.sessions.values()) + ([self._common] if self._common is not None else [])
            live = [s for s in everyone if now - s.hub.last_seen <= self.pause_after_s]
        for svc in live:
            svc.hub.tick_all(force_all=False)

    def start(self) -> None:
        if self._thread and self._thread.is_alive():
            return
        period = 1.0 / self.base.tick_rate_hz

        def loop() -> None:
            due = time.perf_counter()
            while not self._stop.is_set():
                self.tick_all()
                with self._lock:
                    self._evict_idle()
                due = max(due + period, time.perf_counter() - CATCH_UP_TICKS * period)      # as in RuntimeHub.start
                time.sleep(max(0.0, due - time.perf_counter()))

        self._thread = threading.Thread(target=loop, daemon=True, name="session-ticker")
        self._thread.start()

    def stop(self) -> None:
        self._stop.set()
