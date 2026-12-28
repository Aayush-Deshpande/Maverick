# The 28 core papers: keep or drop

For the team and the guide. 26 December 2026.

**What this rests on:** the abstract of each Scopus paper, and the sentences about data, testing and limits searched out of the full PDF. It is **not** a full reading. Before a paper is cited, the member who presents it reads it completely and corrects this table. Nobody should quote a number from here without finding it in the PDF.

**Result: 25 keep, 3 swap.** The three swaps are suggestions for the team; the files stay where they are.

## Digital twin platform (Aayush)

| Paper | Verdict | Tested on | What to say about it |
|---|---|---|---|
| Papacharalampopoulos 2026, supervisory control with an LLM | **Keep** | Simulated process plants | Same idea as ours: the LLM writes records and does not decide. The authors call it a proof of concept |
| Reis 2025, edge fault detection for UAVs | **Keep** | Real PX4 flight logs with added faults | Handles gaps and jitter in telemetry. Faults are added, not real |
| Khattach 2025, stream processing for maintenance | **Keep** | General industrial data | Useful for the data pipeline only. No engine |
| Kim 2025, 3D display of sensor data | **Keep** | Demonstration | The only one on our 3D view. It interpolates between sensors, it does not compute physics |
| Jang 2026, intrusion detection on CAN | **Keep** | Recorded cars with injected attacks | The authors warn that it was not tested on unseen attacks or another vehicle |
| Kapteyn 2021, digital twins at scale (C1) | **Keep** | A UAV structure | The reference definition of a digital twin for a UAV |
| Degrave 2022, tokamak control (C2) | **Keep** | Real tokamak after training in simulation | The best example of simulation to reality |

## Anomaly detection (Prasad)

| Paper | Verdict | Tested on | What to say about it |
|---|---|---|---|
| Grigore-Müler 2026, light aircraft monitoring | **Keep** | **Simulated** Cessna 172 (MATLAB) | Closest aircraft to ours. Its remaining life is hours at touchdown in a simulation, like ours: assumed, not measured |
| Erdem 2026, fuel flow and exhaust temperature | **Keep, most important** | **Real flights**, four Boeing 747 | Intervals made for 90 % covered 86 to 90 % on average on unseen flights, but only 57 % for exhaust temperature on one of them. A random split understated the error 1.7 to 2.4 times. This is our own finding, on another engine |
| Zheng 2026, UAV anomalies and their location | **Keep** | One real and one simulated flight, injected anomalies in compass, gyroscope and accelerometer. **No engine data** | The authors ask for tests on naturally occurring faults |
| Mudasir 2026, conformal detection | **Keep** | Simulated chemical plant | Near-perfect scores only on windows after the fault begins; 34.3 % false alarms when the healthy stretch before it is counted. The authors want thresholds that follow gradual change, which we tested on a real diesel |
| Nogueira 2026, alarm persistence | **Keep** | Simulation, and one real wind turbine | Our 3-of-5 rule. Counts alarms against delay |
| Dasgupta 2018, novelty in the fly brain (A1) | **Keep** | Biology and computing | **PDF still missing.** Needs a download by hand |
| Simon 2014, NASA engine monitoring (B1) | **Keep** | Turbofan data | Measured minus expected, from NASA |

## Fault diagnosis and assistants (Krushna)

| Paper | Verdict | Tested on | What to say about it |
|---|---|---|---|
| Li 2024, UAV engine faults from few samples | **Keep, important** | **Real engine**, faults made on purpose (injector and spark plug removed) | One of the few with real piston-engine faults. One laboratory engine, vibration only |
| Yuan 2026, Bayesian network for engine faults | **Keep** | 634 real maintenance records | Diagnosis from records, not from sensors |
| Karkadakattil 2026, simulated UAV telemetry | **Keep as a warning** | Simulation only | Overlapping windows are split at random 70/30, so neighbouring windows can be in both training and test. Good example of why the split matters |
| Zhu 2026, digital twin and document search | **Keep** | 140 questions on bearing data | Closest to our copilot, and it publishes how it was tested |
| Di Maggio 2026, LLM limited to fixed tools | **Keep** | Demonstration | The same rule as ours: the LLM chooses tools, the tools compute |
| Yao 2023, ReAct (D1) | **Keep** | General tasks | Where tool-using agents come from |
| Rudin 2019, interpretable models (D4) | **Keep** | Argument, with examples | Why a readable diagnosis is better than explaining a black box |

## Remaining life and reliability (Suyash)

| Paper | Verdict | Tested on | What to say about it |
|---|---|---|---|
| Özcan 2025, tree ensembles for remaining life | **Keep** | Simulated turbofans (C-MAPSS) | Same kind of model as ours |
| Diao 2026, intervals for remaining life | **Keep, important** | C-MAPSS | Raw intervals held 59 % instead of 80 %; calibration brought them to 80 % |
| Jiang 2026, "health of a UAV engine" | **Swap** | **C-MAPSS turbofans, no UAV engine** | The title promises more than the data. Swap for Lang 2026 (roster 06), whose calibration follows uncertainty |
| Wu 2025, life prediction in a digital twin | **Swap** | C-MAPSS | A third C-MAPSS model adds little. Swap for Tang 2026 (roster 11): remaining life when sensors fail, which we met on real flights |
| Al-Haddad 2025, "mission reliability" | **Swap** | A route-planning benchmark with synthetic stress | It classifies places on a map. No engine and no failure. Swap for He 2025 (roster 10): using the lower end of an interval to decide |
| Arias Chao 2021, N-CMAPSS (C3) | **Keep** | Simulated engines on real flight profiles | A better benchmark than C-MAPSS |
| Fink 2020, deep learning in prognostics (E1) | **Keep** | Review | Best overview |

## What the set shows, taken together

1. **Real piston-engine faults are almost absent.** Of the 20 Scopus papers, one uses faults on a real UAV piston engine, and one uses real maintenance records of aircraft engines.
2. **"UAV" or "engine" in a title is not evidence.** The data are often turbofans or simulations.
3. **Few papers test on a flight or machine the model has not seen.** The one that does so with real flights finds that its intervals can fail.
4. **False alarms are given per sample, rarely per hour of operation.** Operators count alarms per hour.

These four points are the backbone of the survey. They are counts over 28 papers we chose ourselves, so they show a direction. The systematic search has to confirm them.

## Missing from the set

- A paper on mission reliability that uses real engine failure data. ATSB AR-2013-107 (report, not a paper) fills part of this.
- A paper reporting false alarms per flight hour for a piston aircraft.
- Two that need library access: *Fixed-Wing UAV Rotary Engine Anomaly Detection via Online Digital Twin Methods* (IEEE TAES 2024) and *Piston aero-engine fault cross-domain diagnosis* (EAAI 2024). Both are closer to our work than most of the 28.

## Proposed structure of the survey

1. Why small piston engines of UAVs are a separate problem.
2. How the papers were found and chosen.
3. Detection, diagnosis, remaining life and assistants: what is used.
4. **What was it tested on?** One table: simulation, bench or flight; seen or unseen machine; false alarms per hour given or not. This is the main contribution.
5. The gap between simulator and reality, with examples.
6. What a study should report. A checklist others can use.
7. Open questions.
