"""Build an engine model: D:/Blender/blender.exe -b --factory-startup --python scripts/blender/engines/build_engine.py -- <engine> <folder> [quick]

Writes <folder>/<engine>.blend, <engine>.glb, <engine>.parts.json (moving parts, housings that turn to glass) and pictures. quick: no occlusion, small pictures, no files (while modelling).
"""
import importlib
import json
import struct
import sys
import time
from pathlib import Path

import bpy
from mathutils import Matrix, Vector  # noqa: F401 (Matrix: look_912is.py)

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fittings  # noqa: E402
import inspect_engine  # noqa: E402
import kit  # noqa: E402
import looms  # noqa: E402
import materials as mt  # noqa: E402
import split  # noqa: E402


def export(path):
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", export_apply=True, export_extras=True, export_image_format="WEBP", export_vertex_color="ACTIVE",
                              export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=10, export_draco_normal_quantization=8,
                              export_draco_texcoord_quantization=10, export_draco_color_quantization=6)
    wide_indices(path)


def wide_indices(path):
    """Blender 5.2 announces 16-bit point numbers from the count before compression; Draco can store more points than that, and a reader
    that believes the announcement joins the wrong points. The numbers themselves are inside the Draco data: announce 32 bit."""
    raw = Path(path).read_bytes()
    n = struct.unpack("<I", raw[12:16])[0]
    doc = json.loads(raw[20:20 + n])
    for m in doc["meshes"]:
        for p in m["primitives"]:
            if "KHR_draco_mesh_compression" in p.get("extensions", {}):
                doc["accessors"][p["indices"]]["componentType"] = 5125
    text = json.dumps(doc, separators=(",", ":")).encode()
    text += b" " * (-len(text) % 4)
    rest = raw[20 + n:]
    Path(path).write_bytes(struct.pack("<4sIII4s", b"glTF", 2, 20 + len(text) + len(rest), len(text), b"JSON") + text + rest)


def studio(objects, folder, name, views, size, samples):
    pts = [o.matrix_world @ Vector(c) for o in objects for c in o.bound_box]
    lo = Vector([min(p[i] for p in pts) for i in range(3)])
    hi = Vector([max(p[i] for p in pts) for i in range(3)])
    c, r = (lo + hi) / 2, (hi - lo).length / 2
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "OPTIX"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = d.type == "OPTIX"
    s.cycles.device, s.cycles.samples, s.cycles.use_denoising = "GPU", samples, True
    s.render.resolution_x, s.render.resolution_y = size
    s.view_settings.view_transform = "AgX"
    s.view_settings.look = "AgX - Medium High Contrast"
    w = bpy.data.worlds.new("studio")
    s.world = w
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs[0].default_value, bg.inputs[1].default_value = (.45, .48, .52, 1), .22
    for d, energy, side in (((.7, -1, 1.2), 30, 1.3), ((-1, -.5, .5), 14, 1.0), ((.2, 1, .8), 18, 1.4), ((0, 0, 1), 14, 1.6)):
        l = bpy.data.lights.new("soft", "AREA")
        l.energy, l.size = energy * r * r * 10, side * r * 2
        o = bpy.data.objects.new("soft", l)
        v = Vector(d).normalized()
        o.location, o.rotation_euler = c + v * r * 4, v.to_track_quat("Z", "Y").to_euler()
        s.collection.objects.link(o)
    bpy.ops.mesh.primitive_plane_add(size=r * 30, location=(c.x, c.y, lo.z - .002))
    floor = bpy.context.object
    fm = bpy.data.materials.new("floor")
    fm.use_nodes = True
    fb = next(n for n in fm.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    fb.inputs["Base Color"].default_value, fb.inputs["Roughness"].default_value = (.10, .103, .108, 1), .6
    floor.data.materials.append(fm)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    cam.data.lens = 70
    s.collection.objects.link(cam)
    s.camera = cam
    for v in views:
        d = Vector(views[v]).normalized()
        cam.data.lens = 190 if v == "close" else 70
        cam.location, cam.rotation_euler = c + d * r * 4.1, d.to_track_quat("Z", "Y").to_euler()
        s.render.filepath = f"{folder}/{name}_{v}.png"
        bpy.ops.render.render(write_still=True)


def main():
    a = sys.argv[sys.argv.index("--") + 1:]
    engine, folder, quick = a[0], a[1], "quick" in a[2:]
    t = time.time()
    module = importlib.import_module(engine)
    if hasattr(module, "MASTER"):                         # an existing model, taken apart into its real parts
        bpy.ops.wm.open_mainfile(filepath=str(module.MASTER))
        source = split.take_apart(module)
        for o in source:                                  # parts the master only lays beside the engine, put where they work
            if o["component_id"] in getattr(module, "MOVE", {}):
                o.data.transform(Matrix.Scale(.001, 4) @ module.MOVE[o["component_id"]] @ Matrix.Scale(1000, 4))
    else:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        source = []
    k = kit.Kit()
    k.surface = fittings.Surface(source)
    module.build(k)
    if not quick or "inspect" in a[2:]:
        looms.route(k, source, module.MAIN)
        inspect_engine.run(k, module, source, engine)
    finishes = mt.materials(sorted({m for _, m in k.parts} | {o["finish"] for o in source}))
    objects = k.finish(finishes, engine)
    for o in source:
        o.data.materials.clear()
        o.data.materials.append(finishes[o["finish"]])
        del o["finish"]
    objects += source
    for o in objects:
        mt.box_uv(o)
    if not quick:
        mt.bake_occlusion(objects)
    tris = sum(len(p.vertices) - 2 for o in objects for p in o.data.polygons)
    print(f"BUILT {engine}: {len({o['component_id'] for o in objects})} components, {len(objects)} objects, {tris} triangles, {time.time() - t:.0f} s")
    print("SIZE mm", [round(1000 * (max((o.matrix_world @ Vector(c))[i] for o in objects for c in o.bound_box)
                                    - min((o.matrix_world @ Vector(c))[i] for o in objects for c in o.bound_box))) for i in range(3)])
    if not quick:
        side = {"glass": sorted(module.GLASS), "motion": k.motion}
        Path(folder, f"{engine}.parts.json").write_text(json.dumps(side, indent=1), encoding="utf-8")
        bpy.ops.wm.save_as_mainfile(filepath=f"{folder}/{engine}.blend", compress=True)
        export(f"{folder}/{engine}.glb")
    show = [v for v in module.VIEWS if v in a[2:]] or list(module.VIEWS)
    hidden = set(getattr(module, "HIDE_IN", {}).get(show[0], ()))
    for o in objects:
        o.hide_render = o["component_id"] in hidden
    studio(objects, folder, engine, {v: module.VIEWS[v] for v in show}, (900, 700) if quick else (1600, 1200), 32 if quick else 160)
    print(f"DONE {time.time() - t:.0f} s")


if __name__ == "__main__":
    main()
