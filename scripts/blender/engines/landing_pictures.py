"""Pictures of the five engines for the landing page, taken from the models the app shows (D122).

D:/Blender/blender.exe -b --factory-startup --python scripts/blender/engines/landing_pictures.py -- <folder> [engine ...]
"""
import sys
from pathlib import Path

import bpy

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_engine as be  # noqa: E402

VIEW = {"rotax_912is": (1, -.75, .42), "rotax_914": (1, -1.0, .45), "rotax_915is": (1, -1.0, .42), "austro_ae300": (-1, 1.1, .45), "vrde_jayem_2_2l": (-.8, 1.1, .4)}
BACKDROP = (.0085, .0125, .0205, 1)                  # the navy of the landing page


def main():
    a = sys.argv[sys.argv.index("--") + 1:]
    for engine in a[1:] or VIEW:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.import_scene.gltf(filepath=str(ROOT / "assets/web/engines" / f"{engine}.glb"))
        objects = [o for o in bpy.data.objects if o.type == "MESH"]
        size = max((o.matrix_world @ be.Vector(c)).length for o in objects for c in o.bound_box)
        for o in objects:
            if size > 10:                            # the 912 is drawn in centimetres
                mw = o.matrix_world.copy()
                o.parent = None
                o.matrix_world = be.Matrix.Scale(.01, 4) @ mw
        bpy.context.view_layer.update()
        be.studio(objects, a[0], engine, {"landing": VIEW[engine]}, (1600, 900), 1)
        s = bpy.context.scene
        floor = next(o for o in bpy.data.objects if o.name.startswith("Plane"))
        b = next(n for n in floor.active_material.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value = BACKDROP, .38
        bg = next(n for n in s.world.node_tree.nodes if n.type == "BACKGROUND")
        bg.inputs[0].default_value, bg.inputs[1].default_value = BACKDROP, 1
        s.camera.data.lens = 58 if engine in ("rotax_912is", "rotax_914") else 66
        s.cycles.samples = 128
        s.render.image_settings.file_format, s.render.image_settings.quality = "WEBP", 86
        s.render.filepath = f"{a[0]}/{engine}.webp"
        bpy.ops.render.render(write_still=True)
        Path(a[0], f"{engine}_landing.png").unlink()     # the 1-sample picture of the studio set-up
        print("PICTURE", engine)


main()
