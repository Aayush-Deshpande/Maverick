# Aayush Deshpande (RBT24CB045): paper list

**Module:** M1 Digital Twin and Fly-Inspired AI  
**Seminar topic:** Digital Twins and Brain-Inspired AI for UAV Engine Monitoring  
**Question:** What should a healthy engine look like right now?

01 to 05 are the main papers, one slide each. 06 to 08 are mentioned briefly. The others belong to the same topic in our survey.

## Summary

| # | Role | Title | Authors | Journal | Ref. | File |
|---|---|---|---|---|---|---|
| 01 | main paper | A probabilistic graphical model foundation for enabling predictive digital twins at scale | Kapteyn et al. 2021 | Nature Computational Science | [1] | [PDF](01_A_probabilistic_graphical_model_foundation_for_enabling_predictive_digital_twins_at_scal.pdf) |
| 02 | main paper | An intelligent fault diagnosis method for general aviation aircraft based on multi-fidelity digital twin with LLM-driven multi-agent calibration and hybrid-provenance failure-mode knowledge injection | Wei et al. 2026 | Chinese Journal of Aeronautics | [8] | [PDF](02_An_intelligent_fault_diagnosis_method_for_general_aviation_aircraft_based_on_multi_fidel.pdf) |
| 03 | main paper | Virtual sensing-enabled digital twin framework for real-time monitoring of nuclear systems leveraging deep neural operators | Hossain et al. 2025 | npj Materials Degradation | [15] | [PDF](03_Virtual_sensing_enabled_digital_twin_framework_for_real_time_monitoring_of_nuclear_syste.pdf) |
| 04 | main paper | Magnetic control of tokamak plasmas through deep reinforcement learning | Degrave et al. 2022 | Nature | [42] | [PDF](04_Magnetic_control_of_tokamak_plasmas_through_deep_reinforcement_learning.pdf) |
| 05 | main paper | A neural data structure for novelty detection | Dasgupta et al. 2018 | Proceedings of the National Academy of Sciences | [34] | [PDF](05_A_neural_data_structure_for_novelty_detection.pdf) |
| 06 | also used | Whole-body physics simulation of fruit fly locomotion | Vaxenburg et al. 2025 | Nature | [32] | [PDF](06_Whole_body_physics_simulation_of_fruit_fly_locomotion.pdf) |
| 07 | also used | Edge-Based Real-Time Fault Detection in UAV Systems via B-Spline Telemetry Reconstruction and Lightweight Hybrid AI | Reis and Reis 2025 | Sensors | [13] | [PDF](07_Edge_Based_Real_Time_Fault_Detection_in_UAV_Systems_via_B_Spline_Telemetry_Reconstructio.pdf) |
| 08 | also used | Life prediction and health assessment of aero-engine gas path using digital twin and deep learning | Wu et al. 2025 | Complex & Intelligent Systems | [17] | [PDF](08_Life_prediction_and_health_assessment_of_aero_engine_gas_path_using_digital_twin_and_dee.pdf) |
| 09 | same topic | Hardware–Software Co-Optimized Lightweight Real-Time CAN Intrusion Detection and Prevention System for ECUs | Jang et al. 2026 | Electronics | [12] | [PDF](09_Hardware_Software_Co_Optimized_Lightweight_Real_Time_CAN_Intrusion_Detection_and_Prevent.pdf) |
| 10 | same topic | A neural algorithm for a fundamental computing problem | Dasgupta et al. 2017 | Science | [33] | [PDF](10_A_neural_algorithm_for_a_fundamental_computing_problem.pdf) |
| 11 | same topic | Cognitive Supervisory Control with LLM Reasoning Agent for Fault-Tolerant Process Systems: A Digital Twin Perspective | Papacharalampopoulos et al. 2026 | Processes | [62] | [PDF](11_Cognitive_Supervisory_Control_with_LLM_Reasoning_Agent_for_Fault_Tolerant_Process_System.pdf) |
| 12 | same topic | Fault Diagnosis and Prognosis of Satellites and Unmanned Aerial Vehicles: A Review | Hedayati et al. 2024 | Applied Sciences | [4] | [PDF](12_Fault_Diagnosis_and_Prognosis_of_Satellites_and_Unmanned_Aerial_Vehicles_A_Review.pdf) |
| 13 | same topic | Integrating Digital Twins, Data Management and Artificial Intelligence for Predictive Maintenance in Aviation: A Comprehensive Review | Mehdipour et al. 2026 | Digital Twins and Applications | [5] | not on disk |

