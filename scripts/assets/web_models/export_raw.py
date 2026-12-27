"""Uncompressed export of a finished engine model, the input of optimize.mjs.

D:/Blender/blender.exe -b assets/blender/finished/<engine>.blend --python scripts/assets/web_models/export_raw.py -- archive/web_models_raw/<engine>.glb
"""
import sys

import bpy

bpy.ops.export_scene.gltf(filepath=sys.argv[sys.argv.index("--") + 1], export_format="GLB", export_apply=True, export_extras=True,
                          export_image_format="WEBP", export_vertex_color="ACTIVE", export_draco_mesh_compression_enable=False)
