"""Comparison sheet of the five engine models under one camera, one light and one colour setting: clay (shape only) and lit (materials).

  python scripts/render_engine_comparison_sheet.py [engine ...] [--quick] [--neutral] [--turntable] [--models <folder with .glb>]

Every engine is rendered by its own headless Blender from the .glb the website loads, so the sheet shows what a visitor gets. Pictures go
to renders/<engine>/, the sheet to renders/engine_comparison_sheet.png, turntables to renders/turntables/<engine>/. renders/ is not in Git.
Azimuth 0 looks at the propeller flange; the flange comes from configs/components. Sizes are compared with `envelope_mm` of the engine
configuration where a manufacturer document gives one.
"""
import json
import math
import os
import struct
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "renders"
BLENDER = os.environ.get("BLENDER", "D:/Blender/blender.exe")
VIEWS = {"front": (35, 18), "rear": (215, 20), "side": (90, 8), "macro": (35, 18)}
ROWS = [("front", "clay"), ("front", "lit"), ("rear", "clay"), ("rear", "lit"), ("side", "clay"), ("side", "lit"), ("macro", "clay"), ("macro", "lit")]
BESIDE = ("oil_tank", "ecu", "fusebox", "fuel_pumps", "voltage_regulator", "turbo_control_unit", "ambient_sensor", "intercooler", "overboost_valve", "magneto_valve_block",
          "boost_pipes", "oil_lines", "air_filter", "wiring_harness", "exhaust_tailpipe", "ECU_", "Oil_Tank", "Fuel_Pump", "Wiring_Harness", "Starter_Relay", "Water_Hoses")          # not in the overall size of the type certificates
FLANGE = ("prop_flange", "gearbox")                 # the propeller side


# ---------------------------------------------------------------- inside Blender
def in_blender(argv):
    import bpy
    from mathutils import Matrix, Vector
    opt = json.loads(argv[0])
    engine, out = opt["engine"], Path(opt["out"])
    out.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=opt["glb"])
    sc = bpy.context.scene
    parts = [o for o in sc.objects if o.type == "MESH"]
    bpy.context.view_layer.update()
    if max(max(o.matrix_world.translation.length, *(o.matrix_world @ Vector(c)).to_tuple()) for o in parts for c in o.bound_box) > 10:      # the 912 file counts in centimetres
        small = Matrix.Scale(.01, 4)
        for o in [o for o in sc.objects if o.parent is None]:
            o.matrix_world = small @ o.matrix_world
        bpy.context.view_layer.update()
    cloud = [o.matrix_world @ Vector(c) for o in parts for c in o.bound_box]
    lo, hi = (Vector([f(p[i] for p in cloud) for i in range(3)]) for f in (min, max))
    mid, size = (lo + hi) / 2, hi - lo
    ahead = forward(engine, parts, mid)
    radius = (hi - lo).length / 2

    sc.render.engine = "CYCLES"
    gpu(bpy, sc)
    sc.cycles.samples = opt["samples"]
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = .03
    sc.cycles.use_denoising = True
    sc.cycles.denoiser = "OPENIMAGEDENOISE"
    sc.view_settings.view_transform = "Khronos PBR Neutral" if opt["neutral"] else "AgX"
    if not opt["neutral"]:
        sc.view_settings.look = "AgX - Medium High Contrast"
    sc.view_settings.exposure, sc.view_settings.gamma = 0, 1
    sc.render.resolution_x = sc.render.resolution_y = opt["px"]
    sc.render.image_settings.file_format = "PNG"

    occlusion_from_file(bpy)
    rig(bpy, sc, mid, lo, radius, ahead)
    clay = clay_material(bpy)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    cam.data.lens, cam.data.clip_end = 85, 2000
    sc.collection.objects.link(cam)
    sc.camera = cam

    def aim(az, el, target, r):
        a = math.atan2(ahead.y, ahead.x) + math.radians(az)
        d = Vector((math.cos(a) * math.cos(math.radians(el)), math.sin(a) * math.cos(math.radians(el)), math.sin(math.radians(el))))
        cam.location = target + d * r / math.sin(cam.data.angle / 2) * 1.02
        cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()

    def shoot(path, kind):
        sc.view_layers[0].material_override = clay if kind == "clay" else None
        sc.render.filepath = str(path)
        bpy.ops.render.render(write_still=True)

    look_at = mid + ahead * size.length * .12 + Vector((0, 0, size.z * .05))
    for name, (az, el) in VIEWS.items():
        aim(az, el, look_at if name == "macro" else mid, radius * (.36 if name == "macro" else .93))
        for kind in ("clay", "lit"):
            shoot(out / f"{name}_{kind}.png", kind)
    if opt["turntable"]:
        sc.cycles.samples = 40
        for i in range(24):
            aim(i * 15, 14, mid, radius)
            for kind in ("clay", "lit"):
                shoot(OUT / "turntables" / engine / f"{kind}_{i:02d}.png", kind)
    core = [o.matrix_world @ Vector(c) for o in parts if not o.name.startswith(BESIDE) for c in o.bound_box]
    size = Vector([max(p[i] for p in core) - min(p[i] for p in core) for i in range(3)])
    along = abs(ahead.x) > abs(ahead.y)
    (out / "size.json").write_text(json.dumps([round(v * 1000) for v in ((size.x, size.y) if along else (size.y, size.x))] + [round(size.z * 1000)]))


