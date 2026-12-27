"""T-PRG-1 (M4-02): ramped slow faults show a time-to-limit before the limit is reached, and the true crossing time
(noise-free plant value; test-side truth only) lies inside the predicted interval in >= 80 % of the predictions."""
from types import SimpleNamespace

import numpy as np
import pytest
from scipy.stats import theilslopes

from backend.evaluation.tail import calibrated
from backend.prognose.trends import TrendTracker
from backend.status.evaluator import frame_readings

TRUE_ATTR = {"coolant_t": "coolant_c", "oil_t": "oil_c"}
RUNS = [("rotax_914", "F21", (85, 6000, 30), 1001), ("rotax_914", "F25", (85, 6000, 30), 1002),
        ("austro_ae300", "F21", (90, 6000, 30), 1002)]
RAMP_S = 1800


def _run(engine, fault, op, seed):
    src, det = calibrated(engine, seed)
    tr = TrendTracker(src.cfg.limits, det.cal.channel_names(), det.cal.sigma)
    for _ in range(300):
        f, _ = src.step(1.0, *op)
        tr.update(f.t, det.score(f).z_raw, frame_readings(f))
    src.apply(SimpleNamespace(fault_id=fault, cylinder=None, channel=None, severity=1.0, ramp_s=RAMP_S, t0_s=src.now()))
    preds, cross = [], {}
    for i in range(int(RAMP_S * 1.4)):
        f, _ = src.step(1.0, *op)
        tr.update(f.t, det.score(f).z_raw, frame_readings(f))
        for ch, attr in TRUE_ATTR.items():
            lim = (src.cfg.limits.get(ch) or {}).get("warning_high")
            if lim is not None and ch not in cross and getattr(src.last, attr) >= lim:
                cross[ch] = i
        if i % 60 == 0:
            preds += [(i, p) for p in tr.time_to_limit() if p["channel"] in TRUE_ATTR and p["channel"] not in cross]
    return cross, preds


def test_t_prg_1_time_to_limit_precedes_the_crossing_and_covers_it():
    covered = total = 0
    for engine, fault, op, seed in RUNS:
        cross, preds = _run(engine, fault, op, seed)
        assert cross, (engine, fault)                              # the scenario does reach a limit
        ch, t_cross = next(iter(cross.items()))
        before = [(i, p) for i, p in preds if p["channel"] == ch]
        assert before and before[0][0] < t_cross                   # warned before the limit
        covered += sum(i + p["low_s"] <= t_cross <= i + p["high_s"] for i, p in before)
        total += len(before)
    assert covered / total >= 0.8, (covered, total)


def test_flat_residual_gives_no_trend():
    tr = TrendTracker({"oil_t": {"warning_high": 130.0}}, ["oil_t"], [1.0])
    rng = np.random.default_rng(1)
    for k in range(400):
        tr.update(float(k), [rng.normal()], {"oil_t": 100.0 + rng.normal()})
    assert tr.time_to_limit() == []


def test_theilslopes_interval_is_the_documented_api():
    r = theilslopes([1.0, 2.0, 3.1, 4.0], [0.0, 1.0, 2.0, 3.0], alpha=0.95)
    assert r.low_slope <= r.slope <= r.high_slope
    assert r.slope == pytest.approx(1.0)


def test_slow_wander_of_a_healthy_residual_is_not_a_trend():
    """Thermal residuals wander slowly inside the noise band. The slope is statistically clear, but the reading has
    moved less than the configured number of sigmas, so nothing may be projected to a limit (T-PRG-1 follow-up)."""
    def last(total_change):
        tr = TrendTracker({"oil_t": {"warning_high": 130.0}}, ["oil_t"], [1.0])
        rng = np.random.default_rng(1001)
        for k in range(61):                                         # 10 min, one sample per 10 s
            y = total_change * k / 60 + 0.1 * rng.normal()
            tr.update(10.0 * k, [y], {"oil_t": 120.0 + y})
        return tr.time_to_limit()
    assert last(1.0) == []
    assert [p["channel"] for p in last(4.0)] == ["oil_t"]


def _filled(rng, moving, n=361):
    """An hour of samples: wandering noise on every channel, plus a real drift on the channels named in `moving`."""
    limits = {"coolant_t": {"warning_high": 120.0}, "oil_t": {"warning_high": 130.0}, "oil_p": {"warning_low": 0.8}}
    names, sigma = ["coolant_t", "oil_t", "oil_p"], np.array([0.8, 1.0, 0.05])
    base, sign = np.array([90.0, 100.0, 3.0]), np.array([1.0, 1.0, -1.0])
    tr = TrendTracker(limits, names, sigma)
    wander = np.cumsum(rng.normal(0, 0.05, (n, 3)), axis=0)
    for k in range(n):
        z = rng.normal(0, 1, 3) + wander[k] + sign * np.array([c in moving for c in names]) * 12.0 * k / n
        tr.update(10.0 * k, z, dict(zip(names, base + z * sigma)))
    return tr


@pytest.mark.parametrize("seed", range(12))
@pytest.mark.parametrize("moving", [(), ("coolant_t",), ("oil_p",), ("coolant_t", "oil_t", "oil_p")])
def test_the_early_size_check_changes_no_result(monkeypatch, seed, moving):
    tr = _filled(np.random.default_rng(seed), moving)
    fast = tr.time_to_limit()
    monkeypatch.setattr("backend.prognose.trends.median_slope", lambda y, t: float("inf"))     # never skip: as before
    assert tr._time_to_limit() == fast
    assert {d["channel"] for d in fast} >= set(moving)


def test_a_steady_engine_needs_no_confidence_interval_and_no_second_calculation(monkeypatch):
    calls = []
    monkeypatch.setattr("backend.prognose.trends.theilslopes", lambda *a, **k: calls.append(1) or theilslopes(*a, **k))
    rng = np.random.default_rng(3)
    tr = TrendTracker({"coolant_t": {"warning_high": 120.0}}, ["coolant_t"], np.array([0.8]))
    for k in range(361):
        z = rng.normal(0, 0.3)
        tr.update(10.0 * k, [z], {"coolant_t": 90.0 + 0.8 * z})
    assert tr.time_to_limit() == [] and not calls
    moving = _filled(np.random.default_rng(1), ("coolant_t",))
    first, n = moving.time_to_limit(), len(calls)
    assert n and moving.time_to_limit() == first and len(calls) == n             # same samples: not calculated again
