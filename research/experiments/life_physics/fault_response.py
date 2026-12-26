"""Does a fault shorten the life of the right part? SIMULATION. For each engine, fault and tail: settle 45 simulated minutes in
cruise, healthy and faulty, and compare the life-use rates computed from MEASURED readings (never from the plant's truth)."""
import json
import sys
import warnings
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from types import SimpleNamespace

warnings.filterwarnings("ignore")
sys.path[:0] = [str(Path(__file__).resolve().parents[3]), str(Path(__file__).parent)]
import numpy as np                                          # noqa: E402
import life_laws as L                                       # noqa: E402

ENGINES = ("rotax_912is", "rotax_914", "rotax_915is", "austro_ae300", "vrde_jayem_2_2l")
FAULTS = ("F01", "F07", "F13", "F14", "F15", "F17", "F20", "F21", "F23", "F25", "F26")
SEEDS = (3001, 3002, 3003, 3004, 3005)
OP = dict(throttle_pct=75.0, altitude_ft=5000.0, oat_c=20.0)
SETTLE, LAST, SEVERITY = 2700, 120, 0.5


def run(job):
    engine, fault, seed = job
    from backend.sim.source import registry
    from backend.sources import PlantSource
    from backend.twin.virtual_sensors import VirtualSensorSynthesizer
    src = PlantSource(engine, seed=seed)
    if fault and not registry().get(fault).applicability(src.cfg)[0]:
        return job, None
    if fault:
        cyl = 2 if registry().get(fault).scope == "CYLINDER" else None
        src.apply(SimpleNamespace(fault_id=fault, cylinder=cyl, channel=None, severity=SEVERITY, ramp_s=60.0, t0_s=src.now()))
    vs, rows = VirtualSensorSynthesizer(src.cfg), []
    for k in range(SETTLE):
        f, _ = src.step(1.0, **OP)
        if f.engine_state != "RUNNING":
            return job, {"stopped_after_min": round(k / 60, 1)}
        if k >= SETTLE - LAST:
            v = vs.synthesize(f)
            head = max(f.cht) if f.cht else f.coolant_t
            rows.append([f.oil_t, head, np.nan if v["TIT_degC"] is None else v["TIT_degC"], np.nan if v["h_min_um"] is None else v["h_min_um"], f.oil_p])
    return job, dict(zip(("oil_t", "head_t", "tit", "h_min", "oil_p"), map(float, np.mean(np.array(rows, float), axis=0))))


if __name__ == "__main__":
    jobs = [(e, f, s) for e in ENGINES for f in (None,) + FAULTS for s in SEEDS]
    with ProcessPoolExecutor(10) as x:
        res = dict(x.map(run, jobs, chunksize=2))
    table = []
    for e in ENGINES:
        for f in FAULTS:
            q = []
            for s in SEEDS:
                a, b = res[e, None, s], res[e, f, s]
                if b is None:
                    continue
                if "stopped_after_min" in b:
                    q.append({"stopped": b["stopped_after_min"]})
                    continue
                q.append({"oil": L.oil_rate(b["oil_t"], a["oil_t"]), "turbo": L.creep_rate(b["tit"], a["tit"]) if a["tit"] == a["tit"] else np.nan,
                          "head": L.head_rate(b["head_t"] - OP["oat_c"], a["head_t"] - OP["oat_c"]), "film": b["h_min"] / a["h_min"], "oil_p": b["oil_p"] / a["oil_p"]})
            if not q:
                continue
            row = {"engine": e, "fault": f, "tails": len(q), "stopped": sum("stopped" in r for r in q)}
            ok = [r for r in q if "oil" in r]
            for k in ("oil", "turbo", "head", "film", "oil_p"):
                v = [r[k] for r in ok if r[k] == r[k]]
                row[k] = [round(min(v), 2), round(float(np.median(v)), 2), round(max(v), 2)] if v else None
            table.append(row)
    base = {e: {k: round(float(np.mean([res[e, None, s][k] for s in SEEDS])), 1) for k in ("oil_t", "head_t", "tit", "h_min", "oil_p")} for e in ENGINES}
    json.dump({"evidence_class": "SIMULATION", "condition": OP, "severity": SEVERITY, "seeds": SEEDS, "healthy": base, "life_use_rate_vs_healthy_min_median_max": table},
              open(Path(__file__).parent / "results" / "fault_response.json", "w"), indent=1)
    print(json.dumps(base))
    for r in table:
        print(r["engine"], r["fault"], f"stopped {r['stopped']}/{r['tails']}", *(f"{k} {r[k][1] if r[k] else None}" for k in ("oil", "turbo", "head", "film", "oil_p")))
