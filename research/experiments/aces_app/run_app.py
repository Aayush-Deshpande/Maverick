"""The unchanged app on real flights (PLAN.md). Usage: python run_app.py [seconds per day, for a quick look]"""
import copy
import json
import os
import pickle
import sys
import tempfile
import time
import warnings
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("ANUMAAN_VAR_DIR", tempfile.mkdtemp(prefix="aces_app_"))
warnings.filterwarnings("ignore")
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import numpy as np                                                                       # noqa: E402
import flights                                                                           # noqa: E402
import backend.detect.calibration as calibration                                         # noqa: E402
from backend.detect.detector import ResidualDetector                                     # noqa: E402
from backend.detect.reference import ModelReference                                      # noqa: E402
from backend.detect.sensor_fdi import SensorFDI, frame_channels                          # noqa: E402
from backend.runtime.engine_runtime import EngineRuntime                                 # noqa: E402

LEARNED = ", stillness learned"
FITS = ("shipped", "calibrated", "calibrated, no physics")
VERSIONS = (*FITS, FITS[1] + LEARNED, FITS[2] + LEARNED)
THIN = 3                                                                                 # calibration uses every third second
CACHE = Path(os.environ["ANUMAAN_VAR_DIR"])


class NoPhysics(ModelReference):
    """Predicts zero for every reading, so only the regression on the operating point is left."""

    def predict(self, f):
        self.last_t = f.t
        return np.zeros(2 * self.n_cyl + len(self.scalars)), np.zeros(self.N_REGRESSORS)


def longest_still(days):
    """Longest unchanged stretch of each reading, in seconds, on healthy flights."""
    best = {}
    for v in days.values():
        since, prev, last_t = {}, {}, None
        for f in v:
            for c, x in frame_channels(f).items():
                if x is None:
                    continue
                if last_t is None or f.t - last_t > 1.5 or x != prev[c]:
                    since[c] = f.t
                prev[c] = x
                best[c] = max(best.get(c, 0.0), f.t - since[c])
            last_t = f.t
    return best


class LearnedStillness(SensorFDI):
    """The app's sensor check, with "frozen" judged by this aircraft's own healthy record."""

    def __init__(self, engine, still):
        super().__init__(engine)
        self.freeze_n, self.still, self.since = 10 ** 9, still, {}

    def _check(self, ch, k, v, t, lane_b, diff=None):
        before = self._prev.get(ch)
        got = super()._check(ch, k, v, t, lane_b, diff)
        if v is not None:
            if before is None or before[1] != v or t - before[0] > 1.5:
                self.since[ch] = t
            if got is None and t - self.since[ch] > self.still.get(ch, float("inf")):
                return "FROZEN", f"{ch} unchanged for longer than ever seen in healthy flight"
        return got


def fit(a):
    version, limit = a
    t = time.time()
    rt = EngineRuntime(flights.ENGINE)
    rt.calibrate()
    if version != "shipped":
        if "no physics" in version:
            calibration.ModelReference = NoPhysics
        days = flights.frames(flights.CALIBRATION_DAYS)
        json.dump(longest_still(days), open(CACHE / f"still_{version}.json", "w"))
        shift, out = 0.0, []
        for _, v in sorted(days.items()):
            for f in v[:limit][::THIN]:
                g = copy.copy(f)
                g.t = f.t + shift
                out.append(g)
            shift = out[-1].t + 86400.0
        rt.detector = ResidualDetector.calibrate(out, alpha=0.01)
    pickle.dump(rt.detector, open(CACHE / f"{version}.pkl", "wb"))
    return version, time.time() - t


def episodes(on, t, join=60):
    at = t[on]
    return 0 if not len(at) else 1 + int((np.diff(at) > join).sum())


