"""Phase 5 parity (T-3D): every fault that applies to an engine lights a REAL part of that engine's official model, or
is on the short documented list of faults whose part the model does not contain (shown as a labelled locator, never
as invented geometry: D47, feedback "no placeholder geometry"). A fault losing its part, or a mapping to a component
with no node, fails here. Sensor faults resolve per channel (by_channel) and are checked for every reading channel."""
import json
from pathlib import Path

import pytest

from backend.faults.registry import load_fault_registry
from backend.physics.engine_config import load_engine_config
from backend.server.state_builder import component_nodes, resolve_fault_components

ROOT = Path(__file__).resolve().parents[2]
ENGINES = ["rotax_912is", "rotax_914", "rotax_915is", "austro_ae300", "vrde_jayem_2_2l"]

# fault -> the part the official model does not contain (the 912 stays as it is)
NO_PART_IN_MODEL = {
    "rotax_912is": {"F13": "airbox / air filter",
                    "F26": "crankcase bearings (inside the one-piece 912 base mesh)",
                    "F30": "cylinder 1 (inside the one-piece 912 base mesh)"},
    "rotax_914": {},                               # D122: every fault of the rebuilt models lights a real part
    "rotax_915is": {},
    "austro_ae300": {},
    "vrde_jayem_2_2l": {},
}


@pytest.mark.parametrize("engine_id", ENGINES)
def test_every_applicable_fault_lights_a_real_part_or_says_which_part_is_missing(engine_id):
    reg = load_fault_registry()
    cfg = load_engine_config(engine_id)
    nodes = component_nodes(engine_id)
    unlit = {}
    for spec in reg.applicable(cfg):
        entry = (spec.raw.get("components") or {}).get(engine_id)
        assert entry is not None, f"{spec.id} applies to {engine_id} but has no component entry"
        if entry.get("by_channel"):                      # sensor faults: the failing sensor's own part
            for channel, comps in entry["by_channel"].items():
                for c in comps:
                    cid = c.replace("{cyl}", "1")
                    assert nodes.get(cid), f"{engine_id} {spec.id} channel {channel}: component {cid} has no node"
            continue
        cyl = 1 if spec.scope == "CYLINDER" else None
        ids, marker = resolve_fault_components(spec.raw, engine_id, cyl, None)
        lit = [n for cid in ids for n in nodes.get(cid, [])]
        for cid in ids:
            assert nodes.get(cid), f"{engine_id} {spec.id}: component {cid} has no node in the manifest"
        if not lit:
            assert marker, f"{engine_id} {spec.id}: no part and no label for the missing part"
            unlit[spec.id] = marker
    assert unlit == NO_PART_IN_MODEL[engine_id]


def test_remapped_faults_sit_on_the_part_that_carries_them():
    """The Phase 5 remaps (existing nodes only)."""
    reg = {f["id"]: f for f in json.loads((ROOT / "configs" / "faults.json").read_text(encoding="utf-8"))["faults"]}
    want = {("F17", "rotax_915is"): ["turbocharger", "turbo_oil_lines"], ("F20", "rotax_915is"): ["water_pump", "coolant_hoses", "expansion_tank", "sensor_coolant_temp"],
            ("F28", "rotax_915is"): ["prop_flange"], ("F32", "rotax_914"): ["generator"],
            ("F32", "rotax_915is"): ["generator"], ("F10", "rotax_914"): ["fuel_pumps"],
            ("F12", "rotax_914"): ["carburettor_1", "carburettor_2"], ("F25", "rotax_914"): ["oil_cooler", "sensor_oil_temp"],
            ("F26", "rotax_912is"): [], ("F30", "rotax_912is"): [],      # the merged 912 base is forbidden (A 8.3)
            ("F31", "rotax_912is"): ["exhaust"], ("F19", "rotax_912is"): ["cooling_air_baffle"]}
    for (fid, eng), now in want.items():
        assert reg[fid]["components"][eng]["now"] == now, (fid, eng)
