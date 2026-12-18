# Research pack context: ANUMAAN

This file holds the state of the research pack (handoff/RESEARCH_PACK_PLAYBOOK.md) for this project. Read it before working on any file under `research/`.

## Project

| Field | Value |
|---|---|
| Short name | ANUMAAN (Sanskrit/Hindi "inference") |
| Working title | AI-Enabled Real-Time Digital Twin for Health Monitoring, Fault Prediction and Mission Reliability of Aero Piston Engines in MALE UAVs (from SIH PS-26054; final academic title pending Checkpoint 1) |
| Origin | Smart India Hackathon, DRDO problem statement 26054 (docs/submission/PS_26054_official.txt) |
| Team name | Midnight Ciphers |
| Institution | JSPM's Rajarshi Shahu College of Engineering (RSCOE), Tathawade, Pune; autonomous, affiliated to SPPU |
| Department | Computer Science and Business Systems (CSBS) |
| Academic year | 2026-27, Third Year B.Tech, Third Year Seminar (2023 Pattern) |
| Project / seminar guide | Prof. Vidyashree Kokane |
| Batch coordinator | Dr. Kirti Deshpande |
| HoD CSBS | Dr. K. P. Moholkar |
| Director | Dr. A. M. Badadhe |
| Group no. | 1 (as in the earlier pack) |
| Source of these names | handoff/examples (same team and college; Prasad, 18 Dec: "names ... you will get in example") |
| Venues | none chosen yet (Checkpoint 3) |
| Paper rules | conferences allowed (earlier pack used NeurIPS/ACL); default 2023+ unless foundational; max 1 survey per member |

### Team and modules (Prasad, 18 Dec)

| Module / Deck | Member | PRN | Module |
|---|---|---|---|
| M1 / Deck 1 | Aayush Deshpande | RBT24CB045 | Digital twin platform and real-time data pipeline |
| M2 / Deck 2 | Prasad Bhalerao | RBT24CB026 | AI anomaly detection on engine sensor data |
| M3 / Deck 3 | Krushna Bade | RBT24CB002 | Fault diagnosis, explainable AI and the maintenance assistant |
| M4 / Deck 4 | Suyash Deshmukh | RBT24CB022 | Predictive maintenance, remaining useful life and mission reliability (+ evaluation) |

Framing (Prasad, 18 Dec): applied AI/ML systems, not engine physics. The simulator is a data source, owned by no module; every document must be explainable by a newcomer.

## What the system is

A digital twin of five aero piston engines used on or proposed for MALE UAVs: Rotax 912 iS Sport, Rotax 914 (turbo), Rotax 915 iS (turbo), Austro AE300 (turbo diesel, common rail) and VRDE/Jayem 2.2 L (turbo diesel, parametrised, mostly ASSUMED data). It runs a physics plant for each engine, estimates the engine state from the sensor frames, detects and isolates faults from physics residuals, grades the engine status (GO / ADVISORY / CAUTION / NO-GO), estimates remaining useful life with conformal intervals, and runs mission reliability and glide reachability. Results reach the operator through a React web console with a 3D engine twin that lights the diagnosed part.

## Architecture (live pipeline, backend/runtime/engine_runtime.py)

```
configs/engines/*.json + configs/faults.json (44 registry faults F01-F37, S01-S07)
   -> sim plant (backend/sim: mean-value engine, ISA atmosphere, induction, combustion per cylinder,
      rotor + governor, thermal lumped heat balances, turbo, fuel systems, electrical, vibration orders,
      wear, sensors with S-faults)                       -> Frame at 20 Hz (1 simulated s per tick, D80)
   -> sensor validation (detect/sensor_fdi.py) + twin observer (twin/sim_ukf.py, UKF, D19)
      + virtual sensors (twin/virtual_sensors.py) + twin validity monitor
   -> residual detection (detect/detector.py: per-tail calibration, split-conformal thresholds,
      persistence gate; CUSUM; sparse reservoir tier; adaptive baseline)
   -> Bayesian fault isolation on residual signatures (diagnose/isolator.py; configs/diagnose/signatures)
      -> deterministic maintenance directive (diagnose/directive.py)
   -> status evaluator + ISA-18.2 style alert manager (status/)
   -> prognostics: trends / time-to-limit (prognose/trends.py), RUL with split-conformal intervals
      (prognose/rul_service.py, rul_model.py), damage accumulation
   -> mission: executive, Monte Carlo mission reliability, glide reachability (mission/)
   -> recording + replay (recording/), sortie report (reports/)
   -> server: FastAPI /api/v1 + one WebSocket /ws/v1 (server/), runtime hub for 5 engines and sessions
   -> clients: React + Vite + React Three Fiber console and 3D twin (frontend/), copilot over the live
      state + TF-IDF index of real manuals (agent/, knowledge/), CAN/J1939 link + IDS (telemetry/, link/)
```

