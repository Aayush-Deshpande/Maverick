"""NASA ACES (aces1am, 2002) loader: the Altus II UAV's engine and flight channels, real flight, 1 Hz. Channel names,
units and the label matching live in configs/datasets.json (aces.channels, ASSUMED). Temperatures are converted to
deg C and pressures to bar so they compare directly with configs/engines/*.json."""
from __future__ import annotations

import json
from typing import Dict, Iterator, List

import numpy as np
import scipy.io as sio

from backend.datasets.real import CONFIG, dataset_path

PSI_TO_BAR = 0.0689476        # 1 psi in bar


def _to_si(x: np.ndarray, unit: str) -> np.ndarray:
    if unit == "F":
        return (x - 32.0) * 5.0 / 9.0
    if unit == "psi":
        return x * PSI_TO_BAR
    return x


def channel_map() -> Dict[str, List[str]]:
    return json.loads(CONFIG.read_text(encoding="utf-8"))["datasets"]["aces"]["channels"]["value"]


def hours() -> Iterator[Dict[str, np.ndarray]]:
    """One dict per engine file (one hour): channel -> 3601 samples in SI-like units, plus 'file'."""
    cmap = channel_map()
    for f in sorted(dataset_path("aces").glob("M*.mat")):
        m = sio.loadmat(f, chars_as_strings=False)
        names = ["".join(m["m_name"][:, j]) for j in range(m["m_name"].shape[1])]
        out = {"file": f.name}
        for ch, (label, unit) in cmap.items():
            idx = next((j for j, n in enumerate(names) if n.startswith(label)), None)
            out[ch] = None if idx is None else _to_si(m["data"][idx].astype(float), unit)
        yield out
