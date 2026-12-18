# Prasad Bhalerao (RBT24CB026): paper list

**Module:** M2: AI anomaly detection on engine sensor data  
**Research question:** How can ML spot abnormal engine behaviour earlier than fixed red lines, without false alarms?  
**What this member explains in ANUMAAN:** Residuals (measured minus expected), per-engine calibration, Mahalanobis / FlyHash / autoencoder scorers, split-conformal alarm thresholds, 3-of-5 persistence gate, CUSUM slow-drift channel, sensor fault checks.

Files 01-05 are the recommended five, in order; 06 onwards are alternatives in order of relevance. Every paper passed: PDF title and first author match Crossref; DOI real and not retracted; journal found on https://www.scopus.com/sources (screenshot linked). Numbers from the papers are checked against the PDF when the study notes are written.

## Summary

| # | Pick | Title | First author | Journal | Year | CiteScore | Type |
|---|---|---|---|---|---|---|---|
| 01 | ★ recommended | Hybrid Deep Learning and Decision-Logic Framework for Predictive Health Monitoring of General Aviation Aircraft | Grigore-Müler | Technologies | 2026 | 6.7 | Method + system |
| 02 | ★ recommended | Machine Learning Baselines of Engine Fuel Flow and Exhaust Gas Temperature Validated on Unseen Boeing 747-400F Flights | Erdem | Aerospace | 2026 | 4.8 | Benchmark study |
| 03 | ★ recommended | An intelligent anomaly detection and location framework for unmanned aerial vehicle flight data | Zheng | Scientific Reports | 2026 | 6.4 | Method |
| 04 | ★ recommended | RBC-AD: conformal anomaly detection with explicit false-alarm control for the Tennessee Eastman Process | Mudasir | Connection Science | 2026 | 11.1 | Method |
| 05 | ★ recommended | Anomaly Detection in Wind Turbines: Persistence-Based Alarm Confirmation for False-Alarm Mitigation and Detection-Latency Trade-Offs | Nogueira | Sensors | 2026 | 9.4 | Method + study |
| 06 | alternative | A Generic Framework for Multivariate Anomaly Detection and Root-Cause Analysis Using Slow and Fast Detection in Process Industries | Dechnorachai | Processes | 2026 | 5.7 | Method + system |
| 07 | alternative | A Two-Stage Method for Aircraft Engine Fault Detection Based on Change Point | Hu | IEEE Access | 2026 | 9.3 | Method |
| 08 | alternative | A Comparative Study of Unsupervised Deep Learning Methods for Anomaly Detection in Flight Data | Jasra | Aerospace | 2025 | 4.8 | Comparative study |
| 09 | alternative | Multi-source data fusion-based knowledge transfer for unmanned aerial vehicle flight data anomaly detection and recovery | Yang | Scientific Reports | 2025 | 6.4 | Method |
| 10 | alternative | On Cost-Effectiveness of Language Models for Time Series Anomaly Detection | Yassine | Information | 2026 | 8.2 | Comparative study |
| 11 | alternative | A Physics-Guided Spatio-Temporal Attention Graph Network for Unsupervised Aircraft Engine Anomaly Detection | Yan | Mathematics | 2026 | 5.4 | Method |
| 12 | alternative | Multi-modal LSTM network for anomaly prediction in piston engine aircraft | Khattak | Heliyon | 2024 | 7.8 | Method |

## 01. Hybrid Deep Learning and Decision-Logic Framework for Predictive Health Monitoring of General Aviation Aircraft

