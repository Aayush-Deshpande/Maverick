"""D108: an engine loaded from the calibration made at image build behaves exactly like one calibrated at start."""
import dataclasses

import numpy as np
import pytest

from backend.physics.engine_config import available_engines
from backend.runtime import prepared
from backend.runtime.engine_runtime import EngineRuntime
from backend.runtime.hub import RuntimeHub

ENGINES = available_engines()


def _run(rt, ticks=240):
    """Healthy, then a fault: every reading, score and diagnosis of the run."""
    out = []
    for i in range(ticks):
        if i == 60:
            rt.inject_fault("F23", severity=0.8, ramp_sec=30.0)
        t = rt.tick(heavy=i % 20 == 0)
        out.append((dataclasses.asdict(t.frame), t.detection.scores if hasattr(t.detection, "scores") else repr(t.detection), repr(t.diagnosis)))
    return out


@pytest.mark.parametrize("engine", ENGINES)
def test_loaded_engine_equals_calibrated_engine(engine, tmp_path):
    fresh = EngineRuntime(engine, seed=3, warmup_ticks=900)
    fresh.calibrate()
    prepared.save(fresh, tmp_path)
    loaded = EngineRuntime(engine, seed=3, warmup_ticks=900)
    assert prepared.load(loaded, tmp_path) and loaded.ready
    a, b = _run(fresh), _run(loaded)
    for x, y in zip(a, b, strict=True):
        np.testing.assert_equal(x, y)


def test_a_file_of_another_version_or_seed_is_never_used(tmp_path, monkeypatch):
    rt = EngineRuntime(ENGINES[0], seed=3, warmup_ticks=900)
    rt.calibrate()
    prepared.save(rt, tmp_path)
    assert not prepared.load(EngineRuntime(ENGINES[0], seed=4, warmup_ticks=900), tmp_path)
    monkeypatch.setattr(prepared, "version_key", lambda: "another")
    other = EngineRuntime(ENGINES[0], seed=3, warmup_ticks=900)
    assert not prepared.load(other, tmp_path) and not other.ready


def test_hub_uses_what_is_there_and_calibrates_the_rest(tmp_path, monkeypatch):
    first = RuntimeHub(engines=ENGINES[:2], warmup_ticks=900)
    first.calibrate_all(parallel=False)
    prepared.save(first.runtimes[ENGINES[0]], tmp_path)
    monkeypatch.setenv(prepared.PREPARED_DIR_ENV, str(tmp_path))
    calibrated = []
    real = EngineRuntime.calibrate
    monkeypatch.setattr(EngineRuntime, "calibrate", lambda self: (calibrated.append(self.engine_id), real(self))[1])
    hub = RuntimeHub(engines=ENGINES[:2], warmup_ticks=900)
    hub.calibrate_all(parallel=False)
    assert calibrated == [ENGINES[1]] and all(r.ready for r in hub.runtimes.values())
