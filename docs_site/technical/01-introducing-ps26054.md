# SIH Problem Statement 26054

> **Built vs roadmap.** Items marked *(roadmap)* are designed but not built or not certified; everything else is running code with a test or a measured report (docs/verification/). ANUMAAN is a research prototype: it is not certified to DO-178C, CEMILAC or ASTM standards.

DRDO, under the Department of Defence R&D, set this problem for the Smart India Hackathon. It sits in the Software category, under the Robotics and Drones theme, and its title is **AI-Enabled Real-Time Digital Twin System for Health Monitoring, Fault Prediction and Mission Reliability Enhancement of Aero Piston Engines used in MALE UAVs**.

A 3D model that spins on a screen would not answer it. DRDO wants a twin that follows a running engine, works out what its sensors cannot measure, and tells the operator what a fault means for the flight. This page covers the problem as DRDO wrote it, then where ANUMAAN answers each part.

---

## Where these aircraft fly

The Indian Armed Forces use Medium Altitude Long Endurance (MALE) and tactical unmanned aircraft, such as the **ADE Tapas-BH-201**, **Archer** and **Rustom-II**, for long surveillance flights, maritime patrol and border security.

A single-engine pusher aircraft has nothing to fall back on. If the engine stops, the mission ends, and the aircraft and its payload may come down over contested ground or in mountains nobody can reach.

The engines have to cope with a wide range of conditions:
- **Altitude:** sea level (0 ft) to $30,000\text{ ft}$ AMSL.
- **Temperature:** from a $-40^\circ\text{C}$ cold soak at forward airfields (e.g., Ladakh, Siachen, AFS Leh) to $+50^\circ\text{C}$ with heavy dust (e.g., Thar Desert, AFS Jodhpur).
- **Engines:** turbocharged petrol engines (Rotax 914 F, Rotax 915 iS), common-rail aero-diesels (Austro Engine AE300), and Indian diesel engines (DRDO VRDE Jayem 2.2L).

```mermaid
graph TD
    subgraph OperationalContext["Indian Defence Operational Flight Envelope"]
        Cold["High-Altitude Cold Soak<br/>AFS Leh / Ladakh (-40°C, 30,000 ft)<br/>Reduced air density, rapid cooling"]
        Hot["Desert Summer Operations<br/>AFS Jodhpur / Thar (+50°C, High Dust)<br/>Turbine thermal limits, oil breakdown"]
        Fleet["Target Powerplants<br/>Rotax 914/915 iS, Austro AE300, VRDE 2.2L<br/>Dual FADEC, Turbocharged, Heavy Fuel"]
        
        Cold --> Fleet
        Hot --> Fleet
    end
```

Most UAV engine monitoring uses fixed limits. If Cylinder Head Temperature passes $135^\circ\text{C}$, an alarm sounds. That goes wrong in two ways:
1. **The alarm is late.** By the time it sounds, the heat or wear has already done permanent damage.
2. **The alarm is wrong.** Thin air or a cold day at Siachen moves every normal reading, so a healthy engine can trip a fixed limit in the middle of a manoeuvre.

---

## What DRDO asks for, parts A to F

**A. Digital twin core.** A virtual engine that stays in step with live engine data, built in modules so that new engines and platforms can be added. Real-time data input is the starting point.

**B. Health monitoring.** Continuous checks on each engine subsystem, with health indices for predictive maintenance. Eight groups of readings are named: RPM, Cylinder Head Temperature, Exhaust Gas Temperature, oil pressure and temperature, fuel flow, vibration signatures, battery and alternator health, and injection timing parameters.

**C. Fault detection and prediction.** Moving from fixed limits to prediction for eight problems: misfire conditions, injector abnormalities, cooling degradation, lubrication issues, sensor drift or failure, combustion instability, overheating trends, and abnormal vibration patterns.

**D. AI/ML layer.** Learning methods for anomaly detection, Remaining Useful Life, trend analysis and maintenance recommendations.

**E. Simulation and replay.** Playing back past missions and simulating the engine under stress: high altitude, endurance missions, hot weather and rapid throttle changes.

**F. Dashboard.** One interface for UAV operators, propulsion engineers and maintenance teams, with live engine health, fault alerts, efficiency trends, maintenance advice and a health report for each mission.

DRDO also lists areas where it would like to see new ideas: physics-informed AI, edge AI for UAVs, lightweight onboard analytics, models that combine thermodynamics with data, federated learning, explainable AI for fault diagnosis, secure telemetry, and autonomous maintenance advice.

---

## How we read the problem

We took the statement apart and found five things a good answer has to do:

