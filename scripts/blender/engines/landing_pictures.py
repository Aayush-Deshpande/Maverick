"""One photo per engine (2560 x 1440 JPEG), taken from the models the app shows (D122): assets/blender/finished/<engine>.jpg.
The landing page uses the same photos as 1600 x 900 WebP, quality 86: frontend/public/images/lineup/<engine>.webp.

D:/Blender/blender.exe -b --factory-startup --python scripts/blender/engines/landing_pictures.py -- <folder> [engine ...]
"""
import sys
from pathlib import Path

import bpy

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_engine as be  # noqa: E402

VIEW = {"rotax_912is": (1, -.75, .42), "rotax_914": (1, -1.0, .45), "rotax_915is": (1, -1.0, .42), "austro_ae300": (-1, -.8, .34), "vrde_jayem_2_2l": (-.62, 1, .3)}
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
        be.studio(objects, a[0], engine, {"landing": VIEW[engine]}, (2560, 1440), 1)
        s = bpy.context.scene
        floor = next(o for o in bpy.data.objects if o.name.startswith("Plane"))
        b = next(n for n in floor.active_material.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value = BACKDROP, .38
        bg = next(n for n in s.world.node_tree.nodes if n.type == "BACKGROUND")
        bg.inputs[0].default_value, bg.inputs[1].default_value = BACKDROP, 1
        s.camera.data.lens = {"rotax_915is": 66, "austro_ae300": 64, "vrde_jayem_2_2l": 54}.get(engine, 58)
        s.cycles.samples = 128
        s.render.image_settings.file_format, s.render.image_settings.quality = "JPEG", 94
        s.render.filepath = f"{a[0]}/{engine}.jpg"
        bpy.ops.render.render(write_still=True)
        Path(a[0], f"{engine}_landing.png").unlink()     # the 1-sample picture of the studio set-up
        print("PICTURE", engine)


main()
