"""The whole app on real flights: NASA ACES, a modified Rotax 914 (REAL_FLIGHT).

Test days 089-096 go through EngineRuntime.ingest, the function the live app calls for every frame. Before each test day the
app is calibrated (EngineRuntime.calibrate_from) on every EARLIER day, as an operator would after each healthy flight:
080-088 for the first test day, 080-095 for the last.

Four flights hold a stretch in which the turning engine shows no combustion (backend/datasets/real/aces.combustion_losses).
Those stretches, two minutes before and ten after, are left out of calibration and of the healthy hours. On the test days
they are the only real engine events, and the report says whether the app noticed. Every other alarm is counted as false.

One false alarm = one EPISODE: confirmed alarms less than JOIN_S apart are the same event. The rate per flight hour has an
exact 95 % Poisson interval; zero alarms in T hours would still only show a rate below 3 / T.

Detection is SEMI_SYNTHETIC: a slow change is added to one reading of a real flight, growing over 30 minutes. It shows
what the detector can see at this false-alarm level, not how a real fault looks.

Usage: python scripts/verify/bench_aces_app.py [out.md]      (about 15 minutes on 6 processes)
"""
import datetime as dt
import os
import pickle
import sys
import tempfile
import warnings
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
warnings.filterwarnings("ignore")
import numpy as np  # noqa: E402
from scipy.stats import chi2  # noqa: E402

from backend.datasets.real.aces import combustion_losses, flight_frames, is_healthy  # noqa: E402
from backend.physics.engine_config import load_engine_config  # noqa: E402

ENGINE = "rotax_914"
CALIBRATION_DAYS = tuple(f"{d:03d}" for d in range(80, 89))
THIN = 3                          # calibration uses every third second (about 21,000 readings)
JOIN_S, DAY_S, RAMP_S = 60.0, 86400.0, 1800
TARGET_PER_H = 0.1
CHANGES = {"coolant_t": 20.0, "oil_t": 20.0, "cht": 20.0, "egt_2": 80.0, "oil_p": -1.0, "fuel_flow": 4.0}      # added at full size


def episodes(on, t):
    at = t[on]
    return 0 if not len(at) else 1 + int((np.diff(at) > JOIN_S).sum())


def poisson_95(n, hours):
    return (chi2.ppf(0.025, 2 * n) / 2 / hours if n else 0.0), chi2.ppf(0.975, 2 * n + 2) / 2 / hours


def frames(days):
    data = flight_frames(load_engine_config(ENGINE).idle_rpm)
    return {d: v for d, v in data.items() if (d in CALIBRATION_DAYS) == (days == "calibration")}


def calibrate(a):
    """The calibration in force on `day`: every healthy flight before it, as after a signed-off return to base."""
    path, day = a
    from backend.runtime.engine_runtime import EngineRuntime
    rt, seq, shift = EngineRuntime(ENGINE, tail_id="ALTUS-II"), [], 0.0
    for _, v in sorted((d, v) for d, v in flight_frames(load_engine_config(ENGINE).idle_rpm).items() if d < day):
        lost = combustion_losses(v)
        for f in [f for f in v if is_healthy(f.t, lost)][::THIN]:
            f.t += shift
            f.engine_config_id = ENGINE
            seq.append(f)
        shift = seq[-1].t + DAY_S
    rt.calibrate_from(seq)
    pickle.dump((rt.detector, rt.sensor_fdi), open(f"{path}{day}", "wb"))
    return len(seq)


def runtime(path, day):
    """A fresh app with the stored calibration (thresholds and learned sensor behaviour), ready for a new day."""
    from backend.runtime.engine_runtime import EngineRuntime
    rt = EngineRuntime(ENGINE, tail_id="ALTUS-II")
    det, fdi = pickle.load(open(f"{path}{day}", "rb"))
    rt.install_calibration(det, fdi)
    return rt


