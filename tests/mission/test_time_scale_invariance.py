"""T-MIS-2 (M5-03): detection, status, diagnosis and RUL run on simulated time only, so the speed the simulation is
played at cannot change them. Two identical runtimes run the same fault at the same simulated time; in the second
every wall clock (time.time, perf_counter, monotonic) runs 20x faster. The published results per simulated second
must be identical (within one tick: here exactly). Evidence class SIMULATION."""
import time

import pytest

from backend.runtime.hub import RuntimeHub

ENGINE = "rotax_912is"
FAULT, SEVERITY, RAMP_S = "F23", 1.0, 5.0
WARM, AFTER = 20, 240                                  # ticks before and after the injection


def _sim_only(x):
    """Drop wall-clock audit stamps (*wall: when the adaptive baseline accepted a reference, kept beside its sim_t)."""
    if isinstance(x, dict):
        return {k: _sim_only(v) for k, v in x.items() if not k.endswith("wall")}
    if isinstance(x, list):
        return [_sim_only(v) for v in x]
    return x


def _run(monkeypatch, speed: float):
    if speed != 1.0:
        t0 = {f: getattr(time, f)() for f in ("time", "perf_counter", "monotonic")}
        real = {f: getattr(time, f) for f in t0}
        for f in t0:
            monkeypatch.setattr(time, f, lambda f=f: t0[f] + (real[f]() - t0[f]) * speed)
    hub = RuntimeHub(engines=[ENGINE])
    hub.calibrate_all(parallel=False)
    rt = hub.runtimes[ENGINE]
    out = []
    for k in range(WARM + AFTER):
        if k == WARM:
            rt.inject_fault(FAULT, severity=SEVERITY, ramp_sec=RAMP_S)
        tick = hub.tick_all(force_all=True)[ENGINE]
        top = (tick.hypotheses or [{}])[0]
        out.append((round(tick.frame.t, 6), bool(tick.detection and tick.detection.confirmed),
                    (tick.status or {}).get("level"), top.get("fault_id"), round(top.get("posterior", 0.0), 6),
                    repr(_sim_only(tick.prognostics))))                    # damage, time-to-limit, RUL
    monkeypatch.undo()
    return out


def test_results_per_simulated_second_do_not_depend_on_playback_speed(monkeypatch):
    base = _run(monkeypatch, 1.0)
    fast = _run(monkeypatch, 20.0)
    assert any(r[1] for r in base), "the fault was never detected: the comparison would be empty"
    assert any(r[3] == FAULT for r in base), "the fault was never isolated: the comparison would be empty"
    assert any(r[5] != "None" for r in base), "no prognostics were published: the comparison would be empty"
    diffs = [(a, b) for a, b in zip(base, fast) if a != b]
    assert not diffs, diffs[:3]
