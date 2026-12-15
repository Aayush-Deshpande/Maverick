"""Inject anywhere, same answer everywhere: the shared focus engine and the Tactical GCS feed on the one v1 runtime.

- PUT /api/v1/focus moves hub.selected; /ws/v1 pushes {"type": "focus"} to every client; the legacy /api/state
  (Tactical GCS) follows the focus engine instead of a fixed legacy engine.
- A fault injected through the Tactical GCS command (/api/control, registry fault_code) is the same active fault the
  v1 API reports, and the reverse.
- The Tactical GCS health index and diagnosis never read the injected-fault list (P Part 0 rule 4).
"""
import pytest
from fastapi.testclient import TestClient

import backend.server.api_v1 as api_v1
import backend.server.security as security
from backend.runtime.hub import RuntimeHub, load_runtime_settings
from backend.server.main import app

SEC = load_runtime_settings()["security"]
ENGINES = ["rotax_912is", "austro_ae300"]          # one spark, one diesel engine


@pytest.fixture(scope="module")
def client():
    hub = RuntimeHub(engines=ENGINES)
    hub.calibrate_all(parallel=False)
    hub.tick_all(force_all=True)
    api_v1._services = api_v1.Services(hub)
    with TestClient(app) as c:
        c.hub = hub
        yield c
    api_v1._services = None


@pytest.fixture(autouse=True)
def fresh_limits(monkeypatch):
    monkeypatch.setattr(security, "RATE_LIMITER", security.RateLimiter(**SEC["command_rate_limit"]))
    monkeypatch.delenv(SEC["token_env"], raising=False)


def _legacy(client):
    client.hub.tick_all(force_all=True)
    r = client.get("/api/state")
    assert r.status_code == 200
    return r.json()


def test_focus_moves_the_tactical_feed_and_is_pushed_on_the_socket(client):
    for engine in ENGINES:
        assert client.put("/api/v1/focus", json={"engine_id": engine}).status_code == 200
        assert client.get("/api/v1/focus").json()["engine_id"] == engine
        assert _legacy(client)["engine_id"] == engine
    with client.websocket_connect("/ws/v1") as ws:
        ws.send_json({"subscribe": ENGINES[0]})
        seen = [ws.receive_json() for _ in range(3)]
    assert {"type": "focus", "engine_id": ENGINES[-1]} in seen


def test_unknown_focus_engine_is_rejected(client):
    assert client.put("/api/v1/focus", json={"engine_id": "no_such_engine"}).status_code == 404
    assert client.put("/api/v1/focus", json={"engine_id": ENGINES[0], "extra": 1}).status_code == 422


def test_tactical_injection_is_the_v1_active_fault_and_back(client):
    engine = ENGINES[1]                                  # the diesel: no legacy id maps there for most faults
    client.put("/api/v1/focus", json={"engine_id": engine})
    r = client.post("/api/control", json={"action": "SET_FAULT", "fault_code": "F23", "severity": 0.9})
    assert r.status_code == 200, r.text
    v1 = client.get(f"/api/v1/engines/{engine}/faults").json()["active"]
    assert [f["fault_id"] for f in v1] == ["F23"]
    assert [f["fault_id"] for f in _legacy(client)["active_faults"]] == ["F23"]
    client.delete(f"/api/v1/engines/{engine}/faults")
    assert _legacy(client)["active_faults"] == []
    # the reverse direction: injected on the v1 API, visible in the Tactical GCS feed
    assert client.post(f"/api/v1/engines/{engine}/faults", json={"fault_id": "F20"}).status_code == 200
    assert [f["fault_id"] for f in _legacy(client)["active_faults"]] == ["F20"]
    client.delete(f"/api/v1/engines/{engine}/faults")


def test_fault_code_scope_is_checked_like_the_v1_api(client):
    client.put("/api/v1/focus", json={"engine_id": ENGINES[1]})
    r = client.post("/api/control", json={"action": "SET_FAULT", "fault_code": "F01", "cylinder": 1})
    assert r.status_code == 422                           # spark misfire does not apply to a diesel
    assert client.get(f"/api/v1/engines/{ENGINES[1]}/faults").json()["active"] == []


def test_tactical_health_and_diagnosis_never_read_the_injected_list(client):
    engine = ENGINES[0]
    client.put("/api/v1/focus", json={"engine_id": engine})
    before = _legacy(client)["analytics"]
    assert client.post(f"/api/v1/engines/{engine}/faults", json={"fault_id": "F23", "ramp_s": 600}).status_code == 200
    after = _legacy(client)["analytics"]                  # one tick later: the slow ramp has not moved any reading
    assert after["health_index"] == before["health_index"]
    assert after["diagnosed_fault_code"] is None and after["diagnosed_fault_id"] is None
    client.delete(f"/api/v1/engines/{engine}/faults")


def test_missing_values_are_null_not_invented(client):
    a = _legacy(client)["analytics"]
    for key in ("rul_p10_hours", "anomaly_score", "health_index"):
        assert key in a
        assert a[key] is None or isinstance(a[key], (int, float))
    assert a["rul_p10_hours"] != 48.0                     # the old invented fallback
