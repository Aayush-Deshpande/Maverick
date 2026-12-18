# Krushna Bade (RBT24CB002): paper list

**Module:** M3: Fault diagnosis, explainable AI and the maintenance copilot  
**Research question:** Once something looks wrong, how does AI name the faulty part, explain why, and tell the technician what to do?  
**What this member explains in ANUMAAN:** Bayesian fault isolation on fault signatures measured in the simulator, sensor-vs-engine fault separation, GO/ADVISORY/CAUTION/NO-GO grading, maintenance directives, 3D part highlight, copilot that answers from live state and real manuals (RAG) and never makes the decision.

Files 01-05 are the recommended five, in order; 06 onwards are alternatives in order of relevance. Every paper passed: PDF title and first author match Crossref; DOI real and not retracted; journal found on https://www.scopus.com/sources (screenshot linked). Numbers from the papers are checked against the PDF when the study notes are written.

## Summary

| # | Pick | Title | First author | Journal | Year | CiteScore | Type |
|---|---|---|---|---|---|---|---|
| 01 | ★ recommended | Research on a Small-Sample Fault Diagnosis Method for UAV Engines Based on an MSSST and ACS-BPNN Optimized Deep Convolutional Network | Li | Processes | 2024 | 5.7 | Method |
| 02 | ★ recommended | Improved bayesian network with graph attention and prior algorithm for aircraft engine fault root cause analysis | Yuan | Scientific Reports | 2026 | 6.4 | Method |
| 03 | ★ recommended | Physics-Informed Telemetry Simulation and Shap-Based Explainable Machine Learning for Multi-Sensor UAV Fault Diagnosis | Karkadakattil | Transactions on Aerospace Research | 2026 | 1.5 | Method |
| 04 | ★ recommended | A Digital-Twin-Based and RAG-Based LLM Agent Framework for Intelligent Bearing Diagnosis and Maintenance | Zhu | Applied Sciences | 2026 | 6.1 | Method + system |
| 05 | ★ recommended | Predictive Maintenance MCP: An Open-Source Framework for Bridging Large Language Models and Industrial Condition Monitoring via the Model Context Protocol | Di Maggio | Applied Sciences | 2026 | 6.1 | System (PoC) |
| 06 | alternative | A Generalized Convolutional Neural Network Model Trained on Simulated Data for Fault Diagnosis in a Wide Range of Bearing Designs | Kiakojouri | Sensors | 2025 | 9.4 | Method |
| 07 | alternative | A Weighted-Transfer Domain-Adaptation Network Applied to Unmanned Aerial Vehicle Fault Diagnosis | Yang | Sensors | 2025 | 9.4 | Method |
| 08 | alternative | A Review of Fault Diagnosis Methods: From Traditional Machine Learning to Large Language Model Fusion Paradigm | Nie | Sensors | 2026 | 9.4 | Review |
| 09 | alternative | Toward Autonomous LLM-Based AI Agents for Predictive Maintenance: State of the Art, Challenges, and Future Perspectives | Di Maggio | Applied Sciences | 2025 | 6.1 | Review |
| 10 | alternative | Artificial Intelligence Agent-Enabled Predictive Maintenance: Conceptual Proposal and Basic Framework | Jiang | Computers | 2025 | 9.1 | Concept |

## 01. Research on a Small-Sample Fault Diagnosis Method for UAV Engines Based on an MSSST and ACS-BPNN Optimized Deep Convolutional Network

