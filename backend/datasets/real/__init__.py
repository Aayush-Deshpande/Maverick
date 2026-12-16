"""Loaders for the REAL public datasets (Phase 7B). Unlike the synthetic generators beside this package (D35), these
read the downloaded files listed in configs/datasets.json; when a file is missing they raise DatasetUnavailable."""
from __future__ import annotations

import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CONFIG = ROOT / "configs" / "datasets.json"


class DatasetUnavailable(FileNotFoundError):
    """The dataset is not on this machine (see <root>/SOURCES.txt for how to get it)."""


def dataset_path(name: str) -> Path:
    cfg = json.loads(CONFIG.read_text(encoding="utf-8"))
    root = Path(os.environ.get("ANUMAAN_DATASETS_DIR") or cfg["default_root"])
    p = root / cfg["datasets"][name]["path"]
    if not p.exists():
        raise DatasetUnavailable(f"{name}: {p} not found (ANUMAAN_DATASETS_DIR={root})")
    return p


def evidence_class(name: str) -> str:
    return json.loads(CONFIG.read_text(encoding="utf-8"))["datasets"][name]["evidence_class"]
