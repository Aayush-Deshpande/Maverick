"""Score every detector on the cached simulator runs (SIMULATION).
Usage: python bench_sim.py dev | python bench_sim.py test "<detector chosen on dev>"
Writes results/sim_<stage>.json. 'dev' ranks the designs; 'test' uses other tails and is run once for the report.
"""
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[2])]
from detectors import FLY, STANDARD, Fly, auroc, conformal, confirmed, tpr_at  # noqa: E402
from gen_sim import DEV, ENGINES, RAMP, SEVERITIES, TEST  # noqa: E402

SKIP = RAMP + 10                                      # label a fault sample only once the fault has fully ramped in


def job(a):
    engine, seed, names = a
    d = np.load(HERE / "cache" / f"sim_{engine}_{seed}.npz")
    cal = d["cal"]
    cut = int(len(cal) * 0.7)
    ok = [d[k] for k in d.files if k.startswith("ok|")]
    faults = [k for k in d.files if k.startswith("f|")]
    out, S = {}, {}
    for n in names:
        m = (Fly(**FLY[n]) if n in FLY else STANDARD[n]()).fit(cal[:cut])
        S[n] = (m.score(cal[cut:]), [m.score(z) for z in ok], {k: m.score(d[k]) for k in faults})
    pairs = [("Mahalanobis", n) for n in names if n in FLY and "Mahalanobis" in names]
    for n in [*names, *pairs]:
        parts, al = ([S[n]], 0.01) if isinstance(n, str) else ([S[p] for p in n], 0.005)
        # score / threshold, combined by max: a pair spends the same 1 % budget, half on each member
        thr = [max(conformal(p[0], al), 1e-6) for p in parts]
        neg = [np.max([p[1][i] / t for p, t in zip(parts, thr)], 0) for i in range(len(ok))]
        pos = {k: np.max([p[2][k] / t for p, t in zip(parts, thr)], 0)[SKIP:] for k in faults}
        N, r = np.concatenate(neg), {}
        for sev in SEVERITIES:
            ks = [k for k in faults if k.endswith(f"|{sev}")]
            P = np.concatenate([pos[k] for k in ks])
            r[str(sev)] = [auroc(N, P), tpr_at(N, P), float(np.mean([confirmed(pos[k] > 1).any() for k in ks]))]
        P = np.concatenate(list(pos.values()))
        r["all"] = [auroc(N, P), tpr_at(N, P), float(np.mean([confirmed(p > 1).any() for p in pos.values()]))]
        r["fpr"] = float((N > 1).mean())
        r["false_confirmed"] = float(np.mean([confirmed(x > 1).mean() for x in neg]))
        out[n if isinstance(n, str) else " OR ".join(n)] = r
    return engine, seed, out


if __name__ == "__main__":
    stage = sys.argv[1]
    names = [*STANDARD, *(FLY if stage == "dev" else ["FlyHash (today)", *sys.argv[2:]])]
    with ProcessPoolExecutor(10) as ex:
        R = list(ex.map(job, [(e, s, names) for s in (DEV if stage == "dev" else TEST) for e in ENGINES]))
    (HERE / "results").mkdir(exist_ok=True)
    (HERE / "results" / f"sim_{stage}.json").write_text(json.dumps([dict(engine=e, seed=s, scores=o) for e, s, o in R], indent=1))
    print(f"{'detector':46s} AUROC  caught@1%FA  events  | caught@1%FA by severity 0.3/0.6/1.0 | real FA %  confirmed FA %")
    for n in R[0][2]:
        g = lambda k, j: np.mean([o[n][k][j] for _, _, o in R])                          # noqa: E731
        sd = np.std([np.mean([o[n]["all"][1] for _, s, o in R if s == x]) for x in {s for _, s, _ in R}], ddof=1)
        print(f"{n:46s} {g('all', 0):.3f}  {g('all', 1):.3f}+-{sd:.3f}  {g('all', 2):.3f}  | " + " / ".join(f"{g(str(v), 1):.3f}" for v in SEVERITIES)
              + f" | {100 * np.mean([o[n]['fpr'] for _, _, o in R]):.2f}  {100 * np.mean([o[n]['false_confirmed'] for _, _, o in R]):.2f}")
