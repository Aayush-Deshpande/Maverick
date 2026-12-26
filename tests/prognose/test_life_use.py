"""D97: life use per part from published laws; each cylinder on its own sensor; faults reach the parts they stress."""
import copy

import pytest

from backend.faults.registry import load_fault_registry
from backend.mission.outlook import MissionOutlook, settings, stressed_parts
from backend.mission.reliability import ISR_18H_PROFILE
from backend.physics.engine_config import available_engines, load_engine_config
from backend.prognose.life_use import head_cycles, oil_rate, turbine_rate
from backend.runtime.engine_runtime import EngineRuntime


@pytest.fixture(scope="module")
def healthy():
    rt = EngineRuntime("rotax_914", seed=1001)
    rt.calibrate()
    for _ in range(60):
        rt.tick()
    return rt


def rates(rt):
    return {p["part"]: p["rate"] for p in rt.life_use.as_list()}


def run(rt, fault=None, n=500, **kw):
    rt = copy.deepcopy(rt, {id(rt._lock): rt._lock, id(rt._heavy_lock): rt._heavy_lock})
    rt.set_levers(throttle_pct=85)
    if fault:
        rt.inject_fault(fault, ramp_sec=60, **kw)
    for _ in range(n):
        t = rt.tick()
    return rt, t


def test_published_laws_give_the_published_behaviour():
    assert 2.0 < oil_rate(110, 100) < 2.8                       # 110.5 kJ/mol: about 2.5 times per 10 C near 100 C
    assert oil_rate(100, 100) == pytest.approx(1.0)
    assert 3.0 < turbine_rate(775, 750) < 5.0
    assert turbine_rate(500, 480) is None                       # colder than any creep test: no data, not "no wear"
    assert head_cycles(150) < head_cycles(80)


def test_a_healthy_engine_is_used_at_the_normal_rate(healthy):
    rt, t = run(healthy)
    seen = [r for r in rates(rt).values() if r is not None]
    assert seen and all(0.6 < r < 1.7 for r in seen), rates(rt)
    assert t.reliability["no_limit_probability"] > 0.99 and t.reliability["stressed_parts"] == []


def test_coolant_loss_uses_up_the_heads_and_lowers_the_outlook(healthy):
    rt, t = run(healthy, "F20", severity=0.8)
    r = rates(rt)
    assert min(r[f"cylinder_head_{i}"] for i in (1, 2, 3, 4)) > 2.0, r
    assert "cylinder_head_1" in {p["part"] for p in t.reliability["stressed_parts"]}


def test_oil_cooler_blockage_uses_up_the_oil_first(healthy):
    rt, t = run(healthy, "F25", severity=0.8)
    assert rt.life_use.as_list()[0]["part"] == "oil" and rates(rt)["oil"] > 1.5, rates(rt)


def test_one_hot_cylinder_does_not_age_the_others(healthy):
    rt, _ = run(healthy, "F19", cylinder=3, severity=1.0)
    r = rates(rt)
    assert r["cylinder_head_3"] > 1.2 * max(r[f"cylinder_head_{i}"] for i in (1, 2, 4)), r


def test_a_stopped_engine_is_not_used(healthy):
    rt, _ = run(healthy, n=5)
    rt.engine_command("STOP")
    for _ in range(120):
        rt.tick()
    assert set(rates(rt).values()) == {None}


def test_a_quarantined_sensor_gives_no_life_use(healthy):
    rt, _ = run(healthy, n=5)
    rt.sensor_fdi.quarantine("cht_2")
    for _ in range(6):
        rt.tick()
    assert rates(rt)["cylinder_head_2"] is None and rates(rt)["cylinder_head_1"] is not None


def test_every_engine_fault_names_the_parts_it_stresses():
    table = settings()["stressed_parts"]["value"]
    reg = load_fault_registry()
    for e in available_engines():
        for f in reg.applicable(load_engine_config(e)):
            if f.kind == "PHYSICAL":
                assert table[f.id]["parts"] and table[f.id]["mechanism"], f.id


def test_a_cylinder_fault_names_only_its_own_cylinder():
    h = {"fault_id": "F19", "kind": "PROCESS", "posterior": 0.9, "cylinder": 3, "severity": 1.0}
    assert [p["part"] for p in stressed_parts([h], 4, 0.7)] == ["cylinder_head_3"]
    assert stressed_parts([{**h, "posterior": 0.5}], 4, 0.7) == []
    assert stressed_parts([{**h, "kind": "SENSOR", "fault_id": "S02"}], 4, 0.7) == []


def test_outlook_follows_evidence():
    o = MissionOutlook("BRP-Rotax", seed=1)
    assert o.assess(ISR_18H_PROFILE, [], [], 2000)["no_limit_probability"] == 1.0
    near = o.assess(ISR_18H_PROFILE, [{"channel": "oil_t", "time_to_limit_s": 7200, "low_s": 5400, "high_s": 10800}], [], 2000)
    assert near["no_limit_probability"] < 0.05 and near["limiting_component"] == "limit:oil_t"
    assert near["mission_reliability"] is None                                # the average engine is not heading for a limit


def test_survival_uses_the_published_rotax_rate_and_nothing_else():
    """ATSB AR-2013-107: 87 events, 1.56 per 10,000 h. 18 h: exp(-0.002808) = 0.9972; Poisson range of 87 events."""
    r = MissionOutlook("BRP-Rotax").assess(ISR_18H_PROFILE, [], [], 500)
    assert r["mission_reliability"] == pytest.approx(0.9972, abs=1e-4) and "ATSB" in r["mission_reliability_basis"]
    assert r["mission_reliability_low"] == pytest.approx(0.99654, abs=1e-4) and r["mission_reliability_high"] == pytest.approx(0.99775, abs=1e-4)
    fault = [{"part": "radiator", "fault_id": "F21", "mechanism": "x", "posterior": 0.9, "severity": 1.0}]
    assert MissionOutlook("BRP-Rotax").assess(ISR_18H_PROFILE, [], fault, 500)["mission_reliability"] is None


@pytest.mark.parametrize("engine_id", available_engines())
def test_a_rate_is_only_used_for_the_engines_it_was_published_for(engine_id):
    m = load_engine_config(engine_id).manufacturer
    r = MissionOutlook(m).assess(ISR_18H_PROFILE, [], [], 500)
    assert (r["mission_reliability"] is not None) == (m == "BRP-Rotax") and r["mission_reliability_basis"]
