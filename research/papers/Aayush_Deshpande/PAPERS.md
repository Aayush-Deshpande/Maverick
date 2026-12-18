# Aayush Deshpande (RBT24CB045): paper list

**Module:** M1: Digital twin platform and real-time data pipeline  
**Research question:** How are AI digital twins for engine monitoring built as software, and how do live sensor data reach the AI and the operator safely and in real time?  
**What this member explains in ANUMAAN:** CAN / SAE J1939 data link and CAN intrusion detection; the Frame stream and quality flags; Unscented Kalman Filter and virtual sensors; FastAPI + WebSocket runtime for five engines; React + three.js console and 3D engine twin.

Files 01-05 are the recommended five, in order; 06 onwards are alternatives in order of relevance. Every paper passed: PDF title and first author match Crossref; DOI real and not retracted; journal found on https://www.scopus.com/sources (screenshot linked). Numbers from the papers are checked against the PDF when the study notes are written.

## Summary

| # | Pick | Title | First author | Journal | Year | CiteScore | Type |
|---|---|---|---|---|---|---|---|
| 01 | ★ recommended | Cognitive Supervisory Control with LLM Reasoning Agent for Fault-Tolerant Process Systems: A Digital Twin Perspective | Papacharalampopoulos | Processes | 2026 | 5.7 | Method + system |
| 02 | ★ recommended | Edge-Based Real-Time Fault Detection in UAV Systems via B-Spline Telemetry Reconstruction and Lightweight Hybrid AI | Reis | Sensors | 2025 | 9.4 | Method + system |
| 03 | ★ recommended | End-to-End Architecture for Real-Time IoT Analytics and Predictive Maintenance Using Stream Processing and ML Pipelines | Khattach | Sensors | 2025 | 9.4 | System |
| 04 | ★ recommended | An Integrated Approach to Real-Time 3D Sensor Data Visualization for Digital Twin Applications | Kim | Electronics | 2025 | 7.0 | Method + system |
| 05 | ★ recommended | Hardware–Software Co-Optimized Lightweight Real-Time CAN Intrusion Detection and Prevention System for ECUs | Jang | Electronics | 2026 | 7.0 | Method + system |
| 06 | alternative | Virtual sensing-enabled digital twin framework for real-time monitoring of nuclear systems leveraging deep neural operators | Hossain | npj Materials Degradation | 2025 | 11.8 | Method + system |
| 07 | alternative | ASIC Design for Real-Time CAN-Bus Intrusion Detection and Prevention System Using Random Forest | Lee | IEEE Access | 2025 | 9.3 | Method + hardware |
| 08 | alternative | Ground Control Station for Multi-UAV Systems in Infrastructure Inspection and Environmental Monitoring Applications | Poma | Journal of Intelligent & Robotic Systems | 2025 | 7.8 | System |
| 09 | alternative | Development of an Integrated Digital Twin Framework for Online Monitoring and Anomaly Detection | Bailey | International Journal of Prognostics and Health Management | 2026 | 2.6 | System |
| 10 | alternative | Generative AI in AI-Based Digital Twins for Fault Diagnosis for Predictive Maintenance in Industry 4.0/5.0 | Mikołajewska | Applied Sciences | 2025 | 6.1 | Review |
| 11 | alternative | Generative and Predictive AI for digital twin systems in manufacturing | Dai | Frontiers in Artificial Intelligence | 2025 | 8.0 | System (partial) |
| 12 | alternative | Real-Time Gas Path Fault Diagnosis for Aeroengines Based on Enhanced State-Space Modeling and State Tracking | Cao | Aerospace | 2025 | 4.8 | Method |

## 01. Cognitive Supervisory Control with LLM Reasoning Agent for Fault-Tolerant Process Systems: A Digital Twin Perspective

