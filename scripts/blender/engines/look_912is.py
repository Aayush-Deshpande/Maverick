"""New look for the Rotax 912 iS Sport (D122): the same finishes and contact shadows as the other engines. Its geometry, part names and
labels are the official model's and stay as they are: the script stops if a point is more than 0.1 mm off.

D:/Blender/blender.exe -b --factory-startup --python scripts/blender/engines/look_912is.py -- <old .glb> <folder> [quick]
"""
import sys
import time
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils.kdtree import KDTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_engine as be  # noqa: E402
import materials as mt  # noqa: E402

FINISH = {"M_Chrome": "machined", "M_PlasticWhite": "paint_white", "M_Cobalt": "cast", "M_PlasticBlack": "plastic", "M_PlasticCable": "loom", "M_PlasticGreen": "plastic_green",
          "M_PlasticTheme": "plastic_green", "M_Steel": "cast", "M_SteelDark": "steel_dark", "M_Copper": "copper", "M_TimingBelt": "rubber", "M_Rubber": "rubber",
          "M_MetalPaintedBlack": "paint_black", "M_Black": "rubber", "M_SteelBlack": "cast_dark", "Rotax914_Extras": "steel"}
BY_NODE = {"Exhaust_System": "exhaust", "Fittings_": "steel", "Oil_Tank_M_Chrome": "machined"}       # node name starts with ...: metal finish of that part
# stainless exhaust with a hint of warmth, and covers no brighter than the metal around them (Prasad, 27 Dec 2026)
COLOUR = {"machined": (.56, .563, .567), "exhaust": (.40, .385, .365), "paint_white": (.38, .38, .37)}
VIEWS = {"front_right": (1, -1.1, .55), "rear_left": (-1, 1.1, .6), "close": (1, -1.1, .551)}


def points(objects):
    out = {}
    for o in objects:
        co = np.empty(len(o.data.vertices) * 3)
        o.data.vertices.foreach_get("co", co)
        out[o.name] = (co.reshape(-1, 3), len(o.data.polygons))
    return out


def same_shape(old, new, limit):
    """Every point of the old model has a point of the new one at the same place, and the other way round."""
    before, after = points(load(old)), points(load(new))
    assert set(before) == set(after), "part names changed"
    worst = 0.0
    for n in before:
        for p, q in ((before[n][0], after[n][0]), (after[n][0], before[n][0])):
            tree = KDTree(len(q))
            for i, c in enumerate(q):
                tree.insert(c, i)
            tree.balance()
            far = max(tree.find(c)[2] for c in p[:: max(1, len(p) // 4000)])
            worst = max(worst, far)
            assert far < limit, f"{n}: a point is {far} away from its place"
    print("SAME SHAPE:", len(after), "parts,", sum(t for _, t in before.values()), "faces before,", sum(t for _, t in after.values()), "after; largest distance", round(worst, 4), "cm")


def weld(me):
    """The file stores a point once for every face that uses it: keep one."""
    b = bmesh.new()
    b.from_mesh(me)
    bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-5)
    b.to_mesh(me)
    b.free()


def load(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=path)
    return [o for o in bpy.data.objects if o.type == "MESH"]


def main():
    a = sys.argv[sys.argv.index("--") + 1:]
    old, folder, quick, t = a[0], a[1], "quick" in a, time.time()
    if "check" in a:                                   # only compare two files
        return same_shape(old, f"{folder}/rotax_912is.glb", .01)
    objects = load(old)

    unit = 100                                                                   # the official model is drawn in centimetres
    print("SIZE", [round(max((o.matrix_world @ be.Vector(c))[i] for o in objects for c in o.bound_box) - min((o.matrix_world @ be.Vector(c))[i] for o in objects for c in o.bound_box), 1) for i in range(3)], "cm")
    for name, colour in COLOUR.items():
        mt.FINISH[name] = (colour, *mt.FINISH[name][1:])
    finishes = mt.materials(sorted({*FINISH.values(), *BY_NODE.values()}))
    for o in objects:
        weld(o.data)
        name = o.data.materials[0].name.split(".")[0]
        finish = FINISH.get(name)
        if finish and mt.FINISH[finish][2]:
            finish = next((f for n, f in BY_NODE.items() if o.name.startswith(n)), finish)
        if finish:
            o.data.materials[0] = finishes[finish]
            mt.box_uv(o, mt.TILE_MM * .001 * unit)
        for c in list(o.data.color_attributes):
            o.data.color_attributes.remove(c)
    if not quick:
        mt.bake_occlusion(objects, rays=14, reach=.09 * unit, lift=6e-4 * unit)
        out = f"{folder}/rotax_912is.glb"
        be.export(out)
        same_shape(old, out, 1e-4 * unit)
        objects = load(out)
    for o in objects:
        mw = o.matrix_world.copy()
        o.parent = None
        o.matrix_world = be.Matrix.Scale(1 / unit, 4) @ mw
    bpy.context.view_layer.update()
    show = [v for v in VIEWS if v in a] or ["front_right"]
    be.studio(objects, folder, "rotax_912is", {v: VIEWS[v] for v in show}, (900, 700) if quick else (1600, 1200), 32 if quick else 160)
    print(f"DONE {time.time() - t:.0f} s")


main()
