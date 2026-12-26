# How ANUMAAN decides: logic, sources and validation

For the team, the guide and reviewers. State of branch Beta, 26 Dec 2026, night. **SIM** = measured on our simulator. **REAL** = measured on real data. **ASSUMED** = our own choice, no source.

## The chain
readings -> what a healthy engine would read -> gap -> is it abnormal? -> which fault? -> how serious? -> how much life is left?

| Step | Logic | Where (Beta) | Validated by | Weak point |
|---|---|---|---|---|
| 1. Healthy prediction | Thermodynamic model of the engine at the same lever, altitude and air temperature | `backend/sim`, `backend/twin` | Physics tests (T-PHY); published power and fuel figures | 132 physics settings are ASSUMED. The simulator and the twin share this model |
| 2. Gap | Reading minus prediction, divided by the engine's own noise from a healthy run | `backend/detect/calibration.py` | 20 of 20 healthy tails without a false alarm (SIM) | On a real engine it comes from recorded healthy flights (`calibrate_from`, D93), used on NASA flights (REAL). Someone must vouch that they were healthy |
| 3. Abnormal? | Three scorers (distance, largest gap, fly-inspired), thresholds from conformal calibration and, with an hour or more of record, a limit on alarm events per hour (D95); 3 of 5 samples; a drift detector | `backend/detect` | 1 % false alarms: 40.8 % of fault samples caught by the fly scorer, 40.9 % Mahalanobis, 42.6 % nearest neighbour (SIM). NASA ACES healthy flights, separate study: 0.73 % false alarms with within-flight comparison (REAL) | Whole app on real healthy flights: 0.53 false alarms per hour, target 0.1 (REAL). The fly scorer ties simple methods |
| 4. Which fault? | Bayes: compare the gaps with the stored pattern of every fault | `backend/diagnose/isolator.py` | 142 engine faults: right one in the top 3 for 123, first for 111 (SIM, browser run 25 Dec) | Patterns come from our simulator. Mild faults are missed |
| 4b. Second opinion | A fly-inspired memory compares the pattern with remembered faults. Advice only: it changes no decision | `backend/diagnose/fly_memory.py`, D92 | Confident diagnosis and memory agrees: right in 95 to 98 %; differs or unfamiliar: 40 to 81 % (SIM) | Alone it is not better than step 4; nearest neighbour gives a similar signal |
| 5. How serious? | Manual limits, diagnosis graded by severity; a fault that grounds the aircraft needs two agreeing readings | `backend/status`, D60, D91 | A bad exhaust sensor grounded the 912 in 12 of 12 runs, now 0 of 12 (SIM) | Grading thresholds are ASSUMED |
| 6a. Minutes to a limit | Trend of the gap, extended to the manual limit | `backend/prognose/trends.py` | True crossing inside the interval for 83 % of 103 predictions (SIM) | Announces 16 of 20 crossings |
| 6b. Hours of life | Gradient boosting on simulated wear, with a 95 % interval | `backend/prognose/rul_service.py` | 94 to 97 % inside the interval per engine type, 100 unseen engines (SIM) | **Not defensible as real hours: the wear speeds are ASSUMED.** Simulated engines last 528 to 884 h on average against published overhaul intervals of 1,200 to 2,000 h. It knows five wear types, not sudden faults |
| 6c. Mission outlook | Chance of reaching no engine limit, from 6a. For Rotax also the chance of no power loss, from a published rate | `backend/mission/outlook.py`, D97, D98 | Arithmetic; reacts to faults (SIM) | The rate is an average of light aeroplanes (ATSB AR-2013-107), not of UAVs. None for the diesels |
| 6d. Life use per part | Published laws: how much faster than normal | `backend/prognose/life_use.py`, D97 | Right part reacts to each fault (SIM) | A rate, not hours. Head constants provisional |

A correct interval on simulated engines (6b) shows that the model predicts **our simulator**. It says nothing about real life.

## First test on real faults (marine diesel, not our engine)

| Step | On our simulator | On real faults |
|---|---|---|
| False alarms | near the 1 % target | **13 to 20 %** |
| Fault sections detected | 40.8 % at 1 % false alarms | 69 to 71 %, at the higher false-alarm rate |
| Right fault, claimed confidence | claims 70 % or more: right in 84 to 93 % | **claims 93 %, right in 57 %** |

The tests differ in engine, faults and readings, so the columns show a gap, not its exact size. Details: [../experiments/real_faults/README.md](../experiments/real_faults/README.md). Until a real engine has been used to calibrate them, neither the false-alarm rate nor the confidence may be promised.

## What changed on 26 December 2026
The invented failure rates, the damage copied from cylinder 1 and the shock-cooling rule are gone. Remaining life in hours (6b) is still learned from simulated wear and is labelled so. Reasons and costs of each choice: Beta, `docs_site/technical/24-engineering-decisions.md`.

**Still open:** a reference life, a second source for the cylinder-head constants, oil pressure in the bearing margin.

## Rules for every number
1. A constant has a source, or it is labelled ASSUMED on screen and in the paper.
2. The source is checked against itself before use. This caught one bad table.
3. A result names its evidence: SIM, public data, or real flight.
4. A method is compared with a simple baseline on engines it has not seen.
