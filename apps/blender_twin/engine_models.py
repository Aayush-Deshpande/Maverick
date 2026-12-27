"""Engine models of the desktop viewer (D122). The master file holds the Rotax 912 iS only; the other engines come from
the same files the website shows (assets/web/engines), loaded when they are first selected. The master is never saved."""
from pathlib import Path

import bpy
import mathutils

MODELS = Path(__file__).resolve().parents[2] / "assets" / "web" / "engines"
MASTER_ENGINE = "rotax_912is"
CM_PER_M = 100.0                                     # the master scene is in centimetres, the web models in metres
DISTANCE_PER_RADIUS = 3.4
STATIONS = {                                         # key 1-5: components of the station
    "rotax_914": (("gearbox", "prop_flange", "prop_governor"), ("carburettor", "airbox", "intake_manifold", "air_filter"), ("exhaust", "muffler", "coolant_hoses"),
                  ("turbo", "wastegate", "boost_pipes"), ("crankcase", "cylinder_", "crankshaft", "piston", "starter")),
    "rotax_915is": (("gearbox", "prop_flange", "prop_governor"), ("intercooler", "boost_pipes", "airbox"), ("cylinder_", "crankcase", "crankshaft", "piston"),
                    ("turbocharger", "wastegate", "overboost_valve", "magneto_valve_block"), ("ecu", "fusebox", "ambient_sensor", "oil_tank")),
    "austro_ae300": (("gearbox", "prop_"), ("common_rail", "fuel_", "injector"), ("exhaust", "heat_shield"), ("turbo", "wastegate", "boost_pipes"), ("oil_", "alternator", "wiring_harness")),
    "vrde_jayem_2_2l": (("gearbox", "prop_"), ("common_rail", "fuel_", "injector"), ("turbo", "wastegate", "exhaust"), ("engine_block", "oil_"), ("alternator", "throttle", "wiring_harness")),
}


def _extent(objects):
    p = [o.matrix_world @ mathutils.Vector(c) for o in objects for c in o.bound_box]
    lo = mathutils.Vector([min(q[i] for q in p) for i in range(3)])
    hi = mathutils.Vector([max(q[i] for q in p) for i in range(3)])
    return (lo + hi) / 2, (hi - lo).length / 2


def ensure(engine_id, profiles):
    """Load this engine once, at the place of the 912, and set the camera data of its profile from its real size."""
    master = bpy.data.collections.get(profiles[MASTER_ENGINE]["collection"])
    if master is None:                               # first call: the meshes of the master file get their own collection
        master = bpy.data.collections.new(profiles[MASTER_ENGINE]["collection"])
        bpy.context.scene.collection.children.link(master)
        for o in [o for o in bpy.data.objects if o.type == "MESH" and not o.hide_viewport]:
            master.objects.link(o)
    profile, path = profiles[engine_id], MODELS / f"{engine_id}.glb"
    if engine_id == MASTER_ENGINE or bpy.data.collections.get(profile["collection"]) or not path.exists():
        return
    known = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(path))
    new = [o for o in bpy.data.objects if o not in known]
    col = bpy.data.collections.new(profile["collection"])
    bpy.context.scene.collection.children.link(col)
    meshes = [o for o in new if o.type == "MESH"]
    centre, radius = _extent(meshes)
    home = profiles[MASTER_ENGINE]["default_center"]
    move = mathutils.Matrix.Translation(home) @ mathutils.Matrix.Scale(CM_PER_M, 4) @ mathutils.Matrix.Translation(-centre)
    for o in new:
        for c in list(o.users_collection):
            c.objects.unlink(o)
        col.objects.link(o)
        if o.parent is None:
            o.matrix_world = move @ o.matrix_world
    bpy.context.view_layer.update()
    profile["default_center"], profile["default_distance"] = home.copy(), radius * CM_PER_M * DISTANCE_PER_RADIUS
    for number, parts in enumerate(STATIONS[engine_id], start=1):
        station = profile["subsystems"][number]
        station["parts"] = list(parts)
        station.pop("target", None)                  # framed from the parts themselves
        station.pop("distance", None)
    for fault in profile.get("faults", {}).values():
        fault.pop("center", None)
        fault.pop("distance", None)
