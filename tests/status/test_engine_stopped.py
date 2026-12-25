"""An engine that stops in flight is NO-GO with that reason, and its speed never reads below zero."""
from types import SimpleNamespace

from backend.evaluation.tail import calibrated
from backend.physics.engine_config import load_engine_config
from backend.status.evaluator import StatusEvaluator

ENGINE = "rotax_912is"


def _stopped(ev, f):
    return any("Engine has stopped" in r.text for r in ev.evaluate(f.t, f, engine_state=f.engine_state).reasons)


def test_fuel_starvation_is_reported_as_a_stopped_engine():
    src, _ = calibrated(ENGINE, 1001)
    ev = StatusEvaluator(load_engine_config(ENGINE))
    f, _ = src.step(1.0, throttle_pct=60, altitude_ft=5000, oat_c=15)
    assert not _stopped(ev, f)
    src.apply(SimpleNamespace(fault_id="F10", cylinder=None, channel=None, severity=1.0, ramp_s=1.0, t0_s=src.now()))
    speeds = []
    for _ in range(90):
        f, _ = src.step(1.0, throttle_pct=60, altitude_ft=5000, oat_c=15)
        speeds += [f.rpm, f.prop_rpm]
    assert min(speeds) >= 0.0 and _stopped(ev, f)
    assert ev.evaluate(f.t, f, engine_state=f.engine_state).level == "NO-GO"


def test_one_dead_speed_sensor_is_not_a_stopped_engine():
    src, _ = calibrated(ENGINE, 1001)
    ev = StatusEvaluator(load_engine_config(ENGINE))
    f, _ = src.step(1.0, throttle_pct=60, altitude_ft=5000, oat_c=15)
    f.rpm = 0.0
    assert not _stopped(ev, f)
