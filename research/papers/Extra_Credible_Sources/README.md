# Extra credible sources (not limited to Scopus)

Separate from the seminar picks in [../ROSTER.md](../ROSTER.md), which stay Scopus-only. A paper is here only if it comes from a leading lab or venue (NASA, ESA, Google, DeepMind, IBM, Meta, MIT, Stanford, ETH; Nature, Science, PNAS, NeurIPS, ICML, ICLR, KDD, AAAI) **and** helps with something ANUMAAN does. No student projects.

Checked 23 Dec 2026: title page of every PDF read; DOIs marked with a tick resolved on Crossref to the same title. PDFs are gitignored. "Preprint" means not peer reviewed: say so when citing. Uses are based on abstracts and our code, not a full read.

**Read first:** A1, B1, B2, B3, B5, C1, D1, D4.

## A. Fly brain

| File | Paper | Source | DOI / arXiv | Use for us |
|---|---|---|---|---|
| A1 (PDF missing) | A neural data structure for novelty detection (Dasgupta et al.) | PNAS 2018 | 10.1073/pnas.1814448115 ✓ | The idea behind our FlyHash scorer: "have I seen this before?" Site blocks scripts; open https://pmc.ncbi.nlm.nih.gov/articles/PMC6304992 and save the PDF by hand |
| A2 | A neural algorithm for a fundamental computing problem (Dasgupta, Stevens, Navlakha) | Science 2017 (our PDF is the bioRxiv version) | 10.1126/science.aam9868 ✓ | The original FlyHash |
| A3 | Federated Nearest Neighbor Classification with a Colony of Fruit-Flies (Ram, Sinha) | IBM Research; arXiv, extended version | 2112.07157 | Merging fly memories across a fleet; our `merge()` does this. Related KDD 2021 paper: 10.1145/3447548.3467246 ✓ |
| A4 | Bio-Inspired Hashing for Unsupervised Similarity Search (Ryali, Hopfield, et al.) | ICML 2020 | 2001.04907 | Learned FlyHash: a possible upgrade to our random one |
| A5 | The Drosophila Connectome as a Computational Reservoir for Time-Series Prediction (Costi et al.) | ESA; Biomimetics 2025 | 10.3390/biomimetics10050341 ✓ | Closest to our connectome experiment |
| A6 | Connectome-based reservoir computing with the conn2res toolbox (Suarez et al.) | Nature Communications 2024 | 10.1038/s41467-024-44900-4 ✓ | Proper method and controls for connectome reservoirs |
| A7 | Whole-body physics simulation of fruit fly locomotion (Vaxenburg et al.) | Janelia + Google DeepMind; Nature 2025 | 10.1038/s41586-025-09029-4 ✓ | Inspiration only: movement, not detection |
| A8 | Sexual dimorphism in the complete connectome of the Drosophila male CNS (Berg et al.) | Janelia with Google Research; bioRxiv 2025, preprint | 10.1101/2025.10.09.680999 ✓ | Source of the wiring map in configs/connectome |

## B. Anomaly detection and false alarms

| File | Paper | Source | DOI / arXiv | Use for us |
|---|---|---|---|---|
| B1 | A Model-Based Anomaly Detection Approach for Analyzing Streaming Aircraft Engine Measurement Data (Simon, Rinehart) | NASA Glenn; ASME Turbo Expo 2014 | 10.1115/gt2014-27172 ✓ | Same core idea as ours: residual = measured minus model. Turbofan, not piston |
| B2 | Detecting Spacecraft Anomalies Using LSTMs and Nonparametric Dynamic Thresholding (Hundman et al.) | NASA JPL; KDD 2018 | 10.1145/3219819.3219845 ✓ | Telemetry detection with automatic thresholds; baseline |
| B3 | Towards a Rigorous Evaluation of Time-Series Anomaly Detection (Kim et al.) | AAAI 2022 | 10.1609/aaai.v36i7.20680 ✓ | Why point-adjusted F1 misleads |
| B4 | Testing for outliers with conformal p-values (Bates, Candes, et al.) | Annals of Statistics 2023 | 10.1214/22-aos2244 ✓ | Theory behind our thresholds (hard) |
| B5 | Adaptive Conformal Inference Under Distribution Shift (Gibbs, Candes) | Stanford; NeurIPS 2021 | 2106.00170 | Fix if thresholds drift between flights |
| B6 | A Gentle Introduction to Conformal Prediction (Angelopoulos, Bates) | UC Berkeley; tutorial | 2107.07511 | Easiest way to learn conformal prediction |
| B7 | Large language models can be zero-shot anomaly detectors for time series? (Alnegheimish et al.) | MIT; IEEE DSAA 2024 | 2405.14755 | LLM detection, for comparison |

## C. Digital twin and simulation to reality

| File | Paper | Source | DOI / arXiv | Use for us |
|---|---|---|---|---|
| C1 | A probabilistic graphical model foundation for enabling predictive digital twins at scale (Kapteyn, Pretorius, Willcox) | MIT / UT Austin; Nature Computational Science 2021 | 10.1038/s43588-021-00069-0 ✓ | Digital twin demonstrated on a UAV |
| C2 | Magnetic control of tokamak plasmas through deep reinforcement learning (Degrave et al.) | Google DeepMind; Nature 2022 | 10.1038/s41586-021-04301-9 ✓ | Trained in a simulator, worked on the real machine |
| C3 | Aircraft Engine Run-to-Failure Dataset under Real Flight Conditions (Arias Chao et al.) | NASA / ETH Zurich; Data 2021 | 10.3390/data6010005 ✓ | N-CMAPSS, the newer RUL benchmark |

## D. LLM copilot and explainability

| File | Paper | Source | DOI / arXiv | Use for us |
|---|---|---|---|---|
| D1 | ReAct: Synergizing Reasoning and Acting in Language Models (Yao et al.) | Google / Princeton; ICLR 2023 | 2210.03629 | The reason-then-use-a-tool pattern behind agents like our copilot |
| D2 | Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks (Lewis et al.) | Meta AI; NeurIPS 2020 | 2005.11401 | The original RAG paper |
| D3 | AssetOpsBench (Patel et al.) | IBM Research; arXiv 2025, preprint | 2506.03828 | How to evaluate maintenance agents |
| D4 | Stop explaining black box machine learning models for high stakes decisions... (Rudin) | Duke; Nature Machine Intelligence 2019 | 10.1038/s42256-019-0048-x ✓ | Supports our choice of an interpretable diagnosis over SHAP |

## E. RUL, uncertainty, foundation models

| File | Paper | Source | DOI / arXiv | Use for us |
|---|---|---|---|---|
| E1 | Potential, challenges and future directions for deep learning in PHM (Fink et al.) | ETH Zurich; EAAI 2020 | 10.1016/j.engappai.2020.103678 ✓ | Best overview of our field |
| E2 | A decoder-only foundation model for time-series forecasting (Das et al.) | Google Research; arXiv | 2310.10688 | TimesFM: possible baseline |
| E3 | Simple and Scalable Predictive Uncertainty Estimation using Deep Ensembles (Lakshminarayanan et al.) | DeepMind; NeurIPS 2017 | 1612.01474 | Standard uncertainty method to compare with conformal |
