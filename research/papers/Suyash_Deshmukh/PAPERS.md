# Suyash Deshmukh (RBT24CB022): paper list

**Module:** M4: Remaining useful life, maintenance decisions and mission reliability (and evaluation)  
**Research question:** How long can the engine keep running, how sure are we, and can the next mission be flown safely?  
**What this member explains in ANUMAAN:** Gradient-boosted RUL with split-conformal 95 % intervals (C-MAPSS), Theil-Sen trends and time-to-limit, Monte Carlo mission reliability, glide reachability, benchmarks (C-MAPSS, NASA ACES, 142-fault injection test).

Files 01-05 are the recommended five, in order; 06 onwards are alternatives in order of relevance. Every paper passed: PDF title and first author match Crossref; DOI real and not retracted; journal found on https://www.scopus.com/sources (screenshot linked). Numbers from the papers are checked against the PDF when the study notes are written.

## Summary

| # | Pick | Title | First author | Journal | Year | CiteScore | Type |
|---|---|---|---|---|---|---|---|
| 01 | ★ recommended | Interpretable ensemble remaining useful life prediction enables dynamic maintenance scheduling for aircraft engines | Özcan | Scientific Reports | 2025 | 6.4 | Method |
| 02 | ★ recommended | Turbofan Engine Remaining Useful Life Prediction with Reliable Prediction Intervals via LSTM-Based Quantile Regression and Conformal Calibration | Diao | Sensors | 2026 | 9.4 | Method |
| 03 | ★ recommended | Health Status Assessment of Unmanned Aerial Vehicle Engine Based on AHP Enhancement and Multimodal Fusion | Jiang | Computers, Materials & Continua | 2026 | 6.6 | Method |
| 04 | ★ recommended | Life prediction and health assessment of aero-engine gas path using digital twin and deep learning | Wu | Complex & Intelligent Systems | 2025 | 11.6 | Method + system |
| 05 | ★ recommended | Reliability-oriented framework for UAV-based inspection missions in modern power and energy systems | Al-Haddad | Scientific Reports | 2025 | 6.4 | Method |
| 06 | alternative | Multi-Sensor Ensembles With Uncertainty- Adaptive Conformal Calibration for Aero-Engine Remaining Useful Life Prediction | Lang | IEEE Access | 2026 | 9.3 | Method |
| 07 | alternative | Leveraging Pre-Trained GPT Models for Equipment Remaining Useful Life Prognostics | Cui | Electronics | 2025 | 7.0 | Method (GenAI) |
| 08 | alternative | Bearing Remaining Useful Life Prediction and Maintenance Decision Support Using a Large Language Model | Wang | Applied Sciences | 2026 | 6.1 | Method |
| 09 | alternative | Predictive maintenance programs for aircraft engines based on remaining useful life prediction | Xue | Scientific Reports | 2025 | 6.4 | Method |
| 10 | alternative | Optimal Imperfect Predictive Maintenance Based on Interval Remaining Useful
Life Prediction | He | Eksploatacja i Niezawodność – Maintenance and Reliability | 2025 | 6.0 | Method |
| 11 | alternative | A deep learning framework for remaining useful life prediction of turbofan engines with partial sensor failure | Tang | PLOS One | 2026 | 4.8 | Method |

## 01. Interpretable ensemble remaining useful life prediction enables dynamic maintenance scheduling for aircraft engines

