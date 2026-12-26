"""Questions B and C of PLAN.md: name the fault at a load level the method never saw, and test agreement as a trust signal."""
import json
import math
import sys
import warnings
from pathlib import Path

warnings.filterwarnings("ignore")
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), "D:/Programming/PS054-beta", str(HERE.parents[2])]
import numpy as np                                                                       # noqa: E402
from sklearn.ensemble import RandomForestClassifier                                      # noqa: E402
import data                                                                              # noqa: E402
from backend.diagnose.fly_memory import FlyMemory                                        # noqa: E402
from backend.diagnose.isolator import _log_marginal                                      # noqa: E402

FAULTS, WINDOW = ("AF", "AC", "TD", "CP"), 30                                            # one minute
VAR, S_MAX = 0.5, 1.5                                                                    # configs/diagnose/isolation.json


def windows():
    out = []
    for f, load, h, x in data.runs():
        mu, sd = h.mean(0), h.std(0) + 1e-9
        z = (x - mu) / sd
        z = z[len(z) // 2:]                                                              # developed fault, as in the app's lessons
        out.append((f, load, np.array([w.mean(0) for w in np.array_split(z, len(z) // WINDOW)])))
    return out


class Bare:
    """The isolator interface the fly memory needs, without signatures."""
    channels = data.SENSORS
    engine_id, names, hyp = "marine", {}, []


def experiment(drop_direct=False):
    W = windows()
    if drop_direct:
        cut = sorted({data.SENSORS.index(s) for v in data.DIRECT.values() for s in v})
        W = [(f, load, np.delete(z, cut, 1)) for f, load, z in W]
    rows = []
    for load in (40, 60, 75, 85):
        train = [w for w in W if w[1] != load]
        sig = {f: np.mean([z.mean(0) for g, _, z in train if g == f], 0) for f in FAULTS}
        fly = FlyMemory(type("I", (Bare,), {"channels": [f"s{i}" for i in range(W[0][2].shape[1])]}))
        near = []
        for g, _, z in train:
            for v in z[:: max(1, len(z) // 8)]:
                fly.learn((g, "PROCESS", None, None), v)
            near += [(g, v / np.linalg.norm(v)) for v in z]
        X, y = np.vstack([z for _, _, z in train]), np.concatenate([[g] * len(z) for g, _, z in train])
        rf = RandomForestClassifier(300, class_weight="balanced", random_state=0, n_jobs=4).fit(X, y)
        for f, ld, z in W:
            if ld != load:
                continue
            for v, r in zip(z, rf.predict(z)):
                ll = np.array([_log_marginal(v, sig[g], VAR, 0.0, S_MAX)[0] for g in FAULTS])
                p = np.exp(ll - ll.max())
                p /= p.sum()
                m = fly.recall(v)
                u = v / np.linalg.norm(v)
                rows.append({"run": f"{f}{ld}", "true": f, "bayes": FAULTS[int(p.argmax())], "posterior": float(p.max()), "margin": float(np.sort(ll)[-1] - np.sort(ll)[-2]),
                             "fly": m[0]["fault_id"], "similarity": m[0]["similarity"], "nearest": max(near, key=lambda q: float(q[1] @ u))[0], "forest": str(r)})
    return rows


def report(rows, label):
    runs = sorted({r["run"] for r in rows})
    print("\n" + label)
    out = {}
    for m in ("bayes", "fly", "nearest", "forest"):
        share = {q: float(np.mean([r[m] == r["true"] for r in rows if r["run"] == q])) for q in runs}
        out[m] = {"runs_right_by_majority": sum(v > 0.5 for v in share.values()), "mean_over_runs": float(np.mean(list(share.values()))), "per_run": share}
        print(f"  {m:8s} runs right {out[m]['runs_right_by_majority']}/{len(runs)}  mean share of windows {out[m]['mean_over_runs']:.0%} ", " ".join(f"{q}:{100 * v:.0f}" for q, v in share.items()))
    for second in ("fly", "nearest", "forest"):
        ag = [r for r in rows if r["bayes"] == r[second]]
        no = [r for r in rows if r["bayes"] != r[second]]
        w = lambda q: np.mean([np.mean([r["bayes"] == r["true"] for r in q if r["run"] == k]) for k in {r["run"] for r in q}]) if q else math.nan   # noqa: E731
        top = sorted(rows, key=lambda r: -r["margin"])[: len(ag)]
        out["agree_" + second] = {"share": len(ag) / len(rows), "right_if_agree": float(w(ag)), "right_if_not": float(w(no)), "right_same_number_by_margin": float(w(top)), "runs_agree": len({r["run"] for r in ag}), "runs_not": len({r["run"] for r in no})}
        print(f"  bayes with {second:8s} agree {len(ag) / len(rows):.0%} of windows: right {w(ag):.0%} ({len({r['run'] for r in ag})} runs) | differ: right {w(no):.0%} ({len({r['run'] for r in no})} runs) | same number by own confidence: {w(top):.0%}   (each run counts once)")
    print("  mean stated confidence of bayes", f"{np.mean([r['posterior'] for r in rows]):.0%}")
    return out


if __name__ == "__main__":
    res = {"all_readings": report(experiment(), "All readings, load level left out"), "without_direct_readings": report(experiment(True), "Without the readings that measure a fault directly")}
    json.dump(res, open(HERE / "results" / "diagnose.json", "w"), indent=1)
