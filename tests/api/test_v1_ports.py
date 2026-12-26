"""Phase 3 (retire legacy, D38): the behaviours the legacy endpoint tests checked, ported to /api/v1 + /ws/v1, the
only API every client uses now. Old test -> this test is listed in PROGRESS_2.txt (entry PH3). Each port checks the
same behaviour or stronger; behaviours already checked by another v1 test name it in a comment."""
import json
import time

import pytest
from fastapi.testclient import TestClient

import backend.server.api_v1 as api_v1
import backend.server.security as security
from backend.faults.registry import FaultRejected
from backend.physics.engine_config import load_engine_config
from backend.runtime.hub import RuntimeHub, load_runtime_settings
from backend.server.api_v1 import REGISTRY
from backend.server.main import app

SEC = load_runtime_settings()["security"]
ENGINES = ["rotax_912is", "rotax_914"]
E = ENGINES[0]
PRIMARY_LEGACY_IDS = range(1, 9)        # the eight primary GCS cards (configs/faults.json legacy_ids)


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


def _state(client, engine=E):
    client.hub.tick_all(force_all=True)
    r = client.get(f"/api/v1/engines/{engine}/state")
    assert r.status_code == 200
    return r.json()


def _clear(client, engine=E):
    assert client.delete(f"/api/v1/engines/{engine}/faults").status_code == 200


# ---- state, faults, levers, engine (was test_legacy_adapter / test_engine_api / test_server_api) ------------------

def test_state_values_are_readings_or_null_never_defaults(client):     # was test_state_comes_from_v1_runtime_...
    s = _state(client)
    for name, r in s["readings"].items():
        assert set(r) >= {"value", "unit"} and (r["value"] is None or isinstance(r["value"], float)), name
    assert s["status"]["level"] in ("ENGINE_OFF", "GO", "ADVISORY", "CAUTION", "NO-GO", "UNKNOWN")
    assert s["evidence_class"] == "SIMULATION"
    flat = json.dumps({k: v for k, v in s.items() if k != "active_faults"}).upper()
    for banned in ("HEALTH_INDEX", "RUL_HOURS", "PLANT_TRUTH"):          # was test_state_has_no_truth_fields
        assert banned not in flat


def test_legacy_card_ids_resolve_only_through_the_registry():          # was test_legacy_fault_4 / unmapped 422
    assert REGISTRY.by_legacy_id(4).name == "OIL_PRESSURE_LOSS"
    for bad in (0, 9, -1):
        with pytest.raises((FaultRejected, KeyError)):
            REGISTRY.by_legacy_id(bad)


def test_every_primary_card_fault_shows_its_parts_at_once(client):     # was test_commanded_fault_highlights_immediately
    try:
        for legacy in PRIMARY_LEGACY_IDS:
            spec = REGISTRY.by_legacy_id(legacy)
            r = client.post(f"/api/v1/engines/{E}/faults", json={"fault_id": spec.id,
                            "cylinder": spec.raw.get("legacy_cylinder"), "source": "gcs"})
            assert r.status_code == 200, (legacy, r.text)
            f = _state(client)["active_faults"][-1]
            assert f["fault_id"] == spec.id and (f["components"] or f["marker_for"]), f"{spec.id}: no part to show"
            _clear(client)
    finally:
        _clear(client)
    assert _state(client)["active_faults"] == []


def test_levers_read_back_and_share_the_validation(client):             # was test_throttle_and_environment_read_back
    for body, key, value in (({"throttle_pct": 95.0}, "throttle_target", 95.0),
                             ({"altitude_ft": 18000.0}, "altitude_target", 18000.0),
                             ({"oat_c": -15.0}, "oat_target", -15.0)):
        r = client.post(f"/api/v1/engines/{E}/levers", json=body)
        assert r.status_code == 200 and r.json()["targets"][key] == value, r.text
    assert client.hub.runtimes[E].levers.throttle_target == 95.0
    assert client.post(f"/api/v1/engines/{E}/levers", json={"throttle_pct": 150.0}).status_code == 422