def fly(a):
    """One test day through the complete runtime: ingest() is what the live app calls for every frame."""
    from backend.diagnose.fly_memory import FlyMemory
    from backend.diagnose.isolator import BayesianIsolator
    from backend.prognose.trends import TrendTracker
    from backend.detect.adaptive import AdaptiveBaseline
    version, day, limit = a
    if "no physics" in version:
        calibration.ModelReference = NoPhysics
    rt = EngineRuntime(flights.ENGINE, tail_id="ALTUS-II")
    rt.detector = pickle.load(open(CACHE / f"{version.replace(LEARNED, '')}.pkl", "rb"))
    if LEARNED in version:
        rt.sensor_fdi = LearnedStillness(flights.ENGINE, json.load(open(CACHE / f"still_{FITS[1]}.json")))
    names = rt.detector.cal.channel_names()
    rt.isolator = BayesianIsolator(flights.ENGINE, names)
    rt.fly_memory = FlyMemory(rt.isolator)
    rt.trends = TrendTracker(rt.cfg.limits or {}, names, rt.detector.cal.sigma)
    rt.adaptive = AdaptiveBaseline(rt.detector.cal, "ALTUS-II")
    rt.ready = True
    F = flights.frames((day,))[day][:limit]
    conf, raw, drift, status, name, off, Z, reasons = [], [], [], Counter(), Counter(), Counter(), [], Counter()
    for f in F:
        k = rt.ingest(copy.deepcopy(f))
        conf.append(k.detection.confirmed)
        raw.append(k.detection.raw_alarm)
        drift.append(bool((k.detection.drift or {}).get("alarm")))
        status[k.status["level"]] += 1
        if k.status["level"] in ("CAUTION", "NO-GO"):
            reasons.update({f"{r['level']}: {r['code']} {r.get('channel') or ''}" for r in k.status["reasons"] if r["level"] in ("CAUTION", "NO-GO")})
        for c in (k.sanity or {}).get("failed_channels", []):
            off[c] += 1
        top = [h for h in k.hypotheses if h.get("name") != "NOMINAL"][:1]
        if top and top[0]["posterior"] >= rt.status_evaluator.posterior_min:
            name[top[0]["name"]] += 1
        Z.append(k.detection.z_raw)
    t = np.array([f.t for f in F])
    Z = np.array(Z) * rt.detector.cal.sigma
    n = len(F)
    return version, day, {"seconds": n, "confirmed": float(np.mean(conf)), "raw": float(np.mean(raw)), "drift": float(np.mean(drift)), "episodes": episodes(np.array(conf), t),
                          "status": dict(status), "confident_names": dict(name), "quarantined": dict(off), "reasons": dict(reasons.most_common(15)),
                          "error_mean": dict(zip(names, Z.mean(0).tolist())), "error_rms": dict(zip(names, np.sqrt((Z ** 2).mean(0)).tolist())), "still_s": rt.sensor_fdi.still if LEARNED in version else None, "sigma": dict(zip(names, rt.detector.cal.sigma.tolist()))}


if __name__ == "__main__":
    limit = int(sys.argv[1]) if len(sys.argv) > 1 else None
    test_days = sorted({d for d, _, _, ok in flights.hours() if d not in flights.CALIBRATION_DAYS and ok.sum() > 60})
    t0 = time.time()
    with ProcessPoolExecutor(6) as pool:
        for v, s in pool.map(fit, [(v, limit) for v in FITS]):
            print(f"calibrated {v}: {s:.0f} s", flush=True)
        res = {v: {} for v in VERSIONS}
        for v, d, r in pool.map(fly, [(v, d, limit) for v in VERSIONS for d in test_days]):
            res[v][d] = r
    for v in VERSIONS:
        R = list(res[v].values())
        n = sum(r["seconds"] for r in R)
        share = lambda k: sum(r[k] * r["seconds"] for r in R) / n                        # noqa: E731
        st, nm, q, why = Counter(), Counter(), Counter(), Counter()
        for r in R:
            st.update(r["status"])
            nm.update(r["confident_names"])
            q.update(r["quarantined"])
            why.update(r["reasons"])
        print(f"\n{v}: {n / 3600:.1f} h | confirmed {share('confirmed'):.1%} raw {share('raw'):.1%} drift {share('drift'):.1%} | episodes per hour {sum(r['episodes'] for r in R) / (n / 3600):.2f}")
        print("  per day confirmed:", {d: f"{r['confirmed']:.0%}" for d, r in res[v].items()})
        print("  status:", {k: f"{c / n:.1%}" for k, c in st.most_common()}, "\n  confident names:", {k: f"{c / n:.1%}" for k, c in nm.most_common(6)}, "\n  switched off:", {k: f"{c / n:.1%}" for k, c in q.most_common(8)})
        print("  why:", {k: f"{c / n:.1%}" for k, c in why.most_common(8)})
        print("  error rms (sigma):", {c: f"{np.sqrt(sum(r['error_rms'][c] ** 2 * r['seconds'] for r in R) / n):.3g} ({R[0]['sigma'][c]:.3g})" for c in R[0]["sigma"]})
    if limit is None:
        json.dump(res, open(HERE / "results" / "run_app.json", "w"), indent=1)
    print(f"\n{time.time() - t0:.0f} s")