```mermaid
graph TD
    subgraph CoreDRDOIntent["The Five Pillars of DRDO's Solution Intent"]
        P1["Pillar 1: Real-Time Synchronization<br/>Not an offline CAD animation, but an active UKF state observer<br/>mirroring thermodynamic lag and fluid pressures via live CAN telemetry."]
        P2["Pillar 2: True Multi-Physics Modeling<br/>0D/1D thermodynamics, mass/energy conservation, and lubrication physics<br/>acting as the deterministic baseline that constrains and guides AI."]
        P3["Pillar 3: Honest AI/ML<br/>Unsupervised anomaly detection with dynamic EVT thresholds;<br/>RUL stated with conformal 95% intervals whose coverage is measured, not assumed."]
        P4["Pillar 4: Tactical Mission Reliability<br/>Translating thermodynamic degradation into operational pilot guidance:<br/>time to a limit, mission outlook, reachable airfields."]
        P5["Pillar 5: Defence Sovereignty & Modularity<br/>Self-contained, offline execution; a DO-178C-style certification path (roadmap);<br/>plug-and-play modularity supporting VRDE test benches and indigenous engines."]

        P1 <--> P2
        P2 <--> P3
        P3 <--> P4
        P4 <--> P5
        P5 <--> P1
    end
```

1. **Follow the engine in real time.** The twin follows every set of readings, from the simulator, a recording or the CAN bus. A Kalman filter estimates cooling health, and virtual sensors give peak cylinder pressure, turbine inlet temperature and oil-film thickness.
2. **Model the physics.** A mean-value engine model with separate cylinders covers air path, turbocharger, combustion, propeller, heat, oil and vibration. It removes the effect of altitude, weather and lever from every reading.
3. **Be honest about the AI.** The learned models work on **normalized physics residuals**, not raw temperatures. They use Extreme Value Theory (EVT) and conformal prediction intervals that aim for 95% coverage (measured: 91-97% by engine on the simulator, 91-95% on NASA C-MAPSS) instead of a single number with no error range.
4. **Help with the mission.** Will the engine reach a limit before the mission ends? If it stops, which airfield can the aircraft reach?
5. **Work without outside help.** ANUMAAN can run offline (a local language model is optional). A certification path along CEMILAC DDPMAS / DO-178C and an ASTM F3269-style run-time monitor are roadmap, not built or certified.

---

## Where ANUMAAN answers it

| The problem statement asks for | What ANUMAAN does | Measured |
| :--- | :--- | :--- |
| **A digital twin of the engine** | A thermodynamic model of the healthy engine follows the same lever, altitude and air temperature | [Residual Analysis](08-residual-analysis.md) |
| **Real-time telemetry** | A live engine link over a CAN bus (shown with a simulated engine as a separate program), the built-in simulator, or a recorded flight | 2.4 ms from state to screen (95th percentile) |
| **Injection timing, efficiency trends** | Timing from the engine control unit beside its nominal value; thermal efficiency over the last hour | On the engineer screens |
| **Monitoring** | Sensor check, alarms, slow-drift detection | 0.53 false alarms per hour on 17 hours of real NASA flights; our goal is 0.1 |
| **Fault prediction** | Ranked faults with probabilities; time to each engine limit | 246 of 284 faults in the first three, 221 first (simulation) |
| **Degradation and remaining life** | Rate of use per part from published laws; remaining life from simulated engines | [Degradation](13-degradation-modeling.md), [Remaining life](14-remaining-useful-life.md) |
| **Mission reliability** | Chance of reaching no engine limit; chance of no power loss for Rotax engines from a published rate; glide range | [Mission reliability](17-mission-reliability.md) |
| **Historical replay** | Recordings with a hash manifest, played back and analysed again | [Operator station](20-operator-gcs.md) |
| **Dashboard** | Runtime console, 3D twin, tactical workspace | [Operator station](20-operator-gcs.md) |
| **Deployment roadmap** | Five stages from demonstrator to fleet use | [Deployment roadmap](25-deployment-roadmap.md) |

---

## Who is involved

The problem comes from DRDO, in the Ministry of Defence. These are the laboratories, manufacturers and certification bodies around it:

```mermaid
graph TD
    subgraph DRDOStructure["DRDO & Indian Defence Aviation Infrastructure"]
        MoD["Ministry of Defence (MoD) / Dept of Defence R&D"] --> DRDO["Defence Research & Development Organisation (DRDO)"]
        
        DRDO --> AeroCluster["Aeronautical Systems Cluster (AERO)"]
        AeroCluster --> ADE["ADE (Aeronautical Development Establishment)<br/>Lead Lab: MALE UAVs (Tapas-BH-201, Archer-NG)"]
        AeroCluster --> CEMILAC["CEMILAC<br/>Military Airworthiness & Certification Authority"]
        
        DRDO --> ArmamentCluster["Armaments & Combat Systems (ACE)"]
        ArmamentCluster --> VRDE["VRDE (Vehicle Research & Dev Establishment)<br/>Piston Engine Design & Dyno Test Facilities"]
        
        DRDO --> PropulsionCluster["Aero Engines Cluster"]
        PropulsionCluster --> GTRE["GTRE (Gas Turbine Research Establishment)<br/>Turbofan Propulsion & FADEC Tech"]

        DGAQA["DGAQA<br/>Directorate General of Aeronautical Quality Assurance"]
        Industry["Production Partners: HAL & BEL"]
        Services["Armed Forces (Indian Air Force, Navy, Army)"]
    end
```