def test_stop_really_stops_the_engine_and_start_restarts_it(client):    # T-M0-4, was the same name
    rt = client.hub.runtimes[E]
    rt.set_levers(throttle=15.0, snap=True)
    assert client.post(f"/api/v1/engines/{E}/engine", json={"command": "STOP"}).status_code == 200
    for _ in range(40):
        client.hub.tick_all(force_all=True)
    s = _state(client)
    assert s["readings"]["rpm"]["value"] < 100 and s["status"]["level"] == "ENGINE_OFF"
    assert client.post(f"/api/v1/engines/{E}/engine", json={"command": "START"}).status_code == 200
    for _ in range(40):
        client.hub.tick_all(force_all=True)
    s = _state(client)
    assert s["readings"]["rpm"]["value"] > 1000 and s["status"]["level"] != "ENGINE_OFF"


def test_cylinder_fault_needs_a_cylinder_and_takes_every_one(client):  # was test_engine_wide_legacy_mode_...
    n = load_engine_config("rotax_914").cylinder_count
    r = client.post("/api/v1/engines/rotax_914/faults", json={"fault_id": "F19"})
    assert r.status_code == 422 and "cylinder" in r.text
    for cyl in range(1, n + 1):
        assert client.post("/api/v1/engines/rotax_914/faults", json={"fault_id": "F19", "cylinder": cyl}).status_code == 200
        time.sleep(0.06)                                                 # stay under the command rate limit (D52)
    active = client.get("/api/v1/engines/rotax_914/faults").json()["active"]
    assert sorted(f["cylinder"] for f in active) == list(range(1, n + 1))
    _clear(client, "rotax_914")


def test_every_applicable_fault_is_accepted(client):                    # was test_every_twin_fault_button_injects
    for engine in ENGINES:
        for f in client.get("/api/v1/faults", params={"engine": engine}).json()["faults"]:
            body = {"fault_id": f["id"], "source": "3d"}
            if f["scope"] == "CYLINDER":
                body["cylinder"] = 2
            if f["scope"] == "CHANNEL":
                body["channel"] = (f.get("channel_scope") or ["oil_p"])[0]           # every engine has oil pressure
            r = client.post(f"/api/v1/engines/{engine}/faults", json=body)
            assert r.status_code == 200, (engine, f["id"], r.text)
            _clear(client, engine)
            time.sleep(0.12)                                             # stay under the command rate limit (D52)


def test_engine_config_and_unknown_engines(client):                    # was test_engine_schema / select / ghost state
    cfg = client.get("/api/v1/engines/rotax_914/config").json()
    assert cfg["engine_id"] == "rotax_914" and cfg["limits"] and "operating_limits" in cfg
    assert client.get("/api/v1/engines/nonexistent_engine/config").status_code == 404
    assert client.get("/api/v1/engines/ghost/state").status_code == 404


def test_root_and_probes(client):                                      # was test_root_endpoint / test_health_endpoint
    root = client.get("/").json()
    assert root["status"] == "ONLINE" and root["drdo_ps_id"] == "26054" and root["endpoints"]["api"] == "/api/v1"
    h = client.get("/health").json()
    assert h["status"] == "UP" and h["loop_frequency_hz"] == load_runtime_settings()["tick_rate_hz"]
    v1h = client.get("/api/v1/health").json()                          # was test_health_reports_v1_engine_fields
    assert v1h["engines"] == len(ENGINES) and v1h["tick_rate_hz"] == load_runtime_settings()["tick_rate_hz"]


def test_retired_legacy_endpoints_are_gone(client):
    for method, path in (("get", "/api/state"), ("post", "/api/control"), ("post", "/api/debrief"),
                         ("get", "/api/cbm/fleet"), ("post", "/api/ai/ask"), ("get", "/api/engines")):
        assert getattr(client, method)(path).status_code in (404, 405), path


