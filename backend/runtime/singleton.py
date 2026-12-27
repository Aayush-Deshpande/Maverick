"""The ONE RuntimeHub of this process (D52: one simulation owner). Created on first use; calibration runs in a
background thread, so importing this module or the API never blocks."""
from __future__ import annotations

import threading
from typing import Optional

from backend.diagnose.lesson_book import LessonBook
from backend.runtime.hub import RuntimeHub
from backend.runtime.paths import var_path

_hub: Optional[RuntimeHub] = None
_lock = threading.Lock()


def get_hub() -> RuntimeHub:
    global _hub
    with _lock:
        if _hub is None:
            _hub = RuntimeHub()

            def boot() -> None:
                from backend.runtime.sessions import isolation
                _hub.calibrate_all()
                _hub.select(_hub.selected)
                if isolation() == "shared":
                    for rt in _hub.runtimes.values():    # D118: only an installation of its own operators remembers
                        rt.keep_lessons(LessonBook(var_path("learned") / f"{rt.engine_id}.json"))
                    _hub.start()
                # session mode: these runtimes are only the calibrated templates every private simulation is cloned from

            threading.Thread(target=boot, daemon=True, name="hub-boot").start()
        return _hub
