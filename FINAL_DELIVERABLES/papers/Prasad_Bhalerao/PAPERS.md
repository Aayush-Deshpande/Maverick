# Prasad Bhalerao (RBT24CB026): paper list

**Module:** M2 Anomaly Detection  
**Seminar topic:** Machine Learning for Engine Anomaly Detection and Reliable Alarms  
**Question:** Is this difference real, and when should an alarm sound?

01 to 05 are the main papers, one slide each. 06 to 08 are mentioned briefly. The others belong to the same topic in our survey.

## Summary

| # | Role | Title | Authors | Journal | Ref. | File |
|---|---|---|---|---|---|---|
| 01 | main paper | Machine Learning Baselines of Engine Fuel Flow and Exhaust Gas Temperature Validated on Unseen Boeing 747-400F Flights | Erdem et al. 2026 | Aerospace | [20] | [PDF](01_Machine_Learning_Baselines_of_Engine_Fuel_Flow_and_Exhaust_Gas_Temperature_Validated_on.pdf) |
| 02 | main paper | Distributed digital twins for health monitoring: resource constrained aero-engine fleet management | Hartwell et al. 2024 | The Aeronautical Journal | [18] | [PDF](02_Distributed_digital_twins_for_health_monitoring_resource_constrained_aero_engine_fleet_m.pdf) |
| 03 | main paper | Multi-modal LSTM network for anomaly prediction in piston engine aircraft | Khattak et al. 2024 | Heliyon | [26] | [PDF](03_Multi_modal_LSTM_network_for_anomaly_prediction_in_piston_engine_aircraft.pdf) |
| 04 | main paper | A Physics-Guided Spatio-Temporal Attention Graph Network for Unsupervised Aircraft Engine Anomaly Detection | Yan et al. 2026 | Mathematics | [28] | [PDF](04_A_Physics_Guided_Spatio_Temporal_Attention_Graph_Network_for_Unsupervised_Aircraft_Engin.pdf) |
| 05 | main paper | Federated Flight Anomaly Detection with Self-Supervised Forecasting: A Flight-Disjoint Evaluation | Sezgin 2026 | Sensors | [27] | [PDF](05_Federated_Flight_Anomaly_Detection_with_Self_Supervised_Forecasting_A_Flight_Disjoint_Ev.pdf) |
| 06 | also used | Anomaly Detection in Wind Turbines: Persistence-Based Alarm Confirmation for False-Alarm Mitigation and Detection-Latency Trade-Offs | Nogueira et al. 2026 | Sensors | [38] | [PDF](06_Anomaly_Detection_in_Wind_Turbines_Persistence_Based_Alarm_Confirmation_for_False_Alarm.pdf) |
| 07 | also used | RBC-AD: conformal anomaly detection with explicit false-alarm control for the Tennessee Eastman Process | Mudasir et al. 2026 | Connection Science | [37] | [PDF](07_RBC_AD_conformal_anomaly_detection_with_explicit_false_alarm_control_for_the_Tennessee_E.pdf) |
| 08 | also used | Detecting Spacecraft Anomalies Using LSTMs and Nonparametric Dynamic Thresholding | Hundman et al. 2018 | Proceedings of the 24th ACM SIGKDD International Conference on Knowledge Discovery and Data Mining | [39] | [PDF](08_Detecting_Spacecraft_Anomalies_Using_LSTMs_and_Nonparametric_Dynamic_Thresholding.pdf) |
| 09 | same topic | Hybrid Deep Learning and Decision-Logic Framework for Predictive Health Monitoring of General Aviation Aircraft | Grigore-Müler and Costea 2026 | Technologies | [24] | [PDF](09_Hybrid_Deep_Learning_and_Decision_Logic_Framework_for_Predictive_Health_Monitoring_of_Ge.pdf) |
| 10 | same topic | A Comparative Study of Unsupervised Deep Learning Methods for Anomaly Detection in Flight Data | Jasra et al. 2025 | Aerospace | [29] | [PDF](10_A_Comparative_Study_of_Unsupervised_Deep_Learning_Methods_for_Anomaly_Detection_in_Fligh.pdf) |
| 11 | same topic | AI/ML Based Anomaly Detection and Fault Diagnosis of Turbocharged Marine Diesel Engines: Experimental Study on Engine of an Operational Vessel | Upadrashta and Wijaya 2025 | Information | [31] | [PDF](11_AI_ML_Based_Anomaly_Detection_and_Fault_Diagnosis_of_Turbocharged_Marine_Diesel_Engines.pdf) |
| 12 | same topic | On Cost-Effectiveness of Language Models for Time Series Anomaly Detection | Yassine et al. 2026 | Information | [30] | [PDF](12_On_Cost_Effectiveness_of_Language_Models_for_Time_Series_Anomaly_Detection.pdf) |
| 13 | same topic | A Model-Based Anomaly Detection Approach for Analyzing Streaming Aircraft Engine Measurement Data | Simon and Rinehart 2014 | Proceedings of ASME Turbo Expo 2014 | [19] | [PDF](13_A_Model_Based_Anomaly_Detection_Approach_for_Analyzing_Streaming_Aircraft_Engine_Measure.pdf) |
| 14 | same topic | Towards a Rigorous Evaluation of Time-Series Anomaly Detection | Kim et al. 2022 | Proceedings of the AAAI Conference on Artificial Intelligence | [40] | [PDF](14_Towards_a_Rigorous_Evaluation_of_Time_Series_Anomaly_Detection.pdf) |
| 15 | same topic | Testing for outliers with conformal p-values | Bates et al. 2023 | The Annals of Statistics | [36] | [PDF](15_Testing_for_outliers_with_conformal_p_values.pdf) |
| 16 | same topic | Flight Data Anomaly Detection for General Aviation: Evidence Requirements for Performance Degradation Assessment and Continuing Airworthiness-A Review | Wang et al. 2026 | Electronics | [3] | [PDF](16_Flight_Data_Anomaly_Detection_for_General_Aviation_Evidence_Requirements_for_Performance.pdf) |
| 17 | same topic | Deep Learning-Assisted Unmanned Aerial Vehicle Flight Data Anomaly Detection: A Review | Yang et al. 2024 | IEEE Sensors Journal | [2] | not on disk |
| 18 | same topic | Long Short-Term Memory | Hochreiter and Schmidhuber 1997 | Neural Computation | [25] | not on disk |