def forward(engine, parts, mid):
    """Horizontal axis towards the propeller."""
    from mathutils import Vector
    doc = json.loads((ROOT / "configs" / "components" / f"{engine}.json").read_text(encoding="utf-8"))
    nodes = {n for c in doc["components"] if c["component_id"].startswith(FLANGE) for n in c["nodes"]}
    chosen = [o for o in parts if o.name in nodes or o.data.name in nodes]
    if not chosen:
        flat = lambda o: min(o.dimensions) / max(max(o.dimensions), 1e-9)                               # noqa: E731
        chosen = [o for o in parts if "flange" in o.name.lower() or "prop" in o.name.lower()] or [min(parts, key=flat)]
    c = sum((o.matrix_world @ (sum((Vector(b) for b in o.bound_box), Vector()) / 8) for o in chosen), Vector()) / len(chosen) - mid
    return Vector((math.copysign(1, c.x), 0, 0)) if abs(c.x) > abs(c.y) else Vector((0, math.copysign(1, c.y), 0))


def gpu(bpy, sc):
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for kind in ("OPTIX", "CUDA"):
        try:
            prefs.compute_device_type = kind
            prefs.get_devices()
        except TypeError:
            continue
        found = [d for d in prefs.devices if d.type == kind]
        for d in prefs.devices:
            d.use = d.type == kind
        if found:
            sc.cycles.device = "GPU"
            return
    sc.cycles.device = "CPU"


def occlusion_from_file(bpy):
    """The website multiplies the stored vertex shadow into the colour; Blender's importer leaves it unconnected."""
    for m in bpy.data.materials:
        if not m.use_nodes:
            continue
        nt = m.node_tree
        b = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if b is None or any(n.type in ("VERTEX_COLOR", "ATTRIBUTE") for n in nt.nodes):
            continue
        base = b.inputs["Base Color"]
        col, mix = nt.nodes.new("ShaderNodeVertexColor"), nt.nodes.new("ShaderNodeMix")
        mix.data_type, mix.blend_type = "RGBA", "MULTIPLY"
        mix.inputs["Factor"].default_value = 1
        a, c = [s for s in mix.inputs if s.type == "RGBA"]
        if base.is_linked:
            nt.links.new(base.links[0].from_socket, a)
        else:
            a.default_value = base.default_value
        nt.links.new(col.outputs["Color"], c)
        nt.links.new(next(s for s in mix.outputs if s.type == "RGBA"), base)


