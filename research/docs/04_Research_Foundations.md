# Research foundations

## 1-4. Verified literature

Filled in from the verified 20-paper roster after Checkpoint 2 (Phase 3). Nothing is listed here until it passes the four checks in the playbook §3.2 (PDF, Crossref DOI, Scopus Sources screenshot, numbers traced to the PDF).

## 5. Novelty assessment (18 Dec 2026)

**The obvious framing is taken.** "AI-enabled digital twin for UAV aero-piston engine health monitoring with fault injection and RUL" has been built many times for the same SIH problem statement. A web search on 18 Dec 2026 found several public prototypes (for example TwinGuard Aero, AeroTwin-X, Aeris-Twin, VajraTwin, an SIH team's uav-digital-twin). Their READMEs describe synthetic telemetry, rule- or XGBoost-based fault classes, and no measured evaluation or real-data validation. In the peer-reviewed literature, digital twins with deep learning for aero-engine (turbofan) gas-path monitoring and RUL exist, and a few papers treat general-aviation piston engines (for example a deep-autoencoder anomaly detector for aviation piston engines in The Aeronautical Journal, and a transfer-learning UAV engine fault diagnosis paper in Processes, 2024). These are candidates for Phase 3 and must be verified there before they are cited.

**What is distinctive about ANUMAAN (defensible claims):**
1. **Evaluation-first and blind.** Inference never reads the injected fault or the simulator's truth (enforced by tests/test_no_truth_leak.py). Results are reported with evidence classes, null baselines and several seeds.
2. **One engine-agnostic pipeline, five engines.** Two Rotax spark engines with and without turbo, a turbo spark engine, and two common-rail diesels, with no engine names in the code (enforced by a ratchet test).
3. **Calibrated decisions end to end.** Split-conformal alarm thresholds with a stated false-alarm bound, Bayesian isolation with severity integrated out and explicit ambiguity groups, conformal RUL intervals with measured coverage.
4. **Real-data sanity checks.** No false alarms against limits on 39.2 h of real Rotax 914 flight (NASA ACES); C-MAPSS RUL benchmarked against a null model.
5. **Operator-facing integration.** Status grading, 3D part highlight and a manual-grounded copilot that never makes the decision.

**Recommended framing for both papers:** "an evaluation-first, engine-agnostic applied AI pipeline for health monitoring of small aero piston engines, with calibrated uncertainty at every decision". Not "the first digital twin for UAV engines".

## 6. Corrections list (apply to every deliverable)

| Old claim (source) | Correct statement | Evidence |
|---|---|---|
| "Extended Kalman Filter" (docs/submission/ANUMAAN_Abstract_Summary.txt) | Unscented Kalman Filter (thermal state and cooling-health parameters) | backend/twin/sim_ukf.py, DECISIONS D19 |
| "SHAP breakdown" (abstract) | evidence = supporting / contradicting residual channels per hypothesis; SHAP not installed | backend/diagnose/isolator.py, D36 |
| "Federated updates, differentially private" (abstract) | research module, not wired into the runtime | backend/federation, D37 |
| "Bio-inspired fly layer catches slow joint drift" (abstract) | FlyHash is one of three scorers; slow drift is caught by CUSUM; the connectome reservoir showed no gain over a random reservoir | backend/detect/scorers.py, cusum.py, docs/evaluation/E19 |
| "Ten-mode FMECA taxonomy" (abstract) | 44 registry faults (F01-F37, S01-S07); FMECA priors per mode | configs/faults.json, docs/reliability/fmeca.json |
| "Sanity checks clear in under 40 ms" (abstract) | measured: build-to-screen p95 2.4 ms; no 40 ms measurement exists | docs/verification/perf_2026-12-16.md |
| "Real time" | simulation runs at 20x by default; measured time_scale is reported | D80 |