## 01. Machine Learning Baselines of Engine Fuel Flow and Exhaust Gas Temperature Validated on Unseen Boeing 747-400F Flights

| Field | Value |
|---|---|
| Role | main paper |
| Authors and year | Erdem et al. 2026 |
| Journal | Aerospace |
| Link | https://doi.org/10.3390/aerospace13121156 |
| Survey reference | [20] |
| Length | 37 pages |

**What it does:** Seven models predict the normal fuel flow and exhaust temperature of real Boeing 747 flights.

**Why it matters for ANUMAAN:** The heart of our method: predict the healthy value, then look at the difference.

## 02. Distributed digital twins for health monitoring: resource constrained aero-engine fleet management

| Field | Value |
|---|---|
| Role | main paper |
| Authors and year | Hartwell et al. 2024 |
| Journal | The Aeronautical Journal |
| Link | https://doi.org/10.1017/aer.2024.23 |
| Survey reference | [18] |
| Length | 20 pages |

**What it does:** A neural network twin on a real jet engine found signs of a fault six flights early.

**Why it matters for ANUMAAN:** Proves on a real engine that a twin can pick out what is unusual.

## 03. Multi-modal LSTM network for anomaly prediction in piston engine aircraft

| Field | Value |
|---|---|
| Role | main paper |
| Authors and year | Khattak et al. 2024 |
| Journal | Heliyon |
| Link | https://doi.org/10.1016/j.heliyon.2024.e25120 |
| Survey reference | [26] |
| Length | 15 pages |

**What it does:** An LSTM predicts the temperatures of a piston aircraft engine 120 seconds ahead.

**Why it matters for ANUMAAN:** One of the few studies on a piston aircraft engine.

## 04. A Physics-Guided Spatio-Temporal Attention Graph Network for Unsupervised Aircraft Engine Anomaly Detection

