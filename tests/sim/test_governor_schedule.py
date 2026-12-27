"""D123: the propeller governor holds the speed the manual gives for the power setting, and the twin expects the same speed."""
import pytest

from backend.detect.reference import _nominal, balance_rpm
from backend.physics.engine_config import available_engines, load_engine_config
from backend.sim.atmosphere import Atmosphere
from backend.sim.plant import SimEngine

SCHEDULED = [e for e in available_engines() if load_engine_config(e).governor_schedule]


def _settled(engine_id, lever, altitude_ft):
    p = SimEngine(load_engine_config(engine_id))
    p.warm_start(lever)
    p.levers.altitude_ft = altitude_ft
    seen = []
    for i in range(1200):
        p.step(0.05)
        if i > 800:
            seen.append(p.rotor.engine_rpm)
    return seen


def test_the_scheduled_engines_are_the_two_turbocharged_rotax():
    assert SCHEDULED == ["rotax_914", "rotax_915is"]


@pytest.mark.parametrize("engine_id", SCHEDULED)
@pytest.mark.parametrize("throttle,rpm", [(67.0, 5000), (100.0, 5500), (115.0, 5800)])
def test_engine_turns_at_the_speed_of_the_manual(engine_id, throttle, rpm):
    cfg = load_engine_config(engine_id)
    lever = 100.0 * throttle / cfg.governor_schedule["lever_full_scale_pct"]
    for altitude in (0.0, 9000.0):
        seen = _settled(engine_id, lever, altitude)
        assert max(seen) - min(seen) < 30
        assert seen[-1] == pytest.approx(rpm, abs=25)


@pytest.mark.parametrize("engine_id", SCHEDULED)
def test_no_lever_position_exceeds_the_take_off_speed(engine_id):
    top = load_engine_config(engine_id).limits["rpm"]["time_limited"]["max"]
    for lever in (30.0, 60.0, 80.0, 100.0):
        assert max(_settled(engine_id, lever, 15000.0)) < top + 25


@pytest.mark.parametrize("engine_id", [e for e in available_engines() if load_engine_config(e).propeller_governor])
@pytest.mark.parametrize("lever", [15.0, 25.0, 40.0, 75.0])
def test_the_twin_expects_the_speed_the_plant_settles_at(engine_id, lever):
    """Also at low power, where the blades stand at the fine stop and the governor cannot hold its speed."""
    core, rotor = _nominal(engine_id)
    want = balance_rpm(core, rotor, lever, Atmosphere.at(5000.0), None)
    assert _settled(engine_id, lever, 5000.0)[-1] == pytest.approx(want, rel=0.03)
