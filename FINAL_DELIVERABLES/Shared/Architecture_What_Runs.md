# What really runs in ANUMAAN

Checked on 29 December 2026 on branch Beta (6fbdbc6). The engine pipeline was run with a calibrated Rotax 912 iS and a coolant loss, and every backend function that was called was recorded. Only these parts are in the architecture diagram.

| Step in the diagram | Method | Code that ran |
|---|---|---|
| Digital twin | Sensor check | detect/sensor_fdi.py |
| | Physics twin, healthy value, difference | detect/reference.py, detect/calibration.py, sim/ |
| | Kalman filter (UKF) | twin/sim_ukf.py |
| | Virtual sensors | twin/virtual_sensors.py |
| Anomaly detection | Mahalanobis, FlyHash, largest deviation | detect/scorers.py, ml/flyhash_novelty.py |
| | Autoencoder | detect/autoencoder.py |
| | Alarm limits, 3 of 5 rule | detect/detector.py |
| | Slow drift (CUSUM) | detect/cusum.py |
| Fault diagnosis | Bayesian ranking | diagnose/isolator.py |
| | Second opinion of the fly memory | diagnose/fly_memory.py |
| | Repair advice from the fault list | diagnose/directive.py |
| Remaining life | Time to a limit | prognose/trends.py |
| | Boosted trees with a range | prognose/rul_model.py, rul_service.py |
| | Wear of each part | prognose/life_use.py |
| Mission decision | Monte Carlo, 4,000 missions | mission/outlook.py, mission/reliability.py |
| | Glide range | mission/glide.py |
| | Status and alerts | status/evaluator.py, status/alerts.py |
| Server | State message, API, assistant | server/, agent/, knowledge/ |

The Monte Carlo result was also read from the live website: with a healthy engine the chance of reaching no limit was 100 %. After a coolant loss was started, it fell to 0 % for an 18 hour mission once the trend towards the coolant limit was clear.

## In the repository, but not connected to the live server

These backend folders are never loaded by the server, so they are not in the diagram and must not be shown as working: alarms, datasets, dsp, economics, edge, evaluation (Rainflow and Miner), fadec_emulator, federation (federated learning), graph, link, osacbm, performance, reliability, telemetry. Crank-angle analysis is also not connected.