| Field | Value |
|---|---|
| Pick | ★ Recommended |
| Authors | Siyu Li, Zichang Liu, Yunbin Yan, Kai Han, Yueming Han, Xinyu Miao, Zhonghua Cheng, Shifei Ma |
| Journal | Processes (vol. 12, no. 2, art. 367) |
| Year | 2024 |
| Publisher | MDPI AG |
| DOI | [10.3390/pr12020367](https://doi.org/10.3390/pr12020367) |
| ISSN | 2227-9717 |
| Publisher page | https://doi.org/10.3390/pr12020367 |
| PDF source (where we downloaded it) | https://www.mdpi.com/2227-9717/12/2/367/pdf?version=1707557956 |
| Scopus journal page | https://www.scopus.com/sourceid/21100838131 |
| Scopus proof | indexed; CiteScore 2025 5.7; screenshots: [by title](../../verification/Journal_Scopus_Title/Krushna_Bade/01_Research_on_a_Small_Sample_Fault_Diagnosis_Method_for_UAV_Engines_Based_on_an_MSSST_and_AC.png), [by ISSN](../../verification/Journal_Scopus_ISSN/Krushna_Bade/01_Research_on_a_Small_Sample_Fault_Diagnosis_Method_for_UAV_Engines_Based_on_an_MSSST_and_AC.png), [paper on author profile](../../verification/Paper_Scopus/Krushna_Bade/01_Research_on_a_Small_Sample_Fault_Diagnosis_Method_for_UAV_Engines_Based_on_an_MSSST_and_AC.png) |
| Paper type | Method |
| Length | 22 pages |
| PDF | [01_Research_on_a_Small_Sample_Fault_Diagnosis_Method_for_UAV_Engines_Based_on_an_MSSST_and_AC.pdf](01_Research_on_a_Small_Sample_Fault_Diagnosis_Method_for_UAV_Engines_Based_on_an_MSSST_and_AC.pdf) |

**What it does (plain words):** Small-sample transfer-learning fault diagnosis for UAV engines (injector and spark-plug faults).

**Why it matters for ANUMAAN:** Diagnosis without much fault data.

**SIH-26054 item it supports:** C. misfire and injector faults.

**Abstract (from the publisher):** Regarding the difficulty of extracting fault information in the faulty status of UAV (unmanned aerial vehicle) engines and the high time cost and large data requirement of the existing deep learning fault diagnosis algorithms with many training parameters, in this paper, a small-sample transfer learning fault diagnosis algorithm is proposed. First, vibration signals under the engine fault status are converted into a two-dimensional time-frequency map by multiple simultaneous squeezing S-transform (MSSST), which reduces the randomness of manually extracted features. Second, to address the problems of slow network model training and large data sample requirement, a transfer diagnosis strategy using the fine-tuned time-frequency map samples as the pre-training model of the ResNet-18 convolutional neural network is proposed. In addition, in order to improve the training effect of the network model, an agent model is introduced to optimize the hyperparameter network autonomously. Finally, experiments show that the algorithm proposed in this paper can obtain high classification accuracy in fault diagnosis of UAV engines compared to other commonly used methods, with a classification accuracy of faults as high as 97.1751%; in addition, we show that it maintains a very stable small-sample migratory learning capability under this condition.

**IEEE reference:** S. Li et al., "Research on a Small-Sample Fault Diagnosis Method for UAV Engines Based on an MSSST and ACS-BPNN Optimized Deep Convolutional Network," *Processes*, vol. 12, no. 2, art. no. 367, 2024, doi: 10.3390/pr12020367.

## 02. Improved bayesian network with graph attention and prior algorithm for aircraft engine fault root cause analysis

| Field | Value |
|---|---|
| Pick | ★ Recommended |
| Authors | Luwen Yuan, Ge Han, Peng Dong |
| Journal | Scientific Reports (vol. 16, no. 1, art. 5924) |
| Year | 2026 |
| Publisher | Springer Science and Business Media LLC |
| DOI | [10.1038/s41598-026-36883-7](https://doi.org/10.1038/s41598-026-36883-7) |
| ISSN | 2045-2322 |
| Publisher page | https://doi.org/10.1038/s41598-026-36883-7 |
| PDF source (where we downloaded it) | https://www.nature.com/articles/s41598-026-36883-7.pdf |
| Scopus journal page | https://www.scopus.com/sourceid/21100200805 |
| Scopus proof | indexed; CiteScore 2025 6.4; screenshots: [by title](../../verification/Journal_Scopus_Title/Krushna_Bade/02_Improved_bayesian_network_with_graph_attention_and_prior_algorithm_for_aircraft_engine_fau.png), [by ISSN](../../verification/Journal_Scopus_ISSN/Krushna_Bade/02_Improved_bayesian_network_with_graph_attention_and_prior_algorithm_for_aircraft_engine_fau.png), [paper on author profile](../../verification/Paper_Scopus/Krushna_Bade/02_Improved_bayesian_network_with_graph_attention_and_prior_algorithm_for_aircraft_engine_fau.png) |
| Paper type | Method |
| Length | 21 pages |
| PDF | [02_Improved_bayesian_network_with_graph_attention_and_prior_algorithm_for_aircraft_engine_fau.pdf](02_Improved_bayesian_network_with_graph_attention_and_prior_algorithm_for_aircraft_engine_fau.pdf) |

**What it does (plain words):** Bayesian network plus graph attention for aircraft-engine fault root cause.

**Why it matters for ANUMAAN:** Bayesian fault isolation.

**SIH-26054 item it supports:** C. predictive diagnostics; XAI.

**Abstract (from the publisher):** This study proposed a novel Bayesian Network model integrating Graph Attention mechanism and Adaptive Prior algorithm, termed GAT-BN, to address the challenges of data sparsity and imbalanced fault distribution in root cause analysis (RCA) of aircraft engines. The model incorporated domain-specific hierarchical constraints during the structure learning phase, ensuring that the derived network topology aligns with the physical fault propagation logic. For parameter learning, association rules mined from global data serve as robust prior knowledge. A hierarchical attention mechanism was designed to adaptively calibrate the prior strength. This mechanism effectively compensated for the scarcity of deep fault data. Moreover, the embedded GAT module autonomously learns node criticality scores, generating a neural-based prior distribution that enables the model to focus on low-frequency yet high-consequence root causes while mitigating the interference of high-frequency but low-criticality faults. Extensive evaluations on a dataset of 634 engine fault records, using Top-K hit rate and mean absolute error as metrics, demonstrate that GAT-BN performs better than traditional Bayesian Networks and other benchmark models under the experimental settings. It exhibits exceptional robustness under data-sparse scenarios. The proposed framework presents a new paradigm of structure-knowledge-data collaborative driving for intelligent fault diagnosis in complex industrial systems.

**IEEE reference:** L. Yuan, G. Han, and P. Dong, "Improved bayesian network with graph attention and prior algorithm for aircraft engine fault root cause analysis," *Scientific Reports*, vol. 16, no. 1, art. no. 5924, 2026, doi: 10.1038/s41598-026-36883-7.

## 03. Physics-Informed Telemetry Simulation and Shap-Based Explainable Machine Learning for Multi-Sensor UAV Fault Diagnosis

| Field | Value |
|---|---|
| Pick | ★ Recommended |
| Authors | Aswin Karkadakattil |
| Journal | Transactions on Aerospace Research (vol. 2026, no. 2, pp. 1-37) |
| Year | 2026 |
| Publisher | Walter de Gruyter GmbH |
| DOI | [10.2478/tar-2026-0007](https://doi.org/10.2478/tar-2026-0007) |
| ISSN | 2545-2835 |
| Publisher page | https://reference-global.com/article/10.2478/tar-2026-0007 |
| PDF source (where we downloaded it) | https://reference-global.com/download/article/10.2478/tar-2026-0007.pdf |
| Scopus journal page | https://www.scopus.com/sourceid/21101374362 |
| Scopus proof | indexed; CiteScore 2025 1.5; screenshots: [by title](../../verification/Journal_Scopus_Title/Krushna_Bade/03_Physics_Informed_Telemetry_Simulation_and_Shap_Based_Explainable_Machine_Learning_for_Mult.png), [by ISSN](../../verification/Journal_Scopus_ISSN/Krushna_Bade/03_Physics_Informed_Telemetry_Simulation_and_Shap_Based_Explainable_Machine_Learning_for_Mult.png) |
| Paper type | Method |
| Length | 37 pages |
| PDF | [03_Physics_Informed_Telemetry_Simulation_and_Shap_Based_Explainable_Machine_Learning_for_Mult.pdf](03_Physics_Informed_Telemetry_Simulation_and_Shap_Based_Explainable_Machine_Learning_for_Mult.pdf) |

**What it does (plain words):** Simulated UAV telemetry plus SHAP-explained ML fault diagnosis inside a digital twin.

**Why it matters for ANUMAAN:** Simulator-trained diagnosis with explanation.

**SIH-26054 item it supports:** Explainable AI for diagnosis.

**Abstract (from the publisher):** Unmanned Aerial Vehicles (UAVs) rely on tightly coupled onboard sensors for stable and safe flight; however, early-stage fault detection remains challenging due to noisy telemetry, nonlinear dynamics, and limited labelled fault data. This study presents a simulation-driven, explainable machine-learning framework for multi-sensor UAV fault diagnosis within digital-twin environments. A physics-informed telemetry generator produces synchronized accelerometer, gyroscope, motor RPM, battery voltage, and GPS signals with systematic injection of representative fault modes, including motor degradation, battery sag, IMU drift, and GPS anomalies. The multivariate time series is segmented using overlapping windows and transformed into a 60-dimensional statistical feature space designed for interpretability and computational efficiency. A Random Forest classifier achieves 99.33% test accuracy and an AUC of 0.997 under controlled simulation conditions. SHAP-based explainability quantifies feature-level contributions, highlighting the dominant influence of gyroscope drift and battery-voltage descriptors consistent with known degradation mechanisms. The framework provides a lightweight, reproducible, and interpretable diagnostic pipeline for simulation-based verification and early-stage UAV health-monitoring development.

**IEEE reference:** A. Karkadakattil, "Physics-Informed Telemetry Simulation and Shap-Based Explainable Machine Learning for Multi-Sensor UAV Fault Diagnosis," *Transactions on Aerospace Research*, vol. 2026, no. 2, pp. 1-37, 2026, doi: 10.2478/tar-2026-0007.

## 04. A Digital-Twin-Based and RAG-Based LLM Agent Framework for Intelligent Bearing Diagnosis and Maintenance

| Field | Value |
|---|---|
| Pick | ★ Recommended |
| Authors | Bingran Zhu, Hai Huang, Zhengkui Chen |
| Journal | Applied Sciences (vol. 16, no. 18, art. 9247) |
| Year | 2026 |
| Publisher | MDPI AG |
| DOI | [10.3390/app16189247](https://doi.org/10.3390/app16189247) |
| ISSN | 2076-3417 |
| Publisher page | https://www.mdpi.com/2076-3417/16/18/9247 |
| PDF source (where we downloaded it) | https://www.mdpi.com/2076-3417/16/18/9247/pdf |
| Scopus journal page | https://www.scopus.com/sourceid/21100829268 |
| Scopus proof | indexed; CiteScore 2025 6.1; screenshots: [by title](../../verification/Journal_Scopus_Title/Krushna_Bade/04_A_Digital_Twin_Based_and_RAG_Based_LLM_Agent_Framework_for_Intelligent_Bearing_Diagnosis_a.png), [by ISSN](../../verification/Journal_Scopus_ISSN/Krushna_Bade/04_A_Digital_Twin_Based_and_RAG_Based_LLM_Agent_Framework_for_Intelligent_Bearing_Diagnosis_a.png), [paper on author profile](../../verification/Paper_Scopus/Krushna_Bade/04_A_Digital_Twin_Based_and_RAG_Based_LLM_Agent_Framework_for_Intelligent_Bearing_Diagnosis_a.png) |
| Paper type | Method + system |
| Length | 20 pages |
| PDF | [04_A_Digital_Twin_Based_and_RAG_Based_LLM_Agent_Framework_for_Intelligent_Bearing_Diagnosis_a.pdf](04_A_Digital_Twin_Based_and_RAG_Based_LLM_Agent_Framework_for_Intelligent_Bearing_Diagnosis_a.pdf) |

**What it does (plain words):** Digital twin plus RAG LLM agent answering diagnosis and maintenance questions from asset state and documents.

**Why it matters for ANUMAAN:** Copilot over live state and real manuals.

**SIH-26054 item it supports:** Autonomous maintenance advisory.

**Abstract (from the publisher):** Intelligent bearing diagnosis and maintenance require question-answering systems that combine asset-specific condition evidence with engineering knowledge. However, existing bearing diagnosis studies mainly predict fault labels or health states, while document-based RAG systems generally lack access to the condition of a specific asset. Digital twin-based systems provide structured condition data but offer limited support for manual-grounded diagnostic interpretation. Consequently, there is still no unified route-aware framework and benchmark for determining the evidence that is required by different diagnostic questions and evaluating route selection, DT querying, document retrieval, and answer grounding separately. To address this gap, this paper proposes a route-aware digital twin (DT) and retrieval-augmented generation (RAG) large language model (LLM) agent framework for bearing diagnosis question answering (QA). The framework routes questions to four paths: unrelated, DT-only, RAG-only, and DT+RAG. A route-specific 140-question benchmark is constructed from run-to-failure bearing data and a technical maintenance manual corpus to evaluate the router and the four processing paths. The hybrid router achieves an accuracy of 0.979, while the DT-only module obtains 0.967 query accuracy and 0.900 joint accuracy. Hybrid + reranker performs best for RAG-only Hit@5, mean reciprocal rank (MRR), and context precision, whereas hybrid performs best for DT+RAG Hit@1, MRR, faithfulness, and context precision. These results demonstrate that route-aware evidence selection provides a transparent and evaluable approach to LLM-based bearing diagnosis QA.

**IEEE reference:** B. Zhu, H. Huang, and Z. Chen, "A Digital-Twin-Based and RAG-Based LLM Agent Framework for Intelligent Bearing Diagnosis and Maintenance," *Applied Sciences*, vol. 16, no. 18, art. no. 9247, 2026, doi: 10.3390/app16189247.

## 05. Predictive Maintenance MCP: An Open-Source Framework for Bridging Large Language Models and Industrial Condition Monitoring via the Model Context Protocol

| Field | Value |
|---|---|
| Pick | ★ Recommended |
| Authors | Luigi Gianpio Di Maggio |
| Journal | Applied Sciences (vol. 16, no. 6, art. 2812) |
| Year | 2026 |
| Publisher | MDPI AG |
| DOI | [10.3390/app16062812](https://doi.org/10.3390/app16062812) |
| ISSN | 2076-3417 |
| Publisher page | https://doi.org/10.3390/app16062812 |
| PDF source (where we downloaded it) | https://www.mdpi.com/2076-3417/16/6/2812/pdf |
| Scopus journal page | https://www.scopus.com/sourceid/21100829268 |
| Scopus proof | indexed; CiteScore 2025 6.1; screenshots: [by title](../../verification/Journal_Scopus_Title/Krushna_Bade/05_Predictive_Maintenance_MCP_An_Open_Source_Framework_for_Bridging_Large_Language_Models_and.png), [by ISSN](../../verification/Journal_Scopus_ISSN/Krushna_Bade/05_Predictive_Maintenance_MCP_An_Open_Source_Framework_for_Bridging_Large_Language_Models_and.png), [paper on author profile](../../verification/Paper_Scopus/Krushna_Bade/05_Predictive_Maintenance_MCP_An_Open_Source_Framework_for_Bridging_Large_Language_Models_and.png) |
| Paper type | System (PoC) |
| Length | 18 pages |
| PDF | [05_Predictive_Maintenance_MCP_An_Open_Source_Framework_for_Bridging_Large_Language_Models_and.pdf](05_Predictive_Maintenance_MCP_An_Open_Source_Framework_for_Bridging_Large_Language_Models_and.pdf) |

**What it does (plain words):** LLM constrained to deterministic diagnostic tools via the Model Context Protocol.

**Why it matters for ANUMAAN:** Copilot that never makes the decision itself.

**SIH-26054 item it supports:** Maintenance advisory; XAI.

**Abstract (from the publisher):** This paper presents a Proof of Concept (PoC) for PredictiveMaintenance MCP, an open-source server based on the Model Context Protocol (MCP) that supports machine condition monitoring and predictive maintenance via natural language interaction with Large Language Models (LLMs). The server constrains the LLM within an explicit perimeter of deterministic resources and tools for vibration-based diagnostics, including FFT spectral analysis with peak identification, envelope analysis for rolling element bearing defects, time-domain indicators, vibration severity assessment consistent with ISO standards and semi-supervised anomaly detection on extracted features. Each tool invocation produces structured outputs and artifacts that record inputs, parameters, and results. The LLM acts as an orchestrator that selects resources, configures parameters, invokes tools, and synthesizes conclusions anchored to computed evidence, thereby improving traceability and repeatability compared to unconstrained text-only interaction. End-to-end workflows are demonstrated in a reproducible package with code, examples, and demo data to support community-driven validation and extension toward industrial requirements. The software is archived on Zenodo and the GitHub repository serves as the collaboration hub.

**IEEE reference:** L. Di Maggio, "Predictive Maintenance MCP: An Open-Source Framework for Bridging Large Language Models and Industrial Condition Monitoring via the Model Context Protocol," *Applied Sciences*, vol. 16, no. 6, art. no. 2812, 2026, doi: 10.3390/app16062812.

## 06. A Generalized Convolutional Neural Network Model Trained on Simulated Data for Fault Diagnosis in a Wide Range of Bearing Designs

| Field | Value |
|---|---|
| Pick | Alternative |
| Authors | Amirmasoud Kiakojouri, Ling Wang |
| Journal | Sensors (vol. 25, no. 8, art. 2378) |
| Year | 2025 |
| Publisher | MDPI AG |
| DOI | [10.3390/s25082378](https://doi.org/10.3390/s25082378) |
| ISSN | 1424-8220 |
| Publisher page | https://doi.org/10.3390/s25082378 |
| PDF source (where we downloaded it) | https://www.mdpi.com/1424-8220/25/8/2378/pdf?version=1744188351 |
| Scopus journal page | https://www.scopus.com/sourceid/130124 |
| Scopus proof | indexed; CiteScore 2025 9.4; screenshots: [by title](../../verification/Journal_Scopus_Title/Krushna_Bade/06_A_Generalized_Convolutional_Neural_Network_Model_Trained_on_Simulated_Data_for_Fault_Diagnosis.png), [by ISSN](../../verification/Journal_Scopus_ISSN/Krushna_Bade/06_A_Generalized_Convolutional_Neural_Network_Model_Trained_on_Simulated_Data_for_Fault_Diagnosis.png), [paper on author profile](../../verification/Paper_Scopus/Krushna_Bade/06_A_Generalized_Convolutional_Neural_Network_Model_Trained_on_Simulated_Data_for_Fault_Diagnosis.png) |
| Paper type | Method |
| Length | 16 pages |
| PDF | [06_A_Generalized_Convolutional_Neural_Network_Model_Trained_on_Simulated_Data_for_Fault_Diagnosis.pdf](06_A_Generalized_Convolutional_Neural_Network_Model_Trained_on_Simulated_Data_for_Fault_Diagnosis.pdf) |

**What it does (plain words):** CNN trained only on simulated fault data, then used on real machines.

**Why it matters for ANUMAAN:** Fault signatures learned from our simulator.

**SIH-26054 item it supports:** C. diagnostics with simulated data.

**Abstract (from the publisher):** Rolling element bearings (REBs) are critical components in rotating machinery and a leading cause of machine failures. Traditional fault detection methods rely on signal processing, but advances in machine learning (ML) and deep learning (DL) have dramatically improved diagnostic accuracy. However, existing DL models struggle with data availability, generalization, and domain adaptation, making industrial applications challenging. This study proposes a convolutional neural network (CNN) model trained on numerically simulated vibration data generated for a wide range of bearing designs. A novel hybrid signal processing method is employed to enhance feature extraction and reduce domain shifts between simulated and real-world data. The optimized CNN model, trained on simulated data, is tested using experimental and real-world vibration signals from laboratory bearings and jet engine components. The results show high classification accuracy using data from the Case Western Reserve University experimental dataset and successful fault detection in real-world Safran jet engine ground tests. The findings demonstrate the effectiveness of the developed CNN-based model for bearing fault classification, tackling training data scarcity and generalizability challenges while contributing to the development of intelligent fault diagnosis models for several industrial applications.

**IEEE reference:** A. Kiakojouri, and L. Wang, "A Generalized Convolutional Neural Network Model Trained on Simulated Data for Fault Diagnosis in a Wide Range of Bearing Designs," *Sensors*, vol. 25, no. 8, art. no. 2378, 2025, doi: 10.3390/s25082378.

## 07. A Weighted-Transfer Domain-Adaptation Network Applied to Unmanned Aerial Vehicle Fault Diagnosis

| Field | Value |
|---|---|
| Pick | Alternative |
| Authors | Jian Yang, Hairong Chu, Lihong Guo, Xinhong Ge |
| Journal | Sensors (vol. 25, no. 6, art. 1924) |
| Year | 2025 |
| Publisher | MDPI AG |
| DOI | [10.3390/s25061924](https://doi.org/10.3390/s25061924) |
| ISSN | 1424-8220 |
| Publisher page | https://www.mdpi.com/1424-8220/25/6/1924 |
| PDF source (where we downloaded it) | https://www.mdpi.com/1424-8220/25/6/1924/pdf |
| Scopus journal page | https://www.scopus.com/sourceid/130124 |
| Scopus proof | indexed; CiteScore 2025 9.4; screenshots: [by title](../../verification/Journal_Scopus_Title/Krushna_Bade/07_A_Weighted_Transfer_Domain_Adaptation_Network_Applied_to_Unmanned_Aerial_Vehicle_Fault_Diagnosis.png), [by ISSN](../../verification/Journal_Scopus_ISSN/Krushna_Bade/07_A_Weighted_Transfer_Domain_Adaptation_Network_Applied_to_Unmanned_Aerial_Vehicle_Fault_Diagnosis.png), [paper on author profile](../../verification/Paper_Scopus/Krushna_Bade/07_A_Weighted_Transfer_Domain_Adaptation_Network_Applied_to_Unmanned_Aerial_Vehicle_Fault_Diagnosis.png) |
| Paper type | Method |
| Length | 22 pages |
| PDF | [07_A_Weighted_Transfer_Domain_Adaptation_Network_Applied_to_Unmanned_Aerial_Vehicle_Fault_Diagnosis.pdf](07_A_Weighted_Transfer_Domain_Adaptation_Network_Applied_to_Unmanned_Aerial_Vehicle_Fault_Diagnosis.pdf) |

**What it does (plain words):** Weighted-transfer domain adaptation for UAV fault diagnosis.

**Why it matters for ANUMAAN:** Diagnosis across operating conditions.

**SIH-26054 item it supports:** C. diagnostics (UAV).

**Abstract (from the publisher):** With the development of UAV technology, the composition of UAVs has become increasingly complex, interconnected, and tightly coupled. Fault features are characterized by weakness, nonlinearity, coupling, and uncertainty. A promising approach is the use of deep learning methods, which can effectively extract useful diagnostic information from weak, coupled, nonlinear data from inputs with background noise. However, due to the diversity of flight environments and missions, the distribution of the obtained sample data varies. The types of fault data and corresponding labels under different conditions are unknown, and it is time-consuming and expensive to label sample data. These challenges reduce the performance of traditional deep learning models in anomaly detection. To overcome these challenges, a novel weighted-transfer domain-adaptation network (WTDAN) method is introduced to realize the online anomaly detection and fault diagnosis of UAV electromagnetic-sensitive flight data. The method is based on unsupervised transfer learning, which can transfer the knowledge learnt from existing datasets to solve problems in the target domain. The method contains three novel multiscale modules: a feature extractor, used to extract multidimensional features from the input; a domain discriminator, used to improve the imbalance of the data distribution between the source domain and the target domain; and a label classifier, used to classify data categories for the target domain. Multilayer domain adaptation is used to reduce the distance between the source domain datasets and the target domain datasets distributions. The WTDAN assigns different weights to the source domain samples in order to weight the different contributions of source samples to solve the problem during the training process. The dataset adopts not only open datasets from the website but also test datasets from experiments to evaluate the transferability of the proposed WTDAN model. The experimental results show that, under the condition of fewer anomalous target data samples, the proposed method had a classification accuracy of up to 90%, which is higher than that of the other compared methods, and performed with superior transferability on the cross-domain datasets. The capability of fault diagnosis can provide a novel method for online anomaly detection and the prognostics and health management (PHM) of UAVs, which, in turn, would improve the reliability, repairability, and safety of UAV systems.

**IEEE reference:** J. Yang, H. Chu, L. Guo, and X. Ge, "A Weighted-Transfer Domain-Adaptation Network Applied to Unmanned Aerial Vehicle Fault Diagnosis," *Sensors*, vol. 25, no. 6, art. no. 1924, 2025, doi: 10.3390/s25061924.

## 08. A Review of Fault Diagnosis Methods: From Traditional Machine Learning to Large Language Model Fusion Paradigm

| Field | Value |
|---|---|
| Pick | Alternative |
| Authors | Qingwei Nie, Junsai Geng, Changchun Liu |
| Journal | Sensors (vol. 26, no. 2, art. 702) |
| Year | 2026 |
| Publisher | MDPI AG |
| DOI | [10.3390/s26020702](https://doi.org/10.3390/s26020702) |
| ISSN | 1424-8220 |
| Publisher page | https://doi.org/10.3390/s26020702 |
| PDF source (where we downloaded it) | https://www.mdpi.com/1424-8220/26/2/702/pdf?version=1768987546 |
| Scopus journal page | https://www.scopus.com/sourceid/130124 |
| Scopus proof | indexed; CiteScore 2025 9.4; screenshots: [by title](../../verification/Journal_Scopus_Title/Krushna_Bade/08_A_Review_of_Fault_Diagnosis_Methods_From_Traditional_Machine_Learning_to_Large_Language_Mo.png), [by ISSN](../../verification/Journal_Scopus_ISSN/Krushna_Bade/08_A_Review_of_Fault_Diagnosis_Methods_From_Traditional_Machine_Learning_to_Large_Language_Mo.png) |
| Paper type | Review |
| Length | 45 pages |
| PDF | [08_A_Review_of_Fault_Diagnosis_Methods_From_Traditional_Machine_Learning_to_Large_Language_Mo.pdf](08_A_Review_of_Fault_Diagnosis_Methods_From_Traditional_Machine_Learning_to_Large_Language_Mo.pdf) |

**What it does (plain words):** Fault diagnosis from classic ML to LLM fusion.

**Why it matters for ANUMAAN:** Positioning of diagnosis methods.

**SIH-26054 item it supports:** C/D. diagnostics.

**Abstract (from the publisher):** Fault diagnosis is a core technology ensuring the safe and efficient operation of industrial systems. A paradigm shift has been observed wherein traditional signal analysis has been replaced by intelligent, algorithm-driven approaches. In recent years, large language models, digital twins, and knowledge graphs have been introduced. A new stage of intelligent integration has been reached that is characterized by data-driven methods, knowledge guidance, and physical-virtual fusion. In the present paper, the evolutionary context of fault diagnosis technologies was systematically reviewed, with a focus on the theoretical methods and application practices of traditional machine learning, digital twins, knowledge graphs, and large language models. First, the research background, core objectives, and development history of fault diagnosis were described. Second, the principles, industrial applications, and limitations of supervised and unsupervised learning were analyzed. Third, innovative uses were examined involving physical-virtual mapping in digital twins, knowledge modeling in knowledge graphs, and feature learning in large language models. Subsequently, a multi-dimensional comparison framework was constructed to analyze the performance indicators, applicable scenarios, and collaborative potential of different technologies. Finally, the key challenges faced in the current fault diagnosis field were summarized. These included data quality, model generalization, and knowledge reuse. Future directions driven by the fusion of large language models, digital twins, and knowledge graphs were also outlined. A comprehensive technical map was established for fault diagnosis researchers, as well as an up-to-date reference. Theoretical innovation and engineering deployment of intelligent fault diagnosis are intended to be supported.

**IEEE reference:** Q. Nie, J. Geng, and C. Liu, "A Review of Fault Diagnosis Methods: From Traditional Machine Learning to Large Language Model Fusion Paradigm," *Sensors*, vol. 26, no. 2, art. no. 702, 2026, doi: 10.3390/s26020702.

## 09. Toward Autonomous LLM-Based AI Agents for Predictive Maintenance: State of the Art, Challenges, and Future Perspectives

| Field | Value |
|---|---|
| Pick | Alternative |
| Authors | Luigi Gianpio Di Maggio |
| Journal | Applied Sciences (vol. 15, no. 21, art. 11515) |
| Year | 2025 |
| Publisher | MDPI AG |
| DOI | [10.3390/app152111515](https://doi.org/10.3390/app152111515) |
| ISSN | 2076-3417 |
| Publisher page | https://doi.org/10.3390/app152111515 |
| PDF source (where we downloaded it) | https://www.mdpi.com/2076-3417/15/21/11515/pdf?version=1761657264 |
| Scopus journal page | https://www.scopus.com/sourceid/21100829268 |
| Scopus proof | indexed; CiteScore 2025 6.1; screenshots: [by title](../../verification/Journal_Scopus_Title/Krushna_Bade/09_Toward_Autonomous_LLM_Based_AI_Agents_for_Predictive_Maintenance_State_of_the_Art_Challeng.png), [by ISSN](../../verification/Journal_Scopus_ISSN/Krushna_Bade/09_Toward_Autonomous_LLM_Based_AI_Agents_for_Predictive_Maintenance_State_of_the_Art_Challeng.png) |
| Paper type | Review |
| Length | 28 pages |
| PDF | [09_Toward_Autonomous_LLM_Based_AI_Agents_for_Predictive_Maintenance_State_of_the_Art_Challeng.pdf](09_Toward_Autonomous_LLM_Based_AI_Agents_for_Predictive_Maintenance_State_of_the_Art_Challeng.pdf) |

**What it does (plain words):** LLM-based AI agents for predictive maintenance: state of the art.

**Why it matters for ANUMAAN:** Copilot positioning.

**SIH-26054 item it supports:** Maintenance advisory.

**Abstract (from the publisher):** Recent advances in Large Language Models (LLMs) enable agentic systems that combine perception, reasoning, and action across the enitre Predictive Maintenance (PdM) lifecycle, including machine fault diagnosis. However, the literature on LLM-driven agents for PdM remains fragmented and lacks a unified view on contemporary frameworks such as Model Context Procotol. This paper reviews discriminative, generative, and LLM-based approaches for PdM and consolidates fragmented evidence on LLM-driven AI agents. Namely, it introduces agentic AI concepts for PdM and develops an analysis of potential applications, challenges, and risks in light of agency theory, while mapping drivers and barriers to adoption based on recent evidence from industry analysis. Findings indicate near-term value for information and decision-support agents, while higher autonomy needs stronger governance, benchmarks, and safety evidence.

**IEEE reference:** L. Di Maggio, "Toward Autonomous LLM-Based AI Agents for Predictive Maintenance: State of the Art, Challenges, and Future Perspectives," *Applied Sciences*, vol. 15, no. 21, art. no. 11515, 2025, doi: 10.3390/app152111515.

## 10. Artificial Intelligence Agent-Enabled Predictive Maintenance: Conceptual Proposal and Basic Framework

| Field | Value |
|---|---|
| Pick | Alternative |
| Authors | Wenyu Jiang, Fuwen Hu |
| Journal | Computers (vol. 14, no. 8, art. 329) |
| Year | 2025 |
| Publisher | MDPI AG |
| DOI | [10.3390/computers14080329](https://doi.org/10.3390/computers14080329) |
| ISSN | 2073-431X |
| Publisher page | https://doi.org/10.3390/computers14080329 |
| PDF source (where we downloaded it) | https://www.mdpi.com/2073-431X/14/8/329/pdf?version=1755247301 |
| Scopus journal page | https://www.scopus.com/sourceid/21100886391 |
| Scopus proof | indexed; CiteScore 2025 9.1; screenshots: [by title](../../verification/Journal_Scopus_Title/Krushna_Bade/10_Artificial_Intelligence_Agent_Enabled_Predictive_Maintenance_Conceptual_Proposal_and_Basic.png), [by ISSN](../../verification/Journal_Scopus_ISSN/Krushna_Bade/10_Artificial_Intelligence_Agent_Enabled_Predictive_Maintenance_Conceptual_Proposal_and_Basic.png), [paper on author profile](../../verification/Paper_Scopus/Krushna_Bade/10_Artificial_Intelligence_Agent_Enabled_Predictive_Maintenance_Conceptual_Proposal_and_Basic.png) |
| Paper type | Concept |
| Length | 15 pages |
| PDF | [10_Artificial_Intelligence_Agent_Enabled_Predictive_Maintenance_Conceptual_Proposal_and_Basic.pdf](10_Artificial_Intelligence_Agent_Enabled_Predictive_Maintenance_Conceptual_Proposal_and_Basic.pdf) |

**What it does (plain words):** AI-agent predictive maintenance framework (conceptual).

**Why it matters for ANUMAAN:** Copilot architecture.

**SIH-26054 item it supports:** Maintenance advisory.

**Abstract (from the publisher):** Predictive maintenance (PdM) represents a significant evolution in maintenance strategies. However, challenges such as system integration complexity, data quality, and data availability are intricately intertwined, collectively impacting the successful deployment of PdM systems. Recently, large model-based agents, or agentic artificial intelligence (AI), have evolved from simple task automation to active problem-solving and strategic decision-making. As such, we propose an AI agent-enabled PdM method that leverages an agentic AI development platform to streamline the development of a multimodal data-based fault detection agent, a RAG (retrieval-augmented generation)-based fault classification agent, a large model-based fault diagnosis agent, and a digital twin-based fault handling simulation agent. This approach breaks through the limitations of traditional PdM, which relies heavily on single models. This combination of “AI workflow + large reasoning models + operational knowledge base + digital twin” integrates the concepts of BaaS (backend as a service) and LLMOps (large language model operations), constructing an end-to-end intelligent closed loop from data perception to decision execution. Furthermore, a tentative prototype is demonstrated to show the technology stack and the system integration methods of the agentic AI-based PdM.

**IEEE reference:** W. Jiang, and F. Hu, "Artificial Intelligence Agent-Enabled Predictive Maintenance: Conceptual Proposal and Basic Framework," *Computers*, vol. 14, no. 8, art. no. 329, 2025, doi: 10.3390/computers14080329.
