# Research allocation across the four members

Each member presents five papers in detail, one slide each. The other 44 papers of the survey go on one or two "Further papers used" slides, each with the member whose topic it fits. Ref. is the number in the survey.

| Module | Member | PRN | Seminar topic | Question |
|---|---|---|---|---|
| M1 Digital Twin and Fly-Inspired AI | Aayush Deshpande | RBT24CB045 | Digital Twins and Brain-Inspired AI for UAV Engine Monitoring | What should a healthy engine look like right now? |
| M2 Anomaly Detection | Prasad Bhalerao | RBT24CB026 | Machine Learning for Engine Anomaly Detection and Reliable Alarms | Is this difference real, and when should an alarm sound? |
| M3 Fault Diagnosis and AI Assistant | Krushna Bade | RBT24CB002 | Explainable Fault Diagnosis and AI Maintenance Assistants | What is the likely cause, and can the explanation be trusted? |
| M4 Remaining Life and Decision | Suyash Deshmukh | RBT24CB022 | Remaining Useful Life Prediction and Maintenance Planning | How long will it last, and what should be done? |

## M1 Digital Twin and Fly-Inspired AI (Aayush Deshpande)

| # | Paper | Ref. | What to say in one line |
|---|---|---|---|
| 1 | Kapteyn et al. 2021, *A probabilistic graphical model foundation for enabling predictive digital twins at scale* | [1] | The twin of a real UAV updates itself with probability and advises gentler turns when the wing is damaged |
| 2 | Wei et al. 2026, *An intelligent fault diagnosis method for general aviation aircraft based on multi-fidelity digital twin with LLM-driven multi-agent calibration and hybrid-provenance failure-mode knowledge injection* | [8] | The digital twin of a light aircraft simulates 19 engine faults. A network names them, and a language model writes the report |
| 3 | Hossain et al. 2025, *Virtual sensing-enabled digital twin framework for real-time monitoring of nuclear systems leveraging deep neural operators* | [15] | A deep neural network estimates values at places where no sensor can be mounted |
| 4 | Degrave et al. 2022, *Magnetic control of tokamak plasmas through deep reinforcement learning* | [42] | Google DeepMind trained a controller only in simulation, and it then controlled a real fusion reactor |
| 5 | Dasgupta et al. 2018, *A neural data structure for novelty detection* | [34] | How the brain of a fruit fly notices a new smell, the idea behind our fly-inspired detector |

**Further papers used (8):**

- [4] Hedayati et al. 2024, Fault Diagnosis and Prognosis of Satellites and Unmanned Aerial Vehicles: A Review
- [5] Mehdipour et al. 2026, Integrating Digital Twins, Data Management and Artificial Intelligence for Predictive Maintenance in Aviation: A Comprehensive Review
- [12] Jang et al. 2026, Hardware–Software Co-Optimized Lightweight Real-Time CAN Intrusion Detection and Prevention System for ECUs
- [13] Reis and Reis 2025, Edge-Based Real-Time Fault Detection in UAV Systems via B-Spline Telemetry Reconstruction and Lightweight Hybrid AI
- [17] Wu et al. 2025, Life prediction and health assessment of aero-engine gas path using digital twin and deep learning
- [32] Vaxenburg et al. 2025, Whole-body physics simulation of fruit fly locomotion
- [33] Dasgupta et al. 2017, A neural algorithm for a fundamental computing problem
- [62] Papacharalampopoulos et al. 2026, Cognitive Supervisory Control with LLM Reasoning Agent for Fault-Tolerant Process Systems: A Digital Twin Perspective

## M2 Anomaly Detection (Prasad Bhalerao)

| # | Paper | Ref. | What to say in one line |
|---|---|---|---|
| 1 | Erdem et al. 2026, *Machine Learning Baselines of Engine Fuel Flow and Exhaust Gas Temperature Validated on Unseen Boeing 747-400F Flights* | [20] | Seven models predict the normal fuel flow and exhaust temperature of real Boeing 747 flights |
| 2 | Hartwell et al. 2024, *Distributed digital twins for health monitoring: resource constrained aero-engine fleet management* | [18] | A neural network twin on a real jet engine found signs of a fault six flights early |
| 3 | Khattak et al. 2024, *Multi-modal LSTM network for anomaly prediction in piston engine aircraft* | [26] | An LSTM predicts the temperatures of a piston aircraft engine 120 seconds ahead |
| 4 | Yan et al. 2026, *A Physics-Guided Spatio-Temporal Attention Graph Network for Unsupervised Aircraft Engine Anomaly Detection* | [28] | A graph network that knows engine physics. Its score fell from 0.994 in simulation to 0.855 on real airline data |
| 5 | Sezgin 2026, *Federated Flight Anomaly Detection with Self-Supervised Forecasting: A Flight-Disjoint Evaluation* | [27] | Federated learning on UAV flights. Waiting half a second cut false alarms from 66 to about 8 per hour |

