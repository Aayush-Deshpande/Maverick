"""A repaired engine that is still hot (or cold) from the fault is healthy: nothing may be named while it returns to normal. Found 27 Dec
2026 in the browser: F20 stayed named for four minutes on the VRDE after it had been cleared, and F13 appeared on the AE300."""
import pytest

from backend.runtime.engine_runtime import EngineRuntime


@pytest.mark.parametrize("engine,fault,cylinder", [("vrde_jayem_2_2l", "F20", None), ("austro_ae300", "F08", 2), ("rotax_914", "F21", None),
                                                   ("rotax_912is", "F25", None), ("rotax_915is", "F20", None)])
def test_nothing_is_named_after_a_fault_is_cleared(engine, fault, cylinder):
    rt = EngineRuntime(engine, seed=1001)
    rt.calibrate()
    for _ in range(100):
        rt.tick()
    rt.inject_fault(fault, cylinder=cylinder, severity=1.0, ramp_sec=5)
    named = [rt.tick() for _ in range(240)]
    assert any(t.hypotheses and t.hypotheses[0]["fault_id"] == fault for t in named)
    rt.clear_faults()
    after = [rt.tick() for _ in range(600)]
    wrong = [(i, h["fault_id"]) for i, t in enumerate(after) for h in t.hypotheses[:1] if h["fault_id"] and h["posterior"] >= 0.5]
    assert len(wrong) <= 6, f"{len(wrong)} s named, first {wrong[:3]}"          # 1 %: chance alarms are allowed, a cool-down is not
