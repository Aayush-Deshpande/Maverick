"""Fault signatures for the Bayesian isolator (card M3-05). Writes configs/diagnose/signatures/<engine_id>.json.

For each engine and each applicable PHYSICAL registry fault: calibrate the residual detector on a nominal run of a
training tail (seeds SIGNATURE_SEEDS, disjoint from the evaluation seeds >= 1000, D17), inject the fault at each cruise
operating point and store the unclipped z-vector per unit severity.
  z       the developing fault: half strength, mean over the last quarter of ramp + detect window
  phases  its other faces. A held fault does not keep one pattern: oil and coolant heat up, the engine slows, and at full
          strength some effects saturate. Every run (half and full strength) goes on until SETTLE_S or until the engine fails
          (offline tool, so it may read the plant's truth record), cut into WINDOW_S means. Greedily, the window whose
          pattern covers most windows not yet covered (cosine >= PHASE_COS, size up to REACH times) is added. Size matters: at
          full strength the alternator fault is 6 times larger per unit of severity than at half strength.
Until 26 Dec 2026 a second pattern was stored only when EVERY run survived SETTLE_S, so the faults that destroy the engine had
none: F23 on the 912 turned into "bad speed sensor" after four minutes (scripts/verify/held_faults.py).
Cylinder-scope faults are injected at LOCATION_CYLINDER; the isolator permutes the cylinder channels for the other
locations. Sensor faults (S01-S07) need no signature: their hypotheses move one channel (backend/diagnose/isolator.py).
Run: python scripts/diagnose/gen_signatures.py [engine_id ...]   (25 to 45 min for all engines on 12 processes)
"""
import copy
import datetime as _dt
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from types import SimpleNamespace

import numpy as np

os.environ.setdefault("OMP_NUM_THREADS", "1")
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from backend.faults.registry import load_fault_registry                   # noqa: E402
from backend.physics.engine_config import available_engines, load_engine_config   # noqa: E402
from backend.evaluation.tail import calibrated                            # noqa: E402

SIGNATURE_SEEDS = (11, 12)
SIGNATURE_SEVERITY = 0.5
OPERATING_POINTS = ((60.0, 9000.0, 10.0), (75.0, 5000.0, 20.0), (90.0, 12000.0, 0.0))
LOCATION_CYLINDER = 2
SETTLE_S = 1800.0                 # simulated seconds after injection: oil/coolant temperatures settle well within this
SEVERITIES = (0.5, 1.0)
WINDOW_S = 30                     # one sample of the held fault
PHASE_COS = 0.97                  # windows this collinear with a stored pattern are explained by it
MAX_PHASES = 5                    # besides z
REACH = 1.3                       # ... and not larger than this multiple of it (the isolator stretches a pattern to 1.5)
MIN_COVER = 0.03                  # a phase must explain at least this share of the windows
MIN_NORM = 5.0                    # sigmas: a weaker window is noise, not a pattern
OUT = ROOT / "configs" / "diagnose" / "signatures"


def settled(engine_id: str, seed: int, op):
    """Calibrated tail settled at the operating point (frames scored in order so the reference is in step)."""
    src, det = calibrated(engine_id, seed)
    for _ in range(300):
        f, _ = src.step(1.0, throttle_pct=op[0], altitude_ft=op[1], oat_c=op[2])
        det.cal.z(f)
    return src, det