**Further papers used (13):**

- [2] Yang et al. 2024, Deep Learning-Assisted Unmanned Aerial Vehicle Flight Data Anomaly Detection: A Review
- [3] Wang et al. 2026, Flight Data Anomaly Detection for General Aviation: Evidence Requirements for Performance Degradation Assessment and Continuing Airworthiness-A Review
- [19] Simon and Rinehart 2014, A Model-Based Anomaly Detection Approach for Analyzing Streaming Aircraft Engine Measurement Data
- [24] Grigore-Müler and Costea 2026, Hybrid Deep Learning and Decision-Logic Framework for Predictive Health Monitoring of General Aviation Aircraft
- [25] Hochreiter and Schmidhuber 1997, Long Short-Term Memory
- [29] Jasra et al. 2025, A Comparative Study of Unsupervised Deep Learning Methods for Anomaly Detection in Flight Data
- [30] Yassine et al. 2026, On Cost-Effectiveness of Language Models for Time Series Anomaly Detection
- [31] Upadrashta and Wijaya 2025, AI/ML Based Anomaly Detection and Fault Diagnosis of Turbocharged Marine Diesel Engines: Experimental Study on Engine of an Operational Vessel
- [36] Bates et al. 2023, Testing for outliers with conformal p-values
- [37] Mudasir et al. 2026, RBC-AD: conformal anomaly detection with explicit false-alarm control for the Tennessee Eastman Process
- [38] Nogueira et al. 2026, Anomaly Detection in Wind Turbines: Persistence-Based Alarm Confirmation for False-Alarm Mitigation and Detection-Latency Trade-Offs
- [39] Hundman et al. 2018, Detecting Spacecraft Anomalies Using LSTMs and Nonparametric Dynamic Thresholding
- [40] Kim et al. 2022, Towards a Rigorous Evaluation of Time-Series Anomaly Detection

## M3 Fault Diagnosis and AI Assistant (Krushna Bade)

| # | Paper | Ref. | What to say in one line |
|---|---|---|---|
| 1 | Phoulady and Phoulady 2026, *Retrospective Detection and Temporal Localization of Sensor-Fault and Valve-Sticking Signatures in Piston Aircraft Flight Logs* | [16] | Is it the sensor or the engine? Searches more than 30,000 real piston aircraft flight logs |
| 2 | Li et al. 2024, *Research on a Small-Sample Fault Diagnosis Method for UAV Engines Based on an MSSST and ACS-BPNN Optimized Deep Convolutional Network* | [10] | A network that learned from photos names the faults of a real UAV engine from its vibration |
| 3 | Karhinen et al. 2026, *Data-driven torsional vibration-based fault diagnosis of large internal combustion engines without real fault data* | [44] | Learned faults only from simulation, then rose from 58 to 100 % on a real engine once its healthy data was added. One real fault tested |
| 4 | Xie et al. 2025, *An intelligent guided troubleshooting method for aircraft based on HybirdRAG* | [57] | An assistant that searches a knowledge graph and documents. Unsupported content fell from 35 to 17 % |
| 5 | Fahim et al. 2026, *Bearing Fault Diagnosis with Tool-Augmented LLM Agents: A Rule-Verified Multi-Agent System for Collaborative Manufacturing* | [63] | AI agents checked by fixed rules. 79 of 100 reports still had at least one false statement |

**Further papers used (17):**

