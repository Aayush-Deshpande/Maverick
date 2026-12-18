# Engine 3D models: audit and fix plan (18 Dec 2026)

Status: PLAN ONLY, waiting for Prasad's go. Nothing below has been done yet.

Prasad's instructions (18 Dec 2026):
- The Rotax 912 iS Sport geometry is perfect. Do not change it. Only its look (shaders, textures, lighting) may improve.
- For the other four engines (914, 915 iS, AE300, VRDE), anything may change, geometry included, so that they look
  like the real engines.
- Use web references for how each engine really looks.
- Deliver new `.blend` files, the exported web models, and before/after screenshot comparisons.

This supersedes the "never add or alter engine meshes" rule for the four non-912 engines only (record as D83).

## 1. Audit: what is wrong today (measured 18 Dec, read-only)

| Engine | Triangles | Objects | Main problem |
|---|---|---|---|
| Rotax 912 iS | 2.02 M | 109 | None in the geometry. The look is milky: polished metal reflects a flat studio room. |
| Rotax 914 | 0.49 M | 276 | Mostly fine. Two objects lump many parts together: `Engine_Fittings_Fasteners` (294 pieces) and `Turbocharger_Exhaust_Plumbing` (23 pieces). There are no textures (13 flat materials). |
| Rotax 915 iS | 1.98 M | 25 | Parts are lumped together. `Crankcase_Engine_Block` holds 1.04 M triangles in 738 separate pieces. `Engine_Fasteners_Brackets` has 767 pieces, `Coolant_Hoses_Harness` 233 and `Fusebox` 111. A fault lights a whole assembly. The source FBX (16 objects, "Main engine" 1.67 M triangles) came lumped. There are 77 materials, many unnamed ("Material #4253"). |
| Austro AE300 | 0.08 M | 164 | The geometry is crude: the engine block is 4.7 k triangles and the whole engine is 79 k. Two textured parts have no UVs (`Generator_1`, `Wire_Marker_Tags`). |
| VRDE/Jayem 2.2 L | 0.11 M | 432 | The geometry is crude and blocky: the engine block is 404 triangles (commit bc8d561 "Diesel placeholders"). Seven materials lost their colour on export (`M_CastAluminium.003`, `M_SteelDark.005`, `M_MachinedAlloy.001`, `M_MetalPaintedBlack.005`, `M_ExhaustHeatTint.001`, `M_Brass.001`, `M_CastIron.001`). They show white and matte on 71 of 286 surfaces. |

Faults shown with a stand-in marker because no real part exists:

| Engine | Faults with a marker |
|---|---|
| 912 | 22 |
| 914 | 20 |
| 915 | 20 |
| AE300 | 7 |
| VRDE | 4 |

These checks passed:
- Every node named in `configs/components/*.json` exists in its GLB.
- Every fault-to-part link resolves for all cylinders.
- No part is missing its normals or its material.

## 2. References (look and part list per engine)