Truthfulness rules from the project (AGENTS.md "completely dynamic"): inference never reads the injected fault or the plant truth (tests/test_no_truth_leak.py), every engine value has a provenance tag, evidence classes SIMULATION / PUBLIC_PROXY / REAL_FLIGHT.

## Results that exist (every number with its file)

| Result | Numbers | Evidence class | Source |
|---|---|---|---|
| Inject-anywhere acceptance (18 Dec 2026) | 142 fault injections over 5 engines and 4 UI surfaces; 142 accepted; true fault in top-3 hypotheses 131/142 (92.3 %); top-1 102/142 (71.8 %); correct 3D part lit 110/142 (77.5 %); median detection time per engine 13-21 simulated s | SIMULATION | docs/verification/inject_anywhere_2026-12-18.csv (also 11-20, 11-21, 12-16 runs for history) |
| C-MAPSS RUL benchmark | FD001 RMSE 21.9 +- 0.6 vs constant-mean baseline 43.0; NASA score 1532 vs 33083; 95 % interval coverage 91.0 %; FD002-FD004 in file; 5 seeds | PUBLIC_PROXY | docs/verification/bench_cmapss_2026-12-16.md, scripts/verify/bench_cmapss.py |
| NASA ACES real Rotax 914 flights | 70 files, 39.2 airborne hours; 0 % of samples above EGT/CHT/coolant warning limits; oil temperature below the OM normal band most of the time, led to a status rule fix | REAL_FLIGHT (nominal only) | docs/verification/bench_aces_2026-12-16.md, scripts/verify/bench_aces.py |
| Manual retrieval (copilot) | recall@5 0.78 vs 0.040 random; MRR 0.50 vs 0.020; 9 questions, 6 real documents, 455 pages | SIMULATION (small) | docs/verification/rag_eval_2026-12-16.md |
| Performance gate | boot to ready 27.5 s; 220 MB with 1 visitor; build-to-screen p95 2.4 ms; 15.4 messages/s; 0 dropped | SIMULATION (load) | docs/verification/perf_2026-12-16.md |
| Per-visitor sessions | 1/3/5 visitors: 221/267/308 MB; 16.9/13.5/11.0 messages/s | SIMULATION (load) | docs/verification/sessions_2026-12-16.md |
| Render free tier (0.1 CPU, 512 MB) | ready 241 s, 172 MB, 3.8x playback | SIMULATION (load) | docs/verification/render_free_tier_2026-12-17.md |
| Web model compression | 44.0 -> 20.6 MB, node names unchanged | - | docs/verification/model_compression_2026-12-15/ |
| Test suite | 766 backend tests passed + 2 known failures (per-tail calibration criterion 19.6 % vs 20 %; CPU-timing test); Playwright 21 browser tests | - | PROGRESS_2.txt (18 Dec) |
| Older experiments (Sep 2026, earlier code generation) | E17 detector bake-off macro-F1, E19 connectome reservoir vs random ESN (no advantage: 914 0.951 vs 0.955), E20-E25, detection_report.md | SIMULATION | docs/evaluation/*.json; treat as historical, re-run before citing |

## Known weak points (feed the "limitations" sections)

- No real faulted-engine data for these engines; ACES is healthy flight only. Fault results are simulation.
- VRDE data mostly ASSUMED; AE300 partly; documented in configs provenance.
- CWRU, IMS and ALFA datasets are downloaded (D:/AI/datasets) but not benchmarked yet.
- The per-tail calibration acceptance criterion fails narrowly (19.6 % vs 20 %), left failing on purpose (D60).
- SHAP is not installed; federated learning and edge are research-only modules, not wired.
- The submitted abstract says "Extended Kalman Filter"; the system runs an Unscented KF (D19). Correct this in every deliverable.
- 3D models of the 915, AE300 and VRDE are coarse (docs/plan/ENGINE_MODELS_PLAN_2026-12-18.md).

## Layout decision

The playbook puts the pack at the project root. This repo already has `README.md`, `docs/`, `reports/` and `scripts/` for the product, so the whole pack lives under `research/` (same sub-structure as playbook section 8) to avoid collisions. Generators go in `research/scripts/final_deliverables/`.

## Rules (playbook section 0 + project)

Never invent papers, authors, DOIs, venues, metrics or results; every number has a source; never delete files; no AI attribution in commits; commit only when Prasad asks; stop at the three checkpoints; examples in handoff/ are format only (AgentGuard content never copied); no em dashes; Scopus-indexed papers are the top priority (Prasad, 18 Dec): each paper needs a Crossref DOI match and a Scopus Sources screenshot taken in a real browser session on https://www.scopus.com/sources (Scopus Preview, public; Prasad: proof must come from the web).

## Deliverables map

Filled in as phases complete (see HANDOVER.md for status).

## Techniques per module (what each member must explain; drives the paper search)

| Module | Techniques in ANUMAAN (file) |
|---|---|
| M1 platform + pipeline (Aayush) | Frame contract and quality flags (backend/core/frame.py); CAN encode/decode with a DBC, J1939 "not available" convention, python-can + cantools (backend/sources/can_link.py); CAN intrusion detection: unknown ID, sequence gap, out of range (backend/security/can_ids.py); Unscented Kalman Filter on measured inputs estimating head temperatures and cooling-health parameters, NIS for validity (backend/twin/sim_ukf.py, validity.py); virtual sensors (twin/virtual_sensors.py); runtime hub, 5 engines, sessions, FastAPI REST + one WebSocket (backend/runtime, backend/server); React + three.js console and 3D twin (frontend/src) |
| M2 anomaly detection (Prasad) | per-tail calibration of residuals to z-scores (detect/calibration.py); scorers Mahalanobis, max-abs-z, FlyHash expand-and-sparsify novelty (detect/scorers.py); split-conformal thresholds + k-of-n persistence gate (detect/detector.py); two-sided CUSUM drift channel (detect/cusum.py); autoencoder with EVT threshold (detect/autoencoder.py); sparse reservoir tier (detect/reservoir.py); adaptive baseline that does not learn a fault as normal (detect/adaptive.py); sensor FDI: dropout, out of range, rate spike, frozen, noisy, lane disagree (detect/sensor_fdi.py) |
| M3 diagnosis + XAI + copilot (Krushna) | Bayesian isolation: Gaussian likelihood on calibrated fault signatures with severity integrated out, FMECA priors, ambiguity groups, process vs sensor hypotheses, supporting/contradicting evidence (diagnose/isolator.py); deterministic maintenance directive (diagnose/directive.py); graded status GO/ADVISORY/CAUTION/NO-GO (status/evaluator.py) and ISA-18.2 / EEMUA 191 alarm management (status/alerts.py); copilot: tool-using agent over live state, 7-section answer, never invents numbers, Ollama or Gemini or none (agent/orchestrator.py, tools.py); TF-IDF retrieval over real manuals (knowledge/manual_index.py); 3D part highlight (frontend viewer3d) |
| M4 RUL + mission + evaluation (Suyash) | conformal RUL: gradient-boosted trees + split-conformal interval with trajectory-level calibration (prognose/rul_model.py, rul_service.py); Theil-Sen trends and time-to-limit (prognose/trends.py); damage accumulation; Monte Carlo mission reliability with per-component hazards and limiting component (mission/reliability.py); glide reachability (mission/glide.py); mission replay (recording/); benchmarks C-MAPSS, NASA ACES, inject-anywhere, perf (scripts/verify) |
