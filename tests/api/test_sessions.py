"""Phase 4: private simulation per visitor (ANUMAAN_ISOLATION=session). A fault, a lever, the focus engine or a work
order in one session never shows in another; the same session id (the visitor's own phone) joins the same simulation;
the base hub's calibrated runtimes are templates that no session mutates; above max_sessions a new visitor is told
the server is at capacity. Shared mode (laptop, LAN, tunnel) is unchanged: every other API test runs in it."""
import pytest
from fastapi.testclient import TestClient

import backend.server.api_v1 as api_v1
import backend.server.security as security
from backend.runtime.hub import RuntimeHub, load_runtime_settings
from backend.runtime.sessions import SESSION_HEADER, SessionRegistry
from backend.server.main import app

SEC = load_runtime_settings()["security"]
ENGINES = ["rotax_912is", "rotax_914"]
E = ENGINES[0]
A, B = "visitor-aaaa-1111", "visitor-bbbb-2222"


@pytest.fixture(scope="module")
def base():
    hub = RuntimeHub(engines=ENGINES)
    hub.calibrate_all(parallel=False)
    return hub


@pytest.fixture()
def client(base, monkeypatch):
    monkeypatch.setenv("ANUMAAN_ISOLATION", "session")
    monkeypatch.setattr(security, "RATE_LIMITER", security.RateLimiter(max_commands=1000, window_s=1.0))
    monkeypatch.delenv(SEC["token_env"], raising=False)
    api_v1._services = api_v1.Services(base)
    api_v1._SESSIONS = SessionRegistry(base, lambda hub, store: api_v1.Services(hub, store), max_sessions=2,
                                       idle_evict_s=3600)
    with TestClient(app) as c:
        c.base = base
        yield c
    for sid in list(api_v1._SESSIONS.sessions):
        api_v1._SESSIONS.drop(sid)
    api_v1._SESSIONS = None
    api_v1._services = None


def h(sid):
    return {SESSION_HEADER: sid}


def tick(client, n=3):
    for _ in range(n):
        api_v1._SESSIONS.tick_all()


def test_a_session_is_required_and_validated(client):
    r = client.get(f"/api/v1/engines/{E}/state")
    assert r.status_code == 400 and r.json()["detail"]["code"] == "SESSION_REQUIRED"
    assert client.get(f"/api/v1/engines/{E}/faults", headers=h("../../etc")).status_code == 400
    assert client.get("/health").status_code == 200 and client.get("/ready").status_code == 200   # probes stay open


def test_a_fault_in_one_session_never_reaches_another(client):
    assert client.post(f"/api/v1/engines/{E}/faults", json={"fault_id": "F23"}, headers=h(A)).status_code == 200
    tick(client)
    a = client.get(f"/api/v1/engines/{E}/state", headers=h(A)).json()
    client.get(f"/api/v1/engines/{E}/faults", headers=h(B))      # B exists; its clone ticks with the next tick
    tick(client)
    b = client.get(f"/api/v1/engines/{E}/state", headers=h(B))
    assert [f["fault_id"] for f in a["active_faults"]] == ["F23"]
    assert b.status_code in (200, 503)                   # B's clone may have no tick yet on its first read
    assert client.get(f"/api/v1/engines/{E}/faults", headers=h(B)).json()["active"] == []
    # the template the sessions were cloned from is untouched
    assert client.base.runtimes[E] is not api_v1._SESSIONS.sessions[A].hub.runtimes[E]
    assert api_v1._services.channel(E).manager.active() == []


def test_the_same_session_id_joins_the_same_simulation(client):        # the visitor's phone (QR carries the id)
    client.post(f"/api/v1/engines/{E}/faults", json={"fault_id": "F23"}, headers=h(A))
    with TestClient(app) as phone:
        assert [f["fault_id"] for f in phone.get(f"/api/v1/engines/{E}/faults", headers=h(A)).json()["active"]] == ["F23"]


