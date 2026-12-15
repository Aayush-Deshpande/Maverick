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
