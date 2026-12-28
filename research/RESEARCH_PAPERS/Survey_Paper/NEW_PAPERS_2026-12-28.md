# New papers found on 28 December 2026

Search: OpenAlex, 20 queries, articles from 2024 on (364 new records with a DOI, of which 24 abstracts were read). Title, authors, journal and year agree with Crossref. **Only abstracts were read.** One search round, so "not found" does not mean "does not exist". Scopus: "yes" means the journal is already in `verification/Journal_Scopus_Coverage.md`; "check" means look it up on scopus.com/sources first.

## Add to the core

| # | Paper | DOI | Tested on (from the abstract) | Access | Scopus |
|---|---|---|---|---|---|
| N1 | Phoulady, Phoulady 2026, Retrospective Detection and Temporal Localization of Sensor-Fault and Valve-Sticking Signatures in Piston Aircraft Flight Logs, IEEE Access | 10.1109/access.2026.3715214 | **30,318 real piston aircraft flight logs**, 379 labelled by hand. Labels are signatures seen in the data, not confirmed repairs | open | yes |
| N2 | Wei, Hu, Chen et al. 2026, An intelligent fault diagnosis method for general aviation aircraft based on multi-fidelity digital twin with LLM-driven multi-agent calibration..., Chinese Journal of Aeronautics | 10.1016/j.cja.2026.104600 | Digital twin with 19 injected engine faults; also real NGAFID flight data | open | check |
| N3 | Wang, He, Wang 2026, Flight Data Anomaly Detection for General Aviation: Evidence Requirements for Performance Degradation Assessment and Continuing Airworthiness, A Review, Electronics | 10.3390/electronics15235502 | **Review, closest to our survey.** Asks when a flight data anomaly is evidence of degradation | open | yes |
| N4 | Shen, Bi, Bi et al. 2024, Measuring Domain Shift in Vibration Signals to Improve Cross-Domain Diagnosis of Piston Aero Engine Faults, Processes | 10.3390/pr12091902 | Piston aero engine faults, across domains | open | yes |
| N5 | Karhinen et al. 2026, Data-driven torsional vibration-based fault diagnosis of large internal combustion engines without real fault data, Engineering Applications of Artificial Intelligence | 10.1016/j.engappai.2025.113342 | Trained in simulation, tested on measurements of a 20-cylinder gas engine | open | check |
| N6 | Li, Ren, Yang et al. 2026, Thermal-Fluid Modeling and Kriging Surrogate-Assisted Lightweight Simulation of a Piston Engine for Large Unmanned Aerial Vehicles, Applied Sciences | 10.3390/app16147012 | **Rotax 915** model compared with real UAV flight data: error 11 % for exhaust gas temperature, 27 % for oil pressure | open | yes |
| N7 | Upadrashta, Wijaya 2025, AI/ML Based Anomaly Detection and Fault Diagnosis of Turbocharged Marine Diesel Engines, Information | 10.3390/info17010016 | Engine of a working ship, faults introduced on purpose | open | yes |
| N8 | Khattak et al. 2024, Multi-modal LSTM network for anomaly prediction in piston engine aircraft, Heliyon (already on disk, `P12.txt`) | 10.1016/j.heliyon.2024.e25120 | Piston aircraft data | on disk | yes |

## Good support

| # | Paper | DOI | Why | Access | Scopus |
|---|---|---|---|---|---|
| N9 | Heddoub, Homri, Siadat et al. 2026, Class-conditional conformal prediction with discriminant-analysis backbones for reliable open-set fault diagnosis..., Journal of Process Control | 10.1016/j.jprocont.2026.103701 | Says "unknown fault" with a coverage guarantee. Simulation and benchmark | open | check |
| N10 | Karkadakattil, Kalath 2026, Geometry-Anchored Features and Machine-Level Conformal Calibration for Cross-Machine Bearing Fault Diagnosis, Journal of Industrial Intelligence | 10.56578/jii040205 | Random splits overstate accuracy by 0.25 to 0.29 on unseen machines (simulated) | open | check, may not be indexed |
| N11 | Sezgin 2026, Federated Flight Anomaly Detection with Self-Supervised Forecasting: A Flight-Disjoint Evaluation, Sensors | 10.3390/s26206376 | Honest split by whole flights, 47 real flights. The ALFA aircraft is electric | open | yes |
| N12 | Shen, Wang, Cao et al. 2026, Sensor Fault Diagnosis for Wankel Rotary Engine Based on the GASSA-ELM Model, Journal of Sensors | 10.1155/js/5020222 | Rotary engine, injected sensor faults in simulation | open | check |
| N13 | Li, Xu, Ding et al. 2026, A Data-Driven Complex Network Approach for Aviation Piston Engine Safety, Eksploatacja i Niezawodnosc | 10.17531/ein/218331 | Real maintenance records of aviation piston engines | open | yes |
| N14 | Wang, Zhang, Wang et al. 2026, QAR Data-Driven Flight Anomaly Detection and Risk Warning, A Review, Aerospace | 10.3390/aerospace13080693 | Related review, airliners | open | yes |
| N15 | Dabkiewicz et al. 2026, A review of internal combustion engines applied to unmanned aerial vehicles, Combustion Engines | 10.19206/ce-224671 | Background for the introduction | open | check |

## Relevant, but need library access

| # | Paper | DOI |
|---|---|---|
| N16 | Shen, Bi, Bi et al. 2024, Piston aero-engine fault cross-domain diagnosis based on unpaired generative transfer learning, Engineering Applications of Artificial Intelligence | 10.1016/j.engappai.2024.109159 |
| N17 | Shen, Bi, Bi et al. 2025, A Generative Transfer Learning Method for Extreme Class Imbalance Problem and Applied to Piston Aero-Engine Fault Cross-Domain Diagnosis, IEEE Transactions on Reliability | 10.1109/tr.2024.3403660 |
| N18 | Sun, Bi, Hou et al. 2025, Research on piston aircraft engine fault diagnosis based on multisource information fusion by graph convolutional network, Structural Health Monitoring | 10.1177/14759217251389037 |
| N19 | Bi, Sun, Yang et al. 2024, Research on piston aeroengine fault diagnosis method with acoustic emission signal and rough set theory synergy, Structural Health Monitoring | 10.1177/14759217241305708 |

N4 and N16 to N19 share the author Bi and look like one research group: count them with care, they may use the same engine.

## Checked and doubtful

- He, Yu, Deng 2026, A Multi-Sensor Fusion-Based Remaining Useful Life Prediction Model for UAV Engines, Drones, 10.3390/drones10090705: measures thrust, current and voltage, so probably electric motors. Read before using.

## What this changes

1. "No study on real piston aircraft data" would be **wrong**: N1, N2, N8 and N13 use such data. What still seems rare is a fault **confirmed by maintenance** and an alarm rate **per flight hour**.
2. N3 already asks what counts as evidence in general aviation flight data. Our survey must cite it and say what is different: engines, the whole chain from detection to remaining life and assistants, and a table of what each method was tested on.
