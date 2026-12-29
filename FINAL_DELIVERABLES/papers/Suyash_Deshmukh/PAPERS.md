# Suyash Deshmukh (RBT24CB022): paper list

**Module:** M4 Remaining Life and Decision  
**Seminar topic:** Remaining Useful Life Prediction and Maintenance Planning  
**Question:** How long will it last, and what should be done?

01 to 05 are the main papers, one slide each. 06 to 08 are mentioned briefly. The others belong to the same topic in our survey.

## Summary

| # | Role | Title | Authors | Journal | Ref. | File |
|---|---|---|---|---|---|---|
| 01 | main paper | Interpretable ensemble remaining useful life prediction enables dynamic maintenance scheduling for aircraft engines | Özcan 2025 | Scientific Reports | [47] | [PDF](01_Interpretable_ensemble_remaining_useful_life_prediction_enables_dynamic_maintenance_sche.pdf) |
| 02 | main paper | Multi-Sensor Ensembles With Uncertainty-Adaptive Conformal Calibration for Aero-Engine Remaining Useful Life Prediction | Lang et al. 2026 | IEEE Access | [49] | [PDF](02_Multi_Sensor_Ensembles_With_Uncertainty_Adaptive_Conformal_Calibration_for_Aero_Engine_R.pdf) |
| 03 | main paper | A deep learning framework for remaining useful life prediction of turbofan engines with partial sensor failure | Tang 2026 | PLOS One | [14] | [PDF](03_A_deep_learning_framework_for_remaining_useful_life_prediction_of_turbofan_engines_with.pdf) |
| 04 | main paper | A Multi-Sensor Fusion-Based Remaining Useful Life Prediction Model for UAV Engines | He et al. 2026 | Drones | [11] | [PDF](04_A_Multi_Sensor_Fusion_Based_Remaining_Useful_Life_Prediction_Model_for_UAV_Engines.pdf) |
| 05 | main paper | Predictive maintenance programs for aircraft engines based on remaining useful life prediction | Xue et al. 2025 | Scientific Reports | [53] | [PDF](05_Predictive_maintenance_programs_for_aircraft_engines_based_on_remaining_useful_life_pred.pdf) |
| 06 | also used | Aircraft Engine Run-to-Failure Dataset under Real Flight Conditions for Prognostics and Diagnostics | Arias Chao et al. 2021 | Data | [23] | [PDF](06_Aircraft_Engine_Run_to_Failure_Dataset_under_Real_Flight_Conditions_for_Prognostics_and.pdf) |
| 07 | also used | Turbofan Engine Remaining Useful Life Prediction with Reliable Prediction Intervals via LSTM-Based Quantile Regression and Conformal Calibration | Diao et al. 2026 | Sensors | [52] | [PDF](07_Turbofan_Engine_Remaining_Useful_Life_Prediction_with_Reliable_Prediction_Intervals_via.pdf) |
| 08 | also used | Bearing Remaining Useful Life Prediction and Maintenance Decision Support Using a Large Language Model | Wang et al. 2026 | Applied Sciences | [50] | [PDF](08_Bearing_Remaining_Useful_Life_Prediction_and_Maintenance_Decision_Support_Using_a_Large.pdf) |
| 09 | same topic | Optimal Imperfect Predictive Maintenance Based on Interval Remaining Useful Life Prediction | He et al. 2025 | Eksploatacja i Niezawodność – Maintenance and Reliability | [54] | [PDF](09_Optimal_Imperfect_Predictive_Maintenance_Based_on_Interval_Remaining_Useful_Life_Predict.pdf) |
| 10 | same topic | Health Status Assessment of Unmanned Aerial Vehicle Engine Based on AHP Enhancement and Multimodal Fusion | Jiang et al. 2026 | Computers, Materials & Continua | [51] | [PDF](10_Health_Status_Assessment_of_Unmanned_Aerial_Vehicle_Engine_Based_on_AHP_Enhancement_and.pdf) |
| 11 | same topic | Deep learning-stochastic ensemble for RUL prediction and predictive maintenance with dynamic mission abort policies | Faizanbasha A. and Rizwan 2025 | Reliability Engineering & System Safety | [55] | not on disk |

## 01. Interpretable ensemble remaining useful life prediction enables dynamic maintenance scheduling for aircraft engines

| Field | Value |
|---|---|
| Role | main paper |
| Authors and year | Özcan 2025 |
| Journal | Scientific Reports |
| Link | https://doi.org/10.1038/s41598-025-23473-2 |
| Survey reference | [47] |
| Length | 25 pages |

**What it does:** The same model is wrong by about 5 flights in the usual test and by about 85 in a strict one.

**Why it matters for ANUMAAN:** We test only on engines the model has never seen.

## 02. Multi-Sensor Ensembles With Uncertainty-Adaptive Conformal Calibration for Aero-Engine Remaining Useful Life Prediction

| Field | Value |
|---|---|
| Role | main paper |
| Authors and year | Lang et al. 2026 |
| Journal | IEEE Access |
| Link | https://doi.org/10.1109/access.2026.3751338 |
| Survey reference | [49] |
| Length | 17 pages |

