"""AI-07 golden copilot answers: the whole chain on the live runtime (inject -> physics -> detection -> isolation ->
copilot), no language model. For each golden case the answers must name the fault the TWIN diagnosed (equal to the injected
one only because the evidence says so), give the registry's in-flight mitigation and maintenance action, and report a
non-GO status; the ATA chapter is in the picture a model would get. Evidence class SIMULATION."""
import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

import backend.server.api_v1 as api_v1
import backend.server.security as security
from backend.runtime.hub import RuntimeHub
from backend.server import copilot_api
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
    for name in ("PER_MINUTE", "ADDRESS_PER_MINUTE"):
        monkeypatch.setattr(copilot_api, name, security.RateLimiter(max_commands=1000, window_s=1.0))


def ask(client, engine, message):
    r = client.post("/api/v1/copilot/chat", json={"engine_id": engine, "message": message, "conversation_id": "golden"})
    assert r.status_code == 200, r.text
    done = [json.loads(x[6:]) for x in r.text.splitlines() if x.startswith("data: ")][-1]
    assert done["type"] == "done" and done["by"] == "data" and done["model_calls"] == 0
    return done["text"]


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
    spec = REG[fault]
    status, why, act, fix = (ask(client, engine, q) for q in ("What is going on?", "Why is this happening?", "What should I do now?", "How do I repair it?"))
    name = top["name"].replace("_", " ").lower()
    assert "status is GO" not in status and name in status and name in why
    mit = (spec["mitigation_inflight"]["text"]).split("{")[0].strip()[:40]
    assert mit and mit in act, (mit, act)
    assert (spec["maintenance_action"]["text"]).split("{")[0].strip()[:40] in fix
    assert copilot_api._picture(api_v1.services(), engine)["diagnosis"][0]["ata_chapter"] == spec["ata_chapter"]
    client.delete(f"/api/v1/engines/{engine}/faults")
