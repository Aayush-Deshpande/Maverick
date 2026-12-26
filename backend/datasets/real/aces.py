"""NASA ACES (aces1am, 2002) loader: the Altus II UAV's engine and flight channels, real flight, 1 Hz. Channel names,
units and the label matching live in configs/datasets.json (aces.channels, ASSUMED). Temperatures are converted to
deg C and pressures to bar so they compare directly with configs/engines/*.json."""
from __future__ import annotations

import json
import re
from typing import Dict, Iterator, List, Tuple

import numpy as np
import scipy.io as sio

from backend.core.frame import Frame
from backend.datasets.real import CONFIG, dataset_path

PSI_TO_BAR = 0.0689476        # 1 psi in bar
INHG_TO_KPA = 3.38639         # 1 inch of mercury in kPa
LB_TO_KG = 0.45359237
S_PER_H = 3600.0
NO_COMBUSTION_C = 400.0       # every exhaust port colder than this with the engine turning: nothing burns (idle reads above 480)
EVENT_JOIN_S, EVENT_BEFORE_S, EVENT_AFTER_S = 120.0, 120.0, 600.0       # one event; lead-in; time for the engine to warm up again
STANDARD_NAME = re.compile(r"^M(\d{3})(\d{3})$")             # M<day><hour>: one hour of the engine recorder


def _to_si(x: np.ndarray, unit: str) -> np.ndarray:
    if unit == "F":
        return (x - 32.0) * 5.0 / 9.0
    if unit == "psi":
        return x * PSI_TO_BAR
    if unit == "inHg":
        return x * INHG_TO_KPA
    if unit == "lb/h":
        return x * LB_TO_KG
    return x


def channel_map() -> Dict[str, List[str]]:
    return json.loads(CONFIG.read_text(encoding="utf-8"))["datasets"]["aces"]["channels"]["value"]


def hours() -> Iterator[Dict[str, np.ndarray]]:
    """One dict per recorded hour: channel -> 3601 samples in SI-like units, plus 'file'. An hour is used once: the archive
    also holds second issues of five hours (names ending in "a"; of the four compared, three are byte-identical and one has 86 % equal
    values), which counted 3.1 airborne hours twice until 26 Dec 2026."""
    cmap = channel_map()
    for f in sorted(dataset_path("aces").glob("M*.mat")):
        if not STANDARD_NAME.match(f.stem):
            continue
        m = sio.loadmat(f, chars_as_strings=False)
        names = ["".join(m["m_name"][:, j]) for j in range(m["m_name"].shape[1])]
        out = {"file": f.name}
        for ch, (label, unit) in cmap.items():
            idx = next((j for j, n in enumerate(names) if n.startswith(label)), None)
            out[ch] = None if idx is None else _to_si(m["data"][idx].astype(float), unit)
        yield out


def flight_frames(idle_rpm: float, airborne_ft: float = 100.0) -> Dict[str, List[Frame]]:
    """Airborne, engine-running seconds as the app's own frames, per day and in time order (a gap in the record stays a gap
    in time). The aircraft has one head-temperature reading, given to every cylinder; there is no bus-voltage or fuel-pressure
    value here because this installation (28 V, injected) is not the one in configs/engines/rotax_914.json."""
    days: Dict[str, List[Frame]] = {}
    need = ("throttle", "rpm", "map_kpa", "oat", "fuel_flow", "oil_p", "tas", "alt_msl_ft", "oil_t", "coolant_t", "cht",
            "egt_1", "egt_2", "egt_3", "egt_4")
    for h in hours():
        if any(h[c] is None for c in (*need, "alt_agl_ft")):
            continue
        day, hour = STANDARD_NAME.match(h["file"].split(".")[0]).groups()
        ok = (h["rpm"] >= idle_rpm) & (h["alt_agl_ft"] > airborne_ft) & np.all([np.isfinite(h[c]) for c in need], 0)
        for i in np.flatnonzero(ok):
            v = {c: float(h[c][i]) for c in need}
            days.setdefault(day, []).append(Frame(
                t=int(hour) * S_PER_H + float(i), source="REPLAY", engine_config_id="", tail_id="ALTUS-II", engine_state="RUNNING",
                cht=[v["cht"]] * 4, egt=[v[f"egt_{k}"] for k in (1, 2, 3, 4)], alt=v["alt_msl_ft"],
                **{c: v[c] for c in ("throttle", "rpm", "map_kpa", "oat", "fuel_flow", "oil_p", "tas", "oil_t", "coolant_t")}))
    return days


def combustion_losses(frames: List[Frame]) -> List[Tuple[float, float]]:
    """(first, last) second of every stretch in which the turning engine shows no combustion. ACES was used as "healthy
    flights only" until 26 Dec 2026; days 085, 088, 090 and 091 each have one such stretch of 3 to 13 minutes at the start
    of the descent from above 44,000 ft, with exhaust down to 78 to 168 C. Why is not documented (NASA describes the engine as
    one of a kind with relatively low reliability, NTRS 20030069011), so they are neither called healthy nor given a fault name."""
    out: List[List[float]] = []
    for f in frames:
        if max(f.egt) < NO_COMBUSTION_C:
            if out and f.t - out[-1][1] <= EVENT_JOIN_S:
                out[-1][1] = f.t
            else:
                out.append([f.t, f.t])
    return [(a, b) for a, b in out]


def is_healthy(t: float, losses: List[Tuple[float, float]]) -> bool:
    """Outside every loss of combustion, its lead-in and the warm-up after it."""
    return all(t < a - EVENT_BEFORE_S or t > b + EVENT_AFTER_S for a, b in losses)
