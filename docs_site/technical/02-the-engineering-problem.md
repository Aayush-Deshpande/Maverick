# Understanding the Engineering Problem

[Introducing PS-26054](01-introducing-ps26054.md) covers what DRDO asked for. This page explains why ordinary engine monitoring is not enough for a MALE UAV, and what a digital twin adds.

---

## One engine, no second chance

An airliner or a twin-engine transport can lose an engine and keep flying. Tactical and MALE UAVs such as the ADE Tapas-BH-201 and Archer have a **single engine that pushes from the back**. If it fails in flight:

1. **Nothing else holds the altitude.** There is no second engine.
2. **The dead propeller adds drag.** It cannot always be feathered, so the aircraft glides less far than its best glide ratio ($L/D_{\max}$).
3. **Nobody on board notices.** A pilot would feel the roughness, smell burning oil or hear a new vibration. Here, the ground crew has only the telemetry.
4. **The landing place may be the worst one possible.** Along the Line of Actual Control in Ladakh or in the Thar Desert, the aircraft can be captured, its payload compromised, or the wreck lost in a ravine.

---

## Why fixed limits are not enough

Ordinary monitoring compares each reading, such as Cylinder Head Temperature ($CHT$) or Oil Pressure ($P_{\text{oil}}$), with a fixed number. It is simple to build, but it speaks up **late, when there is little left to save**:

```mermaid
flowchart TD
    subgraph Conventional["Conventional Threshold-Based Monitoring"]
        C1["Sensor Threshold Exceeded"] --> C2["Cockpit Late Alarm"]
        C2 --> C3["Irreversible Component Damage"]
        C3 --> C4["In-Flight Abort / Airframe Loss"]
    end
    subgraph Anumaan["ANUMAAN Digital Twin Paradigm"]
        A1["Physics Model Expected State"] --> A2["Continuous Residual Generation"]
        A2 --> A3["Residual Detection (persistence gate + CUSUM)"]
        A3 --> A4["Bayesian Fault Isolation (engine vs sensor)"]
        A4 --> A5["Conformal RUL & Mission R(t)"]
        A5 --> A6["Mitigation, Glide Reach & Maintenance Action"]
    end
```

### 1. The warning comes at the end

When the cylinder head passes its red line or the oil pressure drops below its minimum, the damage (such as con-rod bearing spalling or exhaust valve neck stretching) is already permanent. The operator has seconds left to act.

### 2. A changing flight sets off false alarms

A fixed band cannot tell a hot climb from a failing engine. We measured this on real data: on 36 airborne hours of a real Rotax 914 (NASA ACES flights, docs/verification/bench_aces_2026-12-26.md) the oil temperature sat below the manual's 90-110 °C "normal" band 93 % of the time. An alert based on that band would have shown amber for most of every healthy flight. Either the operator learns to ignore it, or someone loosens the limit until real failures slip through.

ANUMAAN compares each reading with what the twin expects at the current altitude, outside air temperature and power. A hot day raises the expected values instead of raising an alarm (test: an ISA+30 desert flight gives no confident fault).

---

## Is it the engine or the sensor?

A failing sensor and a failing engine can produce the same number on the screen:

$$y_{\text{meas}}(t) = x_{\text{phys}}(t) + b_{\text{sensor}}(t) + v(t)$$

Where:

- $x_{\text{phys}}(t)$ is the true physical state (e.g., actual exhaust gas temperature).
- $b_{\text{sensor}}(t)$ is sensor bias or drift (e.g., an oxidised thermocouple whose Seebeck coefficient has shifted the reading by $-40^\circ\text{C}$).
- $v(t) \sim \mathcal{N}(0, \sigma^2)$ is electrical measurement noise.

If $y_{\text{meas}}$ drops by $50^\circ\text{C}$, a simple system cannot say whether the injector is clogged or the thermocouple is dying. The right response is completely different:

- If the **sensor is failing**, the engine is healthy, and turning back throws away a multi-million-dollar surveillance mission for nothing.
- If the **injector is failing**, the cylinder is burning lean. Flying on will burn through the exhaust valve within 20 minutes and stop the engine in flight.

ANUMAAN separates the two in two steps. First, checks on each channel catch readings that are stuck, spiking, out of range or changing too fast. Then the Bayesian isolator compares explanations. A real engine fault moves several linked readings together (a clogged injector changes EGT, CHT and power), while a sensor fault moves one channel only. By watching the trend over two minutes, it also tells an offset that keeps growing (drift, S03) from one that appears and holds (bias, S02). Every diagnosis lists the channels that support it and the ones that speak against it.

---