def test_levers_and_focus_are_per_session(client):
    client.post(f"/api/v1/engines/{E}/levers", json={"throttle_pct": 33}, headers=h(A))
    client.post(f"/api/v1/engines/{E}/levers", json={"throttle_pct": 88}, headers=h(B))
    reg = api_v1._SESSIONS.sessions
    assert reg[A].hub.runtimes[E].levers.throttle_target == 33 and reg[B].hub.runtimes[E].levers.throttle_target == 88
    assert client.put("/api/v1/focus", json={"engine_id": ENGINES[1]}, headers=h(A)).status_code == 200
    assert client.get("/api/v1/focus", headers=h(A)).json()["engine_id"] == ENGINES[1]
    assert client.get("/api/v1/focus", headers=h(B)).json()["engine_id"] == E


def test_only_touched_engines_are_cloned(client):
    client.get(f"/api/v1/engines/{E}/faults", headers=h(A))
    assert set(api_v1._SESSIONS.sessions[A].hub.runtimes.cloned) == {E}
    assert len(client.get("/api/v1/engines", headers=h(A)).json()["engines"]) == len(ENGINES)     # listing clones none
    assert set(api_v1._SESSIONS.sessions[A].hub.runtimes.cloned) == {E}


def test_above_capacity_a_new_visitor_is_told_so(client):
    client.get(f"/api/v1/engines/{E}/faults", headers=h(A))
    client.get(f"/api/v1/engines/{E}/faults", headers=h(B))
    r = client.get(f"/api/v1/engines/{E}/faults", headers=h("visitor-cccc-3333"))
    assert r.status_code == 503 and r.json()["detail"]["code"] == "AT_CAPACITY"
    api_v1._SESSIONS.idle_evict_s = 0.0                   # idle sessions make room
    assert client.get(f"/api/v1/engines/{E}/faults", headers=h("visitor-cccc-3333")).status_code == 200
    assert A not in api_v1._SESSIONS.sessions


def test_work_orders_are_per_session(client):
    sa = api_v1._SESSIONS.get(A)
    sa.work_orders.open_from_time_to_limit(E, "T", [{"channel": "oil_t", "limit": 1.0, "time_to_limit_s": 60.0,
                                                     "low_s": 30.0, "high_s": 90.0}], sim_t=1.0)
    assert client.get(f"/api/v1/engines/{E}/work_orders", headers=h(A)).json()["work_orders"]
    assert client.get(f"/api/v1/engines/{E}/work_orders", headers=h(B)).json()["work_orders"] == []


def test_the_socket_shows_only_its_own_session(client):
    client.post(f"/api/v1/engines/{E}/faults", json={"fault_id": "F23"}, headers=h(A))
    client.get(f"/api/v1/engines/{E}/faults", headers=h(B))
    tick(client, 5)
    for sid, expect in ((A, ["F23"]), (B, [])):
        api_v1.services_for(sid).build_message(E)        # a message exists for the snapshot on subscribe
        with client.websocket_connect(f"/ws/v1?session={sid}") as ws:
            ws.send_json({"subscribe": E})
            msgs = [ws.receive_json() for _ in range(3)]
        states = [m for m in msgs if "seq" in m]
        assert states and [f["fault_id"] for f in states[0]["active_faults"]] == expect, sid
    with client.websocket_connect("/ws/v1") as ws:        # no session in session mode: told why, then closed
        assert ws.receive_json()["code"] == "SESSION_REQUIRED"


def test_a_new_visitor_opens_on_the_default_engine_whatever_the_base_shows(client):
    default = load_runtime_settings()["default_engine_id"]
    other = next(e for e in ENGINES if e != default)
    client.base.select(other, warm_heavy=False)                   # the template hub's own pick must not leak
    try:
        assert client.get("/api/v1/focus", headers=h(A)).json()["engine_id"] == default
    finally:
        client.base.select(default, warm_heavy=False)
