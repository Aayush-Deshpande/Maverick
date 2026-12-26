"""How sure can 13 runs make us? Whole runs are drawn again with replacement (2,000 times)."""
import json
from pathlib import Path
import numpy as np
from diagnose import experiment

rng, out = np.random.default_rng(0), {}
for label, drop in (("all readings", False), ("without direct readings", True)):
    rows = experiment(drop)
    runs = sorted({r["run"] for r in rows})
    by = {q: [r for r in rows if r["run"] == q] for q in runs}
    A = {}
    for q in runs:
        ok = np.array([r["bayes"] == r["true"] for r in by[q]], float)
        A[q] = (ok, np.array([r["posterior"] for r in by[q]]), {s: np.array([r["bayes"] == r[s] for r in by[q]]) for s in ("fly", "nearest", "forest")}, np.array([r["margin"] for r in by[q]]))

    def stats(pick):
        res = {"right": np.mean([A[q][0].mean() for q in pick]), "claimed": np.mean([A[q][1].mean() for q in pick])}
        cat = lambda k: np.concatenate([A[q][k] for q in pick])                          # noqa: E731
        ok, mg = cat(0), cat(3)
        for s in ("fly", "nearest", "forest"):
            ag = np.concatenate([A[q][2][s] for q in pick])
            top = np.argsort(-mg)[: int(ag.sum())]
            res[f"{s}: agree minus differ"] = ok[ag].mean() - ok[~ag].mean() if ag.any() and (~ag).any() else np.nan
            res[f"{s}: agree minus own confidence"] = ok[ag].mean() - ok[top].mean() if ag.any() else np.nan
        return res
    base = stats(runs)
    boot = [stats(list(rng.choice(runs, len(runs)))) for _ in range(2000)]
    out[label] = {k: [round(float(v), 2)] + [round(float(x), 2) for x in np.nanpercentile([b[k] for b in boot], [2.5, 97.5])] for k, v in base.items()}
    print(label)
    for k, v in out[label].items():
        print(f"  {k:36s} {v[0]:+.2f}  95 % range {v[1]:+.2f} to {v[2]:+.2f}")
json.dump(out, open(Path(__file__).parent / "results" / "uncertainty.json", "w"), indent=1)
