"""M8-01 / T-OPS-1: Production operational endpoints (/health, /ready, /api/v1/health, /api/v1/ready)."""

import time

import pytest
from fastapi.testclient import TestClient

from backend.server.main import app


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c


def _wait_ready(client, path, timeout_s=240.0):
    """D74: readiness is 503 while the engines calibrate, then 200."""
    deadline = time.time() + timeout_s
    while True:
        res = client.get(path)
        if res.status_code == 200 or time.time() > deadline:
            return res
        assert res.status_code == 503 and "Calibrating" in res.json()["detail"]
        time.sleep(1.0)


def test_root_liveness_and_readiness_probes(client):
    res_health = client.get("/health")
    assert res_health.status_code == 200
    data_health = res_health.json()
    assert data_health["status"] == "UP"
    assert data_health["ready"] is True
    assert data_health["loop_frequency_hz"] == 20.0

    res_ready = _wait_ready(client, "/ready")
    assert res_ready.status_code == 200
    data_ready = res_ready.json()
    assert data_ready["ready"] is True
    assert data_ready["total_engines"] >= 5


def test_v1_health_and_ready(client):
    res_h = client.get("/api/v1/health")
    assert res_h.status_code == 200
    assert res_h.json()["status"] == "UP"

    res_r = _wait_ready(client, "/api/v1/ready")
    assert res_r.status_code == 200
    assert res_r.json()["ready"] is True


def test_the_health_path_of_the_live_host_still_answers():
    """The live Render service was created with healthCheckPath /api/health; a 404 there fails the first deploy."""
    from fastapi.testclient import TestClient
    from backend.server.main import app
    r = TestClient(app).get("/api/health")
    assert r.status_code == 200


def test_selecting_an_engine_does_not_disturb_the_live_detector():
    """The tier-1 readout is trained in the background while the engine ticks. The calibration carries the thermal
    reference in time, so training on the live object made healthy engines alarm after every first selection."""
    from backend.runtime.engine_runtime import EngineRuntime
    rt = EngineRuntime("rotax_912is", seed=1, warmup_ticks=600)
    rt.calibrate()
    live = rt.detector.cal.reference
    before = live.last_t                                      # the reference's clock moves with every frame it sees
    rt.ensure_heavy()
    assert rt.heavy_ready and before is not None and live.last_t == before


def test_manual_index_is_built_once_when_two_requests_arrive_together(monkeypatch):
    import threading
    import time
    from backend.knowledge import manual_index as mi
    built = []
    monkeypatch.setattr(mi, "_index", None)
    monkeypatch.setattr(mi.ManualIndex, "load", classmethod(lambda cls: (time.sleep(0.2), built.append(1), object())[2]))
    ts = [threading.Thread(target=mi.manual_index) for _ in range(4)]
    [t.start() for t in ts]
    [t.join() for t in ts]
    assert len(built) == 1
