# Implementation plan: architecture, components, phases, timeline

How ANUMAAN is put together and in what order it was built. What each part does in detail: [07_Build_Blueprint.md](07_Build_Blueprint.md) and [09_Residual_Detection_and_Isolation_Deep_Dive.md](09_Residual_Detection_and_Isolation_Deep_Dive.md).

## 1. Architecture in one picture

```
configs/ (engines, faults, sensors, limits, all with provenance)
   |
   v
Plant source: simulator | recorded sortie | CAN bus          (one Frame contract, backend/core/frame.py)
   |
   v  Frame at 20 ticks/s, 1 simulated s per tick (D80)
Sensor validation (FDI) -> UKF state observer + virtual sensors -> twin validity monitor
   |
   v
Residuals (measured - nominal model tuned to this engine) -> calibrated z-scores
   |
   +--> Detection: 3 scorers + split-conformal thresholds + 3-of-5 persistence; CUSUM; autoencoder (evidence only)
   |
   +--> Bayesian isolation -> maintenance directive -> status GO/ADVISORY/CAUTION/NO-GO -> alerts
   |
   +--> Prognostics: trends, time-to-limit, conformal RUL
   |
   +--> Mission: reliability (Monte Carlo), glide reachability, recorder and replay
   |
   v
FastAPI /api/v1 + one WebSocket /ws/v1 (runtime hub: 5 engines, shared or per-visitor sessions)
   |
   v
React console + 3D twin (React Three Fiber) + copilot (tools over live state + manual retrieval)
```

The simulator is only a data source. Every inference stage reads the Frame and the configs, never the injected fault or the simulator's internal truth; `tests/test_no_truth_leak.py` scans the inference packages to enforce it.

## 2. Components and owners

| Component | Folder | Module |
|---|---|---|
| Frame contract, plant sources, CAN / J1939 link, CAN intrusion detection, tamper-evident log | backend/core, backend/sources, backend/telemetry, backend/link, backend/security | M1 Aayush |
| UKF observer, virtual sensors, twin validity | backend/twin | M1 Aayush |
| Runtime hub, sessions, API, WebSocket | backend/runtime, backend/server | M1 Aayush |
| Console and 3D twin | frontend/src | M1 Aayush (platform), M3 Krushna (diagnosis view, copilot) |
| Sensor FDI, calibration, scorers, conformal thresholds, persistence, CUSUM, autoencoder, reservoir | backend/detect | M2 Prasad |
| Bayesian isolation, directives | backend/diagnose | M3 Krushna |
| Status grading, alarm management | backend/status | M3 Krushna |
| Copilot agent, manual retrieval, voice | backend/agent, backend/knowledge, backend/voice | M3 Krushna |
| Trends, time-to-limit, conformal RUL | backend/prognose | M4 Suyash |
| Mission executive, reliability, glide, recording and replay | backend/mission, backend/recording | M4 Suyash |
| Benchmarks and acceptance runs | scripts/verify, docs/verification | M4 Suyash |
| Engine simulator (shared data source, owned by no module) | backend/sim | none |

## 3. Phases (as built)

The repository history starts on 20 Sep 2026; Beta has 391 commits up to 18 Dec 2026.

| Period | Phase | Result |
|---|---|---|
| Sep 2026 | First generation: study docs, presentation site, dataset loaders, early detectors and experiments (E17-E25) | Ideas and experiments; much of this code was later replaced |
| Nov 2026 | Part 1, Phases 0-8b (PROGRESS.txt): workspace clean-up, binding decisions (DECISIONS.md D1-D69), physics plant for 5 engines, 44-fault registry, residual detector, isolation, status, 3D highlights, copilot | Engine-agnostic pipeline with configs and provenance |
| late Nov to 18 Dec 2026 | Part 2, Phases 1-10 (PROGRESS_2.txt): one API (/api/v1, /ws/v1), legacy retired, per-visitor sessions, faults mapped to real 3D parts, benchmarks (C-MAPSS, ACES), performance gate, Playwright tests, docs corrected | Deployable system with measured results |
| Deferred | Phase 6 realism (materials and lighting), what-if, fleet wall, Hindi labels | Not started |

## 4. What remains (ordered)

1. ACES beyond the limit check: calibrate the Rotax 914 twin on real flights, measure detector false alarms on the 39 h of healthy flight, replay a real flight in the console (Beta).
2. Baselines for the detector and the isolator on the inject-anywhere set (gaps G1, G2 in [01](01_Paper_Enhancement_Strategy.md)).
3. Long healthy runs per engine for alarms per hour (G3).
4. Phase 6 realism and the deferred features.

## 5. Timeline for the research pack

| Step | Output |
|---|---|
| Papers verified and picked (Checkpoint 2) | 20 papers, 5 per member, Scopus-checked |
| Study notes, dossiers, figures | papers/<Member>/notes, dossiers |
| Seminar deliverables | FINAL_DELIVERABLES per member and shared |
| Venues chosen (Checkpoint 3) | Survey paper and implementation paper drafts |