def fly(a):
    path, day = a
    rt, F = runtime(path, day), frames("test")[day]
    conf, drift, level, names, off, why, mild, top_drift = [], [], Counter(), Counter(), Counter(), Counter(), Counter(), Counter()
    gone = combustion_losses(F)
    for f in F:
        f.engine_config_id = ENGINE
        k = rt.ingest(f)
        conf.append(k.detection.confirmed)
        drift.append(bool(k.detection.drift["alarm"]))
        if not is_healthy(f.t, gone):
            continue                             # the shares below describe healthy flight only
        level[k.status["level"]] += 1
        off.update(k.sanity["failed_channels"])
        why.update({f"{r['code']} {r.get('channel') or r.get('fault_id') or ''}".strip() for r in k.status["reasons"] if r["level"] in ("CAUTION", "NO-GO")})
        mild.update({f"{r['code']} {r.get('channel') or r.get('fault_id') or ''}".strip() for r in k.status["reasons"] if r["level"] == "ADVISORY"})
        if drift[-1]:
            top_drift[k.detection.drift["top"][0][0]] += 1
        top = next((h for h in k.hypotheses if h["name"] != "NOMINAL"), None)
        if top and top["posterior"] >= rt.status_evaluator.posterior_min:
            names[top["name"]] += 1
    t, conf, drift = np.array([f.t for f in F]), np.array(conf), np.array(drift)
    lost = combustion_losses(F)
    ok = np.array([is_healthy(x, lost) for x in t])
    starts = [a[0] for a in np.split(t[conf], np.flatnonzero(np.diff(t[conf]) > JOIN_S) + 1)] if conf.any() else []
    noticed = []
    for a, b in lost:
        near = t[(conf | drift) & (t >= a - 120) & (t <= b)]
        noticed.append((a, b - a + 1, near[0] - a if len(near) else None))
    return day, {"n": int(ok.sum()), "all": len(F), "confirmed": np.sum(conf & ok), "drift": np.sum(drift & ok), "ep": sum(is_healthy(x, lost) for x in starts),
                 "ep_all": len(starts), "drift_ep": episodes(drift & ok, t), "level": level, "names": names, "off": off, "why": why, "mild": mild, "top_drift": top_drift, "lost": noticed}


def changed(a):
    """One reading of one flight day changes slowly from the middle of the day on. Detector and sensor check only."""
    path, day, channel = a
    F, size = frames("test")[day], CHANGES[channel]
    gone = combustion_losses(F)
    F = [f for f in F if is_healthy(f.t, gone)]
    start = len(F) // 2
    F = F[max(0, start - 1800): start + 2 * RAMP_S]
    det, fdi = pickle.load(open(f"{path}{day}", "rb"))
    t0, hit = F[min(1800, len(F) - 1)].t, None
    for f in F:
        x = size * min(1.0, max(0.0, (f.t - t0) / RAMP_S))
        if channel == "cht":
            f.cht = [v + x for v in f.cht]
        elif channel.startswith("egt_"):
            f.egt[int(channel[4:]) - 1] += x
        else:
            setattr(f, channel, getattr(f, channel) + x)
        r = det.score(f, shielded_channels=fdi.validate(f).quarantined)
        named = channel in {c.split("_")[0] if channel == "cht" else c for c, _ in (r.drift["top"][:1] if r.drift["alarm"] else r.top_channels[:1])}
        if f.t > t0 and hit is None and (r.confirmed or r.drift["alarm"]) and named:
            hit = (f.t - t0) / 60, x
    return channel, day, hit