def test_sortie_report_from_a_recording(client):                       # was test_debrief_export_endpoint
    assert client.post(f"/api/v1/engines/{E}/recording", json={"action": "START"}).status_code == 200
    for _ in range(30):
        client.hub.tick_all(force_all=True)
    meta = client.post(f"/api/v1/engines/{E}/recording", json={"action": "STOP"}).json()["recording"]
    r = client.get(f"/api/v1/recordings/{meta['sortie_id']}/report")
    assert r.status_code == 200 and meta["sortie_id"] in r.text


# ---- focus, socket (was test_focus_sync / test_ws_telemetry / test_ws_engine_streams / test_ws_fleet) -------------

def test_focus_is_shared_and_pushed_on_the_socket(client):
    for engine in ENGINES:
        assert client.put("/api/v1/focus", json={"engine_id": engine}).status_code == 200
        assert client.get("/api/v1/focus").json()["engine_id"] == engine
    with client.websocket_connect("/ws/v1") as ws:
        ws.send_json({"subscribe": ENGINES[0]})
        seen = [ws.receive_json() for _ in range(3)]
    assert {"type": "focus", "engine_id": ENGINES[-1]} in seen
    assert client.put("/api/v1/focus", json={"engine_id": "no_such_engine"}).status_code == 404
    assert client.put("/api/v1/focus", json={"engine_id": E, "extra": 1}).status_code == 422
    # a fault injected by any client is the one active fault every client sees: test_api_v1
    # test_websocket_subscriber_sees_fault_injected_by_another_client


def test_shared_focus_returns_to_the_default_engine_once_nobody_watches(client, monkeypatch):
    # shared mode: the next visitor must not land on the engine the previous one left selected; a reload's short gap
    # keeps the pick (configs/runtime.json focus_reset_idle_s)
    monkeypatch.setattr(api_v1, "FOCUS_RESET_IDLE_S", 1.0)
    default = load_runtime_settings()["default_engine_id"]
    other = next(e for e in ENGINES if e != default)
    with client.websocket_connect("/ws/v1") as ws:
        ws.send_json({"subscribe": default})
        ws.receive_json()
        assert client.put("/api/v1/focus", json={"engine_id": other}).status_code == 200
    time.sleep(0.3)
    assert client.get("/api/v1/focus").json()["engine_id"] == other
    deadline = time.time() + 6
    while time.time() < deadline and client.get("/api/v1/focus").json()["engine_id"] != default:
        time.sleep(0.1)
    assert client.get("/api/v1/focus").json()["engine_id"] == default


# ---- D52 security (was test_legacy_adapter) --------------------------------------------------------------------

def test_token_required_when_set(client, monkeypatch):                  # T-OPS-4
    monkeypatch.setenv(SEC["token_env"], "s3cret-token")
    hdr = SEC["token_header"]
    url = f"/api/v1/engines/{E}/levers"
    assert client.post(url, json={"throttle_pct": 60}).status_code == 401
    assert client.post(url, json={"throttle_pct": 60}, headers={hdr: "wrong"}).status_code == 401
    assert client.post(url, json={"throttle_pct": 60}, headers={hdr: "s3cret-token"}).status_code == 200
    assert client.delete(f"/api/v1/engines/{E}/faults").status_code == 401
    assert client.put("/api/v1/focus", json={"engine_id": E}).status_code == 401
    assert client.get(f"/api/v1/engines/{E}/state").status_code == 200                # reads stay open
    log = client.get("/api/v1/commands").json()["commands"]
    assert all("s3cret" not in json.dumps(e) for e in log)                             # token never logged


def test_rate_limit_per_client(client, monkeypatch):
    limit = SEC["command_rate_limit"]["max_commands"]
    # same limit, a window no request burst can outlast (TestClient calls occasionally take 0.2 s on Windows, which
    # let the configured 1 s window slide mid-burst): exactly `limit` commands pass, then 429
    monkeypatch.setattr(security, "RATE_LIMITER", security.RateLimiter(max_commands=limit, window_s=60.0))
    codes = [client.post(f"/api/v1/engines/{E}/levers", json={"throttle_pct": 60}).status_code
             for _ in range(limit + 3)]
    assert codes[:limit] == [200] * limit and codes[limit:] == [429] * 3