| Field | Value |
|---|---|
| Role | main paper |
| Authors and year | Yan et al. 2026 |
| Journal | Mathematics |
| Link | https://doi.org/10.3390/math14183413 |
| Survey reference | [28] |
| Length | 25 pages |

**What it does:** A graph network that knows engine physics. Its score fell from 0.994 in simulation to 0.855 on real airline data.

**Why it matters for ANUMAAN:** Shows how much a detector can lose between simulation and real flights.

## 05. Federated Flight Anomaly Detection with Self-Supervised Forecasting: A Flight-Disjoint Evaluation

| Field | Value |
|---|---|
| Role | main paper |
| Authors and year | Sezgin 2026 |
| Journal | Sensors |
| Link | https://doi.org/10.3390/s26206376 |
| Survey reference | [27] |
| Length | 32 pages |

**What it does:** Federated learning on UAV flights. Waiting half a second cut false alarms from 66 to about 8 per hour.

**Why it matters for ANUMAAN:** Counts false alarms per hour, as we do.

## 06. Anomaly Detection in Wind Turbines: Persistence-Based Alarm Confirmation for False-Alarm Mitigation and Detection-Latency Trade-Offs

| Field | Value |
|---|---|
| Role | also used |
| Authors and year | Nogueira et al. 2026 |
| Journal | Sensors |
| Link | https://doi.org/10.3390/s26123896 |
| Survey reference | [38] |
| Length | 33 pages |

**What it does:** Tests how long four detectors should wait before an alarm, on wind turbines.

**Why it matters for ANUMAAN:** The reason for our rule of 3 unusual results out of 5.

## 07. RBC-AD: conformal anomaly detection with explicit false-alarm control for the Tennessee Eastman Process

| Field | Value |
|---|---|
| Role | also used |
| Authors and year | Mudasir et al. 2026 |
| Journal | Connection Science |
| Link | https://doi.org/10.1080/09540091.2026.2707826 |
| Survey reference | [37] |
| Length | 21 pages |

**What it does:** Sets alarm limits with a promise about false alarms, tested on a simulated chemical plant.

**Why it matters for ANUMAAN:** False alarms rose from 3.6 to 34.3 % in healthy operation it had not seen. Our limits must cover all conditions.

## 08. Detecting Spacecraft Anomalies Using LSTMs and Nonparametric Dynamic Thresholding

| Field | Value |
|---|---|
| Role | also used |
| Authors and year | Hundman et al. 2018 |
| Journal | Proceedings of the 24th ACM SIGKDD International Conference on Knowledge Discovery and Data Mining |
| Link | https://doi.org/10.1145/3219819.3219845 |
| Survey reference | [39] |
| Length | 9 pages |

**What it does:** NASA watches spacecraft data with an LSTM and ignores weak error peaks.

**Why it matters for ANUMAAN:** The share of correct alarms rose from 49 to 88 %.

## 09. Hybrid Deep Learning and Decision-Logic Framework for Predictive Health Monitoring of General Aviation Aircraft

| Field | Value |
|---|---|
| Role | same topic |
| Authors and year | Grigore-Müler and Costea 2026 |
| Journal | Technologies |
| Link | https://doi.org/10.3390/technologies14120794 |
| Survey reference | [24] |
| Length | 110 pages |

**What it does:** Compares a deep network with two simple detectors on a simulated light aircraft.

**Why it matters for ANUMAAN:** The deep network was no better on healthy flights, so we start with simple detectors.

## 10. A Comparative Study of Unsupervised Deep Learning Methods for Anomaly Detection in Flight Data

| Field | Value |
|---|---|
| Role | same topic |
| Authors and year | Jasra et al. 2025 |
| Journal | Aerospace |
| Link | https://doi.org/10.3390/aerospace12070645 |
| Survey reference | [29] |
| Length | 32 pages |

**What it does:** Compares deep networks on airline flights with the judgement of experts.

**Why it matters for ANUMAAN:** Helps to choose a network for sequences.

## 11. AI/ML Based Anomaly Detection and Fault Diagnosis of Turbocharged Marine Diesel Engines: Experimental Study on Engine of an Operational Vessel

