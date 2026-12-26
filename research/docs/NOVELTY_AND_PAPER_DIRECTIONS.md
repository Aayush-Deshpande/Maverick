# What could be new, for AI and software engineers

26 Dec 2026. Web search plus reading the front pages of the closest papers. **Not a systematic review: "not found" is not "nobody did it".** Before claiming novelty, run the Scopus search of the survey protocol.

## Closest work, and what it already covers

| Work | What it does | What that means for us |
|---|---|---|
| Baddou, Dadda, Rzine (2026), Sensors 26, 5239, 10.3390/s26165239 | Data-driven and physics-aware networks side by side; their **disagreement** and confidence set an escalation rate and a "deployability class". Paderborn bearings | "Disagreement between physics and data" is taken. We cannot claim it as new |
| Song, Lee, Fecarotti, van Houtum (2026), PHM Society European Conference, paper 5015 | Unknown faults named with high confidence; contrastive learning plus a **Hopfield (associative memory) energy score** | "Associative memory for unknown faults" is close to taken |
| Nguyen et al. (2026), Agentic4PDM, arXiv 2610.17786 (preprint) | LLM agents investigate; a deterministic host controls which evidence counts | "Rules govern the LLM" is taken for signal diagnosis |
| Kunze et al. (2026), arXiv 2612.22224, accepted at IEEE IECON 2026 | LLM queries a knowledge graph of a **simulated aircraft engine fuel system**: top-5 accuracy 76 % over nine fault scenarios | Closest aviation LLM paper. Fuel system only |
| Luo et al. (2026), arXiv 2612.13230 (preprint) | LLM agent for planetary gears; finds weak use of counter-evidence | Shows how to judge the process, not only the answer |
| Spi-Fly (2026), Neuromorphic Computing and Engineering (seen in news only) | Few-shot, continual fly-inspired learning for smells | Fly few-shot learning is taken; use on machine faults not found |
| Shen, Dasgupta, Navlakha (2021), FlyModel, arXiv 2107.07617 | Why fly circuits forget less | Background |

| Erdem et al. (2026), Aerospace 13, 1156, 10.3390/aerospace13121156 | Seven models of fuel flow and exhaust temperature on **four real Boeing 747 flights**, leaving one flight out. Intervals calibrated for 90 % cover 86 to 90 % on average, 57 % at worst | "Intervals fail on unseen real flights" is shown for turbofans. Ours adds a diagnosis, a system trained only in simulation, and piston engines |

## Second real result: healthy flights (26 Dec, evening)

The whole application on a real Rotax 914: 5.5 false alarms per hour as built on the simulator, 0.53 after four fixes ([../experiments/aces_app](../experiments/aces_app/README.md)). For the implementation paper this gives the story its middle part: **which simulator assumptions broke, and what each repair gained and cost.** Two findings strengthen it: a public dataset used as healthy holds four losses of combustion, and an alarm that looked better was partly switched off. A fair test needs flights we have not looked at.

## Directions, ranked for this team

### 1. Does agreement survive contact with reality? (recommended implementation paper)
**Question:** when a diagnosis system built only on simulation meets a real or different engine, which trust signal still tells right from wrong: its own confidence, a second method, or conformal sets?
- **Why it fits:** machine learning evaluation, no engine expertise needed, and it answers what DRDO would ask first.
- **Possible contribution:** a pre-registered comparison of trust signals under a growing gap between simulator and reality, on aero piston engines, with healthy real UAV flights as the false-alarm test. The parts exist; we did not find this comparison.
- **Have:** the simulator, 142 fault cases, the first result (agree 95 to 98 %, differ 40 to 81 %), NASA ACES flights.
- **First real evidence (26 Dec, [../experiments/real_faults](../experiments/real_faults/README.md)):** on real marine diesel faults the diagnosis formula claims 93 % confidence and is right in 57 %. False alarms are 13 to 20 % against a 1 % target. Agreement with a second method beats own confidence in one of two settings, so the question is open, which is what a paper needs.
- **Need:** a "different engine" simulator with changed physics; the marine engine dataset with real labelled faults; bootstrap intervals; baselines (posterior, entropy, conformal sets, nearest neighbour, ensemble).
- **Fails if** the advantage over the isolator's own confidence disappears. It already does on mild faults, so this is a real risk. A negative result is still publishable if the test is fair.

### 2. An assistant that cannot contradict the engine (best fit for agentic AI)
**Question:** how often does an LLM maintenance assistant state something the live engine state does not support, and how much do deterministic checks remove?
- **Have:** a tool-using copilot, checks for numbers and status, official manuals, faults with known truth.
- **Possible contribution:** a public test set for aero piston engines (wrong number, wrong status, invented manual page, ignored counter-evidence, answering when data is missing) and an ablation of each check over several models.
- **Risk:** the field moves monthly (three of the works above are from Oct to Dec 2026).

### 3. Life use that reacts to the diagnosed fault
**Have:** ../experiments/life_physics. **Problem:** no real life data, one contradictory source table, and it needs material science. Good for the product and as a section of a paper, weak as our main paper.

### Do not build a paper on
- "Fly brain beats machine learning": it ties simple methods in both our studies.
- Accuracy on our own simulator alone.

## Survey paper
Still first. Two questions now stand out: which piston-engine studies test on data from outside their own simulator or test rig, and which report how they behave on faults they never saw.

## What DRDO would need, against the problem statement

| Required (docs/00) | State | Biggest gap |
|---|---|---|
| Real-time twin, dashboard, replay, mission conditions | Built | Runs on simulated data |
| Fault detection, 8 target faults | Built | No proof on real faults |
| RUL and degradation trends | Built, **not defensible** | Invented wear speeds |
| CAN / SocketCAN | Virtual bus | No live source |
| Explainable diagnosis, maintenance advice | Built | Trust signal new (D92) |
| Edge and lightweight analytics | Small models | Never measured on a board |
| Deployment roadmap | docs/REAL_ENGINE_INTEGRATION.md | Calibration from recorded flights |

**Order of work:** real NASA flights through the CAN path into the app, false alarms per hour; marine engine faults; life-use rates and removal of the survival percentage; then the trust-signal study.