- [6] Nie et al. 2026, A Review of Fault Diagnosis Methods: From Traditional Machine Learning to Large Language Model Fusion Paradigm
- [7] Di Maggio 2025, Toward Autonomous LLM-Based AI Agents for Predictive Maintenance: State of the Art, Challenges, and Future Perspectives
- [9] Heddoub et al. 2026, Class-conditional conformal prediction with discriminant-analysis backbones for reliable open-set fault diagnosis in safety-critical industrial systems
- [21] Shen et al. 2024, Measuring Domain Shift in Vibration Signals to Improve Cross-Domain Diagnosis of Piston Aero Engine Faults
- [22] Yang et al. 2023, Acoustic emission-based intelligent identification of piston aero-engine ignition advance angle anomalies
- [35] Aslan and Altinors 2026, Acoustic Fault Diagnosis in UAV Propulsion Systems Using GA-Optimized Bio-Inspired Liquid Neural Networks
- [41] Karkadakattil 2026, Physics-Informed Telemetry Simulation and Shap-Based Explainable Machine Learning for Multi-Sensor UAV Fault Diagnosis
- [43] Kiakojouri and Wang 2025, A Generalized Convolutional Neural Network Model Trained on Simulated Data for Fault Diagnosis in a Wide Range of Bearing Designs
- [45] Yuan et al. 2026, Improved bayesian network with graph attention and prior algorithm for aircraft engine fault root cause analysis
- [46] Lundberg and Lee 2017, A Unified Approach to Interpreting Model Predictions
- [48] Rudin 2019, Stop explaining black box machine learning models for high stakes decisions and use interpretable models instead
- [56] Lewis et al. 2020, Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks
- [58] Zhu et al. 2026, A Digital-Twin-Based and RAG-Based LLM Agent Framework for Intelligent Bearing Diagnosis and Maintenance
- [59] Yao et al. 2023, ReAct: Synergizing Reasoning and Acting in Language Models
- [60] Di Maggio 2026, Predictive Maintenance MCP: An Open-Source Framework for Bridging Large Language Models and Industrial Condition Monitoring via the Model Context Protocol
- [61] Maione et al. 2026, Agentic AI for autonomous condition monitoring and predictive maintenance of marine vessels
- [64] Galitsky and Rybalov 2026, Neuro-Symbolic Verification for Preventing LLM Hallucinations in Process Control

## M4 Remaining Life and Decision (Suyash Deshmukh)

| # | Paper | Ref. | What to say in one line |
|---|---|---|---|
| 1 | Özcan 2025, *Interpretable ensemble remaining useful life prediction enables dynamic maintenance scheduling for aircraft engines* | [47] | The same model is wrong by about 5 flights in the usual test and by about 85 in a strict one |
| 2 | Lang et al. 2026, *Multi-Sensor Ensembles With Uncertainty-Adaptive Conformal Calibration for Aero-Engine Remaining Useful Life Prediction* | [49] | Mamba models with calibrated ranges. A standard 80 % range held only 35 % of the values for one engine |
| 3 | Tang 2026, *A deep learning framework for remaining useful life prediction of turbofan engines with partial sensor failure* | [14] | A generative network rebuilds the data of a failed sensor before the remaining life is predicted |
| 4 | He et al. 2026, *A Multi-Sensor Fusion-Based Remaining Useful Life Prediction Model for UAV Engines* | [11] | A real UAV engine run for about 82 hours until it wore out. The closest study to our project |
| 5 | Xue et al. 2025, *Predictive maintenance programs for aircraft engines based on remaining useful life prediction* | [53] | A Transformer and an LSTM predict the remaining life, and the cheapest moment for maintenance is calculated |

**Further papers used (6):**

- [23] Arias Chao et al. 2021, Aircraft Engine Run-to-Failure Dataset under Real Flight Conditions for Prognostics and Diagnostics
- [50] Wang et al. 2026, Bearing Remaining Useful Life Prediction and Maintenance Decision Support Using a Large Language Model
- [51] Jiang et al. 2026, Health Status Assessment of Unmanned Aerial Vehicle Engine Based on AHP Enhancement and Multimodal Fusion
- [52] Diao et al. 2026, Turbofan Engine Remaining Useful Life Prediction with Reliable Prediction Intervals via LSTM-Based Quantile Regression and Conformal Calibration
- [54] He et al. 2025, Optimal Imperfect Predictive Maintenance Based on Interval Remaining Useful Life Prediction
- [55] Faizanbasha A. and Rizwan 2025, Deep learning-stochastic ensemble for RUL prediction and predictive maintenance with dynamic mission abort policies
