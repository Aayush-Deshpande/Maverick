"""Calibrated engines made in advance (D108): a small server loads them instead of calibrating for minutes at every start.

Calibration is a fixed calculation: the same code, configs and seed give the same result. The server image therefore does it
once, while it is built (Dockerfile stage "calibration"), and the server reads it at start. A file belongs to exactly one
version: its name carries a hash of our code, the configs, the models and the library versions, so an old file is never used;
without a matching file the engine calibrates as before. Files are read only from $ANUMAAN_PREPARED_DIR (not set outside the
image), a folder the server's user cannot write to: a pickle runs code when it is loaded.

Make them: ANUMAAN_PREPARED_DIR=<folder> python -m backend.runtime.prepared
"""
from __future__ import annotations

import hashlib
import logging
import os
import pickle
import platform
from functools import lru_cache
from importlib.metadata import version
from pathlib import Path
from typing import Optional

from backend.runtime.paths import REPO_ROOT

PREPARED_DIR_ENV = "ANUMAAN_PREPARED_DIR"
_LIBRARIES = ("numpy", "scipy", "scikit-learn")
_log = logging.getLogger("anumaan.prepared")


def prepared_dir() -> Optional[Path]:
    raw = os.environ.get(PREPARED_DIR_ENV)
    return Path(raw) if raw else None


@lru_cache(maxsize=1)
def version_key() -> str:
    """One hash over everything a calibration depends on."""
    h = hashlib.sha256(f"{platform.python_version()} {platform.machine()}".encode())
    for lib in _LIBRARIES:
        h.update(f"{lib}={version(lib)}".encode())
    files = [p for folder, pattern in (("backend", "*.py"), ("configs", "*"), ("data/models", "*"))
             for p in (REPO_ROOT / folder).rglob(pattern) if p.is_file() and "__pycache__" not in p.parts]
    for p in sorted(files, key=lambda p: p.relative_to(REPO_ROOT).as_posix()):
        h.update(p.relative_to(REPO_ROOT).as_posix().encode())
        h.update(p.read_bytes())
    return h.hexdigest()[:16]


def _file(rt, folder: Path) -> Path:
    return folder / f"{rt.engine_id}-{rt.seed}-{rt._warmup_ticks}-{version_key()}.pkl"


def save(rt, folder: Path) -> Path:
    """Store a runtime that has just been calibrated and has not ticked yet."""
    folder.mkdir(parents=True, exist_ok=True)
    path = _file(rt, folder)
    path.write_bytes(pickle.dumps({"source": rt.source, "detector": rt.detector, "sensor_fdi": rt.sensor_fdi,
                                   "reservoir": rt.reservoir}, protocol=pickle.HIGHEST_PROTOCOL))
    return path


def load(rt, folder: Path) -> bool:
    """Put the stored calibration of exactly this engine, seed and version into a new runtime. False: there is none."""
    path = _file(rt, folder)
    if not path.is_file():
        _log.warning("no prepared calibration for %s in this version: calibrating now", rt.engine_id)
        return False
    data = pickle.loads(path.read_bytes())
    rt.source = data["source"]
    rt.install_calibration(data["detector"], data["sensor_fdi"])
    if data["reservoir"] is not None:
        rt.reservoir, rt.heavy_ready = data["reservoir"], True
    return True


def main() -> None:
    from backend.runtime.hub import RuntimeHub
    folder = prepared_dir()
    if folder is None:
        raise SystemExit(f"set {PREPARED_DIR_ENV} to the folder the files go to")
    hub = RuntimeHub()
    hub.calibrate_all(prepared=False)
    for rt in hub.runtimes.values():
        rt.ensure_heavy()
        print(save(rt, folder).name)


if __name__ == "__main__":
    main()