def main():
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "docs" / "verification" / f"bench_aces_app_{dt.date.today()}.md"
    path = str(Path(tempfile.mkdtemp(prefix="aces_app_")) / "tail.pkl")
    os.environ.setdefault("ANUMAAN_VAR_DIR", str(Path(path).parent))
    seconds = {d: len(v) for d, v in frames("test").items() if len(v) > 60}
    days = sorted(seconds, key=lambda d: -seconds[d])
    with ProcessPoolExecutor(6) as pool:
        n_cal = list(pool.map(calibrate, [(path, d) for d in days]))
        res = dict(pool.map(fly, [(path, d) for d in days]))
        hits = list(pool.map(changed, [(path, d, c) for c in CHANGES for d in days]))
    R = [res[d] for d in sorted(res)]
    n = sum(r["n"] for r in R)
    h = n / 3600
    tot = lambda k: sum((r[k] for r in R), Counter())                                     # noqa: E731
    pct = lambda c, m=6: ", ".join(f"{k} {100 * v / n:.1f} %" for k, v in c.most_common(m)) or "none"       # noqa: E731
    ep, dep = sum(r["ep"] for r in R), sum(r["drift_ep"] for r in R)
    lo, hi = poisson_95(ep, h)
    dlo, dhi = poisson_95(dep, h)
    L = [f"# The whole app on real flights: NASA ACES ({dt.date.today()})", "",
         f"Evidence class: **REAL_FLIGHT**. Script: `scripts/verify/bench_aces_app.py`. Calibrated before each test day on all earlier days ({min(n_cal)} to {max(n_cal)} readings), "
         f"tested on {len(R)} later days, {h:.1f} healthy airborne hours, all altitudes (up to 50,000 ft). The engine is a modified Rotax 914 (extra turbo, fuel injection).", "",
         "| Measure | Result | Target |", "|---|---|---|",
         f"| False alarm episodes per flight hour | **{ep / h:.2f}** ({ep} in {h:.1f} h, 95 % range {lo:.2f} to {hi:.2f}) | {TARGET_PER_H} |",
         f"| Time in a confirmed alarm | {100 * sum(r['confirmed'] for r in R) / n:.2f} % | 1 % |",
         f"| Slow-drift alarm: share of time | {100 * sum(r['drift'] for r in R) / n:.2f} % | 1 % |",
         f"| Slow-drift alarm episodes per flight hour | {dep / h:.2f} (95 % range {dlo:.2f} to {dhi:.2f}) | {TARGET_PER_H} |",
         f"| Status, share of time | {pct(tot('level'))} | no NO-GO |", f"| Reasons for CAUTION and NO-GO | {pct(tot('why'))} | |",
         f"| Reasons for ADVISORY | {pct(tot('mild'))} | |", f"| Reading that caused the slow-drift alarm | {pct(tot('top_drift'))} | none |",
         f"| Confident fault names (all wrong here) | {pct(tot('names'))} | none |", f"| Sensors switched off | {pct(tot('off'))} | none |", "",
         f"To show a rate below {TARGET_PER_H} per hour with 95 % confidence takes at least {3 / TARGET_PER_H:.0f} healthy flight hours without a single false alarm.", "",
         "## Slow changes added to real flights (SEMI_SYNTHETIC)", "",
         f"One reading changes by the size shown over 30 minutes, then holds for 30. Found = an alarm that names this reading, on {len(days)} days.", "",
         "| Reading | Size | Found | Median time | Median size when found |", "|---|---|---|---|---|"]
    for c, size in CHANGES.items():
        v = [x for ch, _, x in hits if ch == c and x]
        L.append(f"| {c} | {size:+g} | {len(v)} of {len(days)} | {f'{np.median([x[0] for x in v]):.0f} min | {np.median([x[1] for x in v]):+.1f}' if v else '- | -'} |")
    L += ["", "## Real engine events in these flights", "",
          "At the start of two descents from above 44,000 ft the exhaust of every cylinder fell below 400 C while the engine kept turning, then recovered. "
          "The cause is not documented. These stretches are not counted as healthy flight.", "", "| Day | Lasted | First alarm, seconds after the exhaust passed 400 C |", "|---|---|---|"] + [
          f"| {d} | {x[1]:.0f} s | {'none' if x[2] is None else f'{x[2]:+.0f}'} |" for d, r in sorted(res.items()) for x in r["lost"]]
    all_h, all_ep = sum(r["all"] for r in R) / 3600, sum(r["ep_all"] for r in R)
    L += ["", f"Counting everything as healthy, as before this was found: {all_ep} alarms in {all_h:.1f} h, {all_ep / all_h:.2f} per hour.", "",
          "| Day | Healthy hours | False alarms | In alarm | Drift alarm |", "|---|---|---|---|---|"] + [
        f"| {d} | {r['n'] / 3600:.1f} | {r['ep']} | {100 * r['confirmed'] / r['n']:.1f} % | {100 * r['drift'] / r['n']:.1f} % |" for d, r in sorted(res.items())]
    out.write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    main()
