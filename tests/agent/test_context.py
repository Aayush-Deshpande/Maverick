"""What the copilot always knows (D120): every part of the live picture reaches the model, the injected fault never does."""
import json

import pytest

from backend.agent.backup import backup_answer
from backend.agent.context import plain, snapshot
from backend.agent.converse import converse
from tests.agent.picture import CONFIG, STATE, Runtime, Scripted, faults

LIVE = snapshot(STATE, CONFIG, Runtime(), {"e2": "GO"}, faults)
MUST_REACH = {                                     # what the operator can see -> a trace of it in the model's input
    "engine name": "Test Engine", "status level": "NO-GO", "why the status": "Oil pressure 0.6 bar below 0.8 bar", "alert": "Oil pressure below minimum",
    "diagnosis": "OIL_PRESSURE_LOSS", "probability": "0.82", "second candidate": "BEARING_WEAR", "mechanism": "Pump capacity falls",
    "what to do in flight": "land as soon as possible", "maintenance": "Inspect the oil pump", "second opinion": "agrees_with_diagnosis",
    "a reading": '"now":0.6', "its limits": '"min":0.8', "a missing reading": "NO DATA", "a bad sensor": "FROZEN", "an earlier value": "5 min ago",
    "an event": "leaves its normal band", "controls": '"throttle":71', "flight": '"altitude_ft":9100', "timing": '"value_btdc":23',
    "time to limit": '"minutes":4', "remaining life": '"rul_h":40', "wear": "bearings", "mission": "Ladakh patrol", "mission chance": "0.31",
    "glide": '"still_air_range_km":37', "airfield": "Leh", "work order": "WO-1", "live link": '"state":"LIVE"', "other engine": '"e2":"GO"',
    "what nothing measures": "fuel on board", "evidence class": "SIMULATION", "far from the model": '"Oil pressure":-6.1',
}


@pytest.fixture(scope="module")
def sent():
    model = Scripted(["Status NO-GO."])
    list(converse("how is it?", LIVE, model))
    return model.seen[0]["turns"][-1]["text"]


@pytest.mark.parametrize("what", MUST_REACH)
def test_it_reaches_the_model(sent, what):
    assert MUST_REACH[what] in sent


def test_the_injected_fault_does_not(sent):
    for secret in ("active_faults", "events_since", "console-injection", "FAULT_INJECTED", "F31"):
        assert secret not in sent
    assert "WO-0" not in sent                                              # signed off: no longer open


def test_empty_state_gives_a_small_honest_picture():
    live = snapshot({"engine_id": "e1"}, {})
    assert live["engine"] == "e1" and live["diagnosis"].startswith("none") and "readings" not in live


def test_a_guess_is_not_a_diagnosis():
    """A healthy engine always has a best guess, at a few percent. It used to be told as the cause."""
    state = {**STATE, "status": {"level": "GO"}, "hypotheses": [{"fault_id": "F24", "name": "BATTERY_DEGRADATION", "posterior": 0.05},
                                                                {"fault_id": "F26", "name": "BEARING_WEAR", "posterior": 0.31}]}
    live = snapshot(state, CONFIG, None, None, faults)
    assert live["diagnosis"].startswith("none") and live["unconfirmed_guesses_with_probability"] == {"BEARING_WEAR": 0.31}
    assert "BATTERY" not in json.dumps(live) and "No fault is diagnosed" in backup_answer("Why is this happening?", live)


def test_internal_names_become_plain_words():
    assert plain("cht[2] 140 C above oil_p") == "Cylinder 2 head temperature 140 C above oil pressure"
    assert plain("engine rpm_x and roil_p stay") == "Engine rpm_x and roil_p stay" and plain(None) is None


def test_the_picture_stays_small():
    assert len(json.dumps(LIVE)) < 4000


def test_no_placeholder_of_the_registry_reaches_the_operator():
    """Every fault of the real registry, as a diagnosis and as a look-up."""
    from backend.agent.lookups import Lookups
    from backend.faults.registry import load_fault_registry
    registry = [f.raw for f in load_fault_registry().all()]
    look = Lookups("e1", lambda q: [], lambda e: {}, lambda: registry, None)
    for f in registry:
        state = {**STATE, "hypotheses": [{"fault_id": f["id"], "name": f["name"], "posterior": 0.9, "channel": "oil_t", "cylinder": 2}]}
        told = json.dumps([snapshot(state, CONFIG, None, None, lambda _: f)["diagnosis"], look("fault_information", {"fault": f["id"]})])
        assert "{c" not in told and "error" not in told, f["id"]
