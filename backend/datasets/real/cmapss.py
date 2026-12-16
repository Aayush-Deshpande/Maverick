"""NASA C-MAPSS loader: reads the official zip in place (no extraction). Columns per the dataset readme: unit, cycle,
3 operational settings, 21 sensors. Train trajectories run to failure, so RUL = last cycle - cycle; test trajectories
stop early and RUL_FDxxx.txt gives the true RUL at their last cycle."""
from __future__ import annotations

import io
import zipfile
from typing import Dict

import numpy as np

from backend.datasets.real import dataset_path

COLUMNS = ["unit", "cycle", "set1", "set2", "set3"] + [f"s{i}" for i in range(1, 22)]


def _read(z: zipfile.ZipFile, name: str) -> np.ndarray:
    return np.loadtxt(io.TextIOWrapper(z.open(name), encoding="ascii"))


def load(subset: str) -> Dict[str, np.ndarray]:
    """subset: FD001..FD004. Returns train/test arrays (rows x 26 COLUMNS), train_rul per train row, test_rul per
    test unit (true RUL at its last row)."""
    with zipfile.ZipFile(dataset_path("cmapss")) as z:
        train = _read(z, f"train_{subset}.txt")
        test = _read(z, f"test_{subset}.txt")
        test_rul = np.atleast_1d(_read(z, f"RUL_{subset}.txt"))
    last = {u: train[train[:, 0] == u, 1].max() for u in np.unique(train[:, 0])}
    train_rul = np.array([last[u] - c for u, c in train[:, :2]])
    return {"train": train, "train_rul": train_rul, "test": test, "test_rul": test_rul}