## 01. A probabilistic graphical model foundation for enabling predictive digital twins at scale

| Field | Value |
|---|---|
| Role | main paper |
| Authors and year | Kapteyn et al. 2021 |
| Journal | Nature Computational Science |
| Link | https://doi.org/10.1038/s43588-021-00069-0 |
| Survey reference | [1] |
| Length | 16 pages |

**What it does:** The twin of a real UAV updates itself with probability and advises gentler turns when the wing is damaged.

**Why it matters for ANUMAAN:** Gives the definition we use: one twin per machine, updated by its readings.

## 02. An intelligent fault diagnosis method for general aviation aircraft based on multi-fidelity digital twin with LLM-driven multi-agent calibration and hybrid-provenance failure-mode knowledge injection

| Field | Value |
|---|---|
| Role | main paper |
| Authors and year | Wei et al. 2026 |
| Journal | Chinese Journal of Aeronautics |
| Link | https://doi.org/10.1016/j.cja.2026.104600 |
| Survey reference | [8] |
| Length | 18 pages |

**What it does:** The digital twin of a light aircraft simulates 19 engine faults. A network names them, and a language model writes the report.

**Why it matters for ANUMAAN:** Closest to our method: compare with a twin, then diagnose the difference. Read in the manuscript version.

## 03. Virtual sensing-enabled digital twin framework for real-time monitoring of nuclear systems leveraging deep neural operators

| Field | Value |
|---|---|
| Role | main paper |
| Authors and year | Hossain et al. 2025 |
| Journal | npj Materials Degradation |
| Link | https://doi.org/10.1038/s41529-025-00557-y |
| Survey reference | [15] |
| Length | 14 pages |

**What it does:** A deep neural network estimates values at places where no sensor can be mounted.

**Why it matters for ANUMAAN:** Our twin also estimates values that no sensor measures.

## 04. Magnetic control of tokamak plasmas through deep reinforcement learning

| Field | Value |
|---|---|
| Role | main paper |
| Authors and year | Degrave et al. 2022 |
| Journal | Nature |
| Link | https://doi.org/10.1038/s41586-021-04301-9 |
| Survey reference | [42] |
| Length | 20 pages |

**What it does:** Google DeepMind trained a controller only in simulation, and it then controlled a real fusion reactor.

**Why it matters for ANUMAAN:** Our AI also learns in simulation first. This is the best example that it can work on a real machine.

## 05. A neural data structure for novelty detection

| Field | Value |
|---|---|
| Role | main paper |
| Authors and year | Dasgupta et al. 2018 |
| Journal | Proceedings of the National Academy of Sciences |
| Link | https://doi.org/10.1073/pnas.1814448115 |
| Survey reference | [34] |
| Length | 6 pages |

**What it does:** How the brain of a fruit fly notices a new smell, the idea behind our fly-inspired detector.

**Why it matters for ANUMAAN:** The idea behind the fly-inspired memory in our detector.

## 06. Whole-body physics simulation of fruit fly locomotion

| Field | Value |
|---|---|
| Role | also used |
| Authors and year | Vaxenburg et al. 2025 |
| Journal | Nature |
| Link | https://doi.org/10.1038/s41586-025-09029-4 |
| Survey reference | [32] |
| Length | 24 pages |

**What it does:** Janelia and Google DeepMind build a virtual fruit fly that walks and flies.