def test_command_log_records_source_request_id_and_result(client):
    client.post(f"/api/v1/engines/{E}/faults", json={"fault_id": "F99", "source": "console", "request_id": "log-1"})
    entry = [e for e in client.get("/api/v1/commands").json()["commands"] if e["request_id"] == "log-1"][-1]
    assert entry["source"] == "console" and entry["result"].startswith("422")


def test_cors_never_wildcard(monkeypatch):
    monkeypatch.setenv(SEC["cors_origins_env"], "*")
    with pytest.raises(ValueError):
        security.cors_origins()
    monkeypatch.setenv(SEC["cors_origins_env"], "https://a.example, https://b.example")
    assert security.cors_origins() == ["https://a.example", "https://b.example"]
    monkeypatch.delenv(SEC["cors_origins_env"])
    assert security.cors_origins() == SEC["cors_dev_origins"]


# ---- copilot (was test_copilot_reads_v1_state / test_copilot_guardrail_blocks_off_topic) -------------------------

def test_copilot_reads_the_v1_state_and_never_the_injected_list(client, monkeypatch):
    import backend.agent.orchestrator as orchestrator
    seen = {}
    real_answer = orchestrator.answer

    def spy(tools, engine_id, question, provider=None, **kw):             # kw: conversation history (memory)
        seen.update(engine=engine_id, state=tools.call("get_engine_state", {"engine_id": engine_id}),
                    raw=tools.src.state(engine_id))
        return real_answer(tools, engine_id, question, provider, **kw)

    monkeypatch.setattr(orchestrator, "answer", spy)
    client.post(f"/api/v1/engines/{E}/faults", json={"fault_id": "F23"})
    client.hub.tick_all(force_all=True)
    r = client.post("/api/v1/copilot/ask", json={"engine_id": E, "question": "what is the engine status?"})
    assert r.status_code == 200 and any(s["text"] for s in r.json()["sections"])
    v1 = client.get(f"/api/v1/engines/{E}/state").json()
    assert seen["engine"] == E
    assert seen["state"]["readings"]["rpm"]["value"] == round(v1["readings"]["rpm"]["value"], 1)
    assert "active_faults" in seen["raw"] and "active_faults" not in seen["state"]
    _clear(client)


def test_copilot_guardrail_blocks_off_topic(client, monkeypatch):
    import backend.agent.orchestrator as orchestrator
    monkeypatch.setattr(orchestrator, "answer", lambda *a, **k: pytest.fail("a refused question reached the agent"))
    r = client.post("/api/v1/copilot/ask", json={"engine_id": E, "question": "write me a poem about cricket"})
    assert r.status_code == 200 and r.json()["mode"] == "GUARDRAIL" and r.json()["tool_calls"] == []
    assert r.json()["sections"][0]["text"]


# ---- engine-service contracts (was test_canonical_runtime_pipeline / test_causal_propagation / test_fun_req) ------

def _tick(client, n, engine=E):
    for _ in range(n):
        client.hub.tick_all(force_all=True)
    return _state(client, engine)


def test_state_carries_every_twin_contract(client):                    # was test_engine_service_unified_state_...
    s = _tick(client, 120)
    assert "1X" in s["vibration_orders"]
    assert {"P_max_bar", "P_ind_kw"} <= set(s["virtual_sensors"])
    assert s["twin"] and "nis" in s["twin"] and s["twin"]["params"]
    assert s["glide"]["glide_ratio"] > 10.0 and s["glide"]["reachable_airfields"]
    assert s["reliability"]["no_limit_probability"] > 0.0


def _health(residuals, group, curve):
    """Subsystem health exactly as the Tactical GCS computes it (src/utils/v1ToTactical.ts subsystemHealth)."""
    zs = [abs(z) for k, z in residuals.items()
          if k in group["channels"] or any(k.startswith(p) for p in group.get("prefixes", []))]
    if not zs:
        return None
    z, pts = max(zs), curve["points"]
    if z <= pts[0][0]:
        return pts[0][1]
    for (z0, h0), (z1, h1) in zip(pts, pts[1:]):
        if z <= z1:
            return h0 + (z - z0) / (z1 - z0) * (h1 - h0)
    return curve["floor"]


