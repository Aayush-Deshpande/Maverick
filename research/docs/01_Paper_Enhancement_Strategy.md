# From project to publishable papers

ANUMAAN is a working system with measured results. Two papers can come out of it. This document says what each paper claims, what evidence already exists, and what is still missing.

## 1. The two papers

| Paper | Claim | Evidence we have | Main risk |
|---|---|---|---|
| **Survey** | A structured review of AI-enabled digital twins for engine health monitoring and predictive maintenance, organised by the four modules (platform and data pipeline, anomaly detection, fault diagnosis and explainability, RUL and mission reliability) | The 20 verified papers plus 20 to 60 more found with the PRISMA protocol | Existing digital-twin and predictive-maintenance reviews; we must show what they leave out (small piston engines, UAV missions, evaluation honesty) |
| **Implementation** | An engine-agnostic applied AI pipeline (residual detection with conformal thresholds, Bayesian fault isolation, conformal RUL, mission reliability) evaluated on five engine types, a public prognostics benchmark and real flight data, with inference provably blind to the injected fault | inject-anywhere 142 faults, C-MAPSS FD001-FD004, NASA ACES 39.2 h, latency and memory probes | All fault results are SIMULATION; reviewers will ask for real faulty-engine data |

## 2. What the implementation paper can claim today (each with its file)

1. Detection and diagnosis across five engines with one code path and per-engine configs: 142/142 injections accepted, top-3 diagnosis 92.3 %, top-1 71.8 % (docs/verification/inject_anywhere_2026-12-18.csv).
2. Conformal RUL beats a constant-mean baseline on all four C-MAPSS subsets (FD001 RMSE 21.9 vs 43.0) with 91.0-95.4 % empirical coverage of a 95 % interval over 5 seeds (docs/verification/bench_cmapss_2026-12-16.md).
3. On 39.2 real airborne hours of a Rotax 914 (NASA ACES), the limit-based status raised no NO-GO; the benchmark exposed one wrong status rule (cool oil in flight) which was fixed (docs/verification/bench_aces_2026-12-16.md).
4. The whole pipeline runs in 220 MB with a 2.4 ms p95 build-to-screen latency (docs/verification/perf_2026-12-16.md).

## 3. What is missing for publication (gaps to close or state)

| # | Gap | What to do | Owner |
|---|---|---|---|
| G1 | No baseline comparison for the detector on the inject-anywhere set (e.g. fixed red-line thresholds, isolation forest, plain autoencoder) | Add a baseline run to scripts/verify/inject_anywhere.py or a new bench script; report detection rate, time and false alarms | M2 |
| G2 | Diagnosis compared with no baseline (e.g. nearest-signature, random forest on residuals) | Add a classifier baseline on the same residual windows | M3 |
| G3 | False-alarm rate on long healthy runs reported only per experiment | Run N healthy hours per engine with 5 seeds and report alarms per hour | M2 |
| G4 | No real fault data | Run the bearing datasets (CWRU, IMS) and the ALFA UAV fault set already downloaded (D:/AI/datasets) as PUBLIC_PROXY checks | M2, M4 |
| G5 | Mission reliability base hazard rates are placeholders | State as a limitation; show ranking behaviour only | M4 |
| G6 | Copilot retrieval evaluated on 9 questions only | Grow the question set to 50+ or present it as a pilot | M3 |
| G7 | Older experiments in docs/evaluation (Sep 2026) came from an earlier code generation | Re-run before quoting, or leave out | all |

Anything not closed goes into `RESEARCH_PAPERS/Implementation_Paper/missing_experiments.md` and is not claimed.

## 4. Order of work

1. Phase 3 papers (Scopus-verified) feed the related-work sections of both papers.
2. Close G1 and G3 first: a detector without a baseline is the first thing a reviewer rejects.
3. Survey paper search with PRISMA logging, in parallel.
4. Venues chosen at Checkpoint 3, then the manuscripts.