| Field | Value |
|---|---|
| Role | same topic |
| Authors and year | Upadrashta and Wijaya 2025 |
| Journal | Information |
| Link | https://doi.org/10.3390/info17010016 |
| Survey reference | [31] |
| Length | 25 pages |

**What it does:** Finds faults made on purpose in a real ship diesel engine.

**Why it matters for ANUMAAN:** A real piston engine. We used its data to test our confidence values.

## 12. On Cost-Effectiveness of Language Models for Time Series Anomaly Detection

| Field | Value |
|---|---|
| Role | same topic |
| Authors and year | Yassine et al. 2026 |
| Journal | Information |
| Link | https://doi.org/10.3390/info17010072 |
| Survey reference | [30] |
| Length | 19 pages |

**What it does:** Compares small forecasting models with language models for finding anomalies.

**Why it matters for ANUMAAN:** The small models were better and cheaper.

## 13. A Model-Based Anomaly Detection Approach for Analyzing Streaming Aircraft Engine Measurement Data

| Field | Value |
|---|---|
| Role | same topic |
| Authors and year | Simon and Rinehart 2014 |
| Journal | Proceedings of ASME Turbo Expo 2014 |
| Link | https://doi.org/10.1115/gt2014-27172 |
| Survey reference | [19] |
| Length | 11 pages |

**What it does:** NASA compares a running jet engine with its model and finds bleed-valve faults.

**Why it matters for ANUMAAN:** The same idea as our difference from the twin.

## 14. Towards a Rigorous Evaluation of Time-Series Anomaly Detection

| Field | Value |
|---|---|
| Role | same topic |
| Authors and year | Kim et al. 2022 |
| Journal | Proceedings of the AAAI Conference on Artificial Intelligence |
| Link | https://doi.org/10.1609/aaai.v36i7.20680 |
| Survey reference | [40] |
| Length | 11 pages |

**What it does:** Shows that a common way of scoring detectors makes even random scores look excellent.

**Why it matters for ANUMAAN:** We count alarm events and not only points.

## 15. Testing for outliers with conformal p-values

| Field | Value |
|---|---|
| Role | same topic |
| Authors and year | Bates et al. 2023 |
| Journal | The Annals of Statistics |
| Link | https://doi.org/10.1214/22-aos2244 |
| Survey reference | [36] |
| Length | 81 pages |

**What it does:** Shows how calibration data give alarm limits with a statistical promise.

**Why it matters for ANUMAAN:** The method behind our alarm limits.

## 16. Flight Data Anomaly Detection for General Aviation: Evidence Requirements for Performance Degradation Assessment and Continuing Airworthiness-A Review

| Field | Value |
|---|---|
| Role | same topic |
| Authors and year | Wang et al. 2026 |
| Journal | Electronics |
| Link | https://doi.org/10.3390/electronics15235502 |
| Survey reference | [3] |
| Length | 40 pages |

**What it does:** Review of anomaly detection in general aviation flight data.

**Why it matters for ANUMAAN:** Shows what is needed before an anomaly can be called wear.

## 17. Deep Learning-Assisted Unmanned Aerial Vehicle Flight Data Anomaly Detection: A Review

| Field | Value |
|---|---|
| Role | same topic |
| Authors and year | Yang et al. 2024 |
| Journal | IEEE Sensors Journal |
| Link | https://doi.org/10.1109/jsen.2024.3451648 |
| Survey reference | [2] |
| Length | PDF not on disk |

**What it does:** Review of deep learning for anomalies in UAV flight data. Only the abstract was available.

**Why it matters for ANUMAAN:** Background for the detection part.

## 18. Long Short-Term Memory

| Field | Value |
|---|---|
| Role | same topic |
| Authors and year | Hochreiter and Schmidhuber 1997 |
| Journal | Neural Computation |
| Link | https://doi.org/10.1162/neco.1997.9.8.1735 |
| Survey reference | [25] |
| Length | PDF not on disk |

**What it does:** Introduces the LSTM network for sequences.

**Why it matters for ANUMAAN:** Used in many of the papers we compare.
