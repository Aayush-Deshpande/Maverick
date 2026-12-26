"""Phase 7B: the Rotax 914 limits in configs/engines/rotax_914.json against REAL healthy flights (NASA ACES 2002,
Altus II UAV, 14 flight days). Evidence class REAL_FLIGHT, nominal only (ACES has no faults).

Why it matters for ANUMAAN: the status evaluator raises CAUTION / NO-GO from these limits on every engine, and the
problem statement (docs_site/technical/02) argues fixed redlines either nuisance-alarm or come too late. This shows
(1) how often a healthy real 914 in flight sits outside each published band (a false-alarm rate for limit-based
status), and (2) where in the band real flight actually sits (the margin the twin's residual detector works inside).

Samples counted: engine running (rpm >= idle_rpm) and airborne (AGL > AIRBORNE_FT). Sensor dropouts (values at the
logger's floor, below SENSOR_FLOOR_C deg C) are excluded and counted separately.

Usage: python scripts/verify/bench_aces.py [out.md]
"""
import datetime as dt
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from backend.datasets.real import evidence_class  # noqa: E402
from backend.datasets.real.aces import hours  # noqa: E402
from backend.physics.engine_config import load_engine_config  # noqa: E402

AIRBORNE_FT = 100.0
SENSOR_FLOOR_C = -40.0       # the logger writes about -50 / -60 when a channel has no reading


def main():
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("docs/verification") / f"bench_aces_{dt.date.today()}.md"
    cfg = load_engine_config("rotax_914")
    cfg.raw if hasattr(cfg, "raw") else None
    import json
    lim = json.loads((Path("configs/engines/rotax_914.json")).read_text(encoding="utf-8"))
    L, idle, mcr = lim["limits"], lim["idle_rpm"], lim["max_continuous_rpm"]
    acc = {}
    n_files = n_air = 0
    for h in hours():
        n_files += 1
        if h["rpm"] is None or h["alt_agl_ft"] is None:
            continue
        air = (h["rpm"] >= idle) & (h["alt_agl_ft"] > AIRBORNE_FT)
        n_air += int(air.sum())
        for ch in ("egt_1", "egt_2", "egt_3", "egt_4", "cht", "coolant_t", "oil_t", "rpm"):
            if h[ch] is not None:
                acc.setdefault(ch, []).append(h[ch][air])
    rows = []
    def band(ch, key):
        v = np.concatenate(acc[ch])
        ok = v > SENSOR_FLOOR_C if ch != "rpm" else np.ones_like(v, bool)
        x = v[ok]
        spec = L[key] if key else None
        lo_w = (spec or {}).get("warning_low")
        hi_w = (spec or {}).get("warning_high")
        normal = (spec or {}).get("normal")
        above = np.mean(x > hi_w) if hi_w is not None else np.nan
        below = np.mean(x < lo_w) if lo_w is not None else np.nan
        in_norm = np.mean((x >= normal[0]) & (x <= normal[1])) if normal else np.nan
        pct = lambda p: "-" if np.isnan(p) else f"{p * 100:.2f} %"
        q = np.percentile(x, [5, 50, 95, 100])
        rows.append(f"| {ch} | {len(x)} | {len(v) - len(x)} | {q[0]:.0f} / {q[1]:.0f} / {q[2]:.0f} / {q[3]:.0f} | "
                    f"{'-' if normal is None else f'{normal[0]:.0f}-{normal[1]:.0f}'} | {pct(in_norm)} | "
                    f"{'-' if hi_w is None else f'{hi_w:.0f}'} | {pct(above)} | {'-' if lo_w is None else f'{lo_w:.0f}'} | {pct(below)} |")
    for ch in ("egt_1", "egt_2", "egt_3", "egt_4"):
        band(ch, "egt")
    band("cht", "cht"); band("coolant_t", "coolant_t"); band("oil_t", "oil_t")
    v = np.concatenate(acc["rpm"])
    over = np.mean(v > mcr)
    lines = [f"# Rotax 914 limits on real flights: NASA ACES ({dt.date.today()})", "",
             f"Evidence class: **{evidence_class('aces')}**, no recorded faults (four stretches without combustion are included, see backend/datasets/real/aces.py). Script: "
             f"`scripts/verify/bench_aces.py`. {n_files} one-hour engine files; {n_air} airborne engine-running "
             f"seconds ({n_air / 3600:.1f} h). Limits: `configs/engines/rotax_914.json` (BRP-Rotax 914 OM). Units and "
             "channel matching ASSUMED (configs/datasets.json aces.channels). The ACES engine had an extra HP turbo "
             "stage, so induction limits (MAP) are not compared; the core temperatures and speed are.", "",
             "| Channel (deg C) | Samples | Dropouts excluded | p5 / p50 / p95 / max | Normal band | In normal band | "
             "Warning high | Above warning high | Warning low | Below warning low |",
             "|---|---|---|---|---|---|---|---|---|---|"] + rows + [
             "", f"Engine speed: p50 {np.median(v):.0f} rpm, {over * 100:.2f} % of airborne seconds above the "
             f"{mcr:.0f} rpm maximum continuous speed (take-off power is time-limited, not a fault).", ""]
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines[4:]))


if __name__ == "__main__":
    main()
