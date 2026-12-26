"""Question A of PLAN.md."""
import json
import sys
import warnings
from pathlib import Path

warnings.filterwarnings("ignore")
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[2])]
import numpy as np                                                                       # noqa: E402
import data                                                                              # noqa: E402
from backend.detect.detector import conformal_threshold                                 # noqa: E402
from backend.detect.scorers import FlyMagnitudeScorer, Mahalanobis, MaxAbsZ              # noqa: E402

ALPHA = 0.01


class Nearest:
    def fit(self, Z):
        self.Z = Z[:: max(1, len(Z) // 800)]
        return self

    def score(self, Z):
        return np.concatenate([np.sqrt(((b[:, None] - self.Z[None]) ** 2).sum(2)).min(1) for b in np.array_split(Z, len(Z) // 500 + 1)])


MAKE = {"fly (app)": lambda d: FlyMagnitudeScorer(d), "mahalanobis (app)": lambda d: Mahalanobis(), "largest gap (app)": lambda d: MaxAbsZ(), "nearest": lambda d: Nearest()}


def persistent(over):
    """The app's 3-of-5 rule."""
    c = np.convolve(over.astype(int), np.ones(5, int))[: len(over)]
    return c >= 3


def one(healthy, later, drop=()):
    keep = [i for i, s in enumerate(data.SENSORS) if s not in drop and healthy[:, i].std() > 0]
    H, F = healthy[:, keep], later[:, keep]
    a, b = len(H) // 2, 3 * len(H) // 4
    mu, sd = H[:a].mean(0), H[:a].std(0) + 1e-9
    z = lambda x: (x - mu) / sd                                                          # noqa: E731
    out = {}
    for name, make in MAKE.items():
        m = make(len(keep)).fit(z(H[:a]))
        t = conformal_threshold(m.score(z(H[a:b])), ALPHA)
        out[name] = [float(persistent(m.score(z(H[b:])) > t).mean()), float(persistent(m.score(z(F)) > t).mean())]
    return out


if __name__ == "__main__":
    res = {"runs": {}, "without_direct_readings": {}, "reference_control": []}
    for f, load, h, x in data.runs():
        res["runs"][f"{f}{load}"] = one(h, x)
        res["without_direct_readings"][f"{f}{load}"] = one(h, x, data.DIRECT[f])
    steps = data.steady_reference()
    for s in steps:
        res["reference_control"].append(one(s, s[3 * len(s) // 4:]))
    json.dump(res, open(HERE / "results" / "detect.json", "w"), indent=1)
    for part in ("runs", "without_direct_readings"):
        print("\n" + part, "  [false alarms on the run's last healthy quarter | detected in the fault section]")
        for k, r in res[part].items():
            print(f"  {k:5s}", " ".join(f"{n.split()[0][:7]:8s}{100 * v[0]:3.0f} |{100 * v[1]:4.0f}  " for n, v in r.items()))
        print("  mean ", " ".join(f"{n.split()[0][:7]:8s}{100 * np.mean([r[n][0] for r in res[part].values()]):3.0f} |{100 * np.mean([r[n][1] for r in res[part].values()]):4.0f}  " for n in MAKE))
    print("\nhealthy reference steps", len(steps), "alarm rate:", {n: f"{100 * np.mean([r[n][0] for r in res['reference_control']]):.0f} %" for n in MAKE})
