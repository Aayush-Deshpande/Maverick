"""Question D of PLAN.md: five ways to handle slow healthy drift, and whether they learn a slow fault as normal."""
import bisect
import json
import math
import os
import sys
import warnings
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
warnings.filterwarnings("ignore")
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[2])]
import numpy as np                                                                       # noqa: E402
import data                                                                              # noqa: E402
from detect import ALPHA, MAKE, persistent                                               # noqa: E402
from backend.detect.detector import conformal_threshold                                 # noqa: E402

MIN, BLOCK = 30, 150                 # samples in 1 and in 5 minutes (one every 2 s)
STEP, FOLLOW_MIN = 0.005, 30         # Gibbs and Candes 2021; PLAN.md
WAYS = ("fixed", "wider noise", "adaptive threshold", "following", "following with a limit")
HOURS = (1, 4, 16, 64)


def block_means(z):
    return np.array([b.mean(0) for b in np.array_split(z, max(2, len(z) // BLOCK))])


class Monitor:
    """Fitted on `fit`, threshold set on `cal` (which comes right after it), then run over anything later."""

    def __init__(self, name, way, fit, cal):
        self.way, self.mu, self.sd = way, fit.mean(0), fit.std(0) + 1e-9
        z = (fit - self.mu) / self.sd
        moved = np.ptp(block_means(z), 0)
        if way == "wider noise":
            self.sd = self.sd * np.sqrt(1 + moved ** 2)
            z = (fit - self.mu) / self.sd
        self.limit = moved if way == "following with a limit" else np.full(z.shape[1], np.inf)
        self.m, self.base = MAKE[name](z.shape[1]).fit(z), np.zeros(z.shape[1])
        zc = (cal - self.mu) / self.sd
        s = self._follow(zc, None) if way.startswith("following") else self.m.score(zc)
        self.t, self.recent = conformal_threshold(s, ALPHA), list(s)

    def _follow(self, z, t):
        """Scores against a moving normal value; with a threshold t, the normal value waits while there is an alarm."""
        gain, out, tail = 1 - math.exp(-1 / FOLLOW_MIN), [], np.zeros(4, bool)
        for c in np.array_split(z, max(1, len(z) // MIN)):
            s = self.m.score(c - self.base)
            out.append(s)
            if t is not None:
                over = np.r_[tail, s > t]
                tail = over[-4:]
                if persistent(over)[4:].any():
                    continue
            self.base = np.clip(self.base + gain * (c.mean(0) - self.base), -self.limit, self.limit)
        return np.concatenate(out)

    def _adaptive(self, s):
        a, window, order, over = ALPHA, list(self.recent), sorted(self.recent), np.zeros(len(s), bool)
        n = len(window)
        for i, v in enumerate(s):
            k = math.ceil((n + 1) * (1 - a))
            t = math.inf if k > n else order[max(k, 1) - 1]
            over[i] = v > t
            a += STEP * (ALPHA - over[i])
            order.pop(bisect.bisect_left(order, window[i]))                              # window grows at its end, oldest leaves
            bisect.insort(order, v)
            window.append(v)
        return over

    def alarms(self, x):
        z = (x - self.mu) / self.sd
        if self.way.startswith("following"):
            return persistent(self._follow(z, self.t) > self.t)
        s = self.m.score(z)
        return persistent(self._adaptive(s) if self.way == "adaptive threshold" else s > self.t)


def split(h):
    a, b = len(h) // 2, 3 * len(h) // 4
    return h[:a], h[a:b], h[b:]


def lasting(alarm):
    """First sample at which the alarm was on for at least 80 % of the last 5 minutes, or None."""
    c = np.cumsum(np.r_[0, alarm.astype(int)])
    hit = np.flatnonzero(c[BLOCK:] - c[:-BLOCK] >= 0.8 * BLOCK)
    return int(hit[0]) + BLOCK if len(hit) else None


def one_run(job):
    key, h, x, slow = job
    keep = h.std(0) > 0
    h = h[:, keep]
    out = {"false": {}, "found": {}, "slow": {}, "slow_no_fault": {}}
    fit, cal, last = split(h)
    if slow:
        x = x[:, keep]
        tt = np.linspace(-1, 1, len(h))[:, None]
        flat = h - tt * ((tt * (h - h.mean(0))).sum(0) / (tt ** 2).sum())                # steady trend removed
        pattern = x[len(x) // 2:].mean(0) - h.mean(0)
        f2, c2, l2 = split(flat)
        late = np.vstack([c2, l2])
        rng = np.random.default_rng(1000 + sum(map(ord, key)))
        starts = rng.integers(0, len(late) - BLOCK, HOURS[-1] * 3600 // 2 // BLOCK)
        noise = np.vstack([late[s:s + BLOCK] for s in starts])
    for name in MAKE:
        for way in WAYS:
            k = f"{name}|{way}"
            m = Monitor(name, way, fit, cal)
            both = m.alarms(np.vstack([last, x]) if slow else last)                      # one continuous record
            out["false"][k] = float(both[: len(last)].mean())
            if not slow:
                continue
            out["found"][k] = float(both[len(last):].mean())
            if name == "nearest":
                continue
            at = lasting(Monitor(name, way, f2, c2).alarms(noise))
            out["slow_no_fault"][k] = None if at is None else at / 1800                  # hours to a lasting false alarm
            for hrs in HOURS:
                n = hrs * 1800
                at = lasting(Monitor(name, way, f2, c2).alarms(noise[:n] + np.linspace(0, 1, n)[:, None] * pattern))
                out["slow"][f"{k}|{hrs}"] = None if at is None else at / n
    return key, out


if __name__ == "__main__":
    jobs = [(f"{f}{ld}", h, x, True) for f, ld, h, x in data.runs()] + [(f"step{i}", s, None, False) for i, s in enumerate(data.steady_reference())]
    with ProcessPoolExecutor(6) as pool:
        res = dict(pool.map(one_run, jobs))
    json.dump(res, open(HERE / "results" / "drift.json", "w"), indent=1)
    R, S = [v for k, v in res.items() if not k.startswith("step")], [v for k, v in res.items() if k.startswith("step")]
    for name in MAKE:
        print(f"\n{name}\n  {'':24s}false: runs  steps | found | lasting false alarm in 64 h | slow fault missed (median size at alarm) after " + ", ".join(f"{h} h" for h in HOURS))
        for way in WAYS:
            k = f"{name}|{way}"
            line = f"  {way:24s}{100 * np.mean([r['false'][k] for r in R]):9.0f}  {100 * np.mean([r['false'][k] for r in S]):5.0f} | {100 * np.mean([r['found'][k] for r in R]):5.0f} |"
            if name != "nearest":
                line += f" {sum(r['slow_no_fault'][k] is not None for r in R):3d} of 13 |"
                for hrs in HOURS:
                    v = [r["slow"][f"{k}|{hrs}"] for r in R]
                    got = [q for q in v if q is not None]
                    line += f"  {len(v) - len(got):2d} ({np.median(got) if got else float('nan'):.0%})"
            print(line)
