# Who presents which paper

20 main papers with one slide each and 12 further papers in one sentence each.

## M1 Digital Twin and Fly-Inspired AI: Aayush Deshpande

**Question:** What should a healthy engine look like right now?

| # | Paper | What it shows | What we took |
|---|---|---|---|
| 1 | Kapteyn et al. 2021, *A probabilistic graphical model foundation for enabling predictive digital twins at scale* | The twin was calibrated on a real UAV in three steps: geometry, stiffness and vibration. | One twin per engine |
| 2 | Wei et al. 2026, *An intelligent fault diagnosis method for general aviation aircraft based on multi-fidelity digital twin with LLM-driven multi-agent calibration and hybrid-provenance failure-mode knowledge injection* | The difference to the healthy twin gave a score of 0.96, raw data 0.91 (1 = every fault named correctly). | Compare with healthy |
| 3 | Hossain et al. 2025, *Virtual sensing-enabled digital twin framework for real-time monitoring of nuclear systems leveraging deep neural operators* | The prediction takes 0.14 seconds. The physics simulation needs 200 seconds. | Virtual sensors |
| 4 | Degrave et al. 2022, *Magnetic control of tokamak plasmas through deep reinforcement learning* | It controlled real plasma in many shapes without any retraining. | Learn in simulation |
| 5 | Dasgupta et al. 2018, *A neural data structure for novelty detection* | The model matched the recorded brain responses of real flies. | Memory for patterns |

Further: Vaxenburg et al. 2025, *Whole-body physics simulation of fruit fly locomotion*; Reis and Reis 2025, *Edge-Based Real-Time Fault Detection in UAV Systems via B-Spline Telemetry Reconstruction and Lightweight Hybrid AI*; Wu et al. 2025, *Life prediction and health assessment of aero-engine gas path using digital twin and deep learning*

## M2 Anomaly Detection: Prasad Bhalerao

**Question:** Is this difference real, and when should an alarm sound?

| # | Paper | What it shows | What we took |
|---|---|---|---|
| 1 | Erdem et al. 2026, *Machine Learning Baselines of Engine Fuel Flow and Exhaust Gas Temperature Validated on Unseen Boeing 747-400F Flights* | The typical error was 89 kg of fuel per hour. In cruise, an engine burns about 1,850. | Predict, then compare |
| 2 | Hartwell et al. 2024, *Distributed digital twins for health monitoring: resource constrained aero-engine fleet management* | It found a real, known fault, and there were signs of it six flights earlier. | Score what is unexpected |
| 3 | Khattak et al. 2024, *Multi-modal LSTM network for anomaly prediction in piston engine aircraft* | It predicts the cylinder head temperature up to two minutes ahead, far better than a decision tree. | Watch the trend |
| 4 | Yan et al. 2026, *A Physics-Guided Spatio-Temporal Attention Graph Network for Unsupervised Aircraft Engine Anomaly Detection* | Best of nine models, both on simulated engines and on real airline flights. | Physics plus data |
| 5 | Sezgin 2026, *Federated Flight Anomaly Detection with Self-Supervised Forecasting: A Flight-Disjoint Evaluation* | Training at separate sites was as good as putting all data in one place. | Wait before the alarm |

Further: Nogueira et al. 2026, *Anomaly Detection in Wind Turbines: Persistence-Based Alarm Confirmation for False-Alarm Mitigation and Detection-Latency Trade-Offs*; Mudasir et al. 2026, *RBC-AD: conformal anomaly detection with explicit false-alarm control for the Tennessee Eastman Process*; Hundman et al. 2018, *Detecting Spacecraft Anomalies Using LSTMs and Nonparametric Dynamic Thresholding*

## M3 Fault Diagnosis and AI Assistant: Krushna Bade

**Question:** What is the cause, and can we trust the explanation?

| # | Paper | What it shows | What we took |
|---|---|---|---|
| 1 | Phoulady and Phoulady 2026, *Retrospective Detection and Temporal Localization of Sensor-Fault and Valve-Sticking Signatures in Piston Aircraft Flight Logs* | A score of 0.93 when every second is judged (1 = no mistakes). | A wrong sensor is a cause too |
| 2 | Li et al. 2024, *Research on a Small-Sample Fault Diagnosis Method for UAV Engines Based on an MSSST and ACS-BPNN Optimized Deep Convolutional Network* | On average, 97 % of the engine states were named correctly: healthy, or one of four faults. | Learn from few examples |
| 3 | Karhinen et al. 2026, *Data-driven torsional vibration-based fault diagnosis of large internal combustion engines without real fault data* | Straight from simulation, it detected faults in only 58 % of cases, almost like guessing. | Add healthy real data |
| 4 | Xie et al. 2025, *An intelligent guided troubleshooting method for aircraft based on HybirdRAG* | The hallucination rate was 17 %. With normal vector RAG it was 35 %. | Search, then answer |
| 5 | Fahim et al. 2026, *Bearing Fault Diagnosis with Tool-Augmented LLM Agents: A Rule-Verified Multi-Agent System for Collaborative Manufacturing* | 67 of 100 diagnoses were correct with the agents, 66 with the rules alone. | AI explains, rules decide |

Further: Karkadakattil 2026, *Physics-Informed Telemetry Simulation and Shap-Based Explainable Machine Learning for Multi-Sensor UAV Fault Diagnosis*; Yuan et al. 2026, *Improved bayesian network with graph attention and prior algorithm for aircraft engine fault root cause analysis*; Shen et al. 2024, *Measuring Domain Shift in Vibration Signals to Improve Cross-Domain Diagnosis of Piston Aero Engine Faults*

## M4 Remaining Life and Decision: Suyash Deshmukh

**Question:** How long will it last, and what should we do?

| # | Paper | What it shows | What we took |
|---|---|---|---|
| 1 | Özcan 2025, *Interpretable ensemble remaining useful life prediction enables dynamic maintenance scheduling for aircraft engines* | An error of 5 flights in the official test, but 85 in a strict test. | Test on new engines |
| 2 | Lang et al. 2026, *Multi-Sensor Ensembles With Uncertainty-Adaptive Conformal Calibration for Aero-Engine Remaining Useful Life Prediction* | They tested 24 cases. In 22 of them the range held the true life as often as promised. | Range per engine |
| 3 | Tang 2026, *A deep learning framework for remaining useful life prediction of turbofan engines with partial sensor failure* | Without the repaired signal the error was 39 % higher. | Replace a dead sensor |
| 4 | He et al. 2026, *A Multi-Sensor Fusion-Based Remaining Useful Life Prediction Model for UAV Engines* | The predicted wear was very close to the real wear. | Normal sensors show wear |
| 5 | Xue et al. 2025, *Predictive maintenance programs for aircraft engines based on remaining useful life prediction* | For a mission of 1,000 hours, the cost was 10,250 instead of 11,635 with a fixed schedule. | From forecast to decision |

Further: Arias Chao et al. 2021, *Aircraft Engine Run-to-Failure Dataset under Real Flight Conditions for Prognostics and Diagnostics*; Diao et al. 2026, *Turbofan Engine Remaining Useful Life Prediction with Reliable Prediction Intervals via LSTM-Based Quantile Regression and Conformal Calibration*; Wang et al. 2026, *Bearing Remaining Useful Life Prediction and Maintenance Decision Support Using a Large Language Model*
