"""Part list of an engine built by scripts/blender/engines (D122): its objects are named "<component>__<material>", so the list
follows from the model itself. Writes configs/components/<engine>.json.

Usage: python scripts/assets/manifest_from_model.py <folder with <engine>.parts.json> austro_ae300 vrde_jayem_2_2l
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb_nodes import node_names  # noqa: E402

# where the 3D view starts (Prasad, 27 Dec 2026): the propeller side in front; without an entry the usual view already shows it
VIEW = {"austro_ae300": {"azimuth_deg": 245, "elevation_deg": 6}, "vrde_jayem_2_2l": {"azimuth_deg": 228, "elevation_deg": 20}}
REPRESENTATIVE = {
    "austro_ae300": "After the labelled views of the Austro maintenance manual E4.08.04 and Austro's product photograph. Assumed: the idler gear and the shape of the moving "
                    "parts inside. Radiator, charge air cooler, air filter and engine computer belong to the aircraft and are not shown",
    "vrde_jayem_2_2l": "After photographs of the engine on the Jayem stand (Aero India 2025, Singapore Airshow 2026); no drawing is public. Assumed: all sizes, everything inside, "
                       "the gear pair, the water pump with its belt, the propeller governor and the hidden sensors. Radiator, charge air cooler and engine computer belong to the "
                       "aircraft and are not shown",
    "rotax_914": "Outside: the original model, its pieces sorted into the right parts after the Rotax illustrated parts catalogue, colours after Rotax's photographs; governor flange "
                 "after installation manual IM-914. Added with assumed shape and place: the moving parts inside, oil tank, turbo control unit with servo and wastegate lever, fuel "
                 "pumps, regulator, air filter, sensors and wiring. Radiator and oil cooler belong to the aircraft and are not shown",
    "rotax_915is": "Outside: the original model, taken apart into the parts of the Rotax illustrated parts catalogue; charge air cooler and overboost valve joined as in photographs. "
                   "Added with assumed shape and place: the moving parts inside, air filter, fuel pumps, propeller governor, some sensors and wiring. Radiator and oil cooler "
                   "belong to the aircraft and are not shown",
}
SUBSYSTEM = [(r"^sensor_|_sensor", "sensors"), (r"cylinder_head|spark|ignition_", "combustion"), (r"injector|fuel|common_rail|rail_", "fuel"), (r"glow|piston|valves|liner", "combustion"),
             (r"turbo|wastegate|boost|intercooler|heat_shield|magneto_valve", "turbo"), (r"exhaust|muffler", "exhaust"), (r"intake|air_f|air_d|airbox|throttle|carb|drip", "induction"),
             (r"coolant|water|thermostat|radiator|expansion|air_baffles", "cooling"), (r"oil|breather|sump", "lubrication"), (r"gearbox|prop_|flywheel", "drivetrain"),
             (r"alternator|generator|starter|belt|wiring|fusebox|voltage", "electrical"), (r"ecu", "control"), (r"mount|lifting", "structure")]


def main(folder, engine):
    glb = f"assets/web/engines/{engine}.glb"
    nodes = sorted(node_names(str(ROOT / glb), mesh_only=True))
    parts = {}
    for n in nodes:
        parts.setdefault(n.split("__")[0].split("#")[0], []).append(n)
    side = json.loads(Path(folder, f"{engine}.parts.json").read_text(encoding="utf-8"))
    out = []
    for c in sorted(parts):
        cyl = re.search(r"_([1-4])$", c) if re.match(r"(injector|fuel_line|glow_plug|sensor_egt|piston|connecting_rod|cylinder_liner|cylinder_barrel|cylinder_head|rocker_cover|sensor_cht|spark_plugs|exhaust_pipe|valves)_", c) else None
        out.append({"component_id": c, "subsystem": next((s for r, s in SUBSYSTEM if re.search(r, c)), "core"), "cylinder": int(cyl.group(1)) if cyl else None, "nodes": parts[c]})
        if c in side["glass"]:
            out[-1]["glass"] = True
        motion = {n: side["motion"][n.split("__")[0]] for n in parts[c] if n.split("__")[0] in side["motion"]}
        if motion:
            out[-1]["motion"] = motion
    doc = {"engine_id": engine, "glb": glb, "mesh_nodes": len(nodes), "representative_geometry": REPRESENTATIVE[engine], **({"view": VIEW[engine]} if engine in VIEW else {}),
           "generated_by": "scripts/assets/manifest_from_model.py (D122)", "components": out, "unassigned_nodes": []}
    (ROOT / "configs" / "components" / f"{engine}.json").write_text(json.dumps(doc, indent=1) + "\n", encoding="utf-8")
    print(engine, len(out), "components", len(nodes), "nodes")


if __name__ == "__main__":
    for e in sys.argv[2:]:
        main(sys.argv[1], e)
