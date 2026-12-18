# Build blueprint: what is built, deliverable by deliverable

Mapped to the problem statement's expected solution (docs/submission/PS_26054_official.txt) and to our four modules.

| PS item | What was built | Code | Module |
|---|---|---|---|
| A. Digital twin core, live data ingestion | Frame contract, plant source, CAN/J1939 link and intrusion detection, runtime hub for 5 engines, sessions | backend/core/frame.py, backend/sources, backend/telemetry, backend/link, backend/runtime | M1 |
| A. Virtual engine synchronised with data | Unscented Kalman Filter on measured inputs; virtual sensors; twin validity monitor | backend/twin/sim_ukf.py, virtual_sensors.py, validity.py | M1 |
| B. Health monitoring (RPM, CHT, EGT, oil, fuel, vibration, battery) | per-engine limits with provenance; status evaluator GO/ADVISORY/CAUTION/NO-GO; ISA-18.2 style alerts | configs/engines, backend/status | M3 |
| C. Fault detection (misfire, injector, cooling, lubrication, sensor drift, vibration) | calibrated residual detector, conformal thresholds, persistence gate, CUSUM drift channel, autoencoder novelty channel, sensor FDI | backend/detect | M2 |
| C. Predictive diagnostics | Bayesian isolation on calibrated fault signatures; maintenance directive from the registry | backend/diagnose | M3 |
| D. AI/ML layer: anomaly detection, RUL, trends, maintenance recommendations | scorers (Mahalanobis, FlyHash, autoencoder), conformal RUL (gradient-boosted trees), trends and time-to-limit, work orders | backend/detect, backend/prognose, backend/maintenance | M2, M4 |
| E. Simulation and replay | mission executive with profiles, Monte Carlo mission reliability, glide reachability, sortie recorder and replay | backend/mission, backend/recording | M4 |
| F. Dashboard | React console, tactical GCS view, 3D twin with diagnosis highlight, command palette, copilot | frontend/src | M1 (platform), M3 (copilot, highlight) |
| Deliverable: engine simulation model | mean-value plant for 5 engines, 44 faults, sensor model | backend/sim, configs | shared data source |
| Deliverable: demonstration on simulated or real data | inject-anywhere acceptance, C-MAPSS, NASA ACES, perf probes | scripts/verify, docs/verification | M4 |

## How each module's part is run
- **M1**: `python run_app.py` (backend), `cd frontend && npm run dev`; probes `scripts/verify/latency_probe.py`, `boot_probe.py`, `session_probe.py`.
- **M2**: `python -m pytest tests/detect -q`; detection is visible in inject-anywhere (`scripts/verify/inject_anywhere.py`).
- **M3**: `python -m pytest tests/diagnose tests/status tests/agent -q`; retrieval `python scripts/verify/rag_eval.py 5`.
- **M4**: `python scripts/verify/bench_cmapss.py`, `bench_aces.py`; `python -m pytest tests/prognose tests/mission -q`.
