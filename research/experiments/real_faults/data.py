"""Marine Engine Fault Dataset 1.0: loading and the healthy/fault split. Only readings of sensors are used; the file's
computed energy balances and efficiencies are left out."""
import os
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(os.environ.get("ANUMAAN_DATASETS_DIR", "D:/AI/datasets")) / "marine_engine_fault/extracted/Marine_Engine_Fault_Data"
SENSORS = [
    "Engine Speed", "Max. In-Cylinder Press. No.1", "Max. In-Cylinder Press. No.2", "Max. In-Cylinder Press. No.3", "Charge Air Press.",
    "Water Brake Weight", "Fuel Flow", "No.1 Exh.Gas Temp.", "No.2 Exh.Gas Temp.", "No.3 Exh.Gas Temp.", "Exh.Gas Temp. Turbine In",
    "Exh.Gas Temp. Turbine Out", "Cooling Water Temp. Engine In", "Cooling Water Temp. Engine Out I", "Cooling Water Temp. Engine Out II",
    "Cooling Water Temp. Engine Out III", "LO Temp. Engine In", "LO Temp. Engine Out", "Charge Air IC Air Temp. In",
    "Charge Air IC Air Temp. Out", "Charge Air IC Cooling Water Temp. In", "Charge Air IC Cooling Water Temp. Out", "Engine room Temp.",
    "LO Circulating Pump Press.", "Fresh Cooling Water Press.", "Sea Cooling Water Press.", "Engine Cooling water flow",
    "Charge Air IC Cooling water flow"]
# readings that measure the induced change most directly, by our own judgement; removed in the ablation
DIRECT = {"AF": ["Charge Air Press."], "AC": ["Charge Air IC Air Temp. Out", "Charge Air IC Cooling water flow", "Charge Air IC Cooling Water Temp. Out"],
          "TD": ["Exh.Gas Temp. Turbine In", "Exh.Gas Temp. Turbine Out", "Charge Air Press."],
          "CP": ["Fresh Cooling Water Press.", "Sea Cooling Water Press.", "Engine Cooling water flow", "Charge Air IC Cooling water flow"]}
RUNS = [("AF", "AF_Clogging/AF_Clogging_{}_Load.csv", (40, 60, 75, 85)), ("AC", "AC_Fouling/AC_Fouling_{}_Load.csv", (40, 60, 75, 85)),
        ("TD", "Turbine_Degradation/Turbine_Degradation_{}_Load.csv", (40, 60, 85)), ("CP", "Pump_Cavitation/CW_Pump_Cavitation_{}_Load.csv", (60, 85))]


def _table(path):
    d = pd.read_csv(ROOT / path, low_memory=False).iloc[2:]
    x = d[SENSORS].apply(pd.to_numeric, errors="coerce").interpolate(limit=5)
    return d, x.to_numpy(float)


def runs():
    """(fault, load, healthy samples, fault samples), one sample every 2 s."""
    for fault, pattern, loads in RUNS:
        for load in loads:
            d, x = _table(pattern.format(load))
            s = pd.to_numeric(d["Anomaly State"], errors="coerce").to_numpy()
            ok = np.isfinite(x).mean(0) > 0.99
            x = np.where(ok, x, 0.0)                       # a sensor not recorded in this run says nothing
            good = np.isfinite(x).all(1)
            yield fault, load, x[good & (s == 0)], x[good & (s == 1)]


def steady_reference(min_len=600):
    """Healthy reference data is a ladder of load steps: keep the parts of each step where the speed is steady."""
    _, x = _table("Reference_Data.csv")
    x = x[np.isfinite(x).all(1)]
    n = pd.Series(x[:, 0])
    calm = (n.rolling(61, center=True, min_periods=61).std() < 1.0).to_numpy()
    edge = np.flatnonzero(np.diff(np.r_[0, calm.astype(int), 0]))
    return [x[a:b] for a, b in zip(edge[::2], edge[1::2]) if b - a >= min_len]
