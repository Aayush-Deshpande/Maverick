"""Phase 7B benchmark: our RUL model (backend/prognose/rul_model.ConformalRUL: gradient-boosted trees + split-conformal
95 % interval, D18) on NASA C-MAPSS FD001-FD004, official test sets. Evidence class PUBLIC_PROXY (a turbofan
simulation, not our engines): it shows the METHOD works on a public run-to-failure benchmark, not field accuracy.

Protocol: training units split 80 % fit / 20 % conformal calibration (whole units, seeds 0-4); sensors z-normalised
per operating condition (condition = rounded settings, as the dataset readme describes six conditions for FD002/4);
features = the normalised sensors averaged over the last WINDOW cycles plus the cycle count; target RUL capped at
RUL_CAP (piecewise-linear target, Heimes 2008). Scored at each test unit's last cycle against RUL_FDxxx.txt.
Null control: predict the training mean of the capped RUL. Metrics: RMSE, NASA score (Saxena et al. 2008:
sum exp(-d/13)-1 for early, exp(d/10)-1 for late predictions, d = predicted - true), and empirical coverage of the
95 % interval (against the capped truth, which is what the model is trained to predict).

Usage: python scripts/verify/bench_cmapss.py [out.md]
"""
import datetime as dt
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from backend.datasets.real import evidence_class  # noqa: E402
from backend.datasets.real.cmapss import load  # noqa: E402
from backend.prognose.rul_model import ConformalRUL  # noqa: E402

RUL_CAP = 125          # piecewise-linear RUL target (Heimes 2008, common C-MAPSS practice)
WINDOW = 10            # cycles averaged per feature
SEEDS = range(5)


def _conditions(rows):
    return [tuple(k) for k in np.column_stack([rows[:, 2].round(0), rows[:, 3].round(2), rows[:, 4].round(0)])]


def _features(rows, stats, keep):
    cond = _conditions(rows)
    s = rows[:, 5:].copy()
    for c, (mu, sd) in stats.items():
        m = np.array([k == c for k in cond])
        s[m] = (s[m] - mu) / sd
    s = s[:, keep]
    out = np.empty((len(rows), s.shape[1] + 1))
    for u in np.unique(rows[:, 0]):
        idx = np.where(rows[:, 0] == u)[0]
        cs = np.cumsum(s[idx], axis=0)
        n = np.arange(1, len(idx) + 1)[:, None]
        lagged = np.vstack([np.zeros((WINDOW, s.shape[1])), cs[:-WINDOW]]) if len(idx) > WINDOW else np.zeros_like(cs)
        lagged = lagged[: len(idx)]
        out[idx, :-1] = (cs - lagged) / np.minimum(n, WINDOW)
        out[idx, -1] = rows[idx, 1]
    return out


def _nasa(d):
    return float(np.sum(np.where(d < 0, np.exp(-d / 13.0) - 1, np.exp(d / 10.0) - 1)))


def run(subset):
    d = load(subset)
    tr, te = d["train"], d["test"]
    cond = _conditions(tr)
    stats = {}
    for c in set(cond):
        m = np.array([k == c for k in cond])
        stats[c] = (tr[m, 5:].mean(axis=0), np.maximum(tr[m, 5:].std(axis=0), 1e-9))
    keep = np.where(np.array([np.std(tr[np.array([k == c for k in cond]), 5:], axis=0) for c in stats]).max(axis=0) > 1e-6)[0]
    Xtr, Xte = _features(tr, stats, keep), _features(te, stats, keep)
    y = np.minimum(d["train_rul"], RUL_CAP)
    last = np.array([np.where(te[:, 0] == u)[0][-1] for u in np.unique(te[:, 0])])
    truth = d["test_rul"]
    res = []
    for seed in SEEDS:
        units = np.unique(tr[:, 0])
        rng = np.random.default_rng(seed)
        cal_u = set(rng.choice(units, size=len(units) // 5, replace=False))
        cal = np.array([u in cal_u for u in tr[:, 0]])
        m = ConformalRUL(alpha=0.05, random_state=seed).fit(Xtr[~cal], y[~cal])
        m.calibrate(Xtr[cal], y[cal], tr[cal, 0])
        p = m.predict(Xte[last])
        cap_truth = np.minimum(truth, RUL_CAP)
        base = np.full(len(truth), y[~cal].mean())
        res.append({"rmse": float(np.sqrt(np.mean((p.point - truth) ** 2))), "nasa": _nasa(p.point - truth),
                    "cover": float(np.mean((cap_truth >= p.lower) & (cap_truth <= p.upper))),
                    "width": float(np.mean(p.upper - p.lower)),
                    "b_rmse": float(np.sqrt(np.mean((base - truth) ** 2))), "b_nasa": _nasa(base - truth)})
    agg = {k: (np.mean([r[k] for r in res]), np.std([r[k] for r in res])) for k in res[0]}
    return len(truth), agg


def main():
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("docs/verification") / f"bench_cmapss_{dt.date.today()}.md"
    lines = [f"# C-MAPSS RUL benchmark ({dt.date.today()})", "",
             f"Evidence class: **{evidence_class('cmapss')}** (public turbofan simulation; shows the method, not field "
             "accuracy on our engines). Script: `scripts/verify/bench_cmapss.py` (protocol in its docstring). "
             f"Seeds {list(SEEDS)}; mean +- std over seeds. Lower RMSE / NASA score is better.", "",
             "| Subset | Test units | Model RMSE | Baseline RMSE | Model NASA score | Baseline NASA score | 95 % interval coverage | Mean interval width |",
             "|---|---|---|---|---|---|---|---|"]
    for sub in ("FD001", "FD002", "FD003", "FD004"):
        n, a = run(sub)
        f = lambda k, p=1: f"{a[k][0]:.{p}f} +- {a[k][1]:.{p}f}"
        lines.append(f"| {sub} | {n} | {f('rmse')} | {f('b_rmse')} | {f('nasa', 0)} | {f('b_nasa', 0)} | "
                     f"{a['cover'][0] * 100:.1f} % +- {a['cover'][1] * 100:.1f} | {f('width')} |")
        print(lines[-1], flush=True)
    lines += ["", "Baseline (null control): constant prediction = training mean of the capped RUL.",
              f"RMSE and NASA score against the true RUL; coverage against the capped truth (cap {RUL_CAP} cycles), "
              "the quantity the model predicts."]
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("wrote", out)


if __name__ == "__main__":
    main()
