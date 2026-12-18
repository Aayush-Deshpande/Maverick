# Domain mastery: what a team member must understand

Written for computer-science students. No engine physics is needed beyond what is here.

## 1. The setting

- **MALE UAV**: Medium Altitude Long Endurance drone. Flies at 15,000-30,000 ft for 12-30 h on intelligence, surveillance and relay missions. India's TAPAS-BH-201 (DRDO) is one.
- **Aero piston engine**: a 4-cylinder engine (petrol like the Rotax 912/914/915, or diesel like the Austro AE300 and VRDE 2.2 L) that turns a propeller. Turbocharged versions (914, 915, AE300, VRDE) push extra air in so they keep power at altitude.
- **Single point of failure**: most of these drones have one engine. An engine failure means a forced landing or loss of the aircraft.
- **Ground Control Station (GCS)**: where the crew flies the drone and watches its health.

## 2. The sensor readings (the "features" our AI sees)

| Reading | Short name | What it tells you |
|---|---|---|
| Engine speed | rpm | how hard the engine is turning |
| Cylinder head temperature | CHT | how hot each cylinder runs (cooling health) |
| Exhaust gas temperature | EGT | how well each cylinder burns its fuel |
| Oil pressure / temperature | oil_p / oil_t | lubrication health |
| Coolant temperature | coolant_t | radiator and water-pump health |
| Manifold pressure | map_kpa | how much air goes in (turbo, leaks) |
| Fuel flow / fuel pressure / rail pressure | fuel_flow, fuel_p, rail_p | fuel supply and injectors |
| Vibration orders | vib_* | imbalance, bearings, gearbox |
| Bus voltage | bus_v | alternator and battery |

Each engine has published limits (for example Rotax 912 iS: EGT max 950 C, oil pressure min 0.8 bar) in its operator manual. ANUMAAN keeps them in `configs/engines/*.json` with the source of each value.

## 3. Fault taxonomy (what can go wrong)

ANUMAAN's registry (`configs/faults.json`) has 44 faults in two families:

- **Process faults F01-F37** (the engine itself is sick): misfire and ignition loss, injector coking or sticking, cooling degradation (radiator blockage, coolant loss, water pump), lubrication (oil pressure loss, oil cooler), induction (air filter blockage, boost leak, turbo wear), fuel supply (pump, rail pressure decay), mechanical (bearing wear, propeller imbalance, gearbox), electrical (alternator, battery), ECU lane loss.
- **Sensor faults S01-S07** (the engine is fine, the measurement is wrong): stuck, bias, drift, noise, dropout, out of range, frozen.

**Key idea for diagnosis:** a process fault moves several physically linked readings together (a blocked radiator raises coolant and every CHT). A sensor fault moves only one reading. That difference is how the system tells "engine problem" from "bad sensor".

## 4. Health monitoring vocabulary

| Term | Plain meaning |
|---|---|
| Digital twin | a live software copy of a physical asset, kept in sync with its data |
| Residual | measured value minus the value the twin expected |
| Anomaly detection | deciding that the data no longer looks like normal behaviour |
| Fault isolation / diagnosis | deciding which fault caused the anomaly |
| Prognostics | predicting future health: degradation trend and remaining useful life |
| RUL | remaining useful life: time or cycles until a limit or failure |
| Health index | one number summarising condition (we prefer residuals and hazards; see 09) |
| False alarm | an alarm on a healthy engine; operators stop trusting a system that cries wolf |
| Conformal prediction | a method that turns any model's scores into thresholds or intervals with a guaranteed error rate on data like the calibration data |
| CUSUM | cumulative sum chart: adds up small deviations so a slow drift is noticed |
| Kalman filter (UKF) | an estimator that blends a model's prediction with noisy measurements; the "unscented" version handles non-linear models |
| FMECA | Failure Modes, Effects and Criticality Analysis (MIL-STD-1629A): a table of how parts fail, how often and how badly |
| Mission reliability | probability a mission finishes without an engine-caused abort |
| Evidence class | SIMULATION, PUBLIC_PROXY (public dataset, not our engine) or REAL_FLIGHT |

## 5. Why thresholds are not enough (the core argument)

A fixed red line on EGT ignores the conditions. On a hot day at full power EGT is high and healthy; at cruise in cold air a failing injector can raise one cylinder by 40 C and stay far below the red line. Comparing with the twin's *expected* value removes the effect of throttle, altitude and weather, so the residual shows only the fault. This is the single idea every member must be able to explain.

## 6. What never to claim

- "Predicts failures on real drones": no field validation exists; fault results are SIMULATION.
- "Extended Kalman Filter": the system runs an **Unscented** Kalman Filter (DECISIONS D19). The old abstract was wrong.
- "SHAP explanations": SHAP is not installed; explanations are the residual channels supporting or contradicting each hypothesis.
- "Federated learning across the fleet" or "edge deployment": research modules only, not wired into the running system.
- "Real-time" without context: the demo runs the simulation 20x faster than real time (D80); latency numbers are server-side.
- "The connectome/fruit-fly reservoir improves detection": the September experiment showed no advantage over a random reservoir (docs/evaluation/E19_connectome_reservoir.json).
- Any VRDE number as fact: most VRDE data is ASSUMED.
- Any accuracy as field accuracy: C-MAPSS is a public turbofan simulation (PUBLIC_PROXY).