| Organization | Location | Operational Role & Relevance to PS 26054 |
| :--- | :--- | :--- |
| **ADE (Aeronautical Development Establishment)** | Bengaluru | Primary DRDO lab for Indian MALE UAVs (Tapas-BH-201, Archer-NG). Governs flight test data, GCS architecture, and propulsion airframe integration. |
| **VRDE (Vehicle Research and Development Establishment)** | Ahmednagar | Premier DRDO lab for reciprocating internal combustion engines. Operates multi-cylinder dynamometer test cells and develops indigenous UAV engines (ABHAY series). |
| **CEMILAC (Centre for Military Airworthiness and Certification)** | Bengaluru | Statutory regulatory body for military airworthiness certification in India. Mandates compliance with DDPMAS, DO-178C, and DO-254 standards. |
| **DGAQA (Directorate General of Aeronautical Quality Assurance)** | New Delhi / Field Units | Regulatory agency under Department of Defence Production overseeing manufacturing quality audits, bench instrumentation, and flight safety surveillance. |
| **GTRE (Gas Turbine Research Establishment)** | Bengaluru | Lead lab for aero turbine propulsion. Provides cross-domain expertise in FADEC architectures, telemetry acquisition, and high-temperature sensor standards. |
| **HAL (Hindustan Aeronautics Limited)** | Bengaluru / Kanpur | Primary defence manufacturing partner. Production agency for Tapas and Archer UAVs, responsible for engine assembly and flight line servicing. |
| **BEL (Bharat Electronics Limited)** | Bengaluru / Hyderabad | Defence manufacturing partner producing tactical GCS consoles, Ku/C-band datalinks, SATCOM terminals, and STANAG 4586 modems. |

---

## Why an Indian system matters

*Atmanirbhar Bharat*, the government's self-reliance programme, is a large part of why DRDO is asking.

1. **Imported engines can be cut off.** In several international conflicts, foreign aero-engine suppliers (such as European and North American manufacturers of Rotax 914/915 powerplants) stopped shipping engines and spare parts under dual-use export embargoes. A blocked supply chain can ground a whole UAV fleet.
2. **Their data can be closed.** Foreign engine controllers often encrypt their diagnostic protocols (CAN/UDS/XCP) and do not share detailed combustion maps with military operators. A twin owned in India gives an independent view of the engine, whoever built it.
3. **Indian engines need testing.** DRDO is developing its own four-stroke aero-engines (such as the VRDE 180 HP program). Using the twin on the test bench at VRDE Ahmednagar can point to local cooling and friction problems before expensive flight trials.

---

## Formal Evidentiary Classification Standards

To maintain engineering discipline and prevent ambiguous claims, all technical capabilities throughout this documentation follow a five-tier evidentiary standard:

1. **[PS Mandated]:** Directly and unambiguously mandated in DRDO Problem Statement 26054.
2. **[Aerospace Standard]:** Established in peer-reviewed aerospace standards and certification baselines (AIAA, IEEE, SAE, NASA, RTCA).
3. **[Physically Derived]:** First-principles aerothermodynamic and kinematic derivations validated across operating envelopes.
4. **[Calibrated Specification]:** Calibrated against bench test cells, high-fidelity HIL hardware, and published manufacturer parameters.
5. **[Production Configuration]:** Configured for tactical MALE UAV operational deployment.

---

## Where to read next

- [System architecture](04-system-architecture.md)
- The twin and its physics: [digital twin](05-the-digital-twin.md), [engine physics](06-engine-physics.md), [telemetry and sensors](07-telemetry-and-sensors.md), [residual analysis](08-residual-analysis.md)
- Finding faults: [AI/ML](09-ai-ml-architecture.md), [novelty coding](10-bio-inspired-sparse-novelty-coding.md), [fault diagnosis](11-fault-diagnosis.md), [vibration](12-vibration-analysis.md)
- Looking ahead: [degradation](13-degradation-modeling.md), [remaining useful life](14-remaining-useful-life.md), [datasets](15-dataset-strategy.md), [missions](16-mission-planning.md), [mission reliability](17-mission-reliability.md)
- The 3D view: [3D digital twin](18-3d-digital-twin.md), [Blender](19-blender-and-simulation-environment.md)
- Using and checking it: [operator station](20-operator-gcs.md), [validation](21-validation-and-experiments.md), [demonstration](22-end-to-end-demonstration.md), [technology stack](23-technology-stack.md)
