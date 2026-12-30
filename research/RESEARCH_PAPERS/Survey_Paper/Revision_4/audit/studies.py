# -*- coding: utf-8 -*-
"""The 81 application studies: key | group | origin | method class | data | method | reported result | limitation.
Keys vN are the reference numbers of version 3, other keys are in KEY. Origin: P aviation piston engine, C other combustion engine, T gas turbine with real data, S simulated gas turbine, U UAV or aircraft, O other field."""
KEY = {"Urban": "10.2514/3.60240", "Patton": "10.2514/3.11413", "Kob03": "10.1115/gt2003-38550", "Kob07": "10.1115/1.2718572", "Meskin": "10.1109/tcst.2011.2177981", "Pour": "10.1109/tcst.2015.2480003", "Helm": "10.1109/tie.2012.2193855", "LiC": "10.2514/1.j055201", "Zacc": "10.1115/gt2018-76414", "WangDT": "10.3390/aerospace10090789",
       "Fu": "10.1016/j.cja.2018.12.011", "Basora": "10.3390/aerospace8040103", "KimD": "10.3390/s21155200", "ALFA": "10.1177/0278364920966642", "Feng": "10.3390/drones9060408", "YangRL": "10.1109/tii.2026.3758264", "Fan": "10.1109/phm.2017.8079278",
       "Lee95": "10.4271/950003", "Ahmed": "10.1109/tvt.2014.2317736", "ChenR": "10.1016/j.ymssp.2015.02.027", "Jaf": "10.1016/j.measurement.2018.04.062", "Qin": "10.1049/cit2.12170", "ZhangD": "10.1016/j.measurement.2024.114338", "JiangD": "10.1038/s41598-021-04545-5", "Gu": "10.21595/jve.2022.22479", "Fen21": "10.3390/machines9120337", "Xu": "10.1109/jsen.2024.3400249",
       "Saxena": "10.1109/phm.2008.4711414", "Baoan": "10.1109/icemi.2009.5274711", "YuanM": "10.1109/aus.2016.7748035", "Listou": "10.1016/j.ress.2018.11.027", "Hu": "10.1109/tcyb.2021.3124838", "ChenPI": "10.1109/tim.2021.3126006", "WangG": "10.1109/tim.2023.3322481", "Wan": "10.1109/tr.2026.3686412", "Pater": "10.1016/j.ress.2022.108341", "LeeRL": "10.1016/j.ress.2022.108908",
       "Tumer": "10.2514/6.1999-2528", "Tahan": "10.1016/j.apenergy.2017.04.048", "Fen19": "10.3390/aerospace6070083", "Youssef": "10.1016/j.ifacol.2024.07.193", "Jardine": "10.1016/j.ymssp.2005.09.012", "Tuegel": "10.1155/2011/154798"}
