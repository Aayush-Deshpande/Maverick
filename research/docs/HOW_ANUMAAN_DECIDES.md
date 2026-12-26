# How ANUMAAN decides: logic, sources and validation

For the team, the guide and reviewers. State of branch Beta, 26 Dec 2026. **SIM** = measured on our simulator. **REAL** = measured on real data. **ASSUMED** = our own choice, no source.

## The chain
readings -> what a healthy engine would read -> gap -> is it abnormal? -> which fault? -> how serious? -> how much life is left?

| Step | Logic | Where (Beta) | Validated by | Weak point |
|---|---|---|---|---|
| 1. Healthy prediction | Thermodynamic model of the engine at the same lever, altitude and air temperature | `backend/sim`, `backend/twin` | Physics tests (T-PHY); published power and fuel figures | 132 physics settings are ASSUMED. The simulator and the twin share this model |
| 2. Gap | Reading minus prediction, divided by the engine's own noise from a healthy run | `backend/detect/calibration.py` | 20 of 20 healthy tails without a false alarm (SIM) | On a real engine this run must come from recorded healthy flights: not built |
| 3. Abnormal? | Three scorers (distance, largest gap, fly-inspired), thresholds from conformal calibration, 3 of 5 samples, plus a drift detector | `backend/detect` | 1 % false alarms: 40.8 % of fault samples caught by the fly scorer, 40.9 % Mahalanobis, 42.6 % nearest neighbour (SIM). NASA ACES healthy flights, separate study: 0.73 % false alarms with within-flight comparison (REAL) | The fly scorer ties simple methods, it does not beat them |
| 4. Which fault? | Bayes: compare the gaps with the stored pattern of every fault | `backend/diagnose/isolator.py` | 142 engine faults: right one in the top 3 for 123, first for 111 (SIM, browser run 25 Dec) | Patterns come from our simulator. Mild faults are missed |
| 4b. Second opinion | A fly-inspired memory compares the pattern with remembered faults. Advice only: it changes no decision | `backend/diagnose/fly_memory.py`, D92 | Confident diagnosis and memory agrees: right in 95 to 98 %; differs or unfamiliar: 40 to 81 % (SIM) | Alone it is not better than step 4; nearest neighbour gives a similar signal |
| 5. How serious? | Manual limits, diagnosis graded by severity; a fault that grounds the aircraft needs two agreeing readings | `backend/status`, D60, D91 | A bad exhaust sensor grounded the 912 in 12 of 12 runs, now 0 of 12 (SIM) | Grading thresholds are ASSUMED |
| 6a. Minutes to a limit | Trend of the gap, extended to the manual limit | `backend/prognose/trends.py` | True crossing inside the interval for 83 % of 103 predictions (SIM) | Announces 16 of 20 crossings |
| 6b. Hours of life | Gradient boosting on simulated wear, with a 95 % interval | `backend/prognose/rul_service.py` | 95.8 % inside the interval on 20 unseen tails (SIM) | **Not defensible as real hours: the wear speeds are ASSUMED.** Simulated engines last 528 to 884 h on average against published overhaul intervals of 1,200 to 2,000 h. It knows five wear types, not sudden faults |
| 6c. Mission survival % | Monte Carlo over part failure rates | `backend/mission/reliability.py` | Arithmetic only | **The failure rates are ASSUMED.** The percentage must not be quoted |
| 6d. Head fatigue counter | Rainflow counting and Miner's rule | `backend/evaluation/damage_accumulation.py` | Counting method only | Its constants are placeholders |

A correct interval on simulated engines (6b) shows that the model predicts **our simulator**. It says nothing about real life.

## First test on real faults (marine diesel, not our engine)

| Step | On our simulator | On real faults |
|---|---|---|
| False alarms | near the 1 % target | **13 to 20 %** |
| Fault sections detected | 40.8 % at 1 % false alarms | 69 to 71 %, at the higher false-alarm rate |
| Right fault, claimed confidence | claims 70 % or more: right in 84 to 93 % | **claims 93 %, right in 57 %** |

The tests differ in engine, faults and readings, so the columns show a gap, not its exact size. Details: [../experiments/real_faults/README.md](../experiments/real_faults/README.md). Until a real engine has been used to calibrate them, neither the false-alarm rate nor the confidence may be promised.

## Correction to our own documentation
`docs_site/technical/13-degradation-modeling.md` describes Arrhenius, Paris, Archard and ISO 281 models as part of the system. We found none of them in the running damage code. It has to be rewritten to match what is built.

## The remaining-life redesign (proposed, tested in an experiment, not in the app)
1. For each part, a published law turns measured readings into a **rate of life use** relative to normal cruise.
2. The rate is added up over time (Miner's rule), so past overheating stays counted after a repair.
3. Life left = unused share / present rate. The part with the least left sets the engine's figure.
4. Heading for a limit within the mission: the minutes to the limit (6a) are shown first.
5. No published constant, or outside the tested range: "no data".

First test: coolant loss uses up the cylinder head 3.7 to 17 times faster, a blocked oil cooler the oil 5.9 to 14 times faster, and parts the fault does not heat stay at 1 (SIM). Method, traps and limits: [../experiments/life_physics/README.md](../experiments/life_physics/README.md).

**Still open before it may replace 6b:**
- A reference life. The published overhaul interval can only be a labelled scale. VRDE has none.
- A second source for the cylinder-head constants: the published table contradicts itself.
- Oil pressure in the bearing margin.
- Mission survival: NASA logbook statistics (L12) could replace our invented rates, as an average for light petrol aircraft without turbo parts.

## Rules for every number
1. A constant has a source, or it is labelled ASSUMED on screen and in the paper.
2. The source is checked against itself before use. This caught one bad table.
3. A result names its evidence: SIM, public data, or real flight.
4. A method is compared with a simple baseline on engines it has not seen.
