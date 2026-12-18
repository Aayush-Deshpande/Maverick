# Landscape of approaches, and the questions you will be asked

## 1. How engine health monitoring is done today (families of approaches)

| Family | Idea | Strength | Weakness | Where ANUMAAN sits |
|---|---|---|---|---|
| Fixed limits (red lines) | alarm when a reading crosses the manual's limit | simple, certified, no data needed | late; blind to conditions; many faults never cross a limit | kept as the safety floor (status evaluator) |
| Trend monitoring | watch readings drift over many flights | catches slow wear | needs long history; ignores conditions | trends and time-to-limit (prognose/trends.py) |
| Model-based (physics residuals) | compare readings with a model's expectation | conditions removed; explainable | needs a model per engine | the twin's expectation is the basis of all detection |
| Data-driven anomaly detection | learn "normal" from data (autoencoders, isolation forest, one-class models) | no physics needed | needs lots of healthy data; hard to explain; false alarms | scorers on calibrated residuals (Mahalanobis, FlyHash novelty, autoencoder channel) |
| Supervised fault classification | train a classifier on labelled faults | high accuracy on seen faults | needs labelled faulty data, rarely available for aircraft | replaced by signature matching with Bayesian posteriors (no labelled real data needed) |
| Data-driven RUL | regress remaining life from features (CNN, LSTM, boosted trees) | strong on benchmarks | point estimates without honest uncertainty | gradient-boosted trees + split-conformal intervals |
| Digital twin platforms | live virtual copy + dashboards | integrates everything | often vendor-locked, large engines only | open, five small engines, one code path |

## 2. Questions by module, with answers

### Everyone
**Q: What is a digital twin, in one sentence?** A software copy of the engine that receives the same inputs and live readings as the real engine, so we can compare what happens with what should happen.

**Q: Your data is simulated. Why should we believe the results?** We say clearly which results are SIMULATION. Two checks use real or public data: 39 h of real Rotax 914 flight (no false alarms from limits) and NASA C-MAPSS (RUL error half of a naive baseline). The inference code never sees the injected fault; a test enforces it.

**Q: What is new compared with the many hackathon prototypes?** Measured evaluation across five engines with one engine-agnostic code path, calibrated thresholds and intervals with stated error rates, and a strict separation between simulator truth and inference.

### M1 Platform and data pipeline (Aayush)
**Q: How does data get from the engine to the screen?** CAN bus frames (SAE J1939 style) or the simulator produce a Frame every tick; the runtime runs detection and diagnosis; the server sends one state message per tick over a WebSocket to every browser. Measured latency from building the state to the screen: 2.4 ms p95.

**Q: Why a WebSocket and not REST polling?** The state changes 20 times a second; polling would send many empty requests and add delay. REST is kept for commands (inject, clear, levers).

**Q: What is the Kalman filter doing?** It blends the model's prediction of temperatures with the noisy sensors to get a cleaner estimate, and it also estimates hidden "health" values such as how well each cylinder head is cooled.

**Q: How do you stop a fake CAN message?** The intrusion detector flags unknown IDs, sequence-counter gaps (missing or replayed frames) and out-of-range values.

### M2 Anomaly detection (Prasad)
**Q: Why not just use the red lines?** Most faults change readings well inside the limits. Residuals against the expected value catch them early; the red lines remain as the last safety net.

**Q: How do you choose the alarm threshold?** Split conformal: score many healthy calibration frames, take the quantile that matches the target false-alarm rate. On data like the calibration data, the false-alarm rate is guaranteed not to exceed the target.

**Q: One noisy sample will trip it.** A persistence gate confirms an alarm only if 3 of the last 5 frames are over the threshold. CUSUM separately accumulates slow drifts.

**Q: What is the FlyHash scorer?** A random sparse expansion of the residual vector inspired by the fruit fly's smell circuit; healthy patterns become familiar, unfamiliar ones score high. It needs no training beyond counting healthy patterns.

### M3 Diagnosis, explainability, copilot (Krushna)
**Q: How do you know which fault it is without labelled fault data?** Each fault's fingerprint (how much each residual moves at full severity) is measured once in the simulator. At run time, Bayes' rule compares the observed residuals with every fingerprint, integrating over unknown severity, and gives a probability per fault.

**Q: How is it explainable?** Each hypothesis lists the readings that support it and the readings its fingerprint predicts but that did not move. The 3D model lights the part.

**Q: Does the LLM make the diagnosis?** No. Diagnosis and status are deterministic. The copilot only explains the live state and cites real manual pages; with no LLM it fills a fixed template from the same tools.

**Q: Top-1 is 71.8 %. Is that good?** Some faults produce almost the same fingerprint (they form ambiguity groups); the system reports the group instead of guessing. The true fault is in the top 3 in 92.3 % of cases.

### M4 Prognostics, mission reliability, evaluation (Suyash)
**Q: How can RUL be trusted?** It is never a single number. The 95 % interval comes from split conformal calibration on whole held-out engines; on C-MAPSS the measured coverage was 91.0-95.4 %.

**Q: What is mission reliability?** The probability the planned mission finishes without an engine-caused abort, computed by simulating the mission many times with random failures drawn from each component's hazard rate.

**Q: Why boosted trees and not an LSTM?** Boosted trees on windowed features are small, fast and already halve the baseline error; the interval method works on top of any model, so a deep model could replace it later.

**Q: How do you make sure the evaluation is fair?** Disjoint train and test seeds (test offset >= 1000), at least 5 seeds, a null baseline in every benchmark, and evidence classes on every number.
