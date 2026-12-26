"""Question E of PLAN.md: can the stated confidence be made honest?"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import data                                                                              # noqa: E402
from diagnose import FAULTS, S_MAX, VAR, windows                                         # noqa: E402
from backend.diagnose.isolator import _log_marginal                                      # noqa: E402

LOADS, TEMPS = (40, 60, 75, 85), np.geomspace(1, 1e5, 101)
WAYS = ("app", "real noise", "temperature", "real noise + temperature", "constant")


def learn(train):
    """One pattern per fault, and the spread of each reading between runs of the same fault."""
    sig = {f: np.mean([z.mean(0) for g, _, z in train if g == f], 0) for f in FAULTS}
    sq, dof = 0.0, 0
    for f in FAULTS:
        m = np.array([z.mean(0) for g, _, z in train if g == f])
        sq, dof = sq + ((m - m.mean(0)) ** 2).sum(0), dof + len(m) - 1
    inside = np.mean([z.var(0) for _, _, z in train], 0)
    return sig, sq / dof + inside + 1e-9


def evidence(z, sig, var=None):
    w = 1.0 if var is None else 1 / np.sqrt(var)
    v = VAR if var is None else 1.0
    return np.array([[_log_marginal(r * w, sig[f] * w, v, 0.0, S_MAX)[0] for f in FAULTS] for r in z])


def soft(ll, t):
    q = (ll - ll.max(1, keepdims=True)) / t
    p = np.exp(q)
    return p / p.sum(1, keepdims=True)


def tune(train, real):
    """Temperature and plain accuracy from leaving out each load inside the training runs."""
    held = []
    for load in sorted({ld for _, ld, _ in train}):
        rest = [w for w in train if w[1] != load]
        if {f for f, _, _ in rest} != set(FAULTS):
            continue
        sig, var = learn(rest)
        held += [(FAULTS.index(f), evidence(z, sig, var if real else None)) for f, ld, z in train if ld == load]
    loss = [np.mean([-np.log(np.maximum(soft(ll, t)[:, k], 1e-12)).mean() for k, ll in held]) for t in TEMPS]
    return float(TEMPS[int(np.argmin(loss))]), float(np.mean([(ll.argmax(1) == k).mean() for k, ll in held]))


def experiment(drop):
    W, cut = windows(), sorted({data.SENSORS.index(s) for v in data.DIRECT.values() for s in v}) if drop else []
    W = [(f, ld, np.delete(z, cut, 1)) for f, ld, z in W]
    out, temps = {}, {}
    for load in LOADS:
        train = [w for w in W if w[1] != load]
        sig, var = learn(train)
        (t0, acc), (t1, _) = tune(train, False), tune(train, True)
        temps[load] = [round(t0, 1), round(t1, 1), round(acc, 2)]
        for f, ld, z in W:
            if ld != load:
                continue
            a, r, k = evidence(z, sig), evidence(z, sig, var), FAULTS.index(f)
            P = {"app": soft(a, 1), "real noise": soft(r, 1), "temperature": soft(a, t0), "real noise + temperature": soft(r, t1)}
            out[f"{f}{ld}"] = {w: (p.max(1), p.argmax(1) == k) for w, p in P.items()}
            out[f"{f}{ld}"]["constant"] = (np.full(len(z), acc), a.argmax(1) == k)
    return out, temps


def summary(res, pick):
    s = {}
    for w in WAYS:
        c, ok = [res[q][w][0] for q in pick], [res[q][w][1] for q in pick]
        s[w] = {"claimed": np.mean([v.mean() for v in c]), "right": np.mean([v.mean() for v in ok]), "brier": np.mean([((v - o) ** 2).mean() for v, o in zip(c, ok)]),
                "sure": np.mean([(v >= 0.8).mean() for v in c])}
        hit = [o[v >= 0.8].mean() for v, o in zip(c, ok) if (v >= 0.8).any()]
        s[w]["right_when_sure"] = np.mean(hit) if hit else np.nan
        s[w]["gap"] = s[w]["claimed"] - s[w]["right"]
    for w in WAYS:
        s[w]["brier_vs_constant"] = s[w]["brier"] - s["constant"]["brier"]
    return s


if __name__ == "__main__":
    rng, final = np.random.default_rng(0), {}
    for label, drop in (("all readings", False), ("without direct readings", True)):
        res, temps = experiment(drop)
        runs, base = sorted(res), summary(res, sorted(res))
        boot = [summary(res, list(rng.choice(runs, len(runs)))) for _ in range(2000)]
        final[label] = {"temperature_app_real_and_inner_accuracy_by_load": temps}
        print(f"\n{label}   load: [temperature app, temperature real noise, inner accuracy] {temps}")
        for w in WAYS:
            final[label][w] = {k: [round(float(v), 3)] + [round(float(x), 3) for x in np.nanpercentile([b[w][k] for b in boot], [2.5, 97.5])] for k, v in base[w].items()}
            g = final[label][w]
            print(f"  {w:26s}claimed {g['claimed'][0]:.0%} right {g['right'][0]:.0%} gap {g['gap'][0]:+.0%} [{g['gap'][1]:+.0%},{g['gap'][2]:+.0%}]  Brier {g['brier'][0]:.3f}, minus constant {g['brier_vs_constant'][0]:+.3f} [{g['brier_vs_constant'][1]:+.3f},{g['brier_vs_constant'][2]:+.3f}]  sure in {g['sure'][0]:.0%}, then right {g['right_when_sure'][0]:.0%}")
    json.dump(final, open(HERE / "results" / "confidence.json", "w"), indent=1)