| Field | Value |
|---|---|
| Pick | ★ Recommended |
| Authors | Octavian Grigore-Müler, Ștefan Alexandru Costea |
| Journal | Technologies (vol. 14, no. 12, art. 794) |
| Year | 2026 |
| Publisher | MDPI AG |
| DOI | [10.3390/technologies14120794](https://doi.org/10.3390/technologies14120794) |
| ISSN | 2227-7080 |
| Publisher page | https://www.mdpi.com/2227-7080/14/12/794 |
| PDF source (where we downloaded it) | https://www.mdpi.com/2227-7080/14/12/794/pdf |
| Scopus journal page | https://www.scopus.com/sourceid/21101133613 |
| Scopus proof | indexed; CiteScore 2025 6.7; screenshots: [by title](../../verification/Journal_Scopus_Title/Prasad_Bhalerao/01_Hybrid_Deep_Learning_and_Decision_Logic_Framework_for_Predictive_Health_Monitoring_of_General_Aviation.png), [by ISSN](../../verification/Journal_Scopus_ISSN/Prasad_Bhalerao/01_Hybrid_Deep_Learning_and_Decision_Logic_Framework_for_Predictive_Health_Monitoring_of_General_Aviation.png) |
| Paper type | Method + system |
| Length | 110 pages |
| PDF | [01_Hybrid_Deep_Learning_and_Decision_Logic_Framework_for_Predictive_Health_Monitoring_of_General_Aviation.pdf](01_Hybrid_Deep_Learning_and_Decision_Logic_Framework_for_Predictive_Health_Monitoring_of_General_Aviation.pdf) |

**What it does (plain words):** Autoencoder anomaly detection plus LSTM for real-time health monitoring of general-aviation (piston) aircraft.

**Why it matters for ANUMAAN:** Detection on small piston aircraft.

**SIH-26054 item it supports:** B/C. piston aircraft monitoring.

**Abstract (from the publisher):** Due to the rising complexity and operational safety requirements of modern general aviation light aircraft, advancing their Prognostics and Health Management (PHM) architectures is important for real-time fault isolation in dynamic flight environments. This paper proposes a real-time, hybrid PHM framework fusing an unsupervised Deep Learning Autoencoder for anomaly detection with a Long Short-Term Memory (LSTM) network for recursive Remaining Useful Life (RUL) forecasting, governed by a rule-based Stateflow decision logic layer. Validated using a MATLAB/Simulink (version R2025b) testbed modeled on a civil Cessna 172S platform under stochastic sensor noise and wind gusts, the framework was systematically evaluated across 21 failure profiles over five independent dynamic simulation runs. The Autoencoder isolated transient anomalies, yielding an elevated AnomalyScore of 2.052 under electrical faults while the Stateflow layer dampened decision saturation. Under compounding multi-system faults, the framework mapped degradation to a 38.99% global HealthIndex and asserted a 4.09 h Remaining Useful Life (RUL) floor at touchdown in its baseline initialization. Furthermore, a cross-run sensitivity analysis verified the architecture’s tracking stability within the simulation environment, demonstrating terminal baseline deviations under 1.85% across five independent stochastic executions, with zero false maintenance dispatches observed across the five nominal runs (corresponding to a Rule-of-Three 95% upper confidence bound of 60%). To evaluate algorithmic computational headroom on a desktop simulation host, in-loop step execution metrics were measured on a single-core CPU thread configuration across 75,621 discrete steps, demonstrating an average execution time of 0.142 milliseconds per step, a maximum observed step time (tmax) of 0.385 milliseconds (excluding external datalink transmission and hardware I/O), and a runtime memory footprint of 14.2 MB RAM. These simulation results indicate that the proposed multi-layered PHM framework achieves deterministic internal consistency under modeled atmospheric perturbations, providing a computationally lightweight proof-of-concept decision-support aid prior to embedded hardware-in-the-loop (HIL) validation.

**IEEE reference:** O. Grigore-Müler, and Ș. Costea, "Hybrid Deep Learning and Decision-Logic Framework for Predictive Health Monitoring of General Aviation Aircraft," *Technologies*, vol. 14, no. 12, art. no. 794, 2026, doi: 10.3390/technologies14120794.

## 02. Machine Learning Baselines of Engine Fuel Flow and Exhaust Gas Temperature Validated on Unseen Boeing 747-400F Flights

| Field | Value |
|---|---|
| Pick | ★ Recommended |
| Authors | Burak Erdem, Seda Arık Hatipoğlu, Mehmet Konar, Karim El Haloui, Erkan Caner Ozkat |
| Journal | Aerospace (vol. 13, no. 12, art. 1156) |
| Year | 2026 |
| Publisher | MDPI AG |
| DOI | [10.3390/aerospace13121156](https://doi.org/10.3390/aerospace13121156) |
| ISSN | 2226-4310 |
| Publisher page | https://doi.org/10.3390/aerospace13121156 |
| PDF source (where we downloaded it) | https://www.mdpi.com/2226-4310/13/12/1156/pdf |
| Scopus journal page | https://www.scopus.com/sourceid/21100853739 |
| Scopus proof | indexed; CiteScore 2025 4.8; screenshots: [by title](../../verification/Journal_Scopus_Title/Prasad_Bhalerao/02_Machine_Learning_Baselines_of_Engine_Fuel_Flow_and_Exhaust_Gas_Temperature_Validated_on_Unseen_Boeing.png), [by ISSN](../../verification/Journal_Scopus_ISSN/Prasad_Bhalerao/02_Machine_Learning_Baselines_of_Engine_Fuel_Flow_and_Exhaust_Gas_Temperature_Validated_on_Unseen_Boeing.png) |
| Paper type | Benchmark study |
| Length | 37 pages |
| PDF | [02_Machine_Learning_Baselines_of_Engine_Fuel_Flow_and_Exhaust_Gas_Temperature_Validated_on_Unseen_Boeing.pdf](02_Machine_Learning_Baselines_of_Engine_Fuel_Flow_and_Exhaust_Gas_Temperature_Validated_on_Unseen_Boeing.pdf) |

**What it does (plain words):** ML baselines of engine fuel flow and EGT, validated on unseen real flights.

**Why it matters for ANUMAAN:** The 'expected value' model behind every residual.

**SIH-26054 item it supports:** B. EGT and fuel-flow monitoring.

**Abstract (from the publisher):** Engine health monitoring requires an accurate baseline of fuel flow and exhaust gas temperature (EGT), but random splits can overstate its accuracy. This study benchmarks seven untuned machine learning models, each run once, by leave-one-flight-out validation on flight data recorder readouts of four Boeing 747-400F flights, one per airframe. A cross-layout check indicated half-scale EGT and oil temperature in one recorder layout, which were doubled; absolute EGT values assume this inferred factor. On these four flights, the global multilayer perceptron with engine-speed inputs (Set B) reached the lowest mean fuel-flow root-mean-square error, 88.6 ± 24.6 kg/h. For EGT, the global long short-term memory network reached 18.9 ± 5.2 °C. No pairwise difference was significant (sign test, p≥0.125). A random split underestimated the gradient-boosting error by 1.7–2.4 times. Phase-aware Set B models cut the fuel-flow error of linear regression by 40.4% but raised the errors of support vector regression and both neural networks by 20.8–59.5%. A phase-label input kept their global accuracy, consistent with smaller per-phase training sets. Cross-flight calibrated 90% gradient-boosting intervals covered 0.863–0.903 on average, but only 0.567 for EGT on one flight. The per-engine cruise residual remains a candidate health indicator awaiting repeated flights and maintenance records.

**IEEE reference:** B. Erdem, S. Hatipoğlu, M. Konar, K. El Haloui, and E. Ozkat, "Machine Learning Baselines of Engine Fuel Flow and Exhaust Gas Temperature Validated on Unseen Boeing 747-400F Flights," *Aerospace*, vol. 13, no. 12, art. no. 1156, 2026, doi: 10.3390/aerospace13121156.

## 03. An intelligent anomaly detection and location framework for unmanned aerial vehicle flight data

| Field | Value |
|---|---|
| Pick | ★ Recommended |
| Authors | Kai Zheng, Shaobo Li, Lei Yang |
| Journal | Scientific Reports |
| Year | 2026 |
| Publisher | Springer Science and Business Media LLC |
| DOI | [10.1038/s41598-026-82459-w](https://doi.org/10.1038/s41598-026-82459-w) |
| ISSN | 2045-2322 |
| Publisher page | https://doi.org/10.1038/s41598-026-82459-w |
| PDF source (where we downloaded it) | https://www.nature.com/articles/s41598-026-82459-w.pdf |
| Scopus journal page | https://www.scopus.com/sourceid/21100200805 |
| Scopus proof | indexed; CiteScore 2025 6.4; screenshots: [by title](../../verification/Journal_Scopus_Title/Prasad_Bhalerao/03_An_intelligent_anomaly_detection_and_location_framework_for_unmanned_aerial_vehicle_flight.png), [by ISSN](../../verification/Journal_Scopus_ISSN/Prasad_Bhalerao/03_An_intelligent_anomaly_detection_and_location_framework_for_unmanned_aerial_vehicle_flight.png) |
| Paper type | Method |
| Length | 29 pages |
| PDF | [03_An_intelligent_anomaly_detection_and_location_framework_for_unmanned_aerial_vehicle_flight.pdf](03_An_intelligent_anomaly_detection_and_location_framework_for_unmanned_aerial_vehicle_flight.pdf) |

**What it does (plain words):** Detects anomalies in UAV flight data and locates which parameter is abnormal.

**Why it matters for ANUMAAN:** Detector plus 'which channels moved' evidence.

**SIH-26054 item it supports:** C. abnormal conditions (UAV).

**Abstract (from the publisher):** With the rapid development and wide application of unmanned aerial vehicles (UAVs), concerns about their safety and reliability are increasing. Detecting anomalies in flight data and accurately locating abnormal parameters are crucial for preventive maintenance of UAVs. However, the complex spatiotemporal correlation in flight data poses significant challenges to accurate model construction and the definition of anomaly boundaries. Furthermore, once anomalous observations have been detected, identifying the flight parameters exhibiting abnormal behavior remains challenging. This paper introduces an intelligent anomaly detection and location framework based on deep convolutional attention neural networks (DCANNs) for UAV flight data, named DCANNs-ADL. First, a DCANNs-based reconstruction model is constructed, in which multiple one-dimensional convolutional (Conv1D) layers extract local temporal features, while a channel-wise attention mechanism recalibrates intermediate feature representations. The encoded features are further transformed into a window-level latent representation for flight data reconstruction. Subsequently, reconstruction residuals are used as a common information source for anomaly detection and parameter location. Specifically, dynamic thresholds based on extreme value theory (EVT) are employed to identify anomalous observations, while variable-level residual statistics are used to rank potentially anomalous parameters and identify the top- \(\:K\) parameters as abnormal, with \(\:K\) prespecified by the anomaly-injection configuration. Finally, the effectiveness of the proposed method is verified through extensive experiments using simulation and real UAV flight data with injected bias, drift, and stuck anomalies.

**IEEE reference:** K. Zheng, S. Li, and L. Yang, "An intelligent anomaly detection and location framework for unmanned aerial vehicle flight data," *Scientific Reports*, 2026, doi: 10.1038/s41598-026-82459-w.

## 04. RBC-AD: conformal anomaly detection with explicit false-alarm control for the Tennessee Eastman Process

| Field | Value |
|---|---|
| Pick | ★ Recommended |
| Authors | Muhammad Mudasir, Yousef Asiri, Iqra Ameer, Mana Saleh Al Reshan, Hamad Almansour, Kamran Ahmad Awan, Asadullah Shaikh |
| Journal | Connection Science (vol. 38, no. 1, art. 2707826) |
| Year | 2026 |
| Publisher | Informa UK Limited |
| DOI | [10.1080/09540091.2026.2707826](https://doi.org/10.1080/09540091.2026.2707826) |
| ISSN | 0954-0091, 1360-0494 |
| Publisher page | https://doi.org/10.1080/09540091.2026.2707826 |
| PDF source (where we downloaded it) | https://www.tandfonline.com/doi/pdf/10.1080/09540091.2026.2707826 |
| Scopus journal page | https://www.scopus.com/sourceid/24173 |
| Scopus proof | indexed; CiteScore 2025 11.1; screenshots: [by title](../../verification/Journal_Scopus_Title/Prasad_Bhalerao/04_RBC_AD_conformal_anomaly_detection_with_explicit_false_alarm_control_for_the_Tennessee_Eas.png), [by ISSN](../../verification/Journal_Scopus_ISSN/Prasad_Bhalerao/04_RBC_AD_conformal_anomaly_detection_with_explicit_false_alarm_control_for_the_Tennessee_Eas.png), [paper on author profile](../../verification/Paper_Scopus/Prasad_Bhalerao/04_RBC_AD_conformal_anomaly_detection_with_explicit_false_alarm_control_for_the_Tennessee_Eas.png) |
| Paper type | Method |
| Length | 21 pages |
| PDF | [04_RBC_AD_conformal_anomaly_detection_with_explicit_false_alarm_control_for_the_Tennessee_Eas.pdf](04_RBC_AD_conformal_anomaly_detection_with_explicit_false_alarm_control_for_the_Tennessee_Eas.pdf) |

**What it does (plain words):** Conformal anomaly detection with an explicit false-alarm budget.

**Why it matters for ANUMAAN:** Split-conformal alarm thresholds.

**SIH-26054 item it supports:** C. beyond fixed thresholds.

**Abstract (from the publisher):** Fault detection in the Tennessee Eastman Process (TEP) is challenged by transient dynamics, post-injection regime transitions, and score drift that destabilize fixed-threshold detectors and increase false alarms. In the proposed Risk-Budgeted Conformal Anomaly Detection (RBC-AD) framework, a calibration-based anomaly detector integrates a causal forecasting backbone, frequency-aware scoring, and conformal decisioning. The forecaster is a dilated temporal convolutional network with causal self-attention, trained on fault-free runs to predict one-step-ahead Gaussian parameters by minimizing negative log-likelihood. Detection then scores each window using a fused nonconformity measure that combines the window-averaged predictive log-likelihood with an FFT-based frequency deviation term, using robust normalization fitted on a held-out calibration split and tuning the fusion weight under leakage-controlled splits. Conformal quantiles at miscoverage level α=0.05 define normal, uncertain, and anomaly states with finite-sample correction. Run-level partitioning over 500 runs per split and post-injection sampling (3,000 normal windows, 8,000 fault windows) achieves ROC-AUC = 1.000 and PR-AUC = 1.000 under the post-injection-only protocol; full-stream results provide the deployment-relevant assessment. Static conformal thresholds (θu=0.1977, θa=0.3033) yield F1 = 0.9989 and F1 = 0.9999. Deployment selects an uncertainty threshold to satisfy an empirical normal alarm-rate target of 0.05. Full-stream evaluation reports uncertainty rate and detection delay under k-consecutive alarm logic, with optional drift-triggered recalibration using normal-stream scores.

**IEEE reference:** M. Mudasir et al., "RBC-AD: conformal anomaly detection with explicit false-alarm control for the Tennessee Eastman Process," *Connection Science*, vol. 38, no. 1, art. no. 2707826, 2026, doi: 10.1080/09540091.2026.2707826.

## 05. Anomaly Detection in Wind Turbines: Persistence-Based Alarm Confirmation for False-Alarm Mitigation and Detection-Latency Trade-Offs

| Field | Value |
|---|---|
| Pick | ★ Recommended |
| Authors | Welker Facchini Nogueira, Miguel Angelo de Carvalho Michalski, Arthur Henrique de Andrade Melani, Luiz David Ricarte de Souza Custodio, Demetrio Cornilios Zachariadis, Gilberto Francisco Martha de Souza |
| Journal | Sensors (vol. 26, no. 12, art. 3896) |
| Year | 2026 |
| Publisher | MDPI AG |
| DOI | [10.3390/s26123896](https://doi.org/10.3390/s26123896) |
| ISSN | 1424-8220 |
| Publisher page | https://www.mdpi.com/1424-8220/26/12/3896 |
| PDF source (where we downloaded it) | https://www.mdpi.com/1424-8220/26/12/3896/pdf |
| Scopus journal page | https://www.scopus.com/sourceid/130124 |
| Scopus proof | indexed; CiteScore 2025 9.4; screenshots: [by title](../../verification/Journal_Scopus_Title/Prasad_Bhalerao/05_Anomaly_Detection_in_Wind_Turbines_Persistence_Based_Alarm_Confirmation_for_False_Alarm_Mi.png), [by ISSN](../../verification/Journal_Scopus_ISSN/Prasad_Bhalerao/05_Anomaly_Detection_in_Wind_Turbines_Persistence_Based_Alarm_Confirmation_for_False_Alarm_Mi.png), [paper on author profile](../../verification/Paper_Scopus/Prasad_Bhalerao/05_Anomaly_Detection_in_Wind_Turbines_Persistence_Based_Alarm_Confirmation_for_False_Alarm_Mi.png) |
| Paper type | Method + study |
| Length | 33 pages |
| PDF | [05_Anomaly_Detection_in_Wind_Turbines_Persistence_Based_Alarm_Confirmation_for_False_Alarm_Mi.pdf](05_Anomaly_Detection_in_Wind_Turbines_Persistence_Based_Alarm_Confirmation_for_False_Alarm_Mi.pdf) |

**What it does (plain words):** Persistence-based alarm confirmation: false alarms vs detection latency.

**Why it matters for ANUMAAN:** 3-of-5 persistence gate.

**SIH-26054 item it supports:** B. monitoring without nuisance alarms.

**Abstract (from the publisher):** Anomaly detection models trained exclusively on healthy data are widely used in wind turbine condition monitoring because failure data are scarce, heterogeneous, and often unavailable. However, these models produce anomaly indicators that are sensitive not only to fault-related degradation but also to normal operational variability, transient disturbances, and changes in loading conditions. As a result, the practical behavior of an alarm system depends not only on the anomaly detection model but also on the decision rule used to activate and maintain alarm states. This study presents a decision-oriented evaluation of persistence-based alarm confirmation in wind turbine anomaly detection. Four representative techniques are analyzed within a unified framework: Isolation Forest, One-Class Support Vector Machine, Referenced Moving Window Principal Component Analysis using Q-statistic and percentage component weight indicators, and Autoencoder-based reconstruction error. The evaluation combines controlled OpenFAST simulations of rotor unbalance under different severity and noise conditions with an industrial SCADA case study involving a documented main bearing fault. Results show that temporal persistence strongly shapes alarm outcomes across methods and datasets. Low persistence values favor early detection but promote alarms from isolated threshold exceedances, whereas moderate persistence substantially reduces false positives while preserving detection capability in severe and well-observable faults. Excessive persistence increases detection latency and missed detections, particularly for weak, intermittent, or slowly evolving fault signatures. These findings indicate that persistence-based alarm confirmation should be treated as an explicit decision-level configuration variable, rather than as a fixed post-processing or alarm-state heuristic, when designing anomaly detection systems for wind turbine condition monitoring.

**IEEE reference:** W. Nogueira, M. Michalski, A. Melani, L. Custodio, D. Zachariadis, and G. Souza, "Anomaly Detection in Wind Turbines: Persistence-Based Alarm Confirmation for False-Alarm Mitigation and Detection-Latency Trade-Offs," *Sensors*, vol. 26, no. 12, art. no. 3896, 2026, doi: 10.3390/s26123896.

## 06. A Generic Framework for Multivariate Anomaly Detection and Root-Cause Analysis Using Slow and Fast Detection in Process Industries

| Field | Value |
|---|---|
| Pick | Alternative |
| Authors | Naruesorn Dechnorachai, Anjan Kumar Tula |
| Journal | Processes (vol. 14, no. 16, art. 2627) |
| Year | 2026 |
| Publisher | MDPI AG |
| DOI | [10.3390/pr14162627](https://doi.org/10.3390/pr14162627) |
| ISSN | 2227-9717 |
| Publisher page | https://www.mdpi.com/2227-9717/14/16/2627 |
| PDF source (where we downloaded it) | https://www.mdpi.com/2227-9717/14/16/2627/pdf |
| Scopus journal page | https://www.scopus.com/sourceid/21100838131 |
| Scopus proof | indexed; CiteScore 2025 5.7; screenshots: [by title](../../verification/Journal_Scopus_Title/Prasad_Bhalerao/06_A_Generic_Framework_for_Multivariate_Anomaly_Detection_and_Root_Cause_Analysis_Using_Slow_and_Fast_Detection.png), [by ISSN](../../verification/Journal_Scopus_ISSN/Prasad_Bhalerao/06_A_Generic_Framework_for_Multivariate_Anomaly_Detection_and_Root_Cause_Analysis_Using_Slow_and_Fast_Detection.png), [paper on author profile](../../verification/Paper_Scopus/Prasad_Bhalerao/06_A_Generic_Framework_for_Multivariate_Anomaly_Detection_and_Root_Cause_Analysis_Using_Slow_and_Fast_Detection.png) |
| Paper type | Method + system |
| Length | 37 pages |
| PDF | [06_A_Generic_Framework_for_Multivariate_Anomaly_Detection_and_Root_Cause_Analysis_Using_Slow_and_Fast_Detection.pdf](06_A_Generic_Framework_for_Multivariate_Anomaly_Detection_and_Root_Cause_Analysis_Using_Slow_and_Fast_Detection.pdf) |

**What it does (plain words):** Multivariate anomaly detection with a slow and a fast detector plus root-cause ranking.

**Why it matters for ANUMAAN:** Per-frame detector + CUSUM drift channel + top channels.

**SIH-26054 item it supports:** C. abnormal conditions and trends.

**Abstract (from the publisher):** The digitalization of process industries via the Industrial Internet of Things (IIoT) has introduced challenges like poor generalization, lack of interpretability, and complex multi-frequency sensor data. Most existing systems struggle to simultaneously detect anomalies and trace their root causes, resulting in over-specialized, inflexible solutions. To address this, we present a generic framework for multivariate anomaly detection and root-cause analysis (RCA) featuring dual detection pathways. The Slow Anomaly Detection System (SADS) blends physics-based models with a data-driven LSTM to detect gradual anomalies in the absolute domain. Meanwhile, the Fast Anomaly Detection System (FADS) identifies abrupt deviations in the derivative domain. When anomalies occur, an RCA module identifies the probable input cause using model-weighted deviation scoring, which amplifies baseline deviations by their target sensitivity. Validated on an operational Reverse Osmosis (RO) plant dataset using synthetic anomaly injections, SADS showed high precision for severe anomalies, and both systems achieved strong AUC scores of 0.85–1.00. The framework is designed for transferability across continuous process industries through its modular architecture, with the physics-based component requiring the most substantial process-specific redevelopment; validation beyond the RO case study presented here is identified as a priority direction for establishing this transferability empirically.

**IEEE reference:** N. Dechnorachai, and A. Tula, "A Generic Framework for Multivariate Anomaly Detection and Root-Cause Analysis Using Slow and Fast Detection in Process Industries," *Processes*, vol. 14, no. 16, art. no. 2627, 2026, doi: 10.3390/pr14162627.

## 07. A Two-Stage Method for Aircraft Engine Fault Detection Based on Change Point

| Field | Value |
|---|---|
| Pick | Alternative |
| Authors | Junying Hu, Huan Xu, Ke Zhang |
| Journal | IEEE Access (vol. 14, pp. 53201-53217) |
| Year | 2026 |
| Publisher | Institute of Electrical and Electronics Engineers (IEEE) |
| DOI | [10.1109/access.2026.3681073](https://doi.org/10.1109/access.2026.3681073) |
| ISSN | 2169-3536 |
| Publisher page | https://ieeexplore.ieee.org/document/11474836 |
| PDF source (where we downloaded it) | https://ieeexplore.ieee.org/stamp/stamp.jsp?arnumber=11474836 |
| Scopus journal page | https://www.scopus.com/sourceid/21100374601 |
| Scopus proof | indexed; CiteScore 2025 9.3; screenshots: [by title](../../verification/Journal_Scopus_Title/Prasad_Bhalerao/07_A_Two_Stage_Method_for_Aircraft_Engine_Fault_Detection_Based_on_Change_Point.png), [by ISSN](../../verification/Journal_Scopus_ISSN/Prasad_Bhalerao/07_A_Two_Stage_Method_for_Aircraft_Engine_Fault_Detection_Based_on_Change_Point.png) |
| Paper type | Method |
| Length | 17 pages |
| PDF | [07_A_Two_Stage_Method_for_Aircraft_Engine_Fault_Detection_Based_on_Change_Point.pdf](07_A_Two_Stage_Method_for_Aircraft_Engine_Fault_Detection_Based_on_Change_Point.pdf) |

**What it does (plain words):** Change-point based two-stage fault detection for aircraft engines.

**Why it matters for ANUMAAN:** CUSUM slow-drift channel.

**SIH-26054 item it supports:** C. degradation and overheating trends.

**Abstract (from the publisher):** Complicated non-linear relationships exist among the subsystems of an aircraft engine. For a large amount of signals collected by monitoring points in a short time, the traditional fault detection method cannot efficiently complete the task. On one hand, the intricate coupling relationships among signals complicate the analysis. On the other hand, individually examining each signal is not only time-consuming but also inefficient. Taking the aircraft engine as the research object, a two-stage method for aircraft engine fault detection based on change point is proposed, posing a formidable challenge to fault detection efficiency. First, in the feature extraction stage, locally linear embedding (LLE) method is used to extract the features of the data. Then, the fault points are found based on the maximum mean discrepancy (MMD) between kernel embeddings of sample distributions in the recognition stage. To demonstrate the performance of the two-stage method for fault detection based on change point, experiments on a real case study of aircraft engine fault detection are conducted. The results on real data sets show that the two-stage method for fault detection based on change point has high accuracy.

**IEEE reference:** J. Hu, H. Xu, and K. Zhang, "A Two-Stage Method for Aircraft Engine Fault Detection Based on Change Point," *IEEE Access*, vol. 14, pp. 53201-53217, 2026, doi: 10.1109/access.2026.3681073.

## 08. A Comparative Study of Unsupervised Deep Learning Methods for Anomaly Detection in Flight Data

| Field | Value |
|---|---|
| Pick | Alternative |
| Authors | Sameer Kumar Jasra, Gianluca Valentino, Alan Muscat, Robert Camilleri |
| Journal | Aerospace (vol. 12, no. 7, art. 645) |
| Year | 2025 |
| Publisher | MDPI AG |
| DOI | [10.3390/aerospace12070645](https://doi.org/10.3390/aerospace12070645) |
| ISSN | 2226-4310 |
| Publisher page | https://doi.org/10.3390/aerospace12070645 |
| PDF source (where we downloaded it) | https://www.mdpi.com/2226-4310/12/7/645/pdf?version=1753103516 |
| Scopus journal page | https://www.scopus.com/sourceid/21100853739 |
| Scopus proof | indexed; CiteScore 2025 4.8; screenshots: [by title](../../verification/Journal_Scopus_Title/Prasad_Bhalerao/08_A_Comparative_Study_of_Unsupervised_Deep_Learning_Methods_for_Anomaly_Detection_in_Flight.png), [by ISSN](../../verification/Journal_Scopus_ISSN/Prasad_Bhalerao/08_A_Comparative_Study_of_Unsupervised_Deep_Learning_Methods_for_Anomaly_Detection_in_Flight.png), [paper on author profile](../../verification/Paper_Scopus/Prasad_Bhalerao/08_A_Comparative_Study_of_Unsupervised_Deep_Learning_Methods_for_Anomaly_Detection_in_Flight.png) |
| Paper type | Comparative study |
| Length | 32 pages |
| PDF | [08_A_Comparative_Study_of_Unsupervised_Deep_Learning_Methods_for_Anomaly_Detection_in_Flight.pdf](08_A_Comparative_Study_of_Unsupervised_Deep_Learning_Methods_for_Anomaly_Detection_in_Flight.pdf) |

**What it does (plain words):** LSTM vs GRU vs CNN vs Transformer for unsupervised anomaly detection on real flight data.

**Why it matters for ANUMAAN:** Unsupervised scorers trained on healthy data.

**SIH-26054 item it supports:** D. anomaly detection algorithms.

**Abstract (from the publisher):** This paper provides a comparative study of unsupervised Deep Learning (DL) methods for anomaly detection in Flight Data Monitoring (FDM). The paper applies Long Short-Term Memory (LSTM), Gated Recurrent Units (GRUs), Convolutional Neural Network (CNN), classic Transformer architecture, and LSTM combined with a self-attention mechanism to real-world flight data and compares the results to the current state-of-the-art flight data analysis techniques applied in the industry. The paper finds that LSTM, when integrated with a self-attention mechanism, offers notable benefits over other deep learning methods as it effectively handles lengthy time series like those present in flight data, establishes a generalized model applicable across various airports and facilitates the detection of trends across the entire fleet. The results were validated by industrial experts. The paper additionally investigates a range of methods for feeding flight data (lengthy time series) to a neural network. The innovation of this paper involves utilizing Transformer architecture and LSTM with self-attention mechanism for the first time in the realm of aviation data, exploring the optimal method for inputting flight data into a model and evaluating all deep learning techniques for anomaly detection against the ground truth determined by human experts. The paper puts forth a compelling case for shifting from the existing method, which relies on examining events through threshold exceedances, to a deep learning-based approach that offers a more proactive style of data analysis. This not only enhances the generalization of the FDM process but also has the potential to improve air transport safety and optimize aviation operations.

**IEEE reference:** S. Jasra, G. Valentino, A. Muscat, and R. Camilleri, "A Comparative Study of Unsupervised Deep Learning Methods for Anomaly Detection in Flight Data," *Aerospace*, vol. 12, no. 7, art. no. 645, 2025, doi: 10.3390/aerospace12070645.

## 09. Multi-source data fusion-based knowledge transfer for unmanned aerial vehicle flight data anomaly detection and recovery

| Field | Value |
|---|---|
| Pick | Alternative |
| Authors | Lei Yang, Shaobo Li, Liya Yu, Caichao Zhu, Congbao Wang |
| Journal | Scientific Reports (vol. 15, no. 1, art. 20924) |
| Year | 2025 |
| Publisher | Springer Science and Business Media LLC |
| DOI | [10.1038/s41598-025-05322-4](https://doi.org/10.1038/s41598-025-05322-4) |
| ISSN | 2045-2322 |
| Publisher page | https://doi.org/10.1038/s41598-025-05322-4 |
| PDF source (where we downloaded it) | https://www.nature.com/articles/s41598-025-05322-4.pdf |
| Scopus journal page | https://www.scopus.com/sourceid/21100200805 |
| Scopus proof | indexed; CiteScore 2025 6.4; screenshots: [by title](../../verification/Journal_Scopus_Title/Prasad_Bhalerao/09_Multi_source_data_fusion_based_knowledge_transfer_for_unmanned_aerial_vehicle_flight_data.png), [by ISSN](../../verification/Journal_Scopus_ISSN/Prasad_Bhalerao/09_Multi_source_data_fusion_based_knowledge_transfer_for_unmanned_aerial_vehicle_flight_data.png), [paper on author profile](../../verification/Paper_Scopus/Prasad_Bhalerao/09_Multi_source_data_fusion_based_knowledge_transfer_for_unmanned_aerial_vehicle_flight_data.png) |
| Paper type | Method |
| Length | 18 pages |
| PDF | [09_Multi_source_data_fusion_based_knowledge_transfer_for_unmanned_aerial_vehicle_flight_data.pdf](09_Multi_source_data_fusion_based_knowledge_transfer_for_unmanned_aerial_vehicle_flight_data.pdf) |

**What it does (plain words):** UAV flight-data anomaly detection and recovery with little data (knowledge transfer).

**Why it matters for ANUMAAN:** Detection with scarce data.

**SIH-26054 item it supports:** C/D. anomaly detection (UAV).

**Abstract (from the publisher):** Flight data anomaly detection (AD) is essential for unmanned aerial vehicle (UAV) health management. Despite the current dominance of data-driven approaches, their effectiveness often requires sufficient data for model training. However, in practice, it is inevitable to face the situation of limited data, such as the high cost of data acquisition and the difficulty of collecting data in special scenarios, resulting in the performance degradation of the traditional data-driven methods with limited samples. This paper proposes an innovative data-driven approach leveraging transfer learning to detect and recover abnormal UAV flight data with limited samples through multi-source data fusion. First, a data-driven framework based on one-dimensional convolutional neural network and bi-directional long short-term memory (1D CNN-BiLSTM) with parameter selection and residual smoothing (1DCB-PSRS) is proposed. It employs the designed 1D CNN-BiLSTM prediction model for fully extracting spatiotemporal features of flight data, the maximum information coefficient (MIC) for parameter selection, and the exponentially weighted moving average (EWMA) for residual smoothing, thereby improving the AD and recovery performance. Second, multiple source domains with sufficient data are fused to pre-train the model to gain initialized parameters for the target domain. Then, the model is fine-tuned using limited training samples in the target domain through model-based transfer learning method and is evaluated using test data of the target domain. Finally, the effectiveness of the proposed method is verified on real UAV flight data.

**IEEE reference:** L. Yang, S. Li, L. Yu, C. Zhu, and C. Wang, "Multi-source data fusion-based knowledge transfer for unmanned aerial vehicle flight data anomaly detection and recovery," *Scientific Reports*, vol. 15, no. 1, art. no. 20924, 2025, doi: 10.1038/s41598-025-05322-4.

## 10. On Cost-Effectiveness of Language Models for Time Series Anomaly Detection

| Field | Value |
|---|---|
| Pick | Alternative |
| Authors | Ali Yassine, Luca Cagliero, Luca Vassio |
| Journal | Information (vol. 17, no. 1, art. 72) |
| Year | 2026 |
| Publisher | MDPI AG |
| DOI | [10.3390/info17010072](https://doi.org/10.3390/info17010072) |
| ISSN | 2078-2489 |
| Publisher page | https://doi.org/10.3390/info17010072 |
| PDF source (where we downloaded it) | https://www.mdpi.com/2078-2489/17/1/72/pdf |
| Scopus journal page | https://www.scopus.com/sourceid/21100223111 |
| Scopus proof | indexed; CiteScore 2025 8.2; screenshots: [by title](../../verification/Journal_Scopus_Title/Prasad_Bhalerao/10_On_Cost_Effectiveness_of_Language_Models_for_Time_Series_Anomaly_Detection.png), [by ISSN](../../verification/Journal_Scopus_ISSN/Prasad_Bhalerao/10_On_Cost_Effectiveness_of_Language_Models_for_Time_Series_Anomaly_Detection.png) |
| Paper type | Comparative study |
| Length | 19 pages |
| PDF | [10_On_Cost_Effectiveness_of_Language_Models_for_Time_Series_Anomaly_Detection.pdf](10_On_Cost_Effectiveness_of_Language_Models_for_Time_Series_Anomaly_Detection.pdf) |

**What it does (plain words):** Are LLMs worth it for time-series anomaly detection? Cost vs accuracy.

**Why it matters for ANUMAAN:** Why detection uses light scorers, not an LLM.

**SIH-26054 item it supports:** D. AI/ML; edge efficiency.

**Abstract (from the publisher):** Detecting anomalies in time series data is crucial across several domains, including healthcare, finance, and automotive. Large Language Models (LLMs) have recently shown promising results by leveraging robust model pretraining. However, fine-tuning LLMs with several billion parameters requires a large number of training samples and significant training costs. Conversely, LLMs under a zero-shot learning setting require lower overall computational costs, but can fall short in handling complex anomalies. In this paper, we explore the use of lightweight language models for Time Series Anomaly Detection, either zero-shot or via fine-tuning them. Specifically, we leverage lightweight models that were originally designed for time series forecasting, benchmarking them for anomaly detection against both open-source and proprietary LLMs across different datasets. Our experiments demonstrate that lightweight models (<1 Billion parameters) provide a cost-effective solution, as they achieve performance that is competitive and sometimes even superior to that of larger models (>70 Billions).

**IEEE reference:** A. Yassine, L. Cagliero, and L. Vassio, "On Cost-Effectiveness of Language Models for Time Series Anomaly Detection," *Information*, vol. 17, no. 1, art. no. 72, 2026, doi: 10.3390/info17010072.

## 11. A Physics-Guided Spatio-Temporal Attention Graph Network for Unsupervised Aircraft Engine Anomaly Detection

| Field | Value |
|---|---|
| Pick | Alternative |
| Authors | Shaokai Yan, Yongjian Zhang, Xiangyu Gong |
| Journal | Mathematics (vol. 14, no. 18, art. 3413) |
| Year | 2026 |
| Publisher | MDPI AG |
| DOI | [10.3390/math14183413](https://doi.org/10.3390/math14183413) |
| ISSN | 2227-7390 |
| Publisher page | https://www.mdpi.com/2227-7390/14/18/3413 |
| PDF source (where we downloaded it) | https://www.mdpi.com/2227-7390/14/18/3413/pdf |
| Scopus journal page | https://www.scopus.com/sourceid/21100830702 |
| Scopus proof | indexed; CiteScore 2025 5.4; screenshots: [by title](../../verification/Journal_Scopus_Title/Prasad_Bhalerao/11_A_Physics_Guided_Spatio_Temporal_Attention_Graph_Network_for_Unsupervised_Aircraft_Engine.png), [by ISSN](../../verification/Journal_Scopus_ISSN/Prasad_Bhalerao/11_A_Physics_Guided_Spatio_Temporal_Attention_Graph_Network_for_Unsupervised_Aircraft_Engine.png), [paper on author profile](../../verification/Paper_Scopus/Prasad_Bhalerao/11_A_Physics_Guided_Spatio_Temporal_Attention_Graph_Network_for_Unsupervised_Aircraft_Engine.png) |
| Paper type | Method |
| Length | 25 pages |
| PDF | [11_A_Physics_Guided_Spatio_Temporal_Attention_Graph_Network_for_Unsupervised_Aircraft_Engine.pdf](11_A_Physics_Guided_Spatio_Temporal_Attention_Graph_Network_for_Unsupervised_Aircraft_Engine.pdf) |

**What it does (plain words):** Physics-guided graph network for unsupervised aircraft-engine anomaly detection.

**Why it matters for ANUMAAN:** Coupled channels move together.

**SIH-26054 item it supports:** Physics-informed AI.

**Abstract (from the publisher):** For unsupervised anomaly detection in aircraft engines, traditional methods predominantly focus on mining temporal features, often neglecting complex interdependencies among multiple variables. Although existing graph neural networks can model spatial relationships, their purely data-driven graph construction tends to overlook system thermodynamic mechanisms, thereby introducing spurious correlations. To address this, this paper proposes a Physics-Guided Spatio-Temporal Attention Graph Network (PG-STAG). This method fuses aerothermodynamic priors with health-data correlation information to construct a knowledge-data collaborative graph topology with physical consistency. Furthermore, a dual spatio-temporal attention mechanism is utilized to extract multi-dimensional spatio-temporal features, and anomaly identification is achieved based on reconstruction errors. Experiments on the N-CMAPSS dataset and real-world civil aviation QAR data demonstrate that PG-STAG achieves the highest F1-score and ROC-AUC among the compared methods, exhibiting strong robustness and physical interpretability.

**IEEE reference:** S. Yan, Y. Zhang, and X. Gong, "A Physics-Guided Spatio-Temporal Attention Graph Network for Unsupervised Aircraft Engine Anomaly Detection," *Mathematics*, vol. 14, no. 18, art. no. 3413, 2026, doi: 10.3390/math14183413.

## 12. Multi-modal LSTM network for anomaly prediction in piston engine aircraft

| Field | Value |
|---|---|
| Pick | Alternative |
| Authors | Waqas Rauf Khattak, Ahmad Salman, Salman Ghafoor, Seemab Latif |
| Journal | Heliyon (vol. 10, no. 3, art. e25120) |
| Year | 2024 |
| Publisher | Elsevier BV |
| DOI | [10.1016/j.heliyon.2024.e25120](https://doi.org/10.1016/j.heliyon.2024.e25120) |
| ISSN | 2405-8440 |
| Publisher page | https://pmc.ncbi.nlm.nih.gov/articles/PMC10840123/ |
| PDF source (where we downloaded it) | publisher page above (download from there) |
| Scopus journal page | https://www.scopus.com/sourceid/21100411756 |
| Scopus proof | indexed; CiteScore 2025 7.8; screenshots: [by title](../../verification/Journal_Scopus_Title/Prasad_Bhalerao/12_Multi_modal_LSTM_network_for_anomaly_prediction_in_piston_engine_aircraft.png), [by ISSN](../../verification/Journal_Scopus_ISSN/Prasad_Bhalerao/12_Multi_modal_LSTM_network_for_anomaly_prediction_in_piston_engine_aircraft.png), [paper on author profile](../../verification/Paper_Scopus/Prasad_Bhalerao/12_Multi_modal_LSTM_network_for_anomaly_prediction_in_piston_engine_aircraft.png) |
| Paper type | Method |
| Length | 15 pages |
| PDF | [12_Multi_modal_LSTM_network_for_anomaly_prediction_in_piston_engine_aircraft.pdf](12_Multi_modal_LSTM_network_for_anomaly_prediction_in_piston_engine_aircraft.pdf) |

**What it does (plain words):** Multi-modal LSTM predicts anomalies in a piston-engine aircraft from engine sensor data (2024).

**Why it matters for ANUMAAN:** Anomaly prediction on piston-engine data.

**SIH-26054 item it supports:** B/C. piston engine health monitoring.

**Abstract (from the publisher):** An aircraft is a highly intricate system that features numerous subsystems, assemblies, and individual components for which regular maintenance is inevitable. The operational efficiency of an aircraft can be maximised, and its maintenance needs can be reduced using an effective yet automatic AI-based health monitoring systems which are more efficient as compared to designing and constructing expensive and harder to operate engine testbeds. It has been observed that aircraft engine anomalies such as undergoing flameouts can occur due to the rapid change in the temperature of the engine. Engine oil temperature and cylinder head temperature, two measures connected to this issue, might be affected differently depending on flight modes and operational conditions which in turn hamper AI-based algorithms to yield accurate prediction on engine failures. In general, previous studies lack comprehensive analysis on anomaly prediction in piston engine aircraft using modern machine learning solutions. Furthermore, abrupt variation in aircraft sensors' data and noise result in either overfitting or unfavourable performance by such techniques. This work aims at studying conventional machine learning and deep learning models to foretell the possibility of engine flameout using engine oil and cylinder head temperatures of a widely used Textron Lycoming IO-540 six-cylinder piston engine. This is achieved through pre-processing the data extracted from the aircraft's real-time flight data recorder followed by prediction using specially designed multi-modal regularised Long Short-Term Memory network to enhance generalisation and avoid overfitting on highly variable data. The proposed architecture yields improved results with root mean square error of 0.55 and 3.20 on cylinder head and engine oil temperatures respectively averaged over three case studies of five different flights. These scores are significantly better i.e., up to 84% as compared to other popular machine learning predictive approaches including Random Forest, Decision Tree Regression, Artificial Neural Networks and vanilla Long Short-Term Memory networks. Through performance evaluation, it can be established that the proposed system is capable of predicting engine flameout 2 minutes ahead and is suitable for integration with the software system of aircraft's engine control unit.

**IEEE reference:** W. Khattak, A. Salman, S. Ghafoor, and S. Latif, "Multi-modal LSTM network for anomaly prediction in piston engine aircraft," *Heliyon*, vol. 10, no. 3, art. no. e25120, 2024, doi: 10.1016/j.heliyon.2024.e25120.