| Field | Value |
|---|---|
| Pick | ★ Recommended |
| Authors | Hikmetcan Özcan |
| Journal | Scientific Reports (vol. 15, no. 1, art. 39795) |
| Year | 2025 |
| Publisher | Springer Science and Business Media LLC |
| DOI | [10.1038/s41598-025-23473-2](https://doi.org/10.1038/s41598-025-23473-2) |
| ISSN | 2045-2322 |
| Publisher page | https://doi.org/10.1038/s41598-025-23473-2 |
| PDF source (where we downloaded it) | https://www.nature.com/articles/s41598-025-23473-2.pdf |
| Scopus journal page | https://www.scopus.com/sourceid/21100200805 |
| Scopus proof | indexed; CiteScore 2025 6.4; screenshots: [by title](../../verification/Journal_Scopus_Title/Suyash_Deshmukh/01_Interpretable_ensemble_remaining_useful_life_prediction_enables_dynamic_maintenance_schedu.png), [by ISSN](../../verification/Journal_Scopus_ISSN/Suyash_Deshmukh/01_Interpretable_ensemble_remaining_useful_life_prediction_enables_dynamic_maintenance_schedu.png) |
| Paper type | Method |
| Length | 25 pages |
| PDF | [01_Interpretable_ensemble_remaining_useful_life_prediction_enables_dynamic_maintenance_schedu.pdf](01_Interpretable_ensemble_remaining_useful_life_prediction_enables_dynamic_maintenance_schedu.pdf) |

**What it does (plain words):** Tree ensembles (LightGBM, CatBoost, GB) for RUL plus cost-aware maintenance scheduling.

**Why it matters for ANUMAAN:** Gradient-boosted RUL to maintenance advice.

**SIH-26054 item it supports:** D. RUL; maintenance recommendations.

**Abstract (from the publisher):** This study introduces a predictive-maintenance framework for aircraft engines that integrates accurate remaining-useful-life (RUL) estimation with a cost-aware scheduling strategy. The predictive layer employs ensemble learning by combining LightGBM, CatBoost, and Gradient Boosting, thereby enhancing both accuracy and stability. The scheduling layer initiates maintenance once the predicted RUL falls below a tunable threshold τ (set to 15 cycles in experiments) and allocates service slots under cost and risk tolerance constraints, ensuring flexibility for conservative operation when necessary. The framework is evaluated on the NASA C-MAPSS dataset (FD001-FD004), covering single- and multi-condition as well as single- and multi-fault scenarios. Experimental results demonstrate strong performance on FD001 and FD003, with competitive results on FD002 and FD004. For instance, the LightGBM+CatBoost ensemble achieves RMSE = 6.62 and RUL Score = [Formula: see text] on FD001, while the three-model ensemble yields RMSE = 9.71 and RUL Score = [Formula: see text] on FD003. To ensure transparency and reliability, SHAP-based interpretability analysis is applied, highlighting critical sensors and operational cycles. The ensemble approach provides more balanced attributions, which enhances auditability and supports engineering validation in safety-critical domains. Overall, this study contributes to aviation predictive maintenance by delivering robust and interpretable RUL predictions and by translating them into tunable maintenance policies; however, these contributions are demonstrated on C-MAPSS and with a fixed illustrative threshold, so the reported gains should be interpreted as benchmark-specific until confirmed on real fleets and under alternative risk-aware policies.

**IEEE reference:** H. Özcan, "Interpretable ensemble remaining useful life prediction enables dynamic maintenance scheduling for aircraft engines," *Scientific Reports*, vol. 15, no. 1, art. no. 39795, 2025, doi: 10.1038/s41598-025-23473-2.

## 02. Turbofan Engine Remaining Useful Life Prediction with Reliable Prediction Intervals via LSTM-Based Quantile Regression and Conformal Calibration

| Field | Value |
|---|---|
| Pick | ★ Recommended |
| Authors | Runsheng Diao, Mingzhe Zhou, Guanglei Meng, Shanze Wang |
| Journal | Sensors (vol. 26, no. 7, art. 2249) |
| Year | 2026 |
| Publisher | MDPI AG |
| DOI | [10.3390/s26072249](https://doi.org/10.3390/s26072249) |
| ISSN | 1424-8220 |
| Publisher page | https://doi.org/10.3390/s26072249 |
| PDF source (where we downloaded it) | https://www.mdpi.com/1424-8220/26/7/2249/pdf?version=1775387604 |
| Scopus journal page | https://www.scopus.com/sourceid/130124 |
| Scopus proof | indexed; CiteScore 2025 9.4; screenshots: [by title](../../verification/Journal_Scopus_Title/Suyash_Deshmukh/02_Turbofan_Engine_Remaining_Useful_Life_Prediction_with_Reliable_Prediction_Intervals_via_LS.png), [by ISSN](../../verification/Journal_Scopus_ISSN/Suyash_Deshmukh/02_Turbofan_Engine_Remaining_Useful_Life_Prediction_with_Reliable_Prediction_Intervals_via_LS.png), [paper on author profile](../../verification/Paper_Scopus/Suyash_Deshmukh/02_Turbofan_Engine_Remaining_Useful_Life_Prediction_with_Reliable_Prediction_Intervals_via_LS.png) |
| Paper type | Method |
| Length | 22 pages |
| PDF | [02_Turbofan_Engine_Remaining_Useful_Life_Prediction_with_Reliable_Prediction_Intervals_via_LS.pdf](02_Turbofan_Engine_Remaining_Useful_Life_Prediction_with_Reliable_Prediction_Intervals_via_LS.pdf) |

**What it does (plain words):** LSTM quantile regression plus conformal calibration: RUL with reliable intervals (C-MAPSS).

**Why it matters for ANUMAAN:** Conformal RUL interval.

**SIH-26054 item it supports:** D. RUL with uncertainty.

**Abstract (from the publisher):** To overcome the inability of point estimates to adequately characterize uncertainty and the unstable coverage of prediction intervals in turbofan engine remaining useful life (RUL) prediction, this study proposes an LSTM-based quantile regression framework (LSTM-QR). The framework generates a point prediction together with upper and lower predictive bounds in a single forward pass, thereby directly constructing a prediction interval with a nominal coverage of 80%. During training, a weighted pinball loss and an overestimation penalty are introduced to improve the robustness of quantile estimation. During inference, Conformalized Quantile Regression (CQR) is further applied for post hoc interval calibration. Experiments on the NASA C-MAPSS dataset show that the proposed method maintains stable point-prediction performance while substantially improving interval reliability after calibration. Under the same operating condition, PICP increases from 0.590 ± 0.035 to 0.800 ± 0.026 for FD001 → FD001 and from 0.722 ± 0.050 to 0.793 ± 0.032 for FD002 → FD002, corresponding to gains of 21.0 and 7.1 percentage points, respectively, with calibrated RMSE values of 16.235 ± 1.297 and 18.323 ± 0.411. Under cross-condition transfer, where the raw intervals exhibit clear under-coverage, CQR further raises PICP from 0.696 ± 0.046 to 0.806 ± 0.032 for FD001 → FD002 and from 0.593 ± 0.071 to 0.803 ± 0.021 for FD002 → FD001, corresponding to gains of 11.0 and 21.0 percentage points, respectively, while preserving RMSE at 21.758 ± 1.208 and 17.562 ± 0.062. These results indicate that the proposed method provides more reliable and interpretable prediction intervals under varying operating conditions, thereby offering effective support for predictive maintenance decision-making.

**IEEE reference:** R. Diao, M. Zhou, G. Meng, and S. Wang, "Turbofan Engine Remaining Useful Life Prediction with Reliable Prediction Intervals via LSTM-Based Quantile Regression and Conformal Calibration," *Sensors*, vol. 26, no. 7, art. no. 2249, 2026, doi: 10.3390/s26072249.

## 03. Health Status Assessment of Unmanned Aerial Vehicle Engine Based on AHP Enhancement and Multimodal Fusion

| Field | Value |
|---|---|
| Pick | ★ Recommended |
| Authors | Kexin Jiang, Yong Fan, Liang Wen, Zhigang Xie, Enzhi Dong, Bo Zhu, Zhonghua Cheng |
| Journal | Computers, Materials & Continua (vol. 87, no. 3, pp. 1-10) |
| Year | 2026 |
| Publisher | Tech Science Press |
| DOI | [10.32604/cmc.2026.077392](https://doi.org/10.32604/cmc.2026.077392) |
| ISSN | 1546-2226 |
| Publisher page | https://doi.org/10.32604/cmc.2026.077392 |
| PDF source (where we downloaded it) | https://cdn.techscience.cn/files/cmc/2026/TSP_CMC-87-3/TSP_CMC_77392/TSP_CMC_77392.pdf |
| Scopus journal page | https://www.scopus.com/sourceid/24364 |
| Scopus proof | indexed; CiteScore 2025 6.6; screenshots: [by title](../../verification/Journal_Scopus_Title/Suyash_Deshmukh/03_Health_Status_Assessment_of_Unmanned_Aerial_Vehicle_Engine_Based_on_AHP_Enhancement_and_Multimodal_Fusion.png), [by ISSN](../../verification/Journal_Scopus_ISSN/Suyash_Deshmukh/03_Health_Status_Assessment_of_Unmanned_Aerial_Vehicle_Engine_Based_on_AHP_Enhancement_and_Multimodal_Fusion.png) |
| Paper type | Method |
| Length | 17 pages |
| PDF | [03_Health_Status_Assessment_of_Unmanned_Aerial_Vehicle_Engine_Based_on_AHP_Enhancement_and_Multimodal_Fusion.pdf](03_Health_Status_Assessment_of_Unmanned_Aerial_Vehicle_Engine_Based_on_AHP_Enhancement_and_Multimodal_Fusion.pdf) |

**What it does (plain words):** Health-status assessment of a UAV engine: AHP-weighted indicators fused across sensor modalities.

**Why it matters for ANUMAAN:** Engine health index and status grading.

**SIH-26054 item it supports:** B. health indices; UAV engine.

**Abstract (from the publisher):** With the growing deployment of unmanned aerial vehicles (UAVs), reliable engine health state assessment (HSA) requires methods that are interpretable, auditable, and transferable under noisy data and varying operating conditions. This paper proposes an AHP-enhanced, data-driven HSA framework that builds a unified health vector from four indicators—remaining useful life (RUL) health, absolute state, relative degradation, and condition health. Indicator weights are derived using AHP with consistency checking, and the resulting continuous health index is mapped through nonlinear stretching and four-level thresholds to produce actionable health grades. Experiments on the NASA CMAPSS benchmark (FD001) evaluate conventional machine-learning models (e.g., XGBoost, SVM, Random Forest, MLP, Logistic) and temporal deep models (CNN-LSTM, Keras DNN). Results show that injecting AHP indicators consistently improves classification performance across models; in particular, AHP-CNN-LSTM achieves 0.92 accuracy and 0.924 Macro-F1, outperforming the CNN-LSTM baseline (0.88/0.872). SHAP-based analysis further supports the contribution of key indicators/features to separating adjacent degradation levels. Additional experiments on FD002–FD004 demonstrate the framework’s applicability under multi-operating-condition settings, providing practical guidance for UAV engine prognostics and health management.

**IEEE reference:** K. Jiang et al., "Health Status Assessment of Unmanned Aerial Vehicle Engine Based on AHP Enhancement and Multimodal Fusion," *Computers, Materials & Continua*, vol. 87, no. 3, pp. 1-10, 2026, doi: 10.32604/cmc.2026.077392.

## 04. Life prediction and health assessment of aero-engine gas path using digital twin and deep learning

| Field | Value |
|---|---|
| Pick | ★ Recommended |
| Authors | Mingyue Wu, Hong Zhou, Rao Yao, Shuhong Ren |
| Journal | Complex & Intelligent Systems (vol. 11, no. 9, art. 399) |
| Year | 2025 |
| Publisher | Springer Science and Business Media LLC |
| DOI | [10.1007/s40747-025-02027-z](https://doi.org/10.1007/s40747-025-02027-z) |
| ISSN | 2199-4536, 2198-6053 |
| Publisher page | https://doi.org/10.1007/s40747-025-02027-z |
| PDF source (where we downloaded it) | https://link.springer.com/content/pdf/10.1007/s40747-025-02027-z.pdf |
| Scopus journal page | https://www.scopus.com/sourceid/21101095931 |
| Scopus proof | indexed; CiteScore 2025 11.6; screenshots: [by title](../../verification/Journal_Scopus_Title/Suyash_Deshmukh/04_Life_prediction_and_health_assessment_of_aero_engine_gas_path_using_digital_twin_and_deep.png), [by ISSN](../../verification/Journal_Scopus_ISSN/Suyash_Deshmukh/04_Life_prediction_and_health_assessment_of_aero_engine_gas_path_using_digital_twin_and_deep.png) |
| Paper type | Method + system |
| Length | 21 pages |
| PDF | [04_Life_prediction_and_health_assessment_of_aero_engine_gas_path_using_digital_twin_and_deep.pdf](04_Life_prediction_and_health_assessment_of_aero_engine_gas_path_using_digital_twin_and_deep.pdf) |

**What it does (plain words):** Digital twin plus improved Transformer for aero-engine gas-path health and RUL.

**Why it matters for ANUMAAN:** RUL inside a twin.

**SIH-26054 item it supports:** D. RUL estimation.

**Abstract (from the publisher):** This study proposes a system for health monitoring and remaining useful life (RUL) prediction of aviation engine gas path that integrates digital twins and deep learning. Addressing the limitations of existing data-driven methods in feature extraction capabilities and dynamic interaction mechanisms, this study designs an improved Transformer model (TMR). By incorporating learnable position encoding, serial multi-head attention mechanisms, and an optimized multi-layer perceptron (MLP) structure, the model significantly enhances its ability to model time-series data and improve prediction accuracy. Based on this, a multi-level virtual-reality interaction mechanism was constructed to achieve real-time linkage between the physical space, health assessment module, and maintenance decision-making scenarios, enhancing the integration capabilities of state perception, information transmission, and collaborative decision-making. At the same time, a three-dimensional visualization interaction framework for digital twin systems was developed to improve the system’s observability and interpretability. Experiments were conducted using the NASA CMAPSS dataset, and the results showed that TMR outperformed mainstream models such as LSTM, CNN, and traditional Transformers in terms of RMSE and Score metrics, particularly in complex multi-condition scenarios. Ablation experiments further validated the critical contributions of each component to the overall performance. Finally, this study constructed a digital twin platform prototype, achieving a complete closed-loop process from data collection to condition monitoring, performance prediction, and decision support, providing a high-precision, real-time solution for aviation engine health management with promising engineering application prospects.

**IEEE reference:** M. Wu, H. Zhou, R. Yao, and S. Ren, "Life prediction and health assessment of aero-engine gas path using digital twin and deep learning," *Complex & Intelligent Systems*, vol. 11, no. 9, art. no. 399, 2025, doi: 10.1007/s40747-025-02027-z.

## 05. Reliability-oriented framework for UAV-based inspection missions in modern power and energy systems

| Field | Value |
|---|---|
| Pick | ★ Recommended |
| Authors | Luttfi A. Al-Haddad, Wissam Khalid, Sarmad Ziyad Tariq, Muhannad M. Mrah, Aymen Flah, Ahmad F. Tazay, Alaa Abdulhady Jaber |
| Journal | Scientific Reports (vol. 16, no. 1, art. 958) |
| Year | 2025 |
| Publisher | Springer Science and Business Media LLC |
| DOI | [10.1038/s41598-025-30410-w](https://doi.org/10.1038/s41598-025-30410-w) |
| ISSN | 2045-2322 |
| Publisher page | https://doi.org/10.1038/s41598-025-30410-w |
| PDF source (where we downloaded it) | https://www.nature.com/articles/s41598-025-30410-w.pdf |
| Scopus journal page | https://www.scopus.com/sourceid/21100200805 |
| Scopus proof | indexed; CiteScore 2025 6.4; screenshots: [by title](../../verification/Journal_Scopus_Title/Suyash_Deshmukh/05_Reliability_oriented_framework_for_UAV_based_inspection_missions_in_modern_power_and_energy_systems.png), [by ISSN](../../verification/Journal_Scopus_ISSN/Suyash_Deshmukh/05_Reliability_oriented_framework_for_UAV_based_inspection_missions_in_modern_power_and_energy_systems.png), [paper on author profile](../../verification/Paper_Scopus/Suyash_Deshmukh/05_Reliability_oriented_framework_for_UAV_based_inspection_missions_in_modern_power_and_energy_systems.png) |
| Paper type | Method |
| Length | 18 pages |
| PDF | [05_Reliability_oriented_framework_for_UAV_based_inspection_missions_in_modern_power_and_energy_systems.pdf](05_Reliability_oriented_framework_for_UAV_based_inspection_missions_in_modern_power_and_energy_systems.pdf) |

**What it does (plain words):** CatBoost predicts before take-off whether a UAV mission is feasible, at risk or infeasible.

**Why it matters for ANUMAAN:** Mission reliability / go-no-go before the sortie.

**SIH-26054 item it supports:** Mission reliability enhancement.

**Abstract (from the publisher):** Ensuring mission reliability is vital for the autonomous deployment of unmanned aerial vehicles (UAVs) in modern power and energy systems, particularly under spatial and operational constraints. This study presents a data-driven classification method that assesses the reliability of UAV-based inspection missions by identifying whether individual mission locations are suitable, at risk, or infeasible based on spatial and operational parameters. Leveraging the Cumulative UAV Routing Problem (CUAVRP) benchmark, four representative mission scenarios were analyzed, each characterized by unique UAV fleet sizes, sensor ranges, and endurance limits. Synthetic stress nodes were introduced to emulate edge-case conditions encountered in infrastructure inspection tasks. Each node was classified based on three categorical targets: Mission Feasibility, Coverage Reliability, and Deployment Suitability. A gradient boosting classification model was trained on spatial and operational features to determine node status. Evaluation across all scenarios yielded consistently high performance, with the cuavrp_d9_k6_r800 scenario achieving 97.05% accuracy, 96.33% precision, 97.72% recall, and 97.02% F1-score. Furthermore, incorporating physical-layer degradation factors such as signal attenuation, multipath fading, and interference is expected to enhance the realism of future reliability assessments and improve classification robustness. The proposed classification framework supports intelligent mission planning, enhances operational resilience, and facilitates automated UAV deployment strategies in critical inspection environments within the power and energy sector.

**IEEE reference:** L. Al-Haddad et al., "Reliability-oriented framework for UAV-based inspection missions in modern power and energy systems," *Scientific Reports*, vol. 16, no. 1, art. no. 958, 2025, doi: 10.1038/s41598-025-30410-w.

## 06. Multi-Sensor Ensembles With Uncertainty- Adaptive Conformal Calibration for Aero-Engine Remaining Useful Life Prediction

| Field | Value |
|---|---|
| Pick | Alternative |
| Authors | Lang Lang, Zhe Wei, Kai Zhang, Zhenglin Qiu |
| Journal | IEEE Access (vol. 14, pp. 176872-176888) |
| Year | 2026 |
| Publisher | Institute of Electrical and Electronics Engineers (IEEE) |
| DOI | [10.1109/access.2026.3751338](https://doi.org/10.1109/access.2026.3751338) |
| ISSN | 2169-3536 |
| Publisher page | https://ieeexplore.ieee.org/document/11782208 |
| PDF source (where we downloaded it) | https://ieeexplore.ieee.org/stamp/stamp.jsp?arnumber=11782208 |
| Scopus journal page | https://www.scopus.com/sourceid/21100374601 |
| Scopus proof | indexed; CiteScore 2025 9.3; screenshots: [by title](../../verification/Journal_Scopus_Title/Suyash_Deshmukh/06_Multi_Sensor_Ensembles_With_Uncertainty_Adaptive_Conformal_Calibration_for_Aero_Engine_RUL_Prediction.png), [by ISSN](../../verification/Journal_Scopus_ISSN/Suyash_Deshmukh/06_Multi_Sensor_Ensembles_With_Uncertainty_Adaptive_Conformal_Calibration_for_Aero_Engine_RUL_Prediction.png), [paper on author profile](../../verification/Paper_Scopus/Suyash_Deshmukh/06_Multi_Sensor_Ensembles_With_Uncertainty_Adaptive_Conformal_Calibration_for_Aero_Engine_RUL_Prediction.png) |
| Paper type | Method |
| Length | 17 pages |
| PDF | [06_Multi_Sensor_Ensembles_With_Uncertainty_Adaptive_Conformal_Calibration_for_Aero_Engine_RUL_Prediction.pdf](06_Multi_Sensor_Ensembles_With_Uncertainty_Adaptive_Conformal_Calibration_for_Aero_Engine_RUL_Prediction.pdf) |

**What it does (plain words):** Multi-sensor ensembles with uncertainty-adaptive conformal calibration for aero-engine RUL.

**Why it matters for ANUMAAN:** Conformal RUL calibration.

**SIH-26054 item it supports:** D. RUL with uncertainty.

**Abstract (from the publisher):** Accurate remaining useful life (RUL) prediction is essential for the prognostics and health management of aero-engines, and risk-aware maintenance requires the point estimate to be accompanied by a reliable uncertainty interval. This article proposes MSPE-Mamba, a multi-scale probabilistic ensemble framework with uncertainty-adaptive conformal calibration for aero-engine RUL prediction from multi-sensor monitoring data. Base predictors are trained on inputs smoothed at multiple granularities and aggregated into an ensemble with quantile and Gaussian probabilistic heads, whose raw intervals over-cover the true RUL and are consequently wider than necessary. The upper and lower bounds are therefore calibrated independently, with scaling factors that vary affinely with the disagreement among ensemble members; the factors are fitted by minimizing aWinkler-type score under a per-side coverage constraint, and a safety floor caps how far the interval may be compressed. On the C-MAPSS (FD001–FD004) benchmark, the proposed framework attains competitive point accuracy and intervals substantially sharper than standard conformal baselines while holding the nominal level in 22 of the 24 subset–level–head combinations. On N-CMAPSS DS02, where the under-covering bound differs between test units, independent calibration recovers the target coverage on the unit where the shared-factor baselines fail, while remaining sharper than them.

**IEEE reference:** L. Lang, Z. Wei, K. Zhang, and Z. Qiu, "Multi-Sensor Ensembles With Uncertainty- Adaptive Conformal Calibration for Aero-Engine Remaining Useful Life Prediction," *IEEE Access*, vol. 14, pp. 176872-176888, 2026, doi: 10.1109/access.2026.3751338.

## 07. Leveraging Pre-Trained GPT Models for Equipment Remaining Useful Life Prognostics

| Field | Value |
|---|---|
| Pick | Alternative |
| Authors | Haoliang Cui, Xiansheng Guo, Liyang Yu |
| Journal | Electronics (vol. 14, no. 7, art. 1265) |
| Year | 2025 |
| Publisher | MDPI AG |
| DOI | [10.3390/electronics14071265](https://doi.org/10.3390/electronics14071265) |
| ISSN | 2079-9292 |
| Publisher page | https://doi.org/10.3390/electronics14071265 |
| PDF source (where we downloaded it) | https://www.mdpi.com/2079-9292/14/7/1265/pdf?version=1742721856 |
| Scopus journal page | https://www.scopus.com/sourceid/21100829272 |
| Scopus proof | indexed; CiteScore 2025 7.0; screenshots: [by title](../../verification/Journal_Scopus_Title/Suyash_Deshmukh/07_Leveraging_Pre_Trained_GPT_Models_for_Equipment_Remaining_Useful_Life_Prognostics.png), [by ISSN](../../verification/Journal_Scopus_ISSN/Suyash_Deshmukh/07_Leveraging_Pre_Trained_GPT_Models_for_Equipment_Remaining_Useful_Life_Prognostics.png) |
| Paper type | Method (GenAI) |
| Length | 15 pages |
| PDF | [07_Leveraging_Pre_Trained_GPT_Models_for_Equipment_Remaining_Useful_Life_Prognostics.pdf](07_Leveraging_Pre_Trained_GPT_Models_for_Equipment_Remaining_Useful_Life_Prognostics.pdf) |

**What it does (plain words):** Pre-trained GPT model adapted to predict remaining useful life.

**Why it matters for ANUMAAN:** RUL model choice (GenAI alternative).

**SIH-26054 item it supports:** D. RUL estimation.

**Abstract (from the publisher):** Remaining Useful Life (RUL) prediction is crucial for optimizing predictive maintenance and resource management in industrial machinery. However, existing methods struggle with rigid spatiotemporal feature fusion, difficulty in capturing long-term dependencies, and poor performance on small datasets. To address these challenges, we propose a GPT-based RUL prediction model that enhances feature integration flexibility while leveraging few-shot learning and cross-modal knowledge transfer for improved accuracy in both data-rich and data-limited scenarios. Experiments on the NASA N-CMAPSS dataset show that our model outperforms state-of-the-art methods across multiple metrics, enabling more precise maintenance, cost optimization, and sustainable operations.

**IEEE reference:** H. Cui, X. Guo, and L. Yu, "Leveraging Pre-Trained GPT Models for Equipment Remaining Useful Life Prognostics," *Electronics*, vol. 14, no. 7, art. no. 1265, 2025, doi: 10.3390/electronics14071265.

## 08. Bearing Remaining Useful Life Prediction and Maintenance Decision Support Using a Large Language Model

| Field | Value |
|---|---|
| Pick | Alternative |
| Authors | Kai Wang, Meng Yan, Daqian Yu, Gaoping Xu, Yize Sun |
| Journal | Applied Sciences (vol. 16, no. 21, art. 10864) |
| Year | 2026 |
| Publisher | MDPI AG |
| DOI | [10.3390/app162110864](https://doi.org/10.3390/app162110864) |
| ISSN | 2076-3417 |
| Publisher page | https://doi.org/10.3390/app162110864 |
| PDF source (where we downloaded it) | https://www.mdpi.com/2076-3417/16/21/10864/pdf |
| Scopus journal page | https://www.scopus.com/sourceid/21100829268 |
| Scopus proof | indexed; CiteScore 2025 6.1; screenshots: [by title](../../verification/Journal_Scopus_Title/Suyash_Deshmukh/08_Bearing_Remaining_Useful_Life_Prediction_and_Maintenance_Decision_Support_Using_a_Large_La.png), [by ISSN](../../verification/Journal_Scopus_ISSN/Suyash_Deshmukh/08_Bearing_Remaining_Useful_Life_Prediction_and_Maintenance_Decision_Support_Using_a_Large_La.png), [paper on author profile](../../verification/Paper_Scopus/Suyash_Deshmukh/08_Bearing_Remaining_Useful_Life_Prediction_and_Maintenance_Decision_Support_Using_a_Large_La.png) |
| Paper type | Method |
| Length | 31 pages |
| PDF | [08_Bearing_Remaining_Useful_Life_Prediction_and_Maintenance_Decision_Support_Using_a_Large_La.pdf](08_Bearing_Remaining_Useful_Life_Prediction_and_Maintenance_Decision_Support_Using_a_Large_La.pdf) |

**What it does (plain words):** LLM-assisted pipeline from degradation evidence to RUL and maintenance rules.

**Why it matters for ANUMAAN:** RUL to maintenance decision explained in words.

**SIH-26054 item it supports:** D. maintenance recommendations.

**Abstract (from the publisher):** Bearing remaining useful life (RUL) estimates require causal inputs and temporal consistency before supporting maintenance. This study develops a large language model (LLM)-assisted pipeline connecting online degradation evidence, prediction applicability, structured state output, and maintenance rules. Historical vibration evidence is used to construct a health indicator and determine the domain in which RUL prediction is applicable. The LLM then generates health stages and RUL predictions, with direct token and regression head methods compared for numerical RUL prediction. A causal median filter and monotonic temporal projection are subsequently applied, and deterministic risk rules are used to generate maintenance recommendations. Direct token and regression head readouts are evaluated separately; only the regression head path supplies nonincreasing temporal processing and the frozen risk mapping. Five bearing disjoint folds cover 15 XJTU-SY bearings and 9216 observations. Seven numerical baselines are evaluated on validation and test data. In the seed-42 test, long short-term memory achieves the lowest sample-pooled mean absolute error (MAE), 0.134, while direct token achieves the lowest bearing-equal MAE, 0.174. The regression head’s validation advantage over direct token is not retained. Across three LLM seeds, temporal processing reduces mean overestimation proportions by 35.762% and 55.666%. The primary rule reaches high on 12 bearings. Complete LLM inference takes a median 10.744 s per observation at batch one on an RTX 3090. The framework makes prediction and rule trade-offs traceable through a common structured interface. Its cross-bearing evidence supports conservative temporal processing and explicit inspection rules, while compact models retain important accuracy and computational advantages.

**IEEE reference:** K. Wang, M. Yan, D. Yu, G. Xu, and Y. Sun, "Bearing Remaining Useful Life Prediction and Maintenance Decision Support Using a Large Language Model," *Applied Sciences*, vol. 16, no. 21, art. no. 10864, 2026, doi: 10.3390/app162110864.

## 09. Predictive maintenance programs for aircraft engines based on remaining useful life prediction

| Field | Value |
|---|---|
| Pick | Alternative |
| Authors | Fei Xue, Guodong Jin, Lining Tan, Chengxi Zhang, Ye Yu |
| Journal | Scientific Reports (vol. 15, no. 1, art. 41756) |
| Year | 2025 |
| Publisher | Springer Science and Business Media LLC |
| DOI | [10.1038/s41598-025-19957-w](https://doi.org/10.1038/s41598-025-19957-w) |
| ISSN | 2045-2322 |
| Publisher page | https://doi.org/10.1038/s41598-025-19957-w |
| PDF source (where we downloaded it) | https://www.nature.com/articles/s41598-025-19957-w.pdf |
| Scopus journal page | https://www.scopus.com/sourceid/21100200805 |
| Scopus proof | indexed; CiteScore 2025 6.4; screenshots: [by title](../../verification/Journal_Scopus_Title/Suyash_Deshmukh/09_Predictive_maintenance_programs_for_aircraft_engines_based_on_remaining_useful_life_prediction.png), [by ISSN](../../verification/Journal_Scopus_ISSN/Suyash_Deshmukh/09_Predictive_maintenance_programs_for_aircraft_engines_based_on_remaining_useful_life_prediction.png) |
| Paper type | Method |
| Length | 15 pages |
| PDF | [09_Predictive_maintenance_programs_for_aircraft_engines_based_on_remaining_useful_life_prediction.pdf](09_Predictive_maintenance_programs_for_aircraft_engines_based_on_remaining_useful_life_prediction.pdf) |

**What it does (plain words):** Aero-engine predictive maintenance planning built on RUL prediction.

**Why it matters for ANUMAAN:** RUL to maintenance plan.

**SIH-26054 item it supports:** Maintenance recommendations.

**Abstract (from the publisher):** The remaining useful life (RUL) and utilization strategy of an aero-engine are related to the flight safety of an aircraft, which directly affects the flight itself and the safety of the occupants. Aiming at the complexity of aero-engine condition monitoring data, an aero-engine predictive maintenance planning framework based on RUL prediction is proposed, which aims to analyze the engine RUL and design predictive maintenance strategies. First, a deep learning integrated model (Trans-LSTM), including Transformer and Long Short Memory Network Model (LSTM), is proposed. Second, Bayesian optimization is used to optimize the hyperparameters of the integrated model to further improve the accuracy of the predictive model. Based on the prediction data, an engine alarm threshold was designed. When the threshold is triggered during engine operation, a predictive maintenance task is applied. The optimal alarm threshold under the Trans-LSTM model is calculated by comparing the total flight cost and other indicators under different flight hours. Experimental results demonstrate that the data-driven predictive maintenance strategy can monitor engine status in real time, promptly identify potential failure risks, and prevent engines from operating in an unknown state. This effectively reduces the risk of sudden engine failures and significantly enhances flight safety compared to the periodic maintenance strategy. In addition, through the accurate prediction of the engine state and reasonable arrangement of maintenance tasks, it can effectively reduce the cost of using the engine and avoid the waste of manpower, material and financial resources caused by excessive maintenance. Moreover, it enhances engine task availability, prolongs the engine's optimal operating period, better meets the actual needs of air transportation, and brings higher economic benefits and operational efficiency for airlines, thus showing great value and potential in practical application.

**IEEE reference:** F. Xue, G. Jin, L. Tan, C. Zhang, and Y. Yu, "Predictive maintenance programs for aircraft engines based on remaining useful life prediction," *Scientific Reports*, vol. 15, no. 1, art. no. 41756, 2025, doi: 10.1038/s41598-025-19957-w.

## 10. Optimal Imperfect Predictive Maintenance Based on Interval Remaining Useful
Life Prediction

| Field | Value |
|---|---|
| Pick | Alternative |
| Authors | Xiaoliang He, Chun Su, Yuru Zhang, Jiuqiang Tang |
| Journal | Eksploatacja i Niezawodność – Maintenance and Reliability (vol. 27, no. 4) |
| Year | 2025 |
| Publisher | Polskie Naukowo-Techniczne Towarzystwo Eksploatacyjne |
| DOI | [10.17531/ein/203458](https://doi.org/10.17531/ein/203458) |
| ISSN | 1507-2711, 2956-3860 |
| Publisher page | https://doi.org/10.17531/ein/203458 |
| PDF source (where we downloaded it) | https://ein.org.pl/pdf-203458-124067 |
| Scopus journal page | https://www.scopus.com/sourceid/19700182638 |
| Scopus proof | indexed; CiteScore 2025 6.0; screenshots: [by title](../../verification/Journal_Scopus_Title/Suyash_Deshmukh/10_Optimal_Imperfect_Predictive_Maintenance_Based_on_Interval_Remaining_Useful_Life_Predictio.png), [by ISSN](../../verification/Journal_Scopus_ISSN/Suyash_Deshmukh/10_Optimal_Imperfect_Predictive_Maintenance_Based_on_Interval_Remaining_Useful_Life_Predictio.png) |
| Paper type | Method |
| Length | 20 pages |
| PDF | [10_Optimal_Imperfect_Predictive_Maintenance_Based_on_Interval_Remaining_Useful_Life_Predictio.pdf](10_Optimal_Imperfect_Predictive_Maintenance_Based_on_Interval_Remaining_Useful_Life_Predictio.pdf) |

**What it does (plain words):** Interval RUL prediction driving imperfect predictive maintenance decisions.

**Why it matters for ANUMAAN:** Trust the low end of the RUL range.

**SIH-26054 item it supports:** Mission reliability; maintenance planning.

**Abstract (from the publisher):** Predictive maintenance is essential in prognostics and health management, where prediction of remaining useful life (RUL) plays a key role. However, various challenges exist in deep learning-based RUL prediction models, including hyperparameter tuning, uncertainty, and applying RUL for maintenance. To address such issues, this paper proposes a novel PdM framework by combining interval RUL prediction with maintenance policy optimization. A bidirectional temporal convolutional network with multi-head attention method is adopted for RUL prediction, and a physical model can integrate the predicted RUL intervals for maintenance decision-making. Moreover, the differential creative search algorithm is introduced to optimize hyperparameters and decision maintenance variables. A case study is conducted with the C-MPASS aero engine dataset. The results show that the proposed model can reduce RMSE by over 3.20% and 3.68% on the FD002 and FD004 datasets, respectively. Sensitivity analysis also confirms its robust performance despite the variations in maintenance costs or times.

**IEEE reference:** X. He, C. Su, Y. Zhang, and J. Tang, "Optimal Imperfect Predictive Maintenance Based on Interval Remaining Useful
Life Prediction," *Eksploatacja i Niezawodność – Maintenance and Reliability*, vol. 27, no. 4, 2025, doi: 10.17531/ein/203458.

## 11. A deep learning framework for remaining useful life prediction of turbofan engines with partial sensor failure

| Field | Value |
|---|---|
| Pick | Alternative |
| Authors | Dongdong Tang |
| Journal | PLOS One (vol. 21, no. 4, art. e0347312) |
| Year | 2026 |
| Publisher | Public Library of Science (PLoS) |
| DOI | [10.1371/journal.pone.0347312](https://doi.org/10.1371/journal.pone.0347312) |
| ISSN | 1932-6203 |
| Publisher page | https://doi.org/10.1371/journal.pone.0347312 |
| PDF source (where we downloaded it) | https://journals.plos.org/plosone/article/file?id=10.1371/journal.pone.0347312&type=printable |
| Scopus journal page | https://www.scopus.com/sourceid/10600153309 |
| Scopus proof | indexed; CiteScore 2025 4.8; screenshots: [by title](../../verification/Journal_Scopus_Title/Suyash_Deshmukh/11_A_deep_learning_framework_for_remaining_useful_life_prediction_of_turbofan_engines_with_pa.png), [by ISSN](../../verification/Journal_Scopus_ISSN/Suyash_Deshmukh/11_A_deep_learning_framework_for_remaining_useful_life_prediction_of_turbofan_engines_with_pa.png) |
| Paper type | Method |
| Length | 23 pages |
| PDF | [11_A_deep_learning_framework_for_remaining_useful_life_prediction_of_turbofan_engines_with_pa.pdf](11_A_deep_learning_framework_for_remaining_useful_life_prediction_of_turbofan_engines_with_pa.pdf) |

**What it does (plain words):** RUL when some engine sensors fail.

**Why it matters for ANUMAAN:** RUL robust to sensor faults.

**SIH-26054 item it supports:** D. RUL; sensor failure.

**Abstract (from the publisher):** During long-term operation, turbofan engine sensors often suffer from partial damage or signal loss caused by complex flight environments, harsh mechanical vibrations, and thermal stresses. Such degradation in sensor reliability leads to incomplete or inaccurate monitoring data, which significantly reduces the precision of remaining useful life (RUL) prediction and poses potential risks to the safety and maintenance scheduling of aero-engines. To address this challenge, this paper proposes a novel generative regression model based on Long Short Term Memory Generative Adversarial Network to achieve robust life prediction under sensor damage conditions. The proposed model first employs a missing-parameter generator to fill in the lost sensor data, which helps restore the integrity of feature inputs. Then, we use an RUL predictor to extract the temporal degradation information from the reconstructed features for more accurate RUL estimation. Experiments conducted on the NASA C-MAPSS dataset, a widely used benchmark for turbofan engine degradation analysis, demonstrate that the proposed model maintains high prediction accuracy even under partial sensor failure scenarios and outperforms multiple baseline methods. The results verify the robustness, generalization, and reliability of the model under complex operating conditions. This study provides a task-oriented and unified modeling approach to improving turbofan engine health management, offering valuable guidance for enhancing system safety, reliability, and predictive maintenance efficiency.

**IEEE reference:** D. Tang, "A deep learning framework for remaining useful life prediction of turbofan engines with partial sensor failure," *PLOS One*, vol. 21, no. 4, art. no. e0347312, 2026, doi: 10.1371/journal.pone.0347312.
