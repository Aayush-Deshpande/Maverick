"""NASA ACES flights as the app's own frames. Decisions in PLAN.md."""
import os
import sys
from pathlib import Path

BETA = os.environ.get("ANUMAAN_BETA", "D:/Programming/PS054-beta")
sys.path.insert(0, BETA)
import numpy as np                                                                       # noqa: E402
import scipy.io as sio                                                                   # noqa: E402
from backend.core.frame import Frame                                                     # noqa: E402

ROOT = Path(os.environ.get("ANUMAAN_DATASETS_DIR", "D:/AI/datasets")) / "aces/extracted"
ENGINE = "rotax_914"
LABELS = {"throttle": "Throttle Cmd", "rpm": "Engine Speed", "map_kpa": "MAP", "oat": "Atmos Temp", "fuel_flow": "F Flow Rate", "oil_p": "Oil   Press",
          "tas": "True Airspd", "alt": "Altitude MSL", "agl": "Altitude AGL", "cht": "CHT", "oil_t": "Oil Temp", "coolant_t": "Water Temp",
          "egt_1": "EGT 1", "egt_2": "EGT 2", "egt_3": "EGT 3", "egt_4": "EGT 4"}
F2C, INHG_KPA, PSI_BAR, LB_KG = lambda x: (x - 32) * 5 / 9, 3.38639, 0.0689476, 0.45359237
UNIT = {**dict.fromkeys(("cht", "oil_t", "coolant_t", "egt_1", "egt_2", "egt_3", "egt_4"), F2C), "map_kpa": lambda x: x * INHG_KPA,
        "oil_p": lambda x: x * PSI_BAR, "fuel_flow": lambda x: x * LB_KG}
CALIBRATION_DAYS = tuple(f"M0{d}" for d in range(80, 89))


TOP_FT = 36000                                                                           # the app's atmosphere model ends at 36,089 ft


def hours(idle_rpm=1400, days=None, top=TOP_FT):
    """(day, first second, table of the hour, usable rows); the repeated files end in 'a'."""
    for f in sorted(ROOT.glob("M*.mat")):
        if f.stem.endswith("a") or (days is not None and f.stem[:4] not in days):
            continue
        m = sio.loadmat(f, chars_as_strings=False)
        names = ["".join(m["m_name"][:, j]) for j in range(m["m_name"].shape[1])]
        col = {k: next((j for j, n in enumerate(names) if n.startswith(v)), None) for k, v in LABELS.items()}
        if None in col.values():
            continue
        d = {k: UNIT.get(k, lambda x: x)(m["data"][j].astype(float)) for k, j in col.items()}
        ok = (d["rpm"] >= idle_rpm) & (d["agl"] > 100) & (d["alt"] <= top) & np.all([np.isfinite(v) for v in d.values()], 0)
        yield f.stem[:4], int(f.stem[4:]) * 3600, d, ok


def frames(days):
    """day -> frames in time order; a gap in the record stays a gap in time."""
    out = {}
    for day, t0, d, ok in hours(days=days):
        for i in np.flatnonzero(ok):
            v = {k: float(x[i]) for k, x in d.items()}
            out.setdefault(day, []).append(Frame(
                t=float(t0 + i), source="REPLAY", engine_config_id=ENGINE, tail_id="ALTUS-II", engine_state="RUNNING", cht=[v["cht"]] * 4,
                egt=[v[f"egt_{k}"] for k in (1, 2, 3, 4)], **{k: v[k] for k in ("throttle", "rpm", "map_kpa", "oat", "fuel_flow", "oil_p", "tas", "alt", "oil_t", "coolant_t")}))
    return out