def clay_material(bpy):
    m = bpy.data.materials.new("clay")
    m.use_nodes = True
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Roughness"].default_value, b.inputs["Metallic"].default_value = .55, 0
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 16
    ao.inputs["Distance"].default_value = .04
    ao.inputs["Color"].default_value = (.42, .42, .42, 1)
    nt.links.new(ao.outputs["Color"], b.inputs["Base Color"])
    return m


def rig(bpy, sc, mid, lo, r, ahead):
    """Soft boxes, a rim light, black cards for contrast on metal, a matte floor. Everything scales with the engine."""
    from mathutils import Vector
    side = Vector((-ahead.y, ahead.x, 0))
    w = bpy.data.worlds.new("studio")
    w.use_nodes = True
    sc.world = w
    nt = w.node_tree
    bg = next(n for n in nt.nodes if n.type == "BACKGROUND")
    geo, sep, ramp = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeSeparateXYZ"), nt.nodes.new("ShaderNodeValToRGB")
    nt.links.new(geo.outputs["Generated"], sep.inputs[0])
    add = nt.nodes.new("ShaderNodeMapRange")
    add.inputs["From Min"].default_value = -1
    nt.links.new(sep.outputs["Z"], add.inputs["Value"])
    nt.links.new(add.outputs["Result"], ramp.inputs[0])
    e = ramp.color_ramp.elements
    e[0].position, e[0].color, e[1].position, e[1].color = .45, (.05, .05, .055, 1), 1.0, (.62, .65, .70, 1)
    nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = .55

    def light(at, w_, h_, watt, colour=(1, 1, 1)):
        d = bpy.data.lights.new("box", "AREA")
        d.shape, d.size, d.size_y, d.energy, d.color = "RECTANGLE", w_ * r, h_ * r, watt * r * r, colour
        o = bpy.data.objects.new("box", d)
        o.location = mid + (ahead * at[0] + side * at[1] + Vector((0, 0, at[2]))) * r
        o.rotation_euler = (mid - o.location).to_track_quat("-Z", "Y").to_euler()
        sc.collection.objects.link(o)
    light((1.6, 2.4, 2.4), 2.0, 1.4, 260)
    light((-1.6, -2.4, 2.4), 2.0, 1.4, 260)
    light((0, 0, 3.6), 2.6, 1.2, 130, (.94, .97, 1))
    light((-2.8, 2.2, 1.2), .5, 2.4, 110, (1, .95, .88))
    light((2.8, -2.2, 1.2), .5, 2.4, 110, (1, .95, .88))

    black = bpy.data.materials.new("card")
    black.use_nodes = True
    next(n for n in black.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (.004, .004, .004, 1)

    def plane(name, at, sx, sy, face=None):
        me = bpy.data.meshes.new(name)
        me.from_pydata([(-sx, -sy, 0), (sx, -sy, 0), (sx, sy, 0), (-sx, sy, 0)], [], [(0, 1, 2, 3)])
        o = bpy.data.objects.new(name, me)
        o.location = at
        if face is not None:
            o.rotation_euler = (face - at).to_track_quat("Z", "Y").to_euler()
        sc.collection.objects.link(o)
        return o
    for a, b in ((3.0, .3), (-3.0, -.3)):
        card = plane("card", mid + (ahead * a + side * b) * r, .5 * r, 1.4 * r, mid)
        card.data.materials.append(black)
        card.visible_camera = card.visible_shadow = False
    grey = bpy.data.materials.new("floor")
    grey.use_nodes = True
    g = next(n for n in grey.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    g.inputs["Base Color"].default_value, g.inputs["Roughness"].default_value = (.16, .165, .17, 1), .8
    plane("floor", Vector((mid.x, mid.y, lo.z - .002)), 400 * r, 400 * r).data.materials.append(grey)


# ---------------------------------------------------------------- outside
def facts(glb):
    raw = glb.read_bytes()
    doc = json.loads(raw[20:20 + struct.unpack("<I", raw[12:16])[0]])
    tris = sum(doc["accessors"][p["indices"]]["count"] // 3 for m in doc["meshes"] for p in m["primitives"])
    return tris, len(doc.get("materials", [])), len(doc.get("images", [])), len(raw) / 1e6


def sheet(engines, models):
    from PIL import Image, ImageDraw, ImageFont
    cell, head, left = 640, 150, 60
    im = Image.new("RGB", (left + cell * len(engines), head + cell * len(ROWS)), (18, 20, 24))
    d = ImageDraw.Draw(im)
    big, small = ImageFont.load_default(26), ImageFont.load_default(19)
    for c, e in enumerate(engines):
        cfg = json.loads((ROOT / "configs" / "engines" / f"{e}.json").read_text(encoding="utf-8"))
        tris, mats, imgs, mb = facts(models / f"{e}.glb")
        size = json.loads((OUT / e / "size.json").read_text())
        spec = cfg.get("envelope_mm")
        x = left + c * cell + 12
        d.text((x, 10), e, font=big, fill="white")
        d.text((x, 46), f"{tris:,} triangles   {mats} materials   {imgs} textures   {mb:.1f} MB", font=small, fill="#b8c0cc")
        d.text((x, 74), "model  L x W x H  " + " x ".join(map(str, size)) + " mm", font=small, fill="#b8c0cc")
        given = [spec[k] for k in ("length", "width", "height")] if spec else None
        d.text((x, 102), "official " + " x ".join(map(str, given)) + "   difference " + ", ".join(f"{a - b:+d}" for a, b in zip(size, given))
               if given else "official size: not published", font=small, fill="#8fd0a0" if given else "#d8b070")
        for r, (view, kind) in enumerate(ROWS):
            im.paste(Image.open(OUT / e / f"{view}_{kind}.png").convert("RGB").resize((cell, cell)), (left + c * cell, head + r * cell))
    for r, (view, kind) in enumerate(ROWS):
        t = Image.new("RGB", (cell, left), (18, 20, 24))
        ImageDraw.Draw(t).text((cell // 2, left // 2), f"{view}, {kind}", font=big, fill="white", anchor="mm")
        im.paste(t.rotate(90, expand=True), (0, head + r * cell))
    im.save(OUT / "engine_comparison_sheet.png")
    print(OUT / "engine_comparison_sheet.png")


def main():
    args, models = sys.argv[1:], ROOT / "assets" / "web" / "engines"
    if "--models" in args:
        i = args.index("--models")
        models = Path(args[i + 1])
        del args[i:i + 2]
    every = json.loads((ROOT / "configs" / "runtime.json").read_text(encoding="utf-8"))["default_engine_id"]
    known = sorted((p.stem for p in (ROOT / "configs" / "engines").glob("*.json")), key=lambda e: (e != every, not e.startswith(every.split("_")[0]), e))
    engines = [a for a in args if not a.startswith("--")] or known
    quick = "--quick" in args
    for e in engines:
        opt = {"engine": e, "glb": str(models / f"{e}.glb"), "out": str(OUT / e), "samples": 24 if quick else 96, "px": 512 if quick else 960,
               "neutral": "--neutral" in args, "turntable": "--turntable" in args}
        r = subprocess.run([BLENDER, "-b", "--factory-startup", "--python-exit-code", "1", "--python", __file__, "--", json.dumps(opt)], capture_output=True, text=True, errors="replace")
        if r.returncode:
            sys.exit(f"{e}: Blender failed\n{(r.stdout + r.stderr)[-3000:]}")
        print("rendered", e, flush=True)
    sheet([e for e in known if (OUT / e / "size.json").exists() and (models / f"{e}.glb").exists()], models)


if __name__ == "__main__":
    if "--" in sys.argv and "bpy" in sys.modules:
        in_blender(sys.argv[sys.argv.index("--") + 1:])
    else:
        main()