def held(snapshot, spec, op, severity):
    """(developing z or None, [window means]) per unit severity, until SETTLE_S or the engine fails."""
    src, det = copy.deepcopy(snapshot)
    cyl = LOCATION_CYLINDER if spec.raw["scope"] == "CYLINDER" else None
    ramp, window = float(spec.raw["default_ramp_s"]), float(spec.raw["detect_window_s"])
    src.apply(SimpleNamespace(fault_id=spec.id, cylinder=cyl, channel=None, severity=severity, ramp_s=ramp, t0_s=src.now()))
    n = int(ramp + window)
    zs = []
    for _ in range(max(n, int(SETTLE_S))):
        f, truth = src.step(1.0, throttle_pct=op[0], altitude_ft=op[1], oat_c=op[2])
        if truth.failed:
            break
        zs.append(det.cal.z(f, clip=False))
    if not zs:
        zs = [np.zeros(len(det.cal.channel_names()))]
    Z = np.array(zs)
    dev = Z[n - max(n // 4, 1):n]
    dev = (dev if len(dev) else Z[-1:]).mean(0) / severity      # failed before the averaging window: last running z
    m = len(Z) // WINDOW_S
    win = Z[: m * WINDOW_S].reshape(m, WINDOW_S, -1).mean(1) if m else np.empty((0, Z.shape[1]))
    return dev, win[np.linalg.norm(win, axis=1) >= MIN_NORM] / severity


def phases(z: np.ndarray, W: np.ndarray):
    """Distinct patterns in the windows W that z does not explain."""
    if not len(W):
        return []
    unit = lambda a: a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-12)          # noqa: E731
    U, size = unit(W), np.linalg.norm(W, axis=1)
    explained = lambda p: (U @ unit(p) >= PHASE_COS) & (size <= REACH * np.linalg.norm(p))      # noqa: E731
    left, out = ~explained(z), []
    C = (U @ U.T >= PHASE_COS) & (size[None, :] <= REACH * size[:, None])       # row: a window as pattern, column: covered
    while left.any() and len(out) < MAX_PHASES:
        cover = C[:, left].sum(1)
        best = int(cover.argmax())
        if cover[best] < max(1, MIN_COVER * len(W)):
            break
        out.append(unit(W[left & C[best]].mean(0)) * size[best])
        left &= ~(C[best] | explained(out[-1]))
    return out


def one_fault(a):
    engine, fid = a
    spec = load_fault_registry().get(fid)
    dev, win, names = [], [], None
    for seed in SIGNATURE_SEEDS:
        for op in OPERATING_POINTS:
            snap = settled(engine, seed, op)
            names = snap[1].cal.channel_names()
            for sev in SEVERITIES:
                d, w = held(snap, spec, op, sev)
                win.append(w)
                if sev == SIGNATURE_SEVERITY:
                    dev.append(d)
    z = np.mean(dev, axis=0)
    ph = phases(z, np.vstack(win))
    entry = {"scope": spec.raw["scope"], "z": [round(float(x), 3) for x in z], "spread": round(float(np.mean(np.std(dev, axis=0))), 3)}
    if ph:
        entry["phases"] = [[round(float(x), 3) for x in p] for p in ph]
    return engine, fid, entry, names


def main(engines) -> None:
    reg = load_fault_registry()
    OUT.mkdir(parents=True, exist_ok=True)
    jobs = [(e, s.id) for e in engines for s in reg.applicable(load_engine_config(e)) if s.kind != "SENSOR"]
    done = {}
    with ProcessPoolExecutor(12) as pool:
        for e, fid, entry, names in pool.map(one_fault, jobs):
            done.setdefault(e, ({}, names))[0][fid] = entry
            print(e, fid, "phases", len(entry.get("phases", [])), flush=True)
    for e, (faults, names) in done.items():
        doc = {"schema": "fault_signatures/2", "engine_id": e, "status": "CALIBRATED",
               "ref": "scripts/diagnose/gen_signatures.py on the backend/sim plant (SIMULATION evidence class)",
               "date": _dt.date.today().isoformat(), "channels": names, "location_cylinder": LOCATION_CYLINDER,
               "operating_points": [list(o) for o in OPERATING_POINTS], "seeds": list(SIGNATURE_SEEDS),
               "severity": SIGNATURE_SEVERITY, "held_severities": list(SEVERITIES), "phase_cosine": PHASE_COS,
               "per_unit_severity": True, "settle_s": SETTLE_S, "faults": faults}
        (OUT / f"{e}.json").write_text(json.dumps(doc, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1:] or available_engines())
