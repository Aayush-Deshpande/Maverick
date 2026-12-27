# Blender and the Simulation Environment

The 3D twin in the browser has to load quickly and stay smooth. The Blender scenes behind it have a different purpose: they are the master copies of the engines, used for authoring, close inspection and high-quality rendering.

---

## One master per engine

Each of the five engines has its own model, and the aircraft, a Predator-class MALE airframe, has one as well. Parts are separate, named objects. That naming is what makes the twin work: "cylinder head 2" in a diagnosis has to find exactly one part of the model.

![The master scene in Blender](/assets/blender/engine_master_hero.png)
*The master scene: four-cylinder boxer engine with ignition harness and reduction gearbox.*

![Wireframe of the mesh](/assets/blender/06_wireframe_clay.png)
*The mesh behind the surface.*

![Turbocharger close-up](/assets/blender/03_closeup_turbo.png)
*Turbocharger with its turbine housing and wastegate actuator.*

![Reduction gearbox close-up](/assets/blender/05_closeup_gearbox.png)
*Propeller reduction gearbox.*

![A combustion fault in cylinder 1](/assets/blender/07_fault_combustion_failure_cyl_1.png)
*A fault shown in Blender: combustion failure in cylinder 1.*

## How the models are made

| Engine | Source of the shape |
| :--- | :--- |
| **Rotax 912 iS Sport** | Official model, shape unchanged; surfaces and contact shadows added |
| **Rotax 914, Rotax 915 iS** | Detailed models, sorted into the parts of the Rotax illustrated parts catalogues, with colours after Rotax's photographs and the propeller governor where the installation manual places it |
| **Austro AE300** | Modelled from the labelled views of the maintenance manual and a photograph of the bare engine, compared with the size in the type certificate |
| **VRDE / Jayem 2.2 L** | Modelled from public photographs of the engine at Aero India 2025 and the Singapore Airshow 2026 |

Parts that no photograph or manual shows, such as the moving parts inside and some sensors, are real parts of these engines in a representative shape and place. The radiator and the engine computer of the diesels belong to the aircraft and are not shown.

The four models are built by scripts, and every build is inspected like a mechanical assembly:

- Every pipe, hose and cable starts and ends at a part, or leads to the aircraft for a stated reason.
- Every part is fastened to the engine, or is one of the parts that are delivered loose and mounted in the aircraft.
- Nothing stands in the space that a turning part sweeps.
- Gears stand at the distance of their pitch circles, the propeller shaft has the ratio of the engine configuration, and all pulleys of a belt lie in one plane.

---

## From Blender to the browser

```mermaid
flowchart LR
    MASTER["Blender master"] --> CHECK["Check of part names"]
    CHECK --> PACK["Compression (Draco)"]
    PACK --> WEB["3D twin in the browser"]
    PACK --> DOCS["3D viewer on this site"]
    MASTER --> LIVE["Blender twin on the desktop"]
```

1. The master is exported to the open GLB format.
2. A check compares the part names with the component table of the engine. A missing name would mean a fault that cannot be shown.
3. Draco compression shrinks the geometry. The five engine files are between 3 and 12 MB.
4. The same files serve the application and the 3D viewer on this site.

---

## The Blender twin

Blender can also run as a live view on a desktop computer. It shows all five engines, connects to the same server as the browser and lights the same parts. This gives a presentation the image quality of Blender while the numbers stay those of the running engine.

---

## Flight scene

A separate Blender scene shows the aircraft flying through a Himalayan canyon. It illustrates the kind of terrain these missions cross. Route planning and glide range do not use this scene. They use measured elevation data from the Copernicus programme, described in [Mission Planning](16-mission-planning.md).

![Canyon flight scene](/assets/playwright/08_canyon_flight_standalone.png)
*The canyon flight scene.*

---

## Related systems

- [The 3D Digital Twin](18-3d-digital-twin.md)
- [Mission Planning](16-mission-planning.md)
- [Mission Reliability](17-mission-reliability.md)
