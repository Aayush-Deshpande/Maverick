"""A held fault keeps its name (reported from an ARM server, 26 Dec 2026: F23 on the 912 became "bad speed sensor" after 12 s of
wall time, about 240 simulated seconds, and a stopped engine went on collecting wrong names)."""
import pytest

from backend.runtime.engine_runtime import EngineRuntime


@pytest.fixture(scope="module", params=[0, 1003])
def held(request):
    rt = EngineRuntime("rotax_912is", seed=request.param)
    rt.calibrate()
    for _ in range(120):
        rt.tick()
    rt.inject_fault("F23", severity=1.0, ramp_sec=5)
    out = []
    for _ in range(600):
        t = rt.tick()
        out.append((t.frame.engine_state, t.hypotheses[0]["fault_id"] if t.hypotheses else None, t.status["level"]))
    return out


def test_full_oil_pressure_loss_keeps_its_name_until_the_engine_stops(held):
    running = [h for s, h, _ in held if s == "RUNNING"]
    first = running.index("F23")
    assert first < 30 and len(running) > 200                     # engine 1003 stops after 225 s, engine 0 after 345 s
    settled = running[first + 20:]                               # the first seconds of the ramp may still be undecided
    assert settled.count("F23") / len(settled) > 0.97, {h: settled.count(h) for h in set(settled)}


def test_a_stopped_engine_keeps_the_last_diagnosis_made_while_it_ran(held):
    stopped = [(h, lv) for s, h, lv in held if s == "FAILED"]
    assert stopped and {h for h, _ in stopped} == {"F23"} and {lv for _, lv in stopped} == {"NO-GO"}
