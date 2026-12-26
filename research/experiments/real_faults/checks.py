"""Checks added AFTER seeing drift.py and confidence.py, so exploratory. (1) Why does the adaptive threshold never alarm?
(2) Is the gain from real noise genuine: shuffled labels, scale against per-reading weights, common baselines, healthy data only."""
import json
import sys
import warnings
from pathlib import Path

warnings.filterwarnings("ignore")
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import numpy as np                                                                       # noqa: E402
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis                     # noqa: E402
from sklearn.ensemble import RandomForestClassifier                                      # noqa: E402
import data                                                                              # noqa: E402
from confidence import LOADS, evidence, learn                                            # noqa: E402
from diagnose import FAULTS, windows                                                     # noqa: E402
import drift                                                                             # noqa: E402

out = {}
raw = []
for f, ld, h, x in data.runs():
    k = h.std(0) > 0
    fit, cal, last = drift.split(h[:, k])
    m = drift.Monitor("mahalanobis (app)", "adaptive threshold", fit, cal)
    over = m._adaptive(m.m.score((np.vstack([last, x[:, k]]) - m.mu) / m.sd))
    n = np.convolve(over.astype(int), np.ones(5, int))[: len(over)]
    raw.append([over[: len(last)].mean(), over[len(last):].mean(), n.max()])
raw = np.array(raw)
out["adaptive"] = {"single alarms healthy": raw[:, 0].mean(), "single alarms fault": raw[:, 1].mean(), "most alarms in any 5 samples": raw[:, 2].max()}
print("adaptive threshold before the 3-of-5 rule:", {k: round(float(v), 4) for k, v in out["adaptive"].items()})

healthy_move = {}
for f, ld, h, _ in data.runs():
    healthy_move[f, ld] = np.ptp(drift.block_means((h - h.mean(0)) / (h.std(0) + 1e-9)), 0) ** 2


def table(W, cut):
    res = {k: {} for k in ("app", "real noise", "real noise, one number for all readings", "healthy drift only", "LDA with shrinkage", "random forest, balanced", "nearest run pattern, real noise")}
    keep = np.setdiff1d(np.arange(len(data.SENSORS)), cut)
    for load in LOADS:
        tr = [w for w in W if w[1] != load]
        sig, var = learn(tr)
        hv = 1 + np.mean([healthy_move[k] for k in healthy_move if k[1] != load], 0)[keep]
        X, y = np.vstack([z for _, _, z in tr]), np.concatenate([[f] * len(z) for f, _, z in tr])
        lda = LinearDiscriminantAnalysis(solver="lsqr", shrinkage="auto", priors=[0.25] * 4).fit(X, y)
        rf = RandomForestClassifier(300, class_weight="balanced", random_state=0, n_jobs=4).fit(X, y)
        for f, ld, z in W:
            if ld != load:
                continue
            i, q = FAULTS.index(f), f"{f}{ld}"
            res["app"][q] = (evidence(z, sig).argmax(1) == i).mean()
            res["real noise"][q] = (evidence(z, sig, var).argmax(1) == i).mean()
            res["real noise, one number for all readings"][q] = (evidence(z, sig, np.full_like(var, var.mean())).argmax(1) == i).mean()
            res["healthy drift only"][q] = (evidence(z, sig, hv).argmax(1) == i).mean()
            res["LDA with shrinkage"][q] = (lda.predict(z) == f).mean()
            res["random forest, balanced"][q] = (rf.predict(z) == f).mean()
            near = min(tr, key=lambda w: (((w[2].mean(0) - z.mean(0)) ** 2) / var).sum())
            res["nearest run pattern, real noise"][q] = float(near[0] == f)
    return res


rng = np.random.default_rng(0)
for label, drop in (("all readings", False), ("without direct readings", True)):
    cut = sorted({data.SENSORS.index(s) for v in data.DIRECT.values() for s in v}) if drop else []
    W = [(f, ld, np.delete(z, cut, 1)) for f, ld, z in windows()]
    res, runs = table(W, cut), [f"{f}{ld}" for f, ld, _ in W]
    draws = [rng.choice(runs, len(runs)) for _ in range(2000)]
    print("\n" + label)
    out[label] = {}
    for k, r in res.items():
        d = np.percentile([np.mean([r[q] - res["app"][q] for q in p]) for p in draws], [2.5, 97.5])
        out[label][k] = {"right": float(np.mean(list(r.values()))), "minus_app_range": d.tolist(), "per_run": {q: float(v) for q, v in r.items()}}
        print(f"  {k:42s}right {out[label][k]['right']:.0%}  minus app 95 % range {d[0]:+.0%} to {d[1]:+.0%}  runs right {sum(v > .5 for v in r.values())}/13 ", " ".join(f"{q}:{100 * v:.0f}" for q, v in r.items() if v < .9))
    null = []
    for _ in range(300):                                                                 # which run had which fault, shuffled
        lab = rng.permutation([w[0] for w in W])
        S = [(g, ld, z) for g, (_, ld, z) in zip(lab, W)]
        ok = []
        for load in LOADS:
            tr = [w for w in S if w[1] != load]
            if {g for g, _, _ in tr} != set(FAULTS):
                break
            sig, var = learn(tr)
            ok += [(evidence(z.mean(0)[None], sig, var).argmax(1) == FAULTS.index(g)).mean() for g, ld, z in S if ld == load]
        if len(ok) == len(S):
            null.append(np.mean(ok))
    true = np.mean([(evidence(z.mean(0)[None], *learn([w for w in W if w[1] != ld])).argmax(1) == FAULTS.index(f)).mean() for f, ld, z in W])
    out[label]["shuffled labels"] = {"n": len(null), "mean": float(np.mean(null)), "p95": float(np.percentile(null, 95)), "true_on_run_means": float(true), "p": float((1 + np.sum(np.array(null) >= true)) / (1 + len(null)))}
    print("  shuffled labels:", {k: round(v, 3) for k, v in out[label]["shuffled labels"].items()})
json.dump(out, open(HERE / "results" / "checks.json", "w"), indent=1, default=float)
