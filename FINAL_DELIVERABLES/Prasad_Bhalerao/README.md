# Prasad Bhalerao: seminar pack

| | |
|---|---|
| PRN | RBT24CB026 |
| Module | M2 Anomaly Detection |
| Seminar topic | Machine Learning for Engine Anomaly Detection and Reliable Alarms |
| Project | ANUMAAN: An AI-Enabled Digital Twin for UAV Engine Health Monitoring |
| Seminar guide | Prof. Vidyashree Kokane |

**My question:** Is this difference real, and when should an alarm sound?

**My part of the system:** Anomaly scores, autoencoder, alarm limits and slow drift. An alarm needs 3 unusual checks in the last 5 (one check per second).

## Files

| File | What it is for |
|---|---|
| [Slide_Guide_Prasad_Bhalerao.md](Slide_Guide_Prasad_Bhalerao.md) | **Start here.** What to say on each of the 26 slides |
| [Seminar_Presentation_Prasad_Bhalerao.pptx](Seminar_Presentation_Prasad_Bhalerao.pptx) ([PDF](Seminar_Presentation_Prasad_Bhalerao.pdf)) | The slides, with speaker notes |
| [Paper_Notes](Paper_Notes) | Study notes for each paper, from the idea to the technical details |
| [Literature_Survey.docx](../Literature_Survey.docx) ([PDF](../Literature_Survey.pdf)) | Our survey paper, the same for all four |
| [Seminar_Report_Prasad_Bhalerao.docx](Seminar_Report_Prasad_Bhalerao.docx) ([PDF](Seminar_Report_Prasad_Bhalerao.pdf)) | Seminar report in the college format |
| [Figures](Figures), [Diagrams](Diagrams) | Original figures of the papers, own diagrams |
| [Scopus_Verification](Scopus_Verification) | Proof that each journal is indexed in Scopus |
| [References.md](References.md) | References in IEEE style |
| Papers | PDFs of the five papers, only on the computer, not in Git |

## My five papers

| # | Paper | What we took from it | Notes |
|---|---|---|---|
| 1 | Erdem et al. 2026, *Machine Learning Baselines of Engine Fuel Flow and Exhaust Gas Temperature Validated on Unseen Boeing 747-400F Flights* | Predict, then compare | [notes](Paper_Notes/01_Erdem2026_Expected_Value.md) |
| 2 | Hartwell et al. 2024, *Distributed digital twins for health monitoring: resource constrained aero-engine fleet management* | Score what is unexpected | [notes](Paper_Notes/02_Hartwell2024_Distributed_Twins.md) |
| 3 | Khattak et al. 2024, *Multi-modal LSTM network for anomaly prediction in piston engine aircraft* | Watch the trend | [notes](Paper_Notes/03_Khattak2024_Piston_LSTM.md) |
| 4 | Yan et al. 2026, *A Physics-Guided Spatio-Temporal Attention Graph Network for Unsupervised Aircraft Engine Anomaly Detection* | Physics plus data | [notes](Paper_Notes/04_Yan2026_Physics_Graph_Network.md) |
| 5 | Sezgin 2026, *Federated Flight Anomaly Detection with Self-Supervised Forecasting: A Flight-Disjoint Evaluation* | Wait before the alarm | [notes](Paper_Notes/05_Sezgin2026_Federated_UAV.md) |

**Further papers:** Nogueira et al. 2026, Mudasir et al. 2026, Hundman et al. 2018 ([notes](Paper_Notes/06_Further_Papers.md))

Basics, architecture and typical questions: [Study guide](../Shared/Study_Guide/00_Start_Here.md)