S = [l.split(" | ") for l in """
Urban | A | T | Physical model | Turbine engine programs | Gas path analysis: readings linked to component condition | Single and multiple faults isolated with their severity | Needs an accurate thermodynamic model
Patton | A | S | Physical model | Jet engine simulation, 17th order | Observer made insensitive to modeling errors | Small, slowly growing sensor faults detected | Linear model, simulation only
Kob03 | A | S | Kalman filter | Nonlinear engine simulation, new and aged | Bank of Kalman filters, one per fault hypothesis | Sensor and actuator faults isolated during cruise | Every fault needs its own filter
Kob07 | A | S | Kalman filter | Engine simulation, cruise | Hybrid Kalman filter with updated healthy baseline | Sensor fault detection kept while the engine ages | Cruise phase only, simulation
Meskin | A | S | Kalman filter | Dual-spool jet engine simulation | Multiple models with probabilities | Single and concurrent faults isolated under noise | Linear models at fixed operating points
Pour | A | S | Kalman filter | Gas turbine simulation, several flight modes | Multiple hybrid Kalman filters | Faster detection and fewer false alarms than linear, extended, unscented and cubature filters | Simulation only
v19 | A | T | Physical model | Engine test runs | Engine model and residuals | Bleed-valve faults found without false alarms | Threshold set by hand
Helm | A | C | Kalman filter | Combustion engine test bed and simulation | Parametric Kalman filter, two filters per cylinder | Misfire recognized early in the combustion phase | Needs test-bed measurements
LiC | A | U | Probabilistic twin | Aircraft wing, fatigue crack example | Dynamic Bayesian network with particle filter | Crack growth tracked and predicted with uncertainty | Structure, no engine
v1 | A | U | Probabilistic twin | UAV wing tests, simulated damage in flight | Probabilistic graphical model | Updated state guides the next maneuver | No engine, damage simulated
Zacc | A | S | Physical model | Simulated turbofan fleet | Limit check, then detection and isolation per engine | Physical and learned methods compared for a fleet | Simulated engines and sensor noise
WangDT | A | S | Hybrid twin | Component-level engine model | Physical model fused with boosted trees | Reading error 0.125 %, diagnosis accuracy 98.6 % | Model data
v18 | A | T | Learned twin | Gas turbine signals, real and synthetic | Network ensemble on the engine computer | Known in-flight fault found, only surprising data sent | One engine family
v20 | A | T | Learned twin | Four airline flights, healthy | Seven regression models | Fuel flow error 48.0 kg/h (random split), 115.1 kg/h (unseen flight) | Four aircraft, one route
v13 | A | U | Signal repair | UAV logs with added faults | Spline repair with a small detector | Repair and detection run on board | Synthetic faults
v15 | A | O | Learned twin | Simulated nuclear plant | Operator network as virtual sensor | Estimates quantities where no sensor fits | Other field, simulation
v24 | B | U | Autoencoder | Simulated light aircraft | Autoencoder, isolation forest, one-class SVM, rules | All mark about 1 % of healthy time steps | Not compared on faults
Fu | B | T | Autoencoder | Real airline ACARS messages | Grouped denoising autoencoder | Better fault detection than compared methods, low cost | Fault cases not described in the abstract
Basora | B | U | Autoencoder | Cooling units of an airline fleet | Several autoencoders, health indicator | High scores match failures in the maintenance log | Aircraft system, no engine
v31 | B | C | Autoencoder | Turbocharged ship diesel, induced faults | Stacked autoencoder | One fault found almost always, another with 75 % balanced accuracy | One engine
KimD | B | C | Autoencoder | Cargo ship main engine, 10 months | Unsupervised detector with SHAP | Sensor contributions group the anomalies | No fault labels mentioned
v26 | B | P | Forecasting | Recorded piston aircraft flights | Two-branch LSTM, 120 s ahead | Head temperature error one fifth of a decision tree | Event defined by a limit
v27 | B | U | Forecasting | 47 UAV flights with induced failures | Federated LSTM | False alarms 66 to 8 per hour with 0.5 s waiting | Short healthy flight time
v39 | B | O | Forecasting | Spacecraft telemetry | LSTM with dynamic threshold | Correct alarms 49 % to 88 % after pruning | Other field
v37 | B | O | Forecasting | Simulated chemical plant | Convolutional forecaster, conformal limit | False alarms 3.6 % to 34.3 % in unseen healthy operation | Other field
v28 | B | S | Graph network | Simulated turbofans and airline data | Graph attention with engine physics | F1 0.994 (simulation), 0.855 (airline) | Few abnormal flights
Feng | B | U | Graph network | ALFA flights | Causality-enhanced graph attention | Higher precision, recall and F1 than compared methods | Sudden failures only
YangRL | B | U | Adaptive limit | Simulated and real UAV data | Gaussian network, limit set by reinforcement learning | Fewer false alarms, early anomalies kept | Engine faults not mentioned
v29 | B | U | Forecasting | Airline flights, judged by experts | LSTM, convolution, Transformer | LSTM with attention preferred | No engine faults
Fan | B | U | Classical ML | UAV engine telemetry | Particle filter, k-means, small network | Typical fault modes modeled | No test values in the abstract
ALFA | B | U | Data set | 47 UAV flights, 23 sudden engine failures | Public data with evaluation tools | 66 min normal and 13 min faulty flight | Small UAV, sudden faults
v38 | B | O | Alarm rule | Wind turbines | Four detectors with waiting time | Waiting removes alarms but hides weak faults | Other field
Lee95 | C | C | Physical model | Spark ignition car engine | Ionization current at the spark plug | Combustion observed directly in each cylinder | Extra hardware
Ahmed | C | C | Classical ML | Four-stroke gasoline engine | Crank-angle vibration, neural network trained by filters | Piston, tensioner and valve train faults classified | Known faults of one test engine
ChenR | C | C | Simulation to real | Simulated misfires, real test rig | Neural networks trained on simulation only | Real misfire located and graded | Misfire only
Jaf | C | C | Classical ML | Car engine, four vibration sensors | Spectrum features with ANN, SVM, kNN | Misfire and valve clearance recognized | One car engine
Gu | C | C | Classical ML | Small piston engine | Mode decomposition and SVM | Carbon deposits: 98.33 % (pressure), 99.17 % (vibration) | One fault type
Qin | C | C | Deep network | Diesel engine misfire tests | CNN and LSTM with denoising | 97.6 % at strong noise, random forest 73.8 % | Misfire only
JiangD | C | C | Hybrid twin | Diesel engine test rig, valve failure | Twin-aided sparse attention network | Same accuracy, clearer interpretation | One fault family
v22 | C | P | Deep network | Piston aero engine, wrong ignition timing | Acoustic emission images, CNN | No error in 100 test samples | One fault type
v16 | C | P | Deep network | 379 marked piston aircraft flights | Rules, then boosted trees and networks | F1 0.933 (time points), 0.689 (events) | Labels not confirmed by repairs
v10 | C | P | Transfer | UAV engine with created faults | Vibration images, pre-trained ResNet-18 | Accuracy 97.2 % for five states | Five test samples per state
v21 | C | P | Transfer | Small piston aero engines, test bench | Measure of transferability | Transfer to another engine is hardest | No classifier proposed
ZhangD | C | C | Transfer | Diesel engines in four scenarios | CNN and LSTM with transfer | Better with few samples across machines and loads | Labeled source data needed
v44 | C | C | Simulation to real | Simulated faults, real gas engine | CNN with normalization and healthy data | 58 % to 92 % to 100 % on the real engine | One real fault
v43 | C | O | Simulation to real | Simulated bearings, laboratory rigs | CNN trained on simulation | Most real faults recognized | Ball faults difficult
v8 | C | U | Hybrid twin | Simulated light aircraft, 19 faults | Twin residuals with several networks | F1 0.961 (ideal residual), 0.914 (raw data) | Simulation only
v41 | C | U | Classical ML | Simulated UAV telemetry | Random forest with SHAP | Accuracy above 99 % | Same generator for training and test
v35 | C | U | Bio-inspired | Quadcopter motors, sound | Spiking network, genetic algorithm | F1 0.94 (clean), 0.07 (strong noise) | Electric motors
Fen21 | C | S | Deep network | Simulated three-shaft turbofan | Physical trend monitor, modular CNN | Above 96 % for multiple faults | Simulation only
Xu | C | S | Transfer | Digital twin of the gas path | Graph network with domain adaptation | Better transfer than compared methods | Data from the twin
v45 | C | T | Bayesian | 634 written engine fault records | Bayesian network with graph attention | True cause first in 82 % of cases | Random split, no telemetry
v9 | C | O | Conformal | Valve benchmark, simulated plant | Acceptance region for each known fault | All unseen faults rejected, 6 % of ordinary samples too | Other field
Saxena | D | S | Data set | Simulated turbofans (C-MAPSS) | Damage growth in a thermodynamic model | Standard benchmark for remaining life | Assumed damage growth
v23 | D | S | Data set | Simulated turbofans (N-CMAPSS) | Real flight conditions in the model | Complete life histories | Modeled wear law
Baoan | D | U | Particle filter | UAV high-altitude flight data | Particle filter on engine speed | Fault predicted from real data | One reading
YuanM | D | S | Recurrent network | C-MAPSS | LSTM and variants | Standard LSTM best | Benchmark only
Listou | D | S | Recurrent network | C-MAPSS | Pre-training without labels, genetic algorithm | Fewer labels needed | Benchmark only
Hu | D | S | Recurrent network | C-MAPSS | Ensemble of bidirectional networks | Lower error than compared methods | Benchmark only
WangG | D | S | Graph network | C-MAPSS, N-CMAPSS | Dynamic graph with engine structure | Better than compared methods | Benchmark only
v17 | D | S | Transformer | C-MAPSS | Modified Transformer, 3D twin | Lower error than recurrent networks | No test with users
Wan | D | S | Recurrent network | N-CMAPSS, one subset | Multi-branch LSTM, 3D twin | Error 5.76 cycles | One subset
v11 | D | P | Transformer | UAV piston engine, about 82 h to wear-out | Convolutions and Transformer | Wear visible in the sensors, small error | One engine, relative life label
v47 | D | S | Boosted trees | C-MAPSS | Boosted trees with SHAP | Error 5 flights (official), 85 (strict); constant guess 57 | Benchmark only
v51 | D | S | Hybrid grading | Turbofan benchmark | Forecasts with expert weights | Four health levels | No UAV data despite the title
v50 | D | O | Language model | Bearings | Language model and LSTM | LSTM has the lowest average error | Other field, slow prediction
ChenPI | D | S | Interval | NASA turbofan data | Clustering and bidirectional LSTM | Intervals from errors of each health state | Benchmark only
v52 | D | S | Interval | Turbofan benchmarks | LSTM quantiles, conformal calibration | 80 % intervals covered 59 % after a change of conditions, restored by calibration | Benchmark only
v49 | D | S | Interval | Turbofan benchmarks | Mamba ensemble, conformal calibration | Average coverage kept; one engine only 35 % with standard method | Benchmark only
v14 | D | S | Sensor repair | Turbofan data, missing sensors | Generative network, then predictor | Error 39 % higher without repair | Failed sensor must be known
v53 | D | S | Decision | Turbofan benchmark | Transformer and LSTM, alarm threshold | Best threshold depends on error and cost | Assumed costs
v54 | D | S | Decision | Turbofan benchmark | Interval forecast and maintenance policy | Whole interval used for planning | Assumed costs
Pater | D | S | Decision | Simulated fleet of 20 aircraft | CNN forecast, alarms, integer program | Failure costs 7.4 % of all maintenance costs | Simulated engines, assumed costs
LeeRL | D | S | Decision | Simulated turbofans | CNN with dropout, reinforcement learning | Maintenance cost 29.3 % lower | Assumed costs
v57 | E | U | RAG | UAV fault records and manuals | Vector, keyword and graph search | Unsupported content 35 % to 17 % | Repair itself not checked
v58 | E | O | RAG | Bearing data and a manual | Question routing before retrieval | Right passage first in 60 % of mixed questions | Constructed questions
v60 | E | O | Tool use | Bearing demonstration data | LLM calls vibration analysis tools | Every step can be repeated | No accuracy measured
v61 | E | O | Tool use | Ship generators, added faults | Transformer autoencoder, local LLM | Monitoring runs without the LLM | Four artificial faults
v62 | E | O | Tool use | Simulated processes | Twin-based control with LLM log | Same control quality with and without the LLM | Text quality not measured
v63 | E | O | Agents | Two bearing data sets | LLM agents checked by rules | Accuracy 67.3 %, rules alone 66.4 %; 79 of 100 reports contain a false statement | Other field
v64 | E | O | Verification | 500 constructed cases | Logic with rival explanations | Weak explanations found more reliably | Constructed cases
""".strip().split("\n")]
assert all(len(r) == 8 for r in S), [r[0] for r in S if len(r) != 8]
if __name__ == "__main__":
    import collections
    print(len(S), collections.Counter(r[1] for r in S), collections.Counter(r[2] for r in S))
    print("abstract level:", sum(not r[0].startswith("v") for r in S))
