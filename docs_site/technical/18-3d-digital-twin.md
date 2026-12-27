# The 3D Digital Twin

A diagnosis is a name and a probability. A mechanic thinks in parts: this cylinder head, this injector, this gearbox. The 3D twin joins the two. It shows the selected engine in the browser and lights the part that the diagnosis points at.

![Rotax 912 iS in the 3D twin](/assets/playwright/rotax_912is_3d_twin.png)

All screens read one state, calculated once by the server. The 3D view, the console and the ground station therefore always agree.

---

## Four ways to look at the engine

Press **V** to step through them.

| View | What it shows |
| :--- | :--- |
| **CAD surface** | The engine with realistic metal, paint and rubber |
| **X-ray casing** | The outer casing as glass, so parts behind it become visible |
| **Thermal** | Heads and exhaust coloured by their live temperatures, with a legend and the values per cylinder |
| **Nominal baseline** | A light wireframe of the healthy engine |

In the thermal view the colours follow the measured cylinder-head temperature (scale 50 to 140 °C) and exhaust temperature (400 to 950 °C). In every view a highlighted fault stays on top.

---

## What the colours mean

| Colour | Meaning |
| :--- | :--- |
| Violet | Training display: this fault was started by the operator in the simulator |
| Cyan | ADVISORY: worth watching |
| Amber | CAUTION |
| Red | NO-GO |

When you start a fault, its part pulses in violet at once and the camera turns towards it. As soon as the diagnosis has found the cause from the readings, the part takes the colour of the alert level. The training display can be switched off with **T**. Then only the diagnosis lights parts.

---

## Keys

| Key | Action |
| :--- | :--- |
| **1** to **9** | Start one of the faults shown |
| **Q** / **E** | Previous or next page of faults |
| **C** | Choose the cylinder |
| **X** | Clear all faults |
| **R** | Undo the last fault |
| **F** | Move the camera to the highlighted part |
| **V** | Change the view |
| **T** | Training display on or off |
| **Ctrl+K** | Command palette |
| **?** | Guide |

---

## From fault to part

```mermaid
flowchart LR
    SIM["Engine or simulator"] --> READ["Measured readings"]
    READ --> TWIN["Twin: residuals"]
    TWIN --> DIAG["Diagnosis"]
    DIAG --> MAP["Component map of this engine"]
    MAP --> VIEW["Part lights up in 3D"]
```

Each engine has a table that links every component to named parts of its 3D model. The diagnosis never reads the list of started faults. An automatic test checks this on every change.

The models of the Rotax 914, Rotax 915 iS, Austro AE300 and VRDE engine are built from 80 to 105 separate parts, inside and outside: crankshaft, pistons, connecting rods, valves, gears, oil pump, turbocharger, pumps, sensors and wiring. A gearbox fault lights the gears and the housing, a cooling fault lights the water pump, a blocked radiator (which sits in the aircraft) lights the water hoses that lead to it, and a faulty exhaust temperature sensor lights that one probe. In the X-ray view the housings of these engines turn clear and the crankshaft, rods and pistons move with the live speed, slowed down 60 times so that the eye can follow.

---

## Fast on ordinary computers

The models are compressed, load one at a time, and run at 60 frames per second with a graphics card. Without one, the view lowers its own resolution so that buttons and readings stay responsive. After the first visit the browser keeps the models.

---

## Related Systems

- [Blender and the Simulation Environment](19-blender-and-simulation-environment.md)
- [Fault Diagnosis](11-fault-diagnosis.md)
- [Telemetry and Sensors](07-telemetry-and-sensors.md)
- [The Operator Ground Control Station](20-operator-gcs.md)
