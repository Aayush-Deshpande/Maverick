"""Injection timing on a diesel and ignition timing on a spark engine reach the screens (problem statement, section B)."""
import pytest

from backend.physics.engine_config import available_engines, load_engine_config
from backend.runtime.engine_runtime import EngineRuntime
from backend.server.state_builder import build_state


@pytest.mark.parametrize("engine", available_engines())
def test_every_engine_reports_its_combustion_timing(engine):
    rt, cfg = EngineRuntime(engine, seed=1), load_engine_config(engine)
    frame, _ = rt.source.step(1.0, throttle_pct=60.0, altitude_ft=5000.0, oat_c=10.0)
    timing = build_state(rt.ingest(frame), seq=1).timing
    assert timing.kind == ("INJECTION" if cfg.is_compression_ignition else "IGNITION")
    assert timing.nominal_btdc == (cfg.nominal_inj_timing_btdc if cfg.is_compression_ignition else cfg.nominal_ign_timing_btdc)
    assert abs(timing.value_btdc - timing.nominal_btdc) < 5.0


def test_a_timing_the_ecu_does_not_report_stays_empty():
    rt = EngineRuntime("rotax_912is", seed=1)
    frame, _ = rt.source.step(1.0, throttle_pct=60.0, altitude_ft=5000.0, oat_c=10.0)
    frame.ign_cmd = None
    assert build_state(rt.ingest(frame), seq=1).timing.value_btdc is None
