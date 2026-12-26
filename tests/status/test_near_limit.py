"""Found by recording one radiator-blockage run (26 Dec 2026): what the app says just before and just after a limit."""
import pytest

from backend.runtime.engine_runtime import EngineRuntime


@pytest.fixture(scope="module")
def run():
    rt = EngineRuntime("rotax_914", seed=1003)
    rt.calibrate()
    rt.set_levers(throttle_pct=75, altitude_ft=12000, oat_c=5)
    for _ in range(300):
        rt.tick()
    rt.inject_fault("F21", severity=0.9, ramp_sec=300)
    out = []
    for _ in range(1500):
        t = rt.tick()
        out.append((t.frame.coolant_t, t.status["level"], {r["code"] for r in t.status["reasons"]}, t.reliability["no_limit_probability"]))
    return rt.cfg.limits["coolant_t"]["warning_high"], out


def test_a_caution_comes_before_the_limit_without_a_planned_mission(run):
    limit, out = run
    crossed = next(i for i, x in enumerate(out) if x[0] > limit)
    warned = next(i for i, x in enumerate(out) if "TIME_TO_LIMIT" in x[2])
    assert 120 <= crossed - warned, (warned, crossed)               # at least two minutes to act
    assert out[warned][1] in ("CAUTION", "NO-GO")


def test_past_the_limit_the_outlook_is_not_good_again(run):
    limit, out = run
    past = [p for c, _, codes, p in out if "LIMIT_WARNING_HIGH" in codes]
    assert past and max(past[40:]) == 0.0, max(past[40:])           # 40 s: the outlook is refreshed every 30 s
