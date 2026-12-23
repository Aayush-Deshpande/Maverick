"""The same detectors on real flights: NASA ACES, Rotax 914 on the Altus II UAV.

False alarms are REAL_FLIGHT (healthy data, unseen days). Detection is SEMI-SYNTHETIC: the simulator's effect of each
fault (faulted run minus the paired healthy run, rotax_914) is added to real readings; it is not a real fault.
Inputs: 'raw' = 9 standardised readings; 'residual' = reading minus a regression on engine speed and altitude;
'change' = residual now minus its mean 150-200 s earlier in the same flight (removes day-to-day shifts, but would
also hide a fault that grows over many minutes).
Days are split in time order: fit / threshold / evaluate. Dev uses only the first 9 days; test evaluates the last ones.
Usage: python bench_aces.py dev | python bench_aces.py test "<detector chosen on dev>"
"""
import json
import os
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[2])]
from backend.datasets.real.aces import hours  # noqa: E402
from backend.physics.engine_config import load_engine_config  # noqa: E402
from detectors import FLY, STANDARD, Fly, auroc, conformal, confirmed, tpr_at  # noqa: E402
from gen_sim import ACES_CH, DEV, RAMP, SEVERITIES, TEST  # noqa: E402

LEN, PRE, FIT_MAX, SEEDS = 140, 200, 10000, 5       # PRE: healthy seconds before the fault starts (used by "change")


def segments():
    """day -> airborne, engine-running, dropout-free stretches of at least LEN seconds."""
    idle, days = load_engine_config("rotax_914").idle_rpm, defaultdict(list)
    for h in hours():
        if any(h[c] is None for c in (*ACES_CH, "alt_agl_ft")):
            continue
        X = np.column_stack([h[c] for c in ACES_CH])
        ok = (h["rpm"] >= idle) & (h["alt_agl_ft"] > 100) & np.isfinite(X).all(1) & (X[:, 1:8] > -40).all(1)
        edges = np.flatnonzero(np.diff(np.r_[0, ok.astype(int), 0]))
        for a, b in zip(edges[::2], edges[1::2]):
            if b - a >= PRE + LEN:
                days[h["file"][:4]].append((X[a:b], h["alt_agl_ft"][a:b]))
    return dict(sorted(days.items()))


class Normalise:
    def __init__(self, mode, segs):
        self.mode = mode
        X, A = np.vstack([s[0] for s in segs]), np.concatenate([s[1] for s in segs])
        if mode != "raw":
            D = self._design(X, A)
            self.B = np.linalg.solve(D.T @ D + 1e-3 * len(D) * np.eye(D.shape[1]), D.T @ X)
        R = np.vstack([self._res(*s) for s in segs])
        self.mu, self.sd = np.median(R, 0), 1.4826 * np.median(np.abs(R - np.median(R, 0)), 0) + 1e-6

    @staticmethod
    def _design(X, A):
        r, a = X[:, 0] / 5000 - 0.9, A / 20000
        return np.column_stack([np.ones(len(r)), r, a, r * r, a * a, r * a])

    def _res(self, X, A):
        if self.mode == "raw":
            return X
        R = np.column_stack([X[:, 0], X[:, 1:] - (self._design(X, A) @ self.B)[:, 1:]])
        if self.mode == "residual":
            return R
        C = np.vstack([np.zeros(R.shape[1]), np.cumsum(R, 0)])
        i = np.arange(PRE, len(R))
        return R[i] - (C[i - 150] - C[i - 200]) / 50

    def __call__(self, X, A):
        return np.clip((self._res(X, A) - self.mu) / self.sd, -30, 30)


def setup(stage):
    days = segments()
    names = list(days)
    split = (names[:4], names[4:6], names[6:9]) if stage == "dev" else (names[:6], names[6:9], names[9:])
    eff = {}
    for sd in (DEV if stage == "dev" else TEST):
        d = np.load(HERE / "cache" / f"sim_rotax_914_{sd}.npz")
        eff.update({f"{k[2:]}|{sd}": np.nan_to_num(d[k]) for k in d.files if k.startswith("a|")})
    return days, split, eff