| Engine | Primary references |
|---|---|
| 914 | Rotax IPC 912/914 ([rotax-owner.com/pdf/IPC_912-914_e4r4.pdf](https://www.rotax-owner.com/pdf/IPC_912-914_e4r4.pdf)); [914 UL datasheet](https://flyrotax.com/assets/files/914-UL_Datasheet_2020.pdf); [Wikipedia](https://en.wikipedia.org/wiki/Rotax_914) (turbo with automatic wastegate controller, two carburettors, airbox, TCU) |
| 915 iS | Rotax IPC 915 i A series ([IPC_915iASeries_Ed0_R2.pdf](https://www.rotax-owner.com/pdf/IPC_915iASeries_Ed0_R2.pdf)), [IPC 915 iS C24](https://www.rotax-owner.com/pdf/IPC_915iS_C24_Ed0_R0.pdf). IPC chapter 73-10-00 lists the intake manifold, airbox, throttle body, intercooler, wastegate, fuel injector, fuel rail, pressure regulator and fuel pump. Also [flyrotax 915 iS](https://flyrotax.com/products/915-is-a-isc-a) and [Wikipedia](https://en.wikipedia.org/wiki/Rotax_915_iS). |
| AE300 | [EASA TCDS](https://www.easa.europa.eu/nl/downloads/7617/en) (gearbox 1:1.69); [AE E4 factsheet](https://diamondaircraft.com/fileadmin/diamondaircraft/products/austro-engine/AE_E4_Series_Factsheet_screen.pdf); [Austro brochure 2024](https://diamondaircraft.com/fileadmin/diamondaircraft/documents/press-kit/Austro_Engine_Company_Brochure_2024_SCREEN.pdf) (component diagram: common rail, intake manifold, HP fuel pump, glow plug control unit, propeller governor, generator); [Wikipedia](https://en.wikipedia.org/wiki/Austro_Engine_E4) (based on the Mercedes OM640; turbo mounted high, so no oil scavenge pump; two-lane EECU in one box) |
| VRDE | [DRDO product page](https://drdo.gov.in/drdo/en/offerings/products/180-hp-diesel-engine-uav) (180 hp held to 11,000 ft, 32,000 ft ceiling); [idrw Aero India 2025](https://idrw.org/jayem-engine-to-unveil-innovative-2-2l-turbocharged-diesel-engine-for-rustom-ii-uav-at-aero-india-2025/); [idrw AeroDef 2026](https://idrw.org/jayem-automotives-unveils-indigenous-180hp-male-uav-engine-at-aerodef-india-2026-to-replace-imported-powerplants/) (2.2 L inline 4, turbocharged CRDi). Few public photos exist, so the model stays labelled "representative" where a part cannot be checked. |

Reference images are only looked at and linked. They are never committed (licence). Before modelling each engine, a
one-page sheet of the chosen photos and IPC figures goes to Prasad.

Third-party models: none was found with a licence we can use. The [3dcadbrowser 915 iS](https://www.3dcadbrowser.com/3d-model/rotax-915-is-engine) is paid. The GrabCAD 914 page was not checked. Rotax gives its shell models to OEM builders only. Plan: improve our own files. Buy nothing without Prasad's OK.

## 3. Safety rules for this work (so nothing breaks)

1. Masters are never overwritten. All work goes in `<engine>_work.blend`. After Prasad approves, the old master is
   `git mv`'d to `variants/` and the work file becomes the master (D1, D53). No `.blend` is ever deleted.
2. The 912 geometry is untouched. Its node names, mesh data and triangle count stay identical, and a hash check of the
   912 mesh data before and after proves it.
3. Part names are a contract. Every node a fault or component uses today either keeps its name or gets an explicit
   rename in `configs/components/<engine>.json` and `configs/faults.json`. The configs are regenerated with
   `scripts/assets/build_component_manifests.py`, never hand-edited blindly.
4. These checks must stay green after each engine:
   - node parity (every config node exists in the GLB)
   - all `tests/` 3D and fault tests
   - inject-anywhere on that engine (`scripts/verify/inject_anywhere.py`)
   - Playwright 21/21
5. Web size budgets (Draco + WebP):

| Engine | Budget | Today |
|---|---|---|
| 912 | ≤ 10.8 MB | same |
| 914 | ≤ 3.5 MB | 2.2 MB |
| 915 | ≤ 6 MB | 5.4 MB |
| AE300 | ≤ 4 MB | 1.3 MB |
| VRDE | ≤ 4 MB | 0.8 MB |

   The landing preload sizes and the warm-up list are updated to match. The console must stay smooth (checked with
   the same long-frame probe as PH10k).
6. Git LFS: the work `.blend` files stay local until approved. Only the approved masters are committed (LFS quota
   unknown, D28).

## 4. Shared look pass (all five engines, the 912 included)

- **Blender:**
  - One shared studio scene: a CC0 studio HDRI from Poly Haven (check the licence and file at download time), a
    shadow-catcher floor and AgX view transform.
  - Fixed cameras: front 3/4, rear 3/4, top and a close-up of the fault area. Every before/after uses the same cameras.
  - The look is applied by linking the scene in, so masters are never edited for lighting.
- **Material classes:** cast aluminium, machined alloy, painted, anodised blue (915), stainless with heat tint, rubber
  hose, black plastic, brass and copper.
  - Each class is one physically based node setup with roughness variation, edge wear and fine normal detail.
  - Procedural textures are baked to small WebP maps where the web needs them, which also fixes the VRDE's lost
    colours for good.
  - Duplicate and unnamed materials (the 915's "Material #xxxx") are merged into these classes.
- **Web (`frontend/src/utils/engineMaterials.ts`, `EngineViewer3D`):**
  - A real HDRI environment, about 1k and ≤ 1 MB, in place of the flat procedural room, or the current room given real
    contrast if the HDRI costs too much.
  - A soft contact shadow under the engine and a tone-mapping check.
  - Clear-coat only on painted parts, and per-class roughness and metalness.
  - The diagnostic highlights keep priority in every mode (D71).

## 5. Per-engine work (order: worst for faults first)

### 5.1 Rotax 915 iS: split and name the real parts
1. In the work file, split the lumped objects into their loose pieces (no change to any vertex).
2. Cluster the pieces into real parts by position, material and size. Name each one after the IPC parts: injectors 1-4,
   fuel rail, pressure regulator, fuel pumps, throttle body, airbox, wastegate and actuator, turbo, intercooler,
   ignition coils, spark plugs, water pump, oil pump, oil filter, starter, alternator, gearbox and governor flange, ECU
   lanes, sensors.
3. Tiny fasteners go back into a few fastener groups per area, so the node count stays around 100-150.
4. Prasad checks a labelled render sheet of the parts.
5. Re-link the 915 faults from stand-in markers to the new real parts.

### 5.2 VRDE/Jayem 2.2 L: remodel to a real inline-4 CRDi turbo diesel
- Keep every node name and position the configs use. Replace each crude mesh with a detailed one that fits the same
  slot:
  - a cast block with ribs and bosses
  - a head and cam cover with a bolt pattern
  - a common rail with HP lines to each injector
  - an HP pump, turbocharger(s) with a proper volute and wastegate
  - an intercooler core with fins
  - an oil filter and cooler, starter, alternator, sump, and real hose bends
- Bevels and subdivision give the real fillets, so nothing looks blocky.
- Correct materials (section 4).
- The two-stage HP/LP turbo in today's model is checked against the references. If nothing public confirms it, it is
  marked ASSUMED in the manifest and Prasad decides.

### 5.3 Austro AE300: remodel to the OM640-based E4
- The same approach as the VRDE. Shape follows the Austro brochure's component diagram:
  - an inline 4 with the reduction gearbox (1:1.69) at the propeller end
  - a high-mounted turbo
  - the common rail and HP pump
  - the dual-lane EECU box, glow plug control unit and propeller governor
  - the generator and intercooler
- Fix the two parts that have no UVs.

### 5.4 Rotax 914: split two lumped objects and add surface detail
- Split `Engine_Fittings_Fasteners` and `Turbocharger_Exhaust_Plumbing` into named parts: wastegate, actuator,
  exhaust pipes per cylinder, turbo oil lines and similar.
- Check against IPC 912/914 for missing visible parts: carburettors, airbox, TCU, servo, fuel pumps and regulator.
  Model only what the IPC shows.
- Material classes and textures (today it has none).

### 5.5 Rotax 912 iS: look only
- Section 4 only (shaders, textures, lighting). No geometry, node or name change.
- 22 of its faults have no matching part in the model. These stay as markers, or are linked to an existing real part
  where one carries the fault.

## 6. Deliverables (at the end)

- New `assets/blender/engines/<engine>/<engine>_work.blend` for 914, 915, AE300 and VRDE. They become masters after
  approval.
- The 912 only gets the shared look scene, which links its master and never edits it.
- New `assets/web/engines/<engine>.glb` (Draco + WebP), synced by `scripts/assets/sync_web_models.mjs`.
- `docs/verification/engine_models_2026-12-xx/`:
  - before/after images per engine, from the same cameras, in Blender (Cycles) and in the web viewer
  - one comparison sheet per engine
  - a table of triangles, nodes, materials and GLB size, before and after
- Updated `configs/components/*.json` and `configs/faults.json`, with fewer stand-in markers.
- D83 in DECISIONS_2.md, a PROGRESS_2 entry, and the memory rule updated.

### Final file layout: exactly two .blend files per engine (Prasad, 18 Dec)

Each engine folder `assets/blender/engines/<engine>/` ends up with exactly two clearly labelled .blend files:

| File | What it is |
|---|---|
| `<engine>_OLD.blend` | the current master as it is today, byte-identical (md5 recorded) |
| `<engine>_NEW.blend` | the approved new model: new geometry for 914/915/AE300/VRDE; for the 912, the same geometry with only the new materials and lighting |

- **Everything else leaves the folder.** That covers the current `_work.blend` files, the `variants/` folder (`_original`, `_showcase`, `ae330_lod1`) and the `.blend1` backups.
- **Nothing is deleted (D1).** The other files are `git mv`'d to `assets/blender/_archive/<engine>/`, with their md5 in `ARCHIVE_REGISTER.csv`.
- **Untracked `.blend1` files** go to `assets/blender/_archive/blend1_backups/` (D42).
- **Source CAD** (`import/`, the FBX and STP files) stays as it is, because it is not a .blend.
- **Code and docs follow the NEW file.** Every script, manifest and doc that names a master path is updated to `<engine>_NEW.blend`: export scripts, `assets/manifests`, the md5 registers, STRUCTURE.txt and T-REPO-1.
- **The renders carry the same labels:** "OLD" and "NEW" next to the file names.

## 7. Prasad's checkpoints

1. Approve this plan.
2. For each engine before modelling: approve the reference sheet and, for the 915, the labelled part sheet.
3. For each engine at the end: approve the before/after sheet. Only then does the work file become the master.
