"""AI-07 golden copilot answers: the whole chain on the live runtime (inject -> physics -> detection -> isolation ->
copilot), no LLM (deterministic answer). For each golden case the answer must name the fault the TWIN diagnosed (equal
to the injected one only because the evidence says so), give the registry's in-flight mitigation and maintenance
action with its ATA chapter, report a non-GO status, and cite its sources. Evidence class SIMULATION."""
import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

import backend.server.api_v1 as api_v1
import backend.server.security as security
from backend.runtime.hub import RuntimeHub
from backend.server.main import app

ROOT = Path(__file__).resolve().parents[2]
REG = {f["id"]: f for f in json.loads((ROOT / "configs" / "faults.json").read_text(encoding="utf-8"))["faults"]}
FAST = {"severity": 1.0, "ramp_s": 5}            # a hard failure: quick to show, same physics
CASES = [  # (engine, fault, inject fields)
    ("rotax_912is", "F23", FAST),
    ("rotax_912is", "F01", {"cylinder": 2, **FAST}),
    ("austro_ae300", "F06", {"cylinder": 3, **FAST}),
    # a drift is only a drift over time: registry severity and ramp, so its growing offset can be told from a bias
    ("austro_ae300", "S03", {"channel": "oil_t"}),
]
MAX_TICKS = 2400                                  # 120 s of sim time at 20 Hz (stops at the first confident match)


@pytest.fixture(scope="module")
def client():
    hub = RuntimeHub(engines=sorted({c[0] for c in CASES}))
    hub.calibrate_all(parallel=False)
    hub.tick_all(force_all=True)
    api_v1._services = api_v1.Services(hub)
    with TestClient(app) as c:
        c.hub = hub
        yield c
    api_v1._services = None


@pytest.fixture(autouse=True)
def no_limits(monkeypatch):
    monkeypatch.setattr(security, "RATE_LIMITER", security.RateLimiter(max_commands=1000, window_s=1.0))
    monkeypatch.setenv("ANUMAAN_LLM_PROVIDER", "none")


@pytest.mark.parametrize("engine,fault,extra", CASES, ids=[f"{e}-{f}" for e, f, _ in CASES])
def test_golden_answer(client, engine, fault, extra):
    client.delete(f"/api/v1/engines/{engine}/faults")
    for _ in range(100):
        client.hub.tick_all(force_all=True)                # let the previous case's aftermath settle
    r = client.post(f"/api/v1/engines/{engine}/faults", json={"fault_id": fault, **extra})
    assert r.status_code == 200, r.text
    top = None
    for _ in range(MAX_TICKS):
        client.hub.tick_all(force_all=True)
        hyps = client.hub.latest[engine].hypotheses or []
        top = hyps[0] if hyps else None
        if top and top.get("fault_id") == fault and top.get("posterior", 0) >= 0.7:
            break
    assert top and top.get("fault_id") == fault, f"twin did not isolate {fault} on {engine}: top {top}"
    ans = client.post("/api/v1/copilot/ask", json={"engine_id": engine, "question": "What is wrong and what do I do?"}).json()
    s = {x["key"]: x["text"] for x in ans["sections"]}
    spec = REG[fault]
    assert ans["mode"] == "deterministic"
    assert not s["what"].startswith("Status GO")
    assert s["confidence"].startswith(fault)
    mit = (spec["mitigation_inflight"]["text"]).split("{")[0].strip()[:40]
    assert mit and mit in s["mitigation"], (mit, s["mitigation"])
    act = (spec["maintenance_action"]["text"]).split("{")[0].strip()[:40]
    assert act in s["fix"] and f"ATA {spec['ata_chapter']}" in s["fix"]
    assert "tool:get_engine_state" in s["sources"] and "tool:get_hypotheses" in s["sources"]
    assert f"registry {fault} maintenance_action" in s["sources"]
    client.delete(f"/api/v1/engines/{engine}/faults")