**What it does:** Mamba models with calibrated ranges. A standard 80 % range held only 35 % of the values for one engine.

**Why it matters for ANUMAAN:** A range must hold for one engine and not only on average.

## 03. A deep learning framework for remaining useful life prediction of turbofan engines with partial sensor failure

| Field | Value |
|---|---|
| Role | main paper |
| Authors and year | Tang 2026 |
| Journal | PLOS One |
| Link | https://doi.org/10.1371/journal.pone.0347312 |
| Survey reference | [14] |
| Length | 23 pages |

**What it does:** A generative network rebuilds the data of a failed sensor before the remaining life is predicted.

**Why it matters for ANUMAAN:** Sensors fail in flight, and the forecast must survive that.

## 04. A Multi-Sensor Fusion-Based Remaining Useful Life Prediction Model for UAV Engines

| Field | Value |
|---|---|
| Role | main paper |
| Authors and year | He et al. 2026 |
| Journal | Drones |
| Link | https://doi.org/10.3390/drones10090705 |
| Survey reference | [11] |
| Length | 19 pages |

**What it does:** A real UAV engine run for about 82 hours until it wore out. The closest study to our project.

**Why it matters for ANUMAAN:** Real wear of a UAV engine can be seen in its sensors.

## 05. Predictive maintenance programs for aircraft engines based on remaining useful life prediction

| Field | Value |
|---|---|
| Role | main paper |
| Authors and year | Xue et al. 2025 |
| Journal | Scientific Reports |
| Link | https://doi.org/10.1038/s41598-025-19957-w |
| Survey reference | [53] |
| Length | 15 pages |

**What it does:** A Transformer and an LSTM predict the remaining life, and the cheapest moment for maintenance is calculated.

**Why it matters for ANUMAAN:** Connects a forecast with a decision, the last step of our system.

## 06. Aircraft Engine Run-to-Failure Dataset under Real Flight Conditions for Prognostics and Diagnostics

| Field | Value |
|---|---|
| Role | also used |
| Authors and year | Arias Chao et al. 2021 |
| Journal | Data |
| Link | https://doi.org/10.3390/data6010005 |
| Survey reference | [23] |
| Length | 14 pages |

**What it does:** Public data set of 128 simulated jet engines that run until they fail.

**Why it matters for ANUMAAN:** The usual test ground for life prediction.

## 07. Turbofan Engine Remaining Useful Life Prediction with Reliable Prediction Intervals via LSTM-Based Quantile Regression and Conformal Calibration

| Field | Value |
|---|---|
| Role | also used |
| Authors and year | Diao et al. 2026 |
| Journal | Sensors |
| Link | https://doi.org/10.3390/s26072249 |
| Survey reference | [52] |
| Length | 22 pages |

**What it does:** Predicts remaining life as a range and corrects it. Coverage rose from 59 to 80 %.

**Why it matters for ANUMAAN:** We show remaining life as a calibrated range.

## 08. Bearing Remaining Useful Life Prediction and Maintenance Decision Support Using a Large Language Model

| Field | Value |
|---|---|
| Role | also used |
| Authors and year | Wang et al. 2026 |
| Journal | Applied Sciences |
| Link | https://doi.org/10.3390/app162110864 |
| Survey reference | [50] |
| Length | 31 pages |

**What it does:** Compares a language model with an LSTM for the life of bearings.

**Why it matters for ANUMAAN:** The simple LSTM was better and much faster.

## 09. Optimal Imperfect Predictive Maintenance Based on Interval Remaining Useful Life Prediction

| Field | Value |
|---|---|
| Role | same topic |
| Authors and year | He et al. 2025 |
| Journal | Eksploatacja i Niezawodność – Maintenance and Reliability |
| Link | https://doi.org/10.17531/ein/203458 |
| Survey reference | [54] |
| Length | 20 pages |

**What it does:** Plans the time and the extent of maintenance from a predicted range.

**Why it matters for ANUMAAN:** Shows how a range leads to a decision.

## 10. Health Status Assessment of Unmanned Aerial Vehicle Engine Based on AHP Enhancement and Multimodal Fusion

| Field | Value |
|---|---|
| Role | same topic |
| Authors and year | Jiang et al. 2026 |
| Journal | Computers, Materials & Continua |
| Link | https://doi.org/10.32604/cmc.2026.077392 |
| Survey reference | [51] |
| Length | 17 pages |

**What it does:** Grades the health of an engine in levels. The title says UAV, the data are simulated jet engines.

**Why it matters for ANUMAAN:** A reminder to check the data behind a title.

## 11. Deep learning-stochastic ensemble for RUL prediction and predictive maintenance with dynamic mission abort policies

| Field | Value |
|---|---|
| Role | same topic |
| Authors and year | Faizanbasha A. and Rizwan 2025 |
| Journal | Reliability Engineering & System Safety |
| Link | https://doi.org/10.1016/j.ress.2025.110919 |
| Survey reference | [55] |
| Length | PDF not on disk |

**What it does:** Combines a life forecast with rules for ending a mission. Only the abstract was available.

**Why it matters for ANUMAAN:** Close to our mission decision.