| Field | Value |
|---|---|
| Pick | ★ Recommended |
| Authors | Alexios Papacharalampopoulos, Olga Maria Karagianni, Panagiotis Stavropoulos |
| Journal | Processes (vol. 14, no. 14, art. 2298) |
| Year | 2026 |
| Publisher | MDPI AG |
| DOI | [10.3390/pr14142298](https://doi.org/10.3390/pr14142298) |
| ISSN | 2227-9717 |
| Publisher page | https://doi.org/10.3390/pr14142298 |
| PDF source (where we downloaded it) | https://www.mdpi.com/2227-9717/14/14/2298/pdf?version=1784104429 |
| Scopus journal page | https://www.scopus.com/sourceid/21100838131 |
| Scopus proof | indexed; CiteScore 2025 5.7; screenshots: [by title](../../verification/Journal_Scopus_Title/Aayush_Deshpande/01_Cognitive_Supervisory_Control_with_LLM_Reasoning_Agent_for_Fault_Tolerant_Process_Systems.png), [by ISSN](../../verification/Journal_Scopus_ISSN/Aayush_Deshpande/01_Cognitive_Supervisory_Control_with_LLM_Reasoning_Agent_for_Fault_Tolerant_Process_Systems.png), [paper on author profile](../../verification/Paper_Scopus/Aayush_Deshpande/01_Cognitive_Supervisory_Control_with_LLM_Reasoning_Agent_for_Fault_Tolerant_Process_Systems.png) |
| Paper type | Method + system |
| Length | 31 pages |
| PDF | [01_Cognitive_Supervisory_Control_with_LLM_Reasoning_Agent_for_Fault_Tolerant_Process_Systems.pdf](01_Cognitive_Supervisory_Control_with_LLM_Reasoning_Agent_for_Fault_Tolerant_Process_Systems.pdf) |

**What it does (plain words):** Lightweight digital twin (synchronised nominal model) drives residual anomaly detection; an LLM reasoning agent turns alarms into operator-readable records.

**Why it matters for ANUMAAN:** Whole ANUMAAN loop: twin, residual detection, explained advisory.

**SIH-26054 item it supports:** A. DT core; D. AI/ML; F. advisory.

**Abstract (from the publisher):** Fault-tolerant control systems deployed in manufacturing and process industries must maintain output regulation under actuator degradation and parametric drift while producing operator-readable intervention records. This paper proposes a three-layer cognitive supervisory control framework: a continuously synchronized nominal plant model serves as a lightweight digital twin, driving residual-based anomaly detection that responds to model-mismatch faults before tracking error accumulates; an event-triggered supervisory layer applies composite anomaly scoring, risk estimation, and dwell-time-constrained mode switching over a bank of pre-verified stable controllers; and an optional bounded LLM reasoning agent forming Layer 3 of the cognitive architecture produces real-time natural-language audit records at each supervisory event. The framework is functionally non-intrusive—the closed-loop response is numerically identical to standalone LQI in three of four benchmark scenarios and on an unstable plant variant, with zero supervisory interventions. Under abrupt 75% actuator loss, a single targeted intervention achieves lower overshoot and better tracking than all baselines, including MPC whose feasibility-degradation under reduced actuator authority is confirmed empirically. On near-undamped plants representative of compressor and pipeline dynamics, integral absolute error improves significantly relative to standalone LQI; on a distributed thermal process representative of laser welding and induction heating, IAE improves substantially under abrupt heater power loss. Parametric sensitivity analysis across fault severity, detection threshold, onset timing, measurement noise, score weights, and dwell-time confirms robustness of the detection architecture. The LLM layer’s contribution is regulatory rather than performative: its value is the causally connected audit record generated at the moment of each decision, not IAE improvement—a form of real-time explainability that after-the-fact attribution methods such as SHAP and LIME cannot provide by construction.

**IEEE reference:** A. Papacharalampopoulos, O. Karagianni, and P. Stavropoulos, "Cognitive Supervisory Control with LLM Reasoning Agent for Fault-Tolerant Process Systems: A Digital Twin Perspective," *Processes*, vol. 14, no. 14, art. no. 2298, 2026, doi: 10.3390/pr14142298.

## 02. Edge-Based Real-Time Fault Detection in UAV Systems via B-Spline Telemetry Reconstruction and Lightweight Hybrid AI

| Field | Value |
|---|---|
| Pick | ★ Recommended |
| Authors | Manuel J. C. S. Reis, António J. D. Reis |
| Journal | Sensors (vol. 25, no. 16, art. 4944) |
| Year | 2025 |
| Publisher | MDPI AG |
| DOI | [10.3390/s25164944](https://doi.org/10.3390/s25164944) |
| ISSN | 1424-8220 |
| Publisher page | https://doi.org/10.3390/s25164944 |
| PDF source (where we downloaded it) | https://www.mdpi.com/1424-8220/25/16/4944/pdf |
| Scopus journal page | https://www.scopus.com/sourceid/130124 |
| Scopus proof | indexed; CiteScore 2025 9.4; screenshots: [by title](../../verification/Journal_Scopus_Title/Aayush_Deshpande/02_Edge_Based_Real_Time_Fault_Detection_in_UAV_Systems_via_B_Spline_Telemetry_Reconstruction.png), [by ISSN](../../verification/Journal_Scopus_ISSN/Aayush_Deshpande/02_Edge_Based_Real_Time_Fault_Detection_in_UAV_Systems_via_B_Spline_Telemetry_Reconstruction.png) |
| Paper type | Method + system |
| Length | 19 pages |
| PDF | [02_Edge_Based_Real_Time_Fault_Detection_in_UAV_Systems_via_B_Spline_Telemetry_Reconstruction.pdf](02_Edge_Based_Real_Time_Fault_Detection_in_UAV_Systems_via_B_Spline_Telemetry_Reconstruction.pdf) |

**What it does (plain words):** Edge-deployed UAV fault detection on irregular telemetry (B-spline reconstruction plus lightweight hybrid AI).

**Why it matters for ANUMAAN:** Telemetry cleaning and quality flags, edge-friendly processing.

**SIH-26054 item it supports:** Edge computing; lightweight onboard analytics.

**Abstract (from the publisher):** Unmanned aerial vehicles (UAVs) increasingly demand robust onboard diagnostic frameworks to ensure safe operation under irregular telemetry and mission-critical conditions. This paper presents a real-time fault detection framework for unmanned aerial vehicles (UAVs), optimized for deployment on edge devices and designed to handle irregular, nonuniform telemetry. The system reconstructs raw sensor data using compactly supported B-spline interpolation, ensuring stable recovery of flight dynamics under jitter, dropouts, and asynchronous sampling. A lightweight hybrid anomaly detection module-combining a Long Short-Term Memory (LSTM) autoencoder with an Isolation Forest-analyzes both temporal patterns and statistical deviations across reconstructed signals. The full pipeline operates entirely onboard embedded platforms such as the Raspberry Pi 4 and NVIDIA Jetson Nano, with end-to-end inference latency under 50 milliseconds. Experiments using real PX4 UAV flight logs and synthetic fault injection demonstrate a detection accuracy of 93.6% and strong resilience to telemetry disruptions. These results support the feasibility of autonomous, sensor-based health monitoring in UAV systems and broader real-time cyber-physical applications.

**IEEE reference:** M. Reis, and A. Reis, "Edge-Based Real-Time Fault Detection in UAV Systems via B-Spline Telemetry Reconstruction and Lightweight Hybrid AI," *Sensors*, vol. 25, no. 16, art. no. 4944, 2025, doi: 10.3390/s25164944.

## 03. End-to-End Architecture for Real-Time IoT Analytics and Predictive Maintenance Using Stream Processing and ML Pipelines

| Field | Value |
|---|---|
| Pick | ★ Recommended |
| Authors | Ouiam Khattach, Omar Moussaoui, Mohammed Hassine |
| Journal | Sensors (vol. 25, no. 9, art. 2945) |
| Year | 2025 |
| Publisher | MDPI AG |
| DOI | [10.3390/s25092945](https://doi.org/10.3390/s25092945) |
| ISSN | 1424-8220 |
| Publisher page | https://doi.org/10.3390/s25092945 |
| PDF source (where we downloaded it) | https://www.mdpi.com/1424-8220/25/9/2945/pdf?version=1746614648 |
| Scopus journal page | https://www.scopus.com/sourceid/130124 |
| Scopus proof | indexed; CiteScore 2025 9.4; screenshots: [by title](../../verification/Journal_Scopus_Title/Aayush_Deshpande/03_End_to_End_Architecture_for_Real_Time_IoT_Analytics_and_Predictive_Maintenance_Using_Strea.png), [by ISSN](../../verification/Journal_Scopus_ISSN/Aayush_Deshpande/03_End_to_End_Architecture_for_Real_Time_IoT_Analytics_and_Predictive_Maintenance_Using_Strea.png) |
| Paper type | System |
| Length | 14 pages |
| PDF | [03_End_to_End_Architecture_for_Real_Time_IoT_Analytics_and_Predictive_Maintenance_Using_Strea.pdf](03_End_to_End_Architecture_for_Real_Time_IoT_Analytics_and_Predictive_Maintenance_Using_Strea.pdf) |

**What it does (plain words):** Kafka stream pipeline plus ML for real-time IoT predictive maintenance, measured end to end.

**Why it matters for ANUMAAN:** Frame stream, runtime, WebSocket pipeline.

**SIH-26054 item it supports:** A. real-time data ingestion.

**Abstract (from the publisher):** The rapid proliferation of Internet of Things (IoT) devices across industries has created a need for robust, scalable, and real-time data processing architectures capable of supporting intelligent analytics and predictive maintenance. This paper presents a novel comprehensive architecture that enables end-to-end processing of IoT data streams, from acquisition to actionable insights. The system integrates Kafka-based message brokering for the high-throughput ingestion of real-time sensor data, with Apache Spark facilitating batch and stream extraction, transformation, and loading (ETL) processes. A modular machine-learning pipeline handles automated data preprocessing, training, and evaluation across various models. The architecture incorporates continuous monitoring and optimization components to track system performance and model accuracy, feeding insights to users via a dedicated Application Programming Interface (API). The design ensures scalability, flexibility, and real-time responsiveness, making it well suited for industrial IoT applications requiring continuous monitoring and intelligent decision-making.

**IEEE reference:** O. Khattach, O. Moussaoui, and M. Hassine, "End-to-End Architecture for Real-Time IoT Analytics and Predictive Maintenance Using Stream Processing and ML Pipelines," *Sensors*, vol. 25, no. 9, art. no. 2945, 2025, doi: 10.3390/s25092945.

## 04. An Integrated Approach to Real-Time 3D Sensor Data Visualization for Digital Twin Applications

| Field | Value |
|---|---|
| Pick | ★ Recommended |
| Authors | Hyungki Kim, Hyowon Suh |
| Journal | Electronics (vol. 14, no. 15, art. 2938) |
| Year | 2025 |
| Publisher | MDPI AG |
| DOI | [10.3390/electronics14152938](https://doi.org/10.3390/electronics14152938) |
| ISSN | 2079-9292 |
| Publisher page | https://doi.org/10.3390/electronics14152938 |
| PDF source (where we downloaded it) | https://www.mdpi.com/2079-9292/14/15/2938/pdf?version=1753274340 |
| Scopus journal page | https://www.scopus.com/sourceid/21100829272 |
| Scopus proof | indexed; CiteScore 2025 7.0; screenshots: [by title](../../verification/Journal_Scopus_Title/Aayush_Deshpande/04_An_Integrated_Approach_to_Real_Time_3D_Sensor_Data_Visualization_for_Digital_Twin_Applications.png), [by ISSN](../../verification/Journal_Scopus_ISSN/Aayush_Deshpande/04_An_Integrated_Approach_to_Real_Time_3D_Sensor_Data_Visualization_for_Digital_Twin_Applications.png), [paper on author profile](../../verification/Paper_Scopus/Aayush_Deshpande/04_An_Integrated_Approach_to_Real_Time_3D_Sensor_Data_Visualization_for_Digital_Twin_Applications.png) |
| Paper type | Method + system |
| Length | 20 pages |
| PDF | [04_An_Integrated_Approach_to_Real_Time_3D_Sensor_Data_Visualization_for_Digital_Twin_Applications.pdf](04_An_Integrated_Approach_to_Real_Time_3D_Sensor_Data_Visualization_for_Digital_Twin_Applications.pdf) |

**What it does (plain words):** Real-time 3D visualisation of live sensor data for digital twins.

**Why it matters for ANUMAAN:** React Three Fiber 3D twin with live readings.

**SIH-26054 item it supports:** F. visualization dashboard.

**Abstract (from the publisher):** Digital twin technology is emerging as a core technology that models physical objects or systems in a digital space and links real-time data to accurately reflect the state and behavior of the real world. For the effective operation of such digital twins, high-performance visualization methods that support an intuitive understanding of the vast amounts of data collected from sensors and enable rapid decision-making are essential. The proposed system is designed as a balanced 3D monitoring solution that prioritizes intuitive, real-time state observation. Conventional 3D-simulation-based systems, while offering high physical fidelity, are often unsuitable for real-time monitoring due to their significant computational cost. Conversely, 2D-based systems are useful for detailed analysis but struggle to provide an intuitive, holistic understanding of multiple assets within a spatial context. This study introduces a visualization approach that bridges this gap. By leveraging sensor data, our method generates a physically plausible representation 3D CAD models, enabling at-a-glance comprehension in a visual format reminiscent of simulation analysis, without claiming equivalent physical accuracy. The proposed method includes GPU-accelerated interpolation, the user-selectable application of geodesic and Euclidean distance calculations, the automatic resolution of CAD model connectivity issues, the integration of Physically Based Rendering (PBR), and enhanced data interpretability through ramp shading. The proposed system was implemented in the Unity3D environment. Through various experiments, it was confirmed that the system maintained high real-time performance, achieving tens to hundreds of Frames Per Second (FPS), even with complex 3D models and numerous sensor data. Moreover, the application of geodesic distance yielded a more intuitive representation of surface-based phenomena, while PBR integration significantly enhanced visual realism, thereby enabling the more effective analysis and utilization of sensor data in digital twin environments.

**IEEE reference:** H. Kim, and H. Suh, "An Integrated Approach to Real-Time 3D Sensor Data Visualization for Digital Twin Applications," *Electronics*, vol. 14, no. 15, art. no. 2938, 2025, doi: 10.3390/electronics14152938.

## 05. Hardware–Software Co-Optimized Lightweight Real-Time CAN Intrusion Detection and Prevention System for ECUs

| Field | Value |
|---|---|
| Pick | ★ Recommended |
| Authors | Youngmin Jang, Hyungchul Im, Jonggwon Kim, Semin Kim, Eunsu Kim, Seongsoo Lee |
| Journal | Electronics (vol. 15, no. 10, art. 2108) |
| Year | 2026 |
| Publisher | MDPI AG |
| DOI | [10.3390/electronics15102108](https://doi.org/10.3390/electronics15102108) |
| ISSN | 2079-9292 |
| Publisher page | https://www.mdpi.com/2079-9292/15/10/2108 |
| PDF source (where we downloaded it) | https://www.mdpi.com/2079-9292/15/10/2108/pdf |
| Scopus journal page | https://www.scopus.com/sourceid/21100829272 |
| Scopus proof | indexed; CiteScore 2025 7.0; screenshots: [by title](../../verification/Journal_Scopus_Title/Aayush_Deshpande/05_Hardware_Software_Co_Optimized_Lightweight_Real_Time_CAN_Intrusion_Detection_and_Preventio.png), [by ISSN](../../verification/Journal_Scopus_ISSN/Aayush_Deshpande/05_Hardware_Software_Co_Optimized_Lightweight_Real_Time_CAN_Intrusion_Detection_and_Preventio.png), [paper on author profile](../../verification/Paper_Scopus/Aayush_Deshpande/05_Hardware_Software_Co_Optimized_Lightweight_Real_Time_CAN_Intrusion_Detection_and_Preventio.png) |
| Paper type | Method + system |
| Length | 26 pages |
| PDF | [05_Hardware_Software_Co_Optimized_Lightweight_Real_Time_CAN_Intrusion_Detection_and_Preventio.pdf](05_Hardware_Software_Co_Optimized_Lightweight_Real_Time_CAN_Intrusion_Detection_and_Preventio.pdf) |

**What it does (plain words):** Lightweight real-time CAN intrusion detection and prevention for ECUs.

**Why it matters for ANUMAAN:** CAN link and intrusion detector.

**SIH-26054 item it supports:** CAN bus acquisition; secure telemetry.

**Abstract (from the publisher):** The Controller Area Network (CAN) protocol used in in-vehicle networks is vulnerable to external attacks because it lacks authentication and encryption mechanisms. Accordingly, CAN Intrusion Detection Systems (IDSs) have been studied. However, existing IDSs remain difficult to deploy in practical vehicles because of their limited real-time capability, complex preprocessing, and high computational cost. To overcome these limitations, this paper proposes an ultra-lightweight Convolutional Neural Network (CNN)-based IDS that significantly reduces parameters and computational complexity while maintaining high detection performance. The proposed IDS improves area efficiency through a streaming pipeline, computation-block reuse, and constrained Processing Element (PE) parallelism. In addition, its lightweighting effect was quantitatively evaluated against an RTL baseline implemented under identical platform and design constraints. When an attack is detected, an Intrusion Prevention System (IPS) integrated with the CAN controller generates an error frame to block it in real time. The proposed IDS achieved over 99.97% detection performance for known frame-level message-injection scenarios on the Car-Hacking Dataset. It also achieved branch-wise real-time feasibility with an 11.46 µs ID-branch precomputation latency and a 5.68 µs DATA-complete-to-decision latency at 50 MHz. In TSMC 28 nm ASIC synthesis, the proposed IDS required 70,592 gates, with an estimated ASIC power of 2.0231 mW and an active inference energy of 34.68 nJ.

**IEEE reference:** Y. Jang, H. Im, J. Kim, S. Kim, E. Kim, and S. Lee, "Hardware–Software Co-Optimized Lightweight Real-Time CAN Intrusion Detection and Prevention System for ECUs," *Electronics*, vol. 15, no. 10, art. no. 2108, 2026, doi: 10.3390/electronics15102108.

## 06. Virtual sensing-enabled digital twin framework for real-time monitoring of nuclear systems leveraging deep neural operators

| Field | Value |
|---|---|
| Pick | Alternative |
| Authors | Raisa Hossain, Farid Ahmed, Kazuma Kobayashi, Seid Koric, Diab Abueidda, Syed Bahauddin Alam |
| Journal | npj Materials Degradation (vol. 9, no. 1, art. 21) |
| Year | 2025 |
| Publisher | Springer Science and Business Media LLC |
| DOI | [10.1038/s41529-025-00557-y](https://doi.org/10.1038/s41529-025-00557-y) |
| ISSN | 2397-2106 |
| Publisher page | https://doi.org/10.1038/s41529-025-00557-y |
| PDF source (where we downloaded it) | https://www.nature.com/articles/s41529-025-00557-y.pdf |
| Scopus journal page | https://www.scopus.com/sourceid/21101040668 |
| Scopus proof | indexed; CiteScore 2025 11.8; screenshots: [by title](../../verification/Journal_Scopus_Title/Aayush_Deshpande/06_Virtual_sensing_enabled_digital_twin_framework_for_real_time_monitoring_of_nuclear_systems.png), [by ISSN](../../verification/Journal_Scopus_ISSN/Aayush_Deshpande/06_Virtual_sensing_enabled_digital_twin_framework_for_real_time_monitoring_of_nuclear_systems.png), [paper on author profile](../../verification/Paper_Scopus/Aayush_Deshpande/06_Virtual_sensing_enabled_digital_twin_framework_for_real_time_monitoring_of_nuclear_systems.png) |
| Paper type | Method + system |
| Length | 14 pages |
| PDF | [06_Virtual_sensing_enabled_digital_twin_framework_for_real_time_monitoring_of_nuclear_systems.pdf](06_Virtual_sensing_enabled_digital_twin_framework_for_real_time_monitoring_of_nuclear_systems.pdf) |

**What it does (plain words):** ML virtual sensors (deep neural operators) inside a real-time digital twin.

**Why it matters for ANUMAAN:** Virtual sensors: values no physical sensor measures.

**SIH-26054 item it supports:** A. DT synchronised with live data.

**Abstract (from the publisher):** Real-time monitoring is a foundation of nuclear digital twin technology, crucial for detecting material degradation and maintaining nuclear system integrity. Traditional physical sensor systems face limitations, particularly in measuring critical parameters in hard-to-reach or harsh environments, often resulting in incomplete data coverage. Machine learning-driven virtual sensors offer a transformative solution by complementing physical sensors in monitoring critical degradation indicators. This paper introduces the use of Deep Operator Networks (DeepONet) to predict key thermal-hydraulic parameters in the hot leg of pressurized water reactor. DeepONet acts as a virtual sensor, mapping operational inputs to spatially distributed system behaviors without requiring frequent retraining. Our results show that DeepONet achieves low mean squared and Relative L2 error, making predictions 1400 times faster than traditional CFD simulations. These characteristics enable DeepONet to function as a real-time virtual sensor, synchronizing with the physical system to track degradation conditions and provide insights within the digital twin framework for nuclear systems.

**IEEE reference:** R. Hossain, F. Ahmed, K. Kobayashi, S. Koric, D. Abueidda, and S. Alam, "Virtual sensing-enabled digital twin framework for real-time monitoring of nuclear systems leveraging deep neural operators," *npj Materials Degradation*, vol. 9, no. 1, art. no. 21, 2025, doi: 10.1038/s41529-025-00557-y.

## 07. ASIC Design for Real-Time CAN-Bus Intrusion Detection and Prevention System Using Random Forest

| Field | Value |
|---|---|
| Pick | Alternative |
| Authors | Junseok Lee, Sangmin Park, Sua Shin, Hyungchul Im, Joosock Lee, Seongsoo Lee |
| Journal | IEEE Access (vol. 13, pp. 129856-129869) |
| Year | 2025 |
| Publisher | Institute of Electrical and Electronics Engineers (IEEE) |
| DOI | [10.1109/access.2025.3585956](https://doi.org/10.1109/access.2025.3585956) |
| ISSN | 2169-3536 |
| Publisher page | https://ieeexplore.ieee.org/document/11071663 |
| PDF source (where we downloaded it) | https://ieeexplore.ieee.org/stamp/stamp.jsp?arnumber=11071663 |
| Scopus journal page | https://www.scopus.com/sourceid/21100374601 |
| Scopus proof | indexed; CiteScore 2025 9.3; screenshots: [by title](../../verification/Journal_Scopus_Title/Aayush_Deshpande/07_ASIC_Design_for_Real_Time_CAN_Bus_Intrusion_Detection_and_Prevention_System_Using_Random_F.png), [by ISSN](../../verification/Journal_Scopus_ISSN/Aayush_Deshpande/07_ASIC_Design_for_Real_Time_CAN_Bus_Intrusion_Detection_and_Prevention_System_Using_Random_F.png) |
| Paper type | Method + hardware |
| Length | 14 pages |
| PDF | [07_ASIC_Design_for_Real_Time_CAN_Bus_Intrusion_Detection_and_Prevention_System_Using_Random_F.pdf](07_ASIC_Design_for_Real_Time_CAN_Bus_Intrusion_Detection_and_Prevention_System_Using_Random_F.pdf) |

**What it does (plain words):** Random-forest CAN intrusion detection and prevention in an ASIC.

**Why it matters for ANUMAAN:** CAN intrusion detector.

**SIH-26054 item it supports:** Secure telemetry; ECU interfaces.

**Abstract (from the publisher):** A controller area network (CAN) is the most widely used protocol to communicate between electronic control units (ECUs) inside a vehicle. however, it lacks basic security functions and a structure vulnerable to external attacks. Therefore, it is important to develop an intrusion detection system (IDS) that can effectively identify malicious and legitimate CAN messages, as well as an intrusion prevention system (IPS) that can block such malicious messages in real time. In this study, a random-forest-based intrusion detection system (RF-IDS) was proposed and integrated with a CAN controller to design a system that can perform real-time detection and attack blocking. Existing IDS studies aim for high detection performance. however, the real-time blocking function is limited or the possibility of hardware implementation is yet to be sufficiently verified. To address this issue, we designed an IDS that can immediately determine if an attack is present when receiving a CAN frame and blocking the attack node. Fast and efficient detection is possible complex matrix operations because the random forest model performs detection based on comparison operations. This confirmed that the corresponding structure achieved an average detection time of 1.86 μs and detection accuracy of more than 99%, allowing real-time intrusion blocking. Finally, hardware implementation was achieved by completing the design of the ASIC chip through a multiproject wafer process.

**IEEE reference:** J. Lee, S. Park, S. Shin, H. Im, J. Lee, and S. Lee, "ASIC Design for Real-Time CAN-Bus Intrusion Detection and Prevention System Using Random Forest," *IEEE Access*, vol. 13, pp. 129856-129869, 2025, doi: 10.1109/access.2025.3585956.

## 08. Ground Control Station for Multi-UAV Systems in Infrastructure Inspection and Environmental Monitoring Applications

| Field | Value |
|---|---|
| Pick | Alternative |
| Authors | Alvaro Poma, Antonio Sojo, Ivan Maza, Anibal Ollero |
| Journal | Journal of Intelligent & Robotic Systems (vol. 111, no. 4, art. 109) |
| Year | 2025 |
| Publisher | Springer Science and Business Media LLC |
| DOI | [10.1007/s10846-025-02312-6](https://doi.org/10.1007/s10846-025-02312-6) |
| ISSN | 1573-0409 |
| Publisher page | https://doi.org/10.1007/s10846-025-02312-6 |
| PDF source (where we downloaded it) | https://link.springer.com/content/pdf/10.1007/s10846-025-02312-6.pdf |
| Scopus journal page | https://www.scopus.com/sourceid/24360 |
| Scopus proof | indexed; CiteScore 2025 7.8; screenshots: [by title](../../verification/Journal_Scopus_Title/Aayush_Deshpande/08_Ground_Control_Station_for_Multi_UAV_Systems_in_Infrastructure_Inspection_and_Environmental_Monitoring.png), [by ISSN](../../verification/Journal_Scopus_ISSN/Aayush_Deshpande/08_Ground_Control_Station_for_Multi_UAV_Systems_in_Infrastructure_Inspection_and_Environmental_Monitoring.png), [paper on author profile](../../verification/Paper_Scopus/Aayush_Deshpande/08_Ground_Control_Station_for_Multi_UAV_Systems_in_Infrastructure_Inspection_and_Environmental_Monitoring.png) |
| Paper type | System |
| Length | 22 pages |
| PDF | [08_Ground_Control_Station_for_Multi_UAV_Systems_in_Infrastructure_Inspection_and_Environmental_Monitoring.pdf](08_Ground_Control_Station_for_Multi_UAV_Systems_in_Infrastructure_Inspection_and_Environmental_Monitoring.pdf) |

**What it does (plain words):** Open-source ground control station software for multi-UAV missions.

**Why it matters for ANUMAAN:** Operator console and GCS integration.

**SIH-26054 item it supports:** F. dashboard; GCS deployment.

**Abstract (from the publisher):** The increasing integration of Unmanned Aerial Vehicles (UAVs) into complex projects, driven by their versatility and accessibility, requires robust mechanisms for interaction with various elements of the system during sophisticated tasks such as monitoring large-scale infrastructure and environmental inspection. This trend demands flexible integration solutions. This paper presents an open-source Ground Control Station (GCS) that serves as a crucial intermediary module, enabling the seamless integration of multi-UAV fleets with external applications working as Control Centers (CC). The GCS facilitates end-to-end automated workflows: from receiving high-level task assignments from the CC, through optimized mission planning and coordinated execution across heterogeneous UAV fleets (e.g., multicopters, VTOLs, fixed-wing, etc.), to data acquisition, processing, and the delivery of consolidated results back to the CC. Unlike many existing GCS solutions, often tied to specific autopilots or lacking straightforward integration capabilities with higher-level command systems, our approach provides a flexible and application-agnostic layer. The capabilities of the system were validated in real-world scenarios, including automated tower and power line inspections. These tests demonstrated that tasks commanded by the CC via the GCS platform were executed automatically and efficiently, as expected.

**IEEE reference:** A. Poma, A. Sojo, I. Maza, and A. Ollero, "Ground Control Station for Multi-UAV Systems in Infrastructure Inspection and Environmental Monitoring Applications," *Journal of Intelligent & Robotic Systems*, vol. 111, no. 4, art. no. 109, 2025, doi: 10.1007/s10846-025-02312-6.

## 09. Development of an Integrated Digital Twin Framework for Online Monitoring and Anomaly Detection

| Field | Value |
|---|---|
| Pick | Alternative |
| Authors | Lauren Bailey, Jamie Coble, Xingang Zhao |
| Journal | International Journal of Prognostics and Health Management (vol. 17, no. 2) |
| Year | 2026 |
| Publisher | PHM Society |
| DOI | [10.36001/ijphm.2026.v17i2.5076](https://doi.org/10.36001/ijphm.2026.v17i2.5076) |
| ISSN | 2153-2648, 2153-2648 |
| Publisher page | https://doi.org/10.36001/ijphm.2026.v17i2.5076 |
| PDF source (where we downloaded it) | https://papers.phmsociety.org/index.php/ijphm/article/download/5076/3028 |
| Scopus journal page | https://www.scopus.com/sourceid/21100283367 |
| Scopus proof | indexed; CiteScore 2025 2.6; screenshots: [by title](../../verification/Journal_Scopus_Title/Aayush_Deshpande/09_Development_of_an_Integrated_Digital_Twin_Framework_for_Online_Monitoring_and_Anomaly_Detection.png), [by ISSN](../../verification/Journal_Scopus_ISSN/Aayush_Deshpande/09_Development_of_an_Integrated_Digital_Twin_Framework_for_Online_Monitoring_and_Anomaly_Detection.png), [paper on author profile](../../verification/Paper_Scopus/Aayush_Deshpande/09_Development_of_an_Integrated_Digital_Twin_Framework_for_Online_Monitoring_and_Anomaly_Detection.png) |
| Paper type | System |
| Length | 14 pages |
| PDF | [09_Development_of_an_Integrated_Digital_Twin_Framework_for_Online_Monitoring_and_Anomaly_Detection.pdf](09_Development_of_an_Integrated_Digital_Twin_Framework_for_Online_Monitoring_and_Anomaly_Detection.pdf) |

**What it does (plain words):** Integrated digital twin framework for online monitoring and anomaly detection (nuclear plant).

**Why it matters for ANUMAAN:** Twin platform with online detection.

**SIH-26054 item it supports:** A. DT core; anomaly detection.

**Abstract (from the publisher):** Digital Twins (DTs) are emerging as an important enabling technology in the nuclear field, as their development leverages the ongoing digitalization of nuclear systems and offers many advantages for optimizing nuclear operations. Nuclear DTs can be used for predictive maintenance, enhanced operations, improved scheduling, cradle-to-grave lifecycle management, decision support, and more. While the advantages are clear, continued DT development is needed, as many gaps remain, including technological and regulatory standardization, validation and verification, and digital-to-physical communication. To help close these gaps, a forced-water-flow experimental system at the University of Tennessee, Knoxville (UTK) was used to develop a complete, integrated DT, offering an end-to-end use case in the nuclear sector and related disciplines. For this work, a Long Short-Term Memory (LSTM) network was used for forecasting, and an interquartile range (IQR) LSTM hybrid method was used for anomaly detection. This was all interfaced with LabVIEW, enabling real-time data analysis and forecasting. A GUI was then created to provide the operator with a clear indication when a system anomaly is detected, enabling better insights during operation. The resulting platform demonstrates an end-to-end proof of concept for integrating data acquisition, machine learning-based forecasting and anomaly detection, and operator interaction within an experimental DT for various nuclear and related engineering systems.

**IEEE reference:** L. Bailey, J. Coble, and X. Zhao, "Development of an Integrated Digital Twin Framework for Online Monitoring and Anomaly Detection," *International Journal of Prognostics and Health Management*, vol. 17, no. 2, 2026, doi: 10.36001/ijphm.2026.v17i2.5076.

## 10. Generative AI in AI-Based Digital Twins for Fault Diagnosis for Predictive Maintenance in Industry 4.0/5.0

| Field | Value |
|---|---|
| Pick | Alternative |
| Authors | Emilia Mikołajewska, Dariusz Mikołajewski, Tadeusz Mikołajczyk, Tomasz Paczkowski |
| Journal | Applied Sciences (vol. 15, no. 6, art. 3166) |
| Year | 2025 |
| Publisher | MDPI AG |
| DOI | [10.3390/app15063166](https://doi.org/10.3390/app15063166) |
| ISSN | 2076-3417 |
| Publisher page | https://doi.org/10.3390/app15063166 |
| PDF source (where we downloaded it) | https://www.mdpi.com/2076-3417/15/6/3166/pdf?version=1741942373 |
| Scopus journal page | https://www.scopus.com/sourceid/21100829268 |
| Scopus proof | indexed; CiteScore 2025 6.1; screenshots: [by title](../../verification/Journal_Scopus_Title/Aayush_Deshpande/10_Generative_AI_in_AI_Based_Digital_Twins_for_Fault_Diagnosis_for_Predictive_Maintenance_in.png), [by ISSN](../../verification/Journal_Scopus_ISSN/Aayush_Deshpande/10_Generative_AI_in_AI_Based_Digital_Twins_for_Fault_Diagnosis_for_Predictive_Maintenance_in.png), [paper on author profile](../../verification/Paper_Scopus/Aayush_Deshpande/10_Generative_AI_in_AI_Based_Digital_Twins_for_Fault_Diagnosis_for_Predictive_Maintenance_in.png) |
| Paper type | Review |
| Length | 22 pages |
| PDF | [10_Generative_AI_in_AI_Based_Digital_Twins_for_Fault_Diagnosis_for_Predictive_Maintenance_in.pdf](10_Generative_AI_in_AI_Based_Digital_Twins_for_Fault_Diagnosis_for_Predictive_Maintenance_in.pdf) |

**What it does (plain words):** How generative AI is used inside AI digital twins for fault diagnosis and predictive maintenance.

**Why it matters for ANUMAAN:** Overall twin plus AI positioning.

**SIH-26054 item it supports:** DT plus AI/ML.

**Abstract (from the publisher):** Generative AI (GenAI) is revolutionizing digital twins (DTs) for fault diagnosis and predictive maintenance in Industry 4.0 and 5.0 by enabling real-time simulation, data augmentation, and improved anomaly detection. DTs, virtual replicas of physical systems, already use generative models to simulate various failure scenarios and rare events, improving system resilience and failure prediction accuracy. They create synthetic datasets that improve training quality while addressing data scarcity and data imbalance. The aim of this paper was to present the current state of the art and perspectives for using AI-based generative DTs for fault diagnosis for predictive maintenance in Industry 4.0/5.0. With GenAI, DTs enable proactive maintenance and minimize downtime, and their latest implementations combine multimodal sensor data to generate more realistic and actionable insights into system performance. This provides realistic operational profiles, identifying potential failure scenarios that traditional methods may miss. New perspectives in this area include the incorporation of Explainable AI (XAI) to increase transparency in decision-making and improve reliability in key industries such as manufacturing, energy, and healthcare. As Industry 5.0 emphasizes a human-centric approach, AI-based generative DT can seamlessly integrate with human operators to support collaboration and decision-making. The implementation of edge computing increases the scalability and real-time capabilities of DTs in smart factories and industrial Internet of Things (IoT) systems. Future advances may include federated learning to ensure data privacy while enabling data exchange between enterprises for fault diagnostics, and the evolution of GenAI alongside industrial systems, ensuring their long-term validity. However, challenges remain in managing computational complexity, ensuring data security, and addressing ethical issues during implementation.

**IEEE reference:** E. Mikołajewska, D. Mikołajewski, T. Mikołajczyk, and T. Paczkowski, "Generative AI in AI-Based Digital Twins for Fault Diagnosis for Predictive Maintenance in Industry 4.0/5.0," *Applied Sciences*, vol. 15, no. 6, art. no. 3166, 2025, doi: 10.3390/app15063166.

## 11. Generative and Predictive AI for digital twin systems in manufacturing

| Field | Value |
|---|---|
| Pick | Alternative |
| Authors | Dan Dai, Baixiang Zhao, Zhiwen Yu, Pasquale Franciosa, Dariusz Ceglarek |
| Journal | Frontiers in Artificial Intelligence (vol. 8, art. 1655470) |
| Year | 2025 |
| Publisher | Frontiers Media SA |
| DOI | [10.3389/frai.2025.1655470](https://doi.org/10.3389/frai.2025.1655470) |
| ISSN | 2624-8212 |
| Publisher page | https://doi.org/10.3389/frai.2025.1655470 |
| PDF source (where we downloaded it) | https://public-pages-files-2025.frontiersin.org/journals/artificial-intelligence/articles/10.3389/frai.2025.1655470/pdf |
| Scopus journal page | https://www.scopus.com/sourceid/21101062817 |
| Scopus proof | indexed; CiteScore 2025 8.0; screenshots: [by title](../../verification/Journal_Scopus_Title/Aayush_Deshpande/11_Generative_and_Predictive_AI_for_digital_twin_systems_in_manufacturing.png), [by ISSN](../../verification/Journal_Scopus_ISSN/Aayush_Deshpande/11_Generative_and_Predictive_AI_for_digital_twin_systems_in_manufacturing.png), [paper on author profile](../../verification/Paper_Scopus/Aayush_Deshpande/11_Generative_and_Predictive_AI_for_digital_twin_systems_in_manufacturing.png) |
| Paper type | System (partial) |
| Length | 13 pages |
| PDF | [11_Generative_and_Predictive_AI_for_digital_twin_systems_in_manufacturing.pdf](11_Generative_and_Predictive_AI_for_digital_twin_systems_in_manufacturing.pdf) |

**What it does (plain words):** Design of an AI-enabled digital twin with generative and predictive AI modules.

**Why it matters for ANUMAAN:** Twin platform architecture.

**SIH-26054 item it supports:** DT core; AI/ML layer.

**Abstract (from the publisher):** The integration of Artificial Intelligence (AI) and Digital Twin (DT) technology is reshaping modern manufacturing by enabling real-time monitoring, predictive maintenance, and intelligent process optimisation. This paper presents the design and partial implementation of an AI-enabled Digital Twin System (AI-DT) for manufacturing, focusing on the deployment of Generative AI (GAI) and Predictive AI (PAI) modules. The GAI component is used to augment training data, perform geometric inspection, and generate 3D virtual testing environments from multiview video input. Meanwhile, PAI leverages sensor data to enable proactive defect detection and predictive quality analysis in welding processes. These integrated capabilities significantly enhance the system's ability to anticipate issues and support decision-making. While the framework also envisions incorporating Explainable AI (EAI), Context-Aware AI (CAI), and Agentic AI (AAI) for future extensions, the current work establishes a robust foundation for scalable, intelligent digital twin systems in smart manufacturing. Our findings contribute toward improving operational efficiency, quality assurance, and early-stage digital-physical convergence.

**IEEE reference:** D. Dai, B. Zhao, Z. Yu, P. Franciosa, and D. Ceglarek, "Generative and Predictive AI for digital twin systems in manufacturing," *Frontiers in Artificial Intelligence*, vol. 8, art. no. 1655470, 2025, doi: 10.3389/frai.2025.1655470.

## 12. Real-Time Gas Path Fault Diagnosis for Aeroengines Based on Enhanced State-Space Modeling and State Tracking

| Field | Value |
|---|---|
| Pick | Alternative |
| Authors | Siyan Cao, Hongfu Zuo, Xincan Zhao, Chunyi Xia |
| Journal | Aerospace (vol. 12, no. 7, art. 588) |
| Year | 2025 |
| Publisher | MDPI AG |
| DOI | [10.3390/aerospace12070588](https://doi.org/10.3390/aerospace12070588) |
| ISSN | 2226-4310 |
| Publisher page | https://doi.org/10.3390/aerospace12070588 |
| PDF source (where we downloaded it) | https://www.mdpi.com/2226-4310/12/7/588/pdf?version=1751197317 |
| Scopus journal page | https://www.scopus.com/sourceid/21100853739 |
| Scopus proof | indexed; CiteScore 2025 4.8; screenshots: [by title](../../verification/Journal_Scopus_Title/Aayush_Deshpande/12_Real_Time_Gas_Path_Fault_Diagnosis_for_Aeroengines_Based_on_Enhanced_State_Space_Modeling.png), [by ISSN](../../verification/Journal_Scopus_ISSN/Aayush_Deshpande/12_Real_Time_Gas_Path_Fault_Diagnosis_for_Aeroengines_Based_on_Enhanced_State_Space_Modeling.png) |
| Paper type | Method |
| Length | 39 pages |
| PDF | [12_Real_Time_Gas_Path_Fault_Diagnosis_for_Aeroengines_Based_on_Enhanced_State_Space_Modeling.pdf](12_Real_Time_Gas_Path_Fault_Diagnosis_for_Aeroengines_Based_on_Enhanced_State_Space_Modeling.pdf) |

**What it does (plain words):** Real-time aero-engine gas-path diagnosis with state tracking on a thermodynamic engine model.

**Why it matters for ANUMAAN:** Kalman-style state tracking (UKF).

**SIH-26054 item it supports:** Physics-informed modelling.

**Abstract (from the publisher):** Failures in gas path components pose significant risks to aeroengine performance and safety. Traditional fault diagnosis methods often require extensive data and struggle with real-time applications. This study addresses these critical limitations in traditional studies through physics-informed modeling and adaptive estimation. A nonlinear component-level model of the JT9D engine is developed through aero-thermodynamic governing equations, enhanced by a dual-loop iterative cycle combining Newton–Raphson steady-state resolution with integration-based dynamic convergence. An augmented state-space model that linearizes nonlinear dynamic models while incorporating gas path health characteristics as control inputs is novelly proposed, supported by similarity-criterion normalization to mitigate matrix ill-conditioning. A hybrid identification algorithm is proposed, synergizing partial derivative analysis with least squares fitting, which uniquely combines non-iterative perturbation advantages with high-precision least squares. This paper proposes a novel enhanced Kalman filter through integral compensation and three-dimensional interpolation, enabling real-time parameter updates across flight envelopes. The experimental results demonstrate a 0.714–2.953% RMSE in fault diagnosis performance, a 3.619% accuracy enhancement over traditional sliding mode observer algorithms, and 2.11 s reduction in settling time, eliminating noise accumulation. The model maintains dynamic trend consistency and steady-state accuracy with errors of 0.482–0.039%. This work shows marked improvements in temporal resolution, diagnostic accuracy, and flight envelope adaptability compared to conventional approaches.

**IEEE reference:** S. Cao, H. Zuo, X. Zhao, and C. Xia, "Real-Time Gas Path Fault Diagnosis for Aeroengines Based on Enhanced State-Space Modeling and State Tracking," *Aerospace*, vol. 12, no. 7, art. no. 588, 2025, doi: 10.3390/aerospace12070588.