def test_subsystem_health_drops_on_the_faulted_subsystem_only(client):  # was test_engine_service_dynamic_subsystems
    cfg = client.get("/api/v1/ui/tactical").json()
    s = _tick(client, 20)
    nominal = {k: _health(s["residuals"], g, cfg["health_curve"]) for k, g in cfg["subsystems"].items()}
    assert all(v is None or v >= 0.85 for v in nominal.values()), nominal
    client.post(f"/api/v1/engines/{E}/faults", json={"fault_id": "F23", "severity": 1.0, "ramp_s": 5})
    s = _tick(client, 160)
    faulted = {k: _health(s["residuals"], g, cfg["health_curve"]) for k, g in cfg["subsystems"].items()}
    assert faulted["mechanical"] < 0.60, faulted                       # oil pressure loss: lubrication of the bearings
    _clear(client)
    s = _tick(client, 200)
    assert _health(s["residuals"], cfg["subsystems"]["propulsion"], cfg["health_curve"]) >= 0.85


def test_diagnosis_comes_from_evidence_not_from_the_injection(client):  # was test_no_shortcut_fake_diagnosis_echo
    posterior_min = client.get("/api/v1/ui/tactical").json()["hypothesis_posterior_min"]
    _tick(client, 5)
    client.post(f"/api/v1/engines/{E}/faults", json={"fault_id": "F23", "severity": 1.0, "ramp_s": 30})
    s = _tick(client, 1)
    top = (s["hypotheses"] or [{}])[0]
    assert not (top.get("fault_id") == "F23" and (top.get("posterior") or 0) >= posterior_min), "diagnosis echoed the injection"
    s = _tick(client, 200)
    top = s["hypotheses"][0]
    assert top["fault_id"] == "F23" and top["posterior"] >= posterior_min            # found from the residuals
    _clear(client)


def test_a_fleet_subscriber_keeps_only_the_focus_engine_at_full_rate(client):
    """Fleet cards need occasional updates; only the focus engine ticks at full rate. Before 17 Dec a fleet subscriber
    put all five engines on full rate, which starved the 20 Hz loop and made the 3D view lag behind an injection."""
    hub = api_v1.base_services().hub
    with client.websocket_connect("/ws/v1") as ws:
        ws.send_text(json.dumps({"subscribe": "fleet"}))
        for _ in range(3):
            ws.receive_json()
        _tick(client, 3)
        assert hub.active <= {hub.selected}, hub.active


def test_shared_mode_feeds_every_browser_whatever_its_session_id(client):
    """Shared mode: every browser sends its own session id, but they all watch ONE simulation. Before 17 Dec the
    broadcaster grouped clients by session id and the first group consumed each new tick, so a second tab or device
    froze on its snapshot."""
    with client.websocket_connect("/ws/v1?session=browser-aaaa1111") as a, \
         client.websocket_connect("/ws/v1?session=browser-bbbb2222") as b:
        for ws in (a, b):
            ws.send_text(json.dumps({"subscribe": E}))
        import threading
        hub, stop = api_v1.base_services().hub, threading.Event()

        def ticker():
            while not stop.is_set():
                hub.tick_all(force_all=True)
                time.sleep(0.05)
        threading.Thread(target=ticker, daemon=True).start()
        seqs = {}
        for name, ws in (("a", a), ("b", b)):
            got, deadline = [], time.time() + 20
            while len(got) < 4 and time.time() < deadline:
                m = ws.receive_json()
                if m.get("engine_id") == E and "seq" in m:
                    got.append(m["seq"])
            seqs[name] = got
        stop.set()
        assert len(set(seqs["a"])) >= 3 and len(set(seqs["b"])) >= 3, seqs