def job(a):
    """One input type x one detector; every job rebuilds the same data and the same fault placements (fixed seed)."""
    stage, mode, n = a
    days, split, eff = setup(stage)
    fit, thr, ev = [[s for d in part for s in days[d]] for part in split]
    nz = Normalise(mode, fit)
    Zf, Zt = (np.vstack([nz(*s) for s in p]) for p in (fit, thr))
    Ze = {d: [nz(*s) for s in days[d]] for d in split[2]}
    rng, F = np.random.default_rng(0), []
    for k, e in eff.items():
        X, A = ev[int(rng.integers(len(ev)))]
        i = int(rng.integers(len(X) - PRE - LEN + 1))
        Y = X[i:i + PRE + LEN].copy()
        Y[PRE:] += e[:LEN]
        F.append((k, nz(Y, A[i:i + PRE + LEN])[-(LEN - RAMP - 10):]))
    runs = []
    for s in range(SEEDS if n in FLY else 1):
        sub = Zf[np.random.default_rng(s).choice(len(Zf), min(FIT_MAX, len(Zf)), False)]
        m = (Fly(**FLY[n], seed=7 + s) if n in FLY else STANDARD[n]()).fit(sub)
        T = conformal(m.score(Zt))
        sc = {d: [m.score(z) for z in zs] for d, zs in Ze.items()}
        neg = np.concatenate([x for v in sc.values() for x in v])
        ps = m.score(np.vstack([z for _, z in F])).reshape(len(F), -1)
        sev = np.array([float(k.split("|")[1]) for k, _ in F])
        runs.append([auroc(neg, ps.ravel()), tpr_at(neg, ps.ravel()), np.mean([confirmed(p > T).any() for p in ps]),
                     *[tpr_at(neg, ps[sev == v].ravel()) for v in SEVERITIES], (neg > T).mean(),
                     max(np.mean(np.concatenate(v) > T) for v in sc.values()),
                     np.mean(np.concatenate([confirmed(x > T) for v in sc.values() for x in v]))])
    return mode, n, np.mean(runs, 0), np.std(runs, 0)


def main(stage, chosen):
    days, split, eff = setup(stage)
    print({"days": len(days), "fit": split[0], "threshold": split[1], "evaluate": split[2]}, "hours fit/thr/eval:",
          [round(sum(len(s[1]) for d in p for s in days[d]) / 3600, 1) for p in split], len(eff), "semi-synthetic fault runs")
    dets = [*STANDARD, *(FLY if stage == "dev" else ["FlyHash (today)", *chosen])]
    out, last = {}, None
    with ProcessPoolExecutor(10) as ex:
        for mode, n, a, sd in ex.map(job, [(stage, m, n) for m in ("raw", "residual", "change") for n in dets]):
            if mode != last:
                print(f"\n[{mode}]\n{'detector':34s} AUROC  caught@1%FA  events | by severity 0.3/0.6/1.0 | real false alarms % (target 1)  worst day %  confirmed %")
                last = mode
            out[f"{mode}|{n}"] = dict(zip(("auroc", "tpr1", "events", *map(str, SEVERITIES), "fpr", "worst_day_fpr", "confirmed_fpr"), a.tolist()), tpr1_sd=float(sd[1]))
            print(f"{n:34s} {a[0]:.3f}  {a[1]:.3f}+-{sd[1]:.3f}  {a[2]:.3f} | {a[3]:.3f} / {a[4]:.3f} / {a[5]:.3f} | {100 * a[6]:.2f}  {100 * a[7]:.2f}  {100 * a[8]:.2f}")
    (HERE / "results").mkdir(exist_ok=True)
    (HERE / "results" / f"aces_{stage}.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