## What can fail (MIL-STD-1629A FMECA)

We sorted the failures into the six main subsystems of a piston aero-engine:

```mermaid
flowchart TD
    subgraph FMECATree["Propulsion Failure Mode Hierarchy"]
        PistonFail["Aero-Piston Propulsion Plant"]

        PistonFail --> Combustion["1. Combustion & Ignition<br/>(Misfire, Knock, Pre-ignition)"]
        PistonFail --> FuelSys["2. Fuel Injection<br/>(Clogging, Solenoid Lag, Rail Drift)"]
        PistonFail --> Thermal["3. Thermal & Cooling<br/>(Pump Cavitation, Radiator Fouling)"]
        PistonFail --> Lubrication["4. Lubrication & Bearings<br/>(Viscosity Breakdown, Bearing Spalling)"]
        PistonFail --> Structural["5. Structural & Mechanical<br/>(Piston Slap, Valve Float, Gear Pitting)"]
        PistonFail --> Sensors["6. Instrumentation & Electrical<br/>(Sensor Bias Drift, ECU Lane Fail)"]

        Combustion --> IFSD["In-Flight Shutdown (IFSD)<br/>Catastrophic Airframe Hull Loss"]
        Thermal --> IFSD
        Lubrication --> IFSD
        Structural --> IFSD
    end
```

| Subsystem                 | Critical Failure Mode     | Physical Degradation Mechanism                                                                         | Criticality (MIL-STD-1629A)   |
| :------------------------ | :------------------------ | :----------------------------------------------------------------------------------------------------- | :---------------------------- |
| **Ignition & Combustion** | Single-Cylinder Misfire   | Spark coil insulation breakdown; zero chemical energy release; $0.5X$ vibration surge.                 | **Category I (Catastrophic)** |
| **Combustion Dynamics**   | Detonation / Heavy Knock  | Supersonic shockwaves ($P_{\text{peak}} > 140\text{ bar}$) perforating piston crown within 10 seconds. | **Category I (Catastrophic)** |
| **Fuel Delivery**         | Injector Micro-Clogging   | Nozzle varnishing causing localized lean combustion ($\lambda \approx 1.05$) and valve burnout.        | **Category II (Critical)**    |
| **Cooling Subsystem**     | Water Pump Cavitation     | Impeller vapor cavity collapse at high altitude ($> 25,000\text{ ft}$), causing rapid coolant loss.    | **Category I (Catastrophic)** |
| **Lubrication Subsystem** | Journal Bearing Spalling  | Hydrodynamic oil film collapse ($h_{\min} < 0.8\ \mu\text{m}$), boundary friction, rod welding.        | **Category I (Catastrophic)** |
| **Instrumentation**       | Thermocouple Open-Circuit | Wire fatigue reading open-circuit rail voltage ($> 1,200^\circ\text{C}$), mimicking engine explosion.  | **Category IV (Minor)**       |

---

## What a digital twin adds

A twin that knows the engine's physics can do three things a fixed limit cannot:

1. **Say what each sensor should read.** The 0D/1D physics engine works this out continuously from altitude, outside temperature, throttle setting and airspeed.
2. **Look at the difference.** Subtracting the expected state from the measured one ($\mathbf{r}^*(t) = \mathbf{y}_{\text{meas}} - \hat{\mathbf{y}}_{\text{mvem}}$) removes most of the effect of the flight condition. A fault then shows well before a hard limit is reached (how early depends on the fault; see the inject-anywhere acceptance run).
3. **Turn engine health into a flight decision.** It feeds the remaining mission endurance ($RME$) and the glide range ($L/D_{\max}$), so the operator can head for a safe airfield while there is still time.

---

## A piston engine is not a small jet

Much of the published work on engine health is about gas turbines. Those methods do not carry over directly, because the two engines work and fail differently:

| Characteristic           | Aero-Piston Reciprocating Engine                                                                                                             | Jet Engine / Gas Turbine                                                                         |
| :----------------------- | :------------------------------------------------------------------------------------------------------------------------------------------- | :----------------------------------------------------------------------------------------------- |
| **Thermodynamic Cycle**  | Intermittent cyclic Otto / Diesel / Seiliger cycle.                                                                                          | Continuous steady-flow Brayton cycle.                                                            |
| **Combustion Physics**   | Cyclic combustion explosions ($P_{\max} \approx 80 \text{ to } 140\text{ bar}$) producing discrete pressure pulses and cyclic torque ripple. | Continuous combustion chamber with steady-state flame holding and uniform mass flow.             |
| **Mechanical Loading**   | Reciprocating piston acceleration, alternating inertial stresses, side thrust slap on cylinder walls, reversing rod forces.                  | Pure continuous rotational motion, centrifugal blade loading, gyroscopic precession.             |
| **Vibration Spectrum**   | Discrete shaft harmonics and half-order sub-harmonics ($0.5X, 1.0X, 1.5X, 2.0X$) driven by four-stroke cyclic firing.                        | High-frequency blading passing frequencies, shaft whirl, continuous rotor resonance.             |
| **Cooling Architecture** | Mixed air-cooled cylinder barrels and liquid-cooled cylinder heads with acute localized thermal gradients.                                   | Internal bypass air cooling, turbine blade transpiration cooling, continuous axial airflow.      |
| **Failure Dynamics**     | Sudden localized seizure: single-cylinder misfire, stuck oil relief valve, or connecting rod weld within seconds.                            | Gradual blade creep, compressor fouling, thermal barrier coating erosion over hundreds of hours. |

---

## The reliability terms we use

These are the standard definitions from Reliability, Availability, and Maintainability (RAM) engineering:

1. **Reliability Function ($R(t)$):** The probability that the aero-piston powerplant operates without propulsion-induced failure throughout duration $t$:
   $$R(t) = \mathbb{P}[T > t] = \exp\left( -\int_0^t \lambda(\tau) \, d\tau \right)$$

2. **Hazard Rate Function ($\lambda(t)$):** The instantaneous failure rate at time $t$ conditioned on survival up to $t$:
   $$\lambda(t) \triangleq \lim_{\Delta t \to 0} \frac{\mathbb{P}[t \le T < t + \Delta t \mid T \ge t]}{\Delta t} = \frac{f(t)}{R(t)}$$

3. **Mean Time Between Failures (MTBF):**
   $$\text{MTBF} = \int_0^\infty R(t) \, dt$$

4. **Mean Time to Repair (MTTR):**
   $$\text{MTTR} = \frac{\sum (\text{Maintenance Downtime Hours})}{\text{Total Corrective Actions}}$$

---

## What we wanted to avoid

We made a list of ten shortcuts that make a demo look good and fall apart under questions. Next to it are the five rules we hold ourselves to:

```mermaid
graph TD
    subgraph TrapsVsCredibility["Hackathon Traps vs. Defence Credibility"]
        subgraph Traps["10 Superficial Hackathon Traps"]
            T1["1. 3D Visualizer Mirage: Spinning CAD with zero thermodynamic state"]
            T2["2. Hard-Coded Dashboards: Pre-baked sine waves disconnected from physics"]
            T3["3. Thresholds Disguised as AI: Wrapping 'if CHT > 140' in a class"]
            T4["4. Random Fault Toggling: UI buttons forcing variables to red"]
            T5["5. Fabricated RUL Precision: Claiming RUL = 14.32 h on zero wear data"]
            T6["6. Altitude-Blind ML: Sea-level models false-alarming at 25,000 ft"]
            T7["7. Disconnected Simulators: Flight game and AI charts with no link"]
            T8["8. Train-on-Test Cheating: Testing neural nets on training faults"]
            T9["9. Sensor-Blind Diagnosis: Broken probe treated as engine explosion"]
            T10["10. Zero Deployment Path: Cannot ingest real CAN or integrate on test rig"]
        end

        subgraph Pillars["5 Defence Credibility Pillars"]
            P1["1. Physical Traceability: Every residual traceable to energy conservation"]
            P2["2. Real-World Telemetry: J1939-style CAN frames with DBC decoding; limits checked on real 914 flights"]
            P3["3. Sensor vs Engine Isolation: coupled-channel evidence separates probe from plant"]
            P4["4. Honest Uncertainty: 95% conformal intervals with MEASURED coverage"]
            P5["5. Actionable Guidance: registry mitigation, maintenance action, glide reach"]
        end
    end
```

Each rule is backed by a test or a measured report: the real-flight limits check (NASA ACES), a method check of the RUL intervals on NASA C-MAPSS (a turbofan benchmark, so it shows the method works, not aero-piston accuracy), the drift-vs-bias isolation tests and the golden copilot answers. Simulator results are labelled SIMULATION and never quoted as field accuracy.

---

## Related Systems

- [Introducing PS-26054](01-introducing-ps26054.md)
- [Introducing ANUMAAN](03-introducing-anumaan.md)
- [System Architecture](04-system-architecture.md)
- [The Digital Twin Core](05-the-digital-twin.md)
- [Residual Analysis](08-residual-analysis.md)
- [Fault Diagnosis and FMECA](11-fault-diagnosis.md)
