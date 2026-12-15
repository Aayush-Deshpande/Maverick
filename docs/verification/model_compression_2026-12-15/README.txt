Web engine model re-compression, 15 Dec 2026 (step 0: smooth film and 3D twin load).

Why: the M7-B01..B06 re-exports (21-22 Nov) replaced the D65 compressed set; the film's 912 grew to 15.3 MB.
Tool: glTF-Transform CLI 4.5.1 (https://gltf-transform.dev/cli), installed on D:\AI\tools\gltf.
Commands per engine (only these two steps; no flatten/join/simplify/prune/material merge):
  gltf-transform webp  assets/web/engines/<id>.glb tmp.glb       (PNG textures -> WebP)
  gltf-transform draco tmp.glb out.glb                          (default quantization: position 14 bits)
The .blend masters were not opened. Only the web exports changed.

Size (bytes)          before        after
  rotax_912is       16,095,124   10,775,628
  rotax_915is       19,613,896    5,427,076
  rotax_914          5,443,060    2,191,980
  austro_ae300       1,931,616    1,323,048
  vrde_jayem_2_2l      894,876      833,712
  total             43,978,572   20,551,444   (-53 %)

Checks: every node name and every material name identical before/after on all five engines; every node named in
configs/components/<id>.json still present. Renders (scripts/blender/render_glb_compare.py, headless Blender 5.2,
same camera and lights): pixels differing by more than 8/255: 912 0.004 %, 914 0.000 %, AE300 0.000 %,
VRDE 0.002 %, 915 0.307 % (small shading specks on the cam covers, no visible change). Images: *_before.jpg / *_after.jpg.
Tried and rejected: position quantization 12 bits on the 912 (10.8 -> 9.8 MB, not worth the precision loss).
