"""The ONE RuntimeHub of this process (D52: one simulation owner). Created on first use; calibration runs in a
background thread, so importing this module or the API never blocks."""
from __future__ import annotations

import threading
from typing import Optional

from backend.runtime.hub import RuntimeHub

_hub: Optional[RuntimeHub] = None
_lock = threading.Lock()


def get_hub() -> RuntimeHub:
    global _hub
    with _lock:
        if _hub is None:
            _hub = RuntimeHub()

            def boot() -> None:
                _hub.calibrate_all()
                _hub.select(_hub.selected)
                _hub.start()

            threading.Thread(target=boot, daemon=True, name="hub-boot").start()
        return _hub