**Why it matters for ANUMAAN:** Background for the fly idea. It is about movement, not detection.

## 07. Edge-Based Real-Time Fault Detection in UAV Systems via B-Spline Telemetry Reconstruction and Lightweight Hybrid AI

| Field | Value |
|---|---|
| Role | also used |
| Authors and year | Reis and Reis 2025 |
| Journal | Sensors |
| Link | https://doi.org/10.3390/s25164944 |
| Survey reference | [13] |
| Length | 19 pages |

**What it does:** Repairs late and missing UAV readings with a smooth curve and looks for faults on a small computer.

**Why it matters for ANUMAAN:** We also estimate missing readings, and we keep the gap visible.

## 08. Life prediction and health assessment of aero-engine gas path using digital twin and deep learning

| Field | Value |
|---|---|
| Role | also used |
| Authors and year | Wu et al. 2025 |
| Journal | Complex & Intelligent Systems |
| Link | https://doi.org/10.1007/s40747-025-02027-z |
| Survey reference | [17] |
| Length | 21 pages |

**What it does:** Predicts the life of a simulated jet engine and colours a 3D engine by its condition.

**Why it matters for ANUMAAN:** Our 3D twin also lights the affected part.

## 09. Hardware–Software Co-Optimized Lightweight Real-Time CAN Intrusion Detection and Prevention System for ECUs

| Field | Value |
|---|---|
| Role | same topic |
| Authors and year | Jang et al. 2026 |
| Journal | Electronics |
| Link | https://doi.org/10.3390/electronics15102108 |
| Survey reference | [12] |
| Length | 26 pages |

**What it does:** A tiny neural network finds fake messages on the CAN bus within microseconds.

**Why it matters for ANUMAAN:** Our engine link also uses the CAN bus.

## 10. A neural algorithm for a fundamental computing problem

| Field | Value |
|---|---|
| Role | same topic |
| Authors and year | Dasgupta et al. 2017 |
| Journal | Science |
| Link | https://doi.org/10.1126/science.aam9868 |
| Survey reference | [33] |
| Length | 19 pages |

**What it does:** Turns a smell into a sparse fingerprint, as the fruit fly does (FlyHash).

**Why it matters for ANUMAAN:** The basis of our fly-inspired detector.

## 11. Cognitive Supervisory Control with LLM Reasoning Agent for Fault-Tolerant Process Systems: A Digital Twin Perspective

| Field | Value |
|---|---|
| Role | same topic |
| Authors and year | Papacharalampopoulos et al. 2026 |
| Journal | Processes |
| Link | https://doi.org/10.3390/pr14142298 |
| Survey reference | [62] |
| Length | 31 pages |

**What it does:** An LLM agent works beside the digital twin of a simulated plant and writes the record of each action.

**Why it matters for ANUMAAN:** Control was the same with and without the LLM, so the AI may explain and need not decide.

## 12. Fault Diagnosis and Prognosis of Satellites and Unmanned Aerial Vehicles: A Review

| Field | Value |
|---|---|
| Role | same topic |
| Authors and year | Hedayati et al. 2024 |
| Journal | Applied Sciences |
| Link | https://doi.org/10.3390/app14209487 |
| Survey reference | [4] |
| Length | 42 pages |

**What it does:** Review of fault diagnosis for satellites and UAVs.

**Why it matters for ANUMAAN:** Shows that engines of UAVs are hardly covered.

## 13. Integrating Digital Twins, Data Management and Artificial Intelligence for Predictive Maintenance in Aviation: A Comprehensive Review

| Field | Value |
|---|---|
| Role | same topic |
| Authors and year | Mehdipour et al. 2026 |
| Journal | Digital Twins and Applications |
| Link | https://doi.org/10.1049/dgt2.70029 |
| Survey reference | [5] |
| Length | PDF not on disk |

**What it does:** Review of digital twins and AI for aviation maintenance. Only the abstract was available.

**Why it matters for ANUMAAN:** Background for the twin part.
