# ANUMAAN: research merit, novelty and publication strategy

A critical evaluation of whether ANUMAAN can produce a publishable survey paper and a publishable implementation paper. Written 21 Dec 2026 from the repository (branch `research`), the verified paper roster (research/papers/ROSTER.md, 45 papers checked on Crossref, PDF and Scopus Sources) and targeted web searches on the novelty claims.

Labels used in this document:
- **[Fact]** comes from the repo, a verification report or a checked source.
- **[Analysis]** is the reviewer's judgment.
- **[Hypothesis]** has not been tested yet.

The team is a CS (CSBS) B.Tech group working in applied AI/ML, GenAI and agentic AI. Every recommendation below is scoped to that: AI, data, evaluation and software contributions, not engine physics.

---

## Phase 1. What the project actually is

### 1.1 Problem and users
- **[Fact]** The problem is DRDO PS-26054: a real-time digital twin for health monitoring, fault prediction and mission reliability of aero piston engines in MALE UAVs.
- **[Fact]** The intended users are UAV operators (go / no-go during a sortie) and maintainers (what failed, what to do).

### 1.2 What is built and measured
- **[Fact]** One Python backend (FastAPI) and one React / React Three Fiber console serve five engine types: Rotax 912 iS Sport, Rotax 914, Rotax 915 iS, Austro AE300 and VRDE 2.2 L.
- **[Fact]** Pipeline (backend/runtime/engine_runtime.py):
  1. A mean-value physics simulator produces 20 Hz sensor frames. It is the data source, and inference never sees its truth (tests/test_no_truth_leak.py).
  2. Sensor validation, then an Unscented Kalman Filter state observer and virtual sensors.
  3. Physics residuals (measured minus nominal model), calibrated per engine with ridge regression into z-scores (13 features).
  4. Three scorers: FlyHash familiarity (fly-brain expand-and-sparsify), Mahalanobis with Ledoit-Wolf shrinkage, and max |z|. Each gets a split-conformal threshold (alpha 0.01), followed by a 3-of-5 persistence gate. A two-sided CUSUM catches drift. An autoencoder with an EVT threshold is reported as evidence only.
  5. Bayesian fault isolation over 44 fault hypotheses (F01-F37 engine faults, S01-S07 sensor faults). Signatures are measured by injecting each fault into the simulator, severity is integrated out, priors come from FMECA ratings, near-identical signatures form ambiguity groups, and sensor faults are separated from process faults.
  6. A deterministic maintenance directive, graded status (GO / ADVISORY / CAUTION / NO-GO) and ISA-18.2 style alarms.
  7. Prognostics: Theil-Sen trends and gradient-boosted RUL with split-conformal intervals.
  8. Mission: Monte Carlo reliability, glide reachability, recording and replay.
  9. A tool-using LLM copilot (Ollama, Gemini or none) over the live state, plus TF-IDF retrieval over real manuals. The LLM never makes the decision.
  10. A CAN / J1939 link with a rule-based intrusion detector.
- **[Fact] Measured results** (research/context.md):

| Result | Numbers | Evidence class |
|---|---|---|
| Inject-anywhere acceptance (142 injections, 5 engines) | Top-3 diagnosis 92.3 %, top-1 71.8 %, median detection 13-21 simulated s | SIMULATION |
| C-MAPSS FD001 RUL (5 seeds) | RMSE 21.9 vs 43.0 for a constant-mean baseline; 95 % interval coverage 91.0 % | PUBLIC_PROXY |
| NASA ACES, real Rotax 914 flights (39.2 h) | Limit check only; found one wrong status rule | REAL_FLIGHT, healthy data only |
| Copilot retrieval (9 questions) | recall@5 0.78 | Small pilot |

### 1.3 What is not built or not measured
- **[Fact]** Exists in code but not wired into the runtime: crank-angle misfire, rainflow, federated learning, INT8, OSA-CBM, and the connectome-initialised reservoir (a random reservoir does run, for the selected engine only).
- **[Fact]** Older experiment E19 (Sep 2026, earlier code generation): the connectome reservoir showed no advantage over a random reservoir (914: 0.951 vs 0.955).
- **[Fact]** Older experiment E17 (Sep 2026, SIMULATION, 5 engines, docs/evaluation/E17_detector_bakeoff.json): FlyHash lost clearly to Mahalanobis. Mean AUROC 0.828 vs 0.976; faults caught at a 1 % false-alarm rate 14.9 % vs 94.1 %. It beat Isolation Forest on AUROC (0.709). Superseded by the 23 Dec re-run on current code (experiments/fly_detector/README.md): today's FlyHash caught 8.8 % of fault samples at 1 % false alarms, an improved version 40.8 %, Mahalanobis 40.9 %, kNN 42.6 %.
- **[Fact]** CWRU, IMS and ALFA were tried and dropped. Kurtogram and the Wiener process are not in the code at all.
- **[Fact]** No baseline detector or classifier has been run on the inject-anywhere set (gaps G1 and G2 in 01_Paper_Enhancement_Strategy.md).
- **[Fact]** The detector has never been run on the real ACES flights; only the limit check has.

### 1.4 Dependencies
- **[Fact]** The work is built on standard parts: numpy / scikit-learn style models, FastAPI, React, three.js, and Ollama / Gemini for the copilot.
- **[Fact]** No new model architecture is trained at scale.

### 1.5 What it contributes beyond combining existing technology
- **[Analysis]** As a product it is unusually complete and unusually honest about evidence: truth-blindness tests, evidence classes, provenance tags.
- **[Analysis]** As research, every individual technique is published elsewhere: residual FDI, conformal thresholds, CUSUM, Bayesian isolation, conformal RUL, LLM tool agents.
- **[Analysis]** The candidate contributions are therefore the **combination applied to an under-studied asset class** (UAV piston engines), the **evaluation protocol**, and possibly **fly-hash novelty scoring on engine residuals**. None of these is shown yet against a baseline.

---

## Phase 2. Literature landscape

### 2.1 What exists (grouped)

| Theme | State of the field | Representative verified papers |
|---|---|---|
| Digital twin + AI for PHM | Very large; many reviews | Mikołajewska et al. 2025 (10.3390/app15063166); Dai et al. 2025 (10.3389/frai.2025.1655470); Wu et al. 2025 (10.1007/s40747-025-02027-z) |
| Aero-engine anomaly detection | Large, dominated by turbofans and C-MAPSS | Hu et al. 2026 (10.1109/access.2026.3681073); Yan et al. 2026 (10.3390/math14183413); Erdem et al. 2026 (10.3390/aerospace13121156) |
| **Piston aero-engine** health monitoring | **Small**: a handful of papers | Khattak et al. 2024 (10.1016/j.heliyon.2024.e25120); Grigore-Müler et al. 2026 (10.3390/technologies14120794); Li et al. 2024 UAV engines (10.3390/pr12020367); Li, Xu, Ding 2026, Aeronautical Journal, deep autoencoder for piston engines (DOI to be fetched) |
| UAV flight-data anomaly detection | Medium, growing | Zheng et al. 2026 (10.1038/s41598-026-82459-w); Yang et al. 2025 (10.1038/s41598-025-05322-4); Reis et al. 2025 (10.3390/s25164944) |
| Conformal / false-alarm-controlled detection | Growing fast, 2024-2026 | Mudasir et al. 2026 RBC-AD (10.1080/09540091.2026.2707826); a 2026 RESS framework and an ESREL 2025 paper (seen in search, not yet verified) |
| Alarm persistence / nuisance alarms | Mature (process industry) | Nogueira et al. 2026 (10.3390/s26123896) |
| Bayesian / graph root cause | Mature | Yuan et al. 2026 (10.1038/s41598-026-36883-7) |
| Simulation-trained diagnosis, sim-to-real | Active, recognised as the open problem | Kiakojouri et al. 2025 (10.3390/s25082378); Karkadakattil 2026 (10.2478/tar-2026-0007) |
| LLM agents for maintenance | Exploding since 2024; reviews already exist | Di Maggio 2025 review (10.3390/app152111515); Di Maggio 2026 MCP (10.3390/app16062812); Zhu et al. 2026 (10.3390/app16189247) |
| Conformal RUL on C-MAPSS | Already done | Diao et al. 2026 (10.3390/s26072249); Lang et al. 2026 (10.1109/access.2026.3751338) |
| Fly-brain hashing | Foundational neuroscience-to-CS work; few applied engineering uses | Dasgupta et al. 2017, Science (FlyLSH); Dasgupta et al. 2018, PNAS, "A neural data structure for novelty detection" (10.1073/pnas.1814448115, checked) |

### 2.2 Papers closest to ANUMAAN (direct competitors for novelty)

1. **"An Intelligent Fault Diagnosis Method for General Aviation Aircraft Based on Multi-Fidelity Digital Twin and FMEA Knowledge Enhancement"** (arXiv 2604.22777, **preprint, not peer reviewed**).
   - JSBSim-based digital twin of a Cessna 172P piston aircraft, faults injected from FMEA, 20 fault classes classified with a 1D-CNN.
   - **[Analysis]** This is the nearest thing to our implementation paper: a simulation-built twin, FMEA-driven fault injection, a piston engine. "First simulation-based piston digital twin for fault diagnosis" is therefore not claimable.
2. **IEEE TAES 2024, "Fixed-Wing UAV Rotary Engine Anomaly Detection via Online Digital Twin Methods"** (10.1109/taes.2023.3329797, paywalled). A UAV engine, an online digital twin and anomaly detection: the closest UAV match.
3. **Li, Xu, Ding 2026, Aeronautical Journal** (Cambridge): a deep autoencoder for piston-engine anomaly detection on real general-aviation data, with operating-condition clustering. It uses real data, which we lack.
4. **Karkadakattil 2026** (10.2478/tar-2026-0007): simulated UAV telemetry and SHAP-explained diagnosis inside a digital twin.
5. **Papacharalampopoulos et al. 2026** (10.3390/pr14142298): a lightweight twin, residual detection and an LLM agent that writes the alarm record. The same architecture idea, in process systems.

### 2.3 What changed in 3-5 years
- **[Analysis]** Three shifts:
  1. From fixed thresholds to calibrated or conformal thresholds with stated false-alarm rates.
  2. From black-box deep models to physics-informed or hybrid models, plus explanation.
  3. Since 2024, LLM agents on top of PHM pipelines.
- **[Analysis]** ANUMAAN sits on all three trends, which makes it relevant but also means the space is crowded.

### 2.4 Benchmarks and metrics in use
- **[Fact] Detection:** AUROC / AUPRC, F1, detection delay, false alarms per hour.
- **[Fact] Diagnosis:** accuracy, macro-F1, top-k.
- **[Fact] RUL:** RMSE, NASA score, interval coverage and width.
- **[Analysis]** Point-adjusted F1 is widely criticised for inflating time-series AD results. Do not use it.
- **[Fact] Public data:** C-MAPSS and N-CMAPSS (turbofans), ALFA (UAV), CWRU / IMS (bearings), NASA ACES (healthy Rotax 914 flights).
- **[Fact, corrected 25 Dec 2026]** A public dataset of real piston-aircraft flights with maintenance labels does exist (NGAFID, Cessna 172), and one of a turbocharged marine diesel with induced faults. None was found for our five engine types or for UAVs. See [DATASETS_What_To_Use.md](DATASETS_What_To_Use.md).

### 2.5 Still to do for the literature review
- The roster has 45 Scopus-verified papers for the seminar. They are limited to 2025-2026, which is **too narrow for a survey**: a survey must also cite the foundational work (Isermann and Gertler on residual FDI, Saxena 2008 on C-MAPSS, Vovk / Angelopoulos and Bates on conformal prediction, Dasgupta 2017 / 2018).
- Every paper added from this document must pass research/verification/HOW_TO_CHECK.md before it is cited.

---

## Phase 3. Novelty assessment

| Existing research | Existing approach | Limitation (our analysis) | Our approach | Actual novelty |
|---|---|---|---|---|
| Residual-based FDI (Isermann, Gertler; Cao 2025) | Model minus measurement, thresholds | Fixed thresholds; per-asset tuning | Per-engine ridge calibration to z-scores, one detector for 5 engines | **B. Incremental** |
| Conformal AD (RBC-AD 2026; RESS 2026) | Conformal quantile thresholds with a false-alarm budget | Process plants; mostly one asset | Split-conformal per scorer per engine | **A/B.** Established method, new asset class |
| Persistence gate (Nogueira 2026) | k-of-n alarm confirmation | None for us | 3-of-5 | **A. Established** |
| CUSUM, autoencoder + EVT | Classic drift detection; reconstruction error | n/a | Same | **A. Established** |
| Fly hashing (Dasgupta 2017, 2018) | Expand-and-sparsify; fly Bloom filter for novelty | Tested on odours and generic datasets, rarely on engineering sensors | FlyHash familiarity on engine residual z-vectors | **C. Potentially novel (application).** Search found no journal paper on fly hashing for engine or sensor AD (absence of evidence, not proof). The version in the app loses clearly; our magnitude-aware version ties Mahalanobis and is slightly behind kNN (experiments/fly_detector). Claim the diagnosis and fix of FlyHash's flaw, not a better detector |
| Connectome reservoir | Reservoir computing | n/a | E19: no gain over random (0.951 vs 0.955) | **Negative result.** Do not claim; can be reported as an honest ablation |
| Bayesian root cause (Yuan 2026); structured residuals | BN / graph attention; signature matching | Usually needs fault labels or expert BN structure | Signatures measured from the simulator, severity integrated out in closed form, FMECA priors, explicit sensor-vs-process and ambiguity groups | **B, maybe C.** The combination (closed-form severity marginalisation + sensor/process separation + ambiguity reporting) is defensible only if compared to kNN / RF / CNN on the same residuals and under severity and condition shift |
| Sim-trained diagnosis (Kiakojouri 2025; arXiv 2604.22777) | Train on simulator, test on sim or real | Sim-to-real gap | Same, plus truth-blindness test | **A** for the idea. The truth-blind protocol is good practice, not novelty |
| Conformal RUL (Diao 2026; Lang 2026) | Conformal intervals on C-MAPSS | n/a | GBT + split-conformal, FD001 RMSE 21.9 | **A. Established** and **weak.** Commonly reported FD001 RMSE for good models is roughly 11-13 (check protocol: last-cycle RMSE, RUL cap 125). Ours is not competitive and must not be framed as a contribution |
| LLM agents for PdM (Di Maggio 2025, 2026; Zhu 2026) | LLM over tools / RAG | Hallucination, no evaluation | Deterministic tools, LLM only explains; 9-question pilot | **A. Established**; evaluation too small |
| CAN IDS (Jang 2026; Lee 2025) | ML IDS on CAN | n/a | Rule-based (unknown ID, sequence gap, range) | **A**, weaker than the literature |
| Digital twin + 3D dashboard | Many systems | n/a | R3F twin lighting the diagnosed part | **Product novelty only.** No academic novelty |
| Multi-engine (4-stroke spark, turbo, diesel common rail) engine-agnostic pipeline for **UAV piston engines** | Most AI-PHM targets turbofans; piston work uses one engine, one method | Single engine, no false-alarm control, rarely open | One code path, config-driven, 5 engines, 44 faults, calibrated false-alarm control | **C. Potentially novel (application and evaluation).** This is the strongest honest angle |
| No public faulty dataset of our engine types (NGAFID covers the Cessna 172) | n/a | Blocks reproducibility in this niche | Our simulator can emit labelled faulty data with provenance | **C. Potentially novel resource**, if released with a protocol and baselines, and if sim fidelity is argued (ACES calibration) |

**[Analysis] Product vs academic novelty.** The 3D twin, the command palette, the copilot UI, five engines in one console and the Render deployment impress judges and recruiters. Reviewers give them zero novelty credit. Technical complexity is not research novelty.

---

## Phase 4. Research gaps (ranked by significance x feasibility)

**Gap 1. False-alarm-controlled detection for UAV piston engines has never been evaluated on real flight data. Feasibility: HIGH.**
- What is missing: the piston-engine AD papers (Khattak 2024; Li 2026; Grigore-Müler 2026) report detection accuracy, but not a controlled false-alarm rate on long healthy real flights. Conformal AD papers (RBC-AD 2026) work on process plants, not aircraft. [Analysis from the abstracts; confirm in the full texts.]
- Why it matters: in a single-engine UAV, nuisance alarms cause aborted sorties, and operators learn to ignore alarms.
- What we do: run the detector on the 39.2 h of real ACES Rotax 914 flight. Report false alarms per flight hour against the conformal target, for our detector and for the baselines.
- Proof it is addressed: alarms per hour vs alpha, per seed and per calibration split (train days vs test days).

**Gap 2. Detection and isolation transfer from simulation to real data in piston engines is unmeasured. Feasibility: MEDIUM-HIGH.**
- What is missing: sim-trained diagnosis papers (Kiakojouri 2025; Karkadakattil 2026; arXiv 2604.22777) test mostly on simulation.
- What we do: semi-synthetic evaluation. Overlay the simulator's measured fault signatures, at graded severities, on **real** ACES flight segments, then detect and isolate. The background is real; only the fault is synthetic. This is a common and accepted protocol when real faults are missing, and it must be named as semi-synthetic.
- Proof it is addressed: detection rate, delay and top-k isolation vs severity, on real backgrounds vs simulated backgrounds. The size of the drop is the finding.

**Gap 3. Diagnosis methods rarely separate sensor faults from engine faults, or report "cannot tell apart" instead of guessing. Feasibility: HIGH.**
- What we do: a sensor-vs-process confusion matrix, and ambiguity-group calibration (when the system says "ambiguous", is it right to?).
- Baselines: nearest signature, kNN, random forest and 1D-CNN on the same residual windows.

**Gap 4. Bio-inspired (fly hashing) novelty detection is untested on engineering sensor data. Feasibility: HIGH. Significance: MEDIUM.**
- What we do: an ablation of FlyHash vs Mahalanobis vs iForest vs OCSVM vs autoencoder, on the same calibrated residuals. Add a sweep of expansion factor and sparsity, and the cost per frame.
- Either outcome is publishable inside the implementation paper as a component study. Do not build the paper on it alone.

**Gap 5. No open, labelled multi-engine piston fault benchmark exists. Feasibility: MEDIUM. Significance: HIGH if done well.**
- What we do: release a dataset generated by the simulator, with provenance-tagged configs, a train/test seed split (test offset >= 1000) and baseline scores.
- Risk: reviewers question simulator fidelity. Mitigate with the ACES calibration of the 914 and by stating the evidence class on every number.

**Gap 6 (weak; do not lead with it). LLM copilots for PHM are rarely evaluated.**
- What we do: grow the pilot from 9 to 50+ questions; measure faithfulness (numbers in the answer match the state) and refusal on unknowns.
- Already crowded; keep it as a section, not the paper.

---

## Phase 5. Survey paper feasibility

### 5.1 Verdict on the domain
- **[Analysis]** A generic survey on "digital twins / AI for predictive maintenance" or "LLM agents for maintenance" is **redundant**. Several reviews exist (e.g. Mikołajewska 2025, Nie 2026, Di Maggio 2025), and a student survey there will be rejected as a summary.
- **[Analysis]** A survey on "AI for UAV piston engines" alone is **too thin**: only a handful of journal papers exist. That is a scoping-review finding, not enough for a systematic review.
- **[Analysis]** The viable angle is a **cross-cutting trust lens on small-aircraft / UAV propulsion health monitoring**: how methods control false alarms, quantify uncertainty, explain decisions, separate sensor from engine faults, and validate (simulation, public proxy or real flight).
- That lens is under-consolidated, it is AI-centric (fits the department) and it yields a taxonomy plus an "evidence class" audit of the literature, which is a contribution beyond summarising.

### 5.2 Review type
- **Recommended: a scoping review (PRISMA-ScR).**
- Reasons: the field is heterogeneous (different engines, data and metrics), so a meta-analysis or a strict SLR with pooled outcomes is impossible.
- The goal is to map the evidence and find gaps, which is exactly what a scoping review is for.
- A systematic mapping study is a close alternative. A narrative survey is easier, but weaker for publication.

### 5.3 Three possible titles
1. "Trustworthy AI for Health Monitoring of Small Aircraft and UAV Propulsion: A Scoping Review of False-Alarm Control, Uncertainty, Explainability and Validation Evidence"
2. "From Thresholds to Calibrated Inference: A Scoping Review of AI-Based Anomaly Detection and Diagnosis for Piston and Small UAV Engines"
3. "How Real Is the Evidence? Validation Practices in AI-Driven Engine Health Monitoring for UAVs and General Aviation"

### 5.4 Scope and boundaries
- **Include:** AI/ML/statistical methods for detection, diagnosis, prognostics or decision support on:
  - piston, rotary and small turbine aero engines;
  - UAV propulsion;
  - general-aviation engines;
  - and, as a comparison stratum, turbofan work that reports false-alarm control or uncertainty.
- **Years:** 2015-2026, because the conformal and deep learning eras start around then. Foundational works are cited, not screened.
- **Exclude:** pure physics or CFD, structural or airframe-only PHM, electric motors only (optional stratum), and non-peer-reviewed work (preprints only in a sensitivity note).

### 5.5 Research questions
- **RQ1.** Which AI methods are used for anomaly detection, diagnosis and RUL in small-aircraft / UAV propulsion, and on what data?
- **RQ2.** How do studies set alarm thresholds, and how many report a false-alarm rate or a guarantee?
- **RQ3.** How is uncertainty quantified and communicated (intervals, conformal, Bayesian)?
- **RQ4.** How are decisions explained, and do studies separate sensor faults from engine faults?
- **RQ5.** What validation evidence is used (simulation, public proxy, real flight, real faults), and how often are results from simulation presented as field performance?
- **RQ6.** Which open problems recur (sim-to-real, data scarcity, edge constraints)?

### 5.6 Search strategy
- **Databases:** Scopus (primary, as required), IEEE Xplore, ScienceDirect, SpringerLink, ACM DL. Google Scholar for snowballing only. Record each query string, the date and the hit count.
- **Query building blocks:**
  - (piston OR "reciprocating" OR rotary OR "UAV engine" OR "general aviation" OR "aero engine")
  - AND (anomaly OR fault OR diagnos* OR prognos* OR "remaining useful life" OR "health monitoring")
  - AND (learning OR "neural" OR Bayesian OR conformal OR "digital twin")
- Then backward and forward snowballing on included papers.
- **Screening:** two reviewers (two team members) on title/abstract, then full text, with Cohen's kappa reported. The `sr-screener` skill supports this workflow.

### 5.7 Inclusion and exclusion criteria
- **Include:** peer-reviewed journal or major conference; English; an AI/ML/statistical method; an aero propulsion asset; at least one quantitative result.
- **Exclude:** no method evaluation; duplicates; retracted papers; predatory venues; papers with no accessible full text.

### 5.8 Taxonomy and comparison dimensions
- **Taxonomy axes:**
  - Asset: piston, rotary, small turbine, turbofan comparison stratum.
  - Task: detect, isolate / diagnose, prognose, decide.
  - Model: physics residual, data-driven, hybrid.
  - Threshold: fixed, statistical, EVT, conformal.
  - Uncertainty: none, interval, Bayesian, conformal.
  - Explanation: none, attribution (SHAP / LIME), evidence decomposition, LLM narrative.
  - Evidence class: SIMULATION, PUBLIC_PROXY, REAL_FLIGHT, REAL_FAULT.
- **Comparison dimensions:**
  - Data size and type.
  - Metrics reported.
  - Whether a false-alarm rate is reported.
  - Whether a baseline is included.
  - Number of seeds / folds.
  - Code or data released.
  - Compute or edge cost.

### 5.9 Paper structure
1. Introduction
2. Background: UAV piston engines and failure modes, kept short and AI-oriented
3. Method (PRISMA-ScR, with the flow diagram)
4. Taxonomy
5. Results per RQ
6. Evidence-class audit
7. Open challenges and research agenda
8. Threats to validity
9. Conclusion

### 5.10 Contribution over existing surveys
- The trust-lens taxonomy.
- The first evidence-class audit (how much of the field is simulation-only). [Hypothesis: likely a striking number.]
- A focus on the piston / UAV niche that turbofan-centric reviews ignore.

---

## Phase 6. Implementation paper feasibility

### 6.1 Central hypothesis
- **[Hypothesis]** For UAV piston engines without real fault data, physics residuals that are calibrated per engine and thresholded conformally give:
  - (a) a false-alarm rate on **real** healthy flights close to the design target;
  - (b) earlier and more reliable detection of slow faults than raw-signal ML detectors trained on the same healthy data;
  - (c) Bayesian signature isolation that separates sensor faults from engine faults better than a supervised classifier on residuals, and degrades more gracefully under severity and operating-condition shift.

### 6.2 Proposed contribution (what to claim)
1. An engine-agnostic, calibrated detect-and-isolate pipeline for UAV piston engines, validated on 5 engine types in simulation and on real Rotax 914 flight data.
2. A semi-synthetic evaluation protocol (real flight background plus simulator fault signatures) with truth-blind inference, offered as a reusable benchmark.
3. A component study of fly-hash novelty scoring vs standard detectors on engine residuals.

**Not to claim:** the digital twin concept, the 3D twin, the LLM copilot, CAN IDS or RUL as contributions. They can appear as system context in one paragraph each.

### 6.3 What is scientifically interesting
- Control of false alarms with a finite-sample guarantee, and an honest test of where that guarantee breaks (distribution shift between flights).
- Isolation that says "I cannot tell these apart" instead of guessing.
- A truth-blind protocol, enforced by a test, which most papers do not have.

### 6.4 What must change or be built (original work needed)
- Run the existing detector on ACES. The data is downloaded; this needs a 914 calibration on train days and a test on other days.
- Semi-synthetic injection on ACES backgrounds.
- A baseline suite and an ablation harness, as scripts in scripts/verify with reports in docs/verification.
- Re-run or drop the September experiments (E17-E25).

### 6.5 Baselines
- **Detection:**
  - fixed OEM red-line limits (what operators use today);
  - raw-signal z-score;
  - Isolation Forest;
  - One-Class SVM;
  - LSTM / dense autoencoder;
  - kNN distance;
  - Mahalanobis without calibration.
- **Isolation:**
  - nearest signature (cosine);
  - kNN, random forest and a small 1D-CNN on residual windows, all trained on simulator labels.
- All of these are scikit-learn or PyTorch-light, within the team's skills.

### 6.6 Datasets
- Inject-anywhere simulation, 5 engines (SIMULATION).
- NASA ACES Rotax 914 flights: healthy, and semi-synthetic faulted (REAL_FLIGHT background).
- Optional external sanity check: ALFA UAV faults (PUBLIC_PROXY). It was tried and dropped earlier; only re-add it if it is quick.
- C-MAPSS only if RUL stays in. Recommendation: move RUL to future work, or to a short appendix with an honest protocol, because 21.9 RMSE invites a negative review.

### 6.7 Metrics
- **Detection:**
  - false alarms per flight hour (headline);
  - detection rate and median and 90th-percentile delay per fault and severity;
  - AUROC and AUPRC on event-level labels;
  - **no** point-adjusted F1.
- **Isolation:** top-1 / top-3 accuracy, macro-F1, the sensor-vs-process confusion matrix, ambiguity-group precision, and calibration of the posterior (expected calibration error).
- **Cost:** ms per frame and memory, which matter for the edge claim.

### 6.8 Experiments
1. **E1: false-alarm control on real flights.** Sweep alpha over {0.001, 0.005, 0.01, 0.05}. Report the empirical alarm rate on held-out ACES days for each detector. Include a null control: shuffled-day calibration.
2. **E2: detection on simulation.** All 5 engines x faults x severities {0.25, 0.5, 1.0} x >= 5 seeds (test offset >= 1000), against every detection baseline.
3. **E3: semi-synthetic real-background detection and isolation.** The sim-to-real gap is the drop from E2 to E3.
4. **E4: isolation vs supervised classifiers** under:
   - the same conditions;
   - unseen operating conditions (hot day, altitude);
   - unseen severity;
   - one engine left out.
5. **E5: ablations.**
   - Remove per-engine calibration.
   - Replace the conformal threshold with 3-sigma.
   - Remove persistence (1-of-1), or use 2-of-3 or 5-of-8.
   - Remove the FMECA priors (uniform).
   - Fix severity instead of integrating it out.
   - FlyHash expansion {5, 10, 20, 40} x sparsity {2, 5, 10 %}.
   - Connectome vs random reservoir, as a reported negative result.
6. **E6: compute cost** on a laptop CPU and on Render free-tier-like limits (0.1 CPU).
7. **Statistics:**
   - Mean and 95 % CI over seeds.
   - A paired Wilcoxon signed-rank test (or McNemar for top-1) between our method and the best baseline.
   - Holm correction across comparisons.
   - Code and configs released, with a pinned environment.

### 6.9 What would support or refute the hypothesis
- **Support:** ACES alarm rate within about 2x of alpha, while fixed limits and uncalibrated detectors miss or over-alarm. Our detection delay is lower on slow faults. Isolation keeps top-3 >= the classifiers under shift, with better sensor/process separation.
- **Refute:** the conformal guarantee collapses on new flight days (very possible, because of non-exchangeability). Or iForest / AE match us at lower complexity. Either outcome must be reported. A collapse is itself a finding, which motivates adaptive or online conformal methods as future work.

### 6.10 Hardware
- Everything runs on a laptop CPU; nothing needs a GPU.
- The full simulation sweep is the slowest part, roughly hours. Run it overnight with seeds in parallel.

### 6.11 Threats to validity
- Simulator fidelity: signatures come from the same model family as the test faults. E3 is the partial answer.
- ACES covers one engine type (914) and one airframe, and is healthy only.
- Assumed data for the VRDE (and parts of the AE300).
- Hyperparameters tuned on simulation.
- The 19.6 % vs 20 % per-tail calibration criterion miss.

---

## Phase 7. What needs to change

### Mandatory (without these, the contribution is too weak)
1. Baselines for detection (G1) and isolation (G2) on the same data.
2. Run the detector on real ACES flights, giving a false-alarm rate on real data (G3, and the Beta ACES task already agreed).
3. Multiple seeds, confidence intervals and significance tests on every claimed number.
4. Narrow the claim to detection plus isolation. Drop novelty language about the digital twin, 3D, the copilot and RUL.
5. Fix overclaims everywhere the paper borrows from: docs_site "real time" (it is 20x accelerated simulation, D80), the "Extended Kalman Filter" wording (it is a UKF, D19), and edge / federated claims (not wired).

### High priority
6. Semi-synthetic evaluation on ACES backgrounds (E3).
7. Ablations (E5), including FlyHash.
8. Release code, configs and a generated benchmark split with a README.
9. Re-run or drop the September experiments.

### Optional
10. Adaptive / online conformal thresholds if E1 shows the guarantee breaking across days. This is a natural small extension, and AI-centric.
11. Grow the copilot evaluation to 50+ questions with a faithfulness metric, for a separate short paper or a workshop.
12. A leave-one-engine-out transfer experiment.

### Do not add
- New features, new engines, federated learning, INT8, OSA-CBM wiring, a new 3D realism pass or more copilot UI. None of them raises the research value.

---

## Phase 8. Publication strategy

**[Analysis]** Check each venue's current scope, Scopus status (scopus.com/sources), fees and the college's rules before submitting. Nothing here is guaranteed. MDPI and Scientific Reports charge article processing fees; ask the college or department about funding before choosing them.

| Venue | Type | Fit | Notes |
|---|---|---|---|
| International Journal of Prognostics and Health Management (PHM Society), https://papers.phmsociety.org/index.php/ijphm | Journal, open access | Implementation | Core PHM audience; values honest evaluation |
| Annual Conference of the PHM Society, https://phmsociety.org | Conference | Implementation (early version) | Good first venue; student-friendly. Note: our seminar paper rule is journals only, but the publication itself can be a conference |
| Defence Science Journal (DRDO / DESIDOC), https://publications.drdo.gov.in/ojs/index.php/dsj | Journal | Implementation or survey | Matches the DRDO problem statement; confirm current Scopus coverage |
| Aerospace (MDPI), https://www.mdpi.com/journal/aerospace | Journal | Both | Many of our references are here |
| Drones (MDPI), https://www.mdpi.com/journal/drones | Journal | Survey (UAV angle) | Check that the scope accepts propulsion health |
| Sensors (MDPI), https://www.mdpi.com/journal/sensors | Journal | Implementation | Broad; fast; APC |
| IEEE Access, https://ieeeaccess.ieee.org | Journal | Implementation | Broad; APC; reviewers expect baselines |
| The Aeronautical Journal (Cambridge / RAeS), https://www.cambridge.org/core/journals/aeronautical-journal | Journal | Implementation | Published the closest piston-engine AD paper (2026); higher bar |
| Engineering Applications of AI / Reliability Engineering & System Safety (Elsevier) | Journal | Implementation, only after E1-E5 are strong | Stretch targets |

### Survey vs implementation, and overlap
- A survey's contribution is synthesis (taxonomy, audit, agenda). An implementation paper's contribution is a tested method and its results.
- **Overlap risk:** do not reuse paragraphs between the two papers. Do not present our system as a surveyed study inside our own survey, beyond a short disclosed mention. Do not split one experiment across two papers ("salami slicing").
- **Order (college requirement, both compulsory): survey first, then implementation.**
  - This order suits the project: the survey needs no new experiments, so the E1-E5 experiments run while the survey is being written and reviewed.
  - The implementation paper then cites the survey for its related-work section and its gap statement.
  - The survey may mention ANUMAAN only as a short, disclosed example in the "open challenges" section, never as a screened study.
- Declare AI-tool use honestly, as each journal's policy requires.

---

## Phase 9. Final verdict

| Criterion | Score | Evidence |
|---|---|---|
| Problem significance | 7/10 | Real DRDO need; single-engine UAV loss risk; niche but genuine |
| Research relevance | 6/10 | Sits on active trends (conformal AD, sim-to-real, LLM agents), but each is crowded |
| Technical depth | 6/10 | Broad, careful engineering; each scientific component is standard |
| Existing literature gap | 6/10 | Piston / UAV engine AI is thin; false-alarm-controlled evaluation on real flight appears absent. Both are niche gaps, not field-level ones |
| Originality and novelty | 4/10 | No new algorithm; novelty is application, evaluation protocol and possibly FlyHash on engine residuals, all unproven |
| Implementation maturity | 8/10 | Running, tested (766 tests), deployed system |
| Experimental maturity (added) | 3/10 | No baselines, no ablations, detector never run on real data |
| Experimental feasibility | 8/10 | All required experiments are CPU-scale and use data already on disk |
| Survey paper potential | 5/10 | Only with the trust-lens scoping angle; generic surveys are redundant |
| Original research paper potential | 5/10 now, about 7/10 after E1-E5 | Depends entirely on baselines and the ACES results |
| Overall publication potential | 5/10 now, 6-7/10 with the mandatory work | |

### SURVEY PAPER
- **Publishable potential: Medium**, with the trust-lens scoping review. Low as a generic DT / PdM survey.
- **Recommended scope:** AI health monitoring of small-aircraft / UAV propulsion, 2015-2026, PRISMA-ScR, with the evidence-class audit.
- **Main contribution:** a taxonomy across false-alarm control, uncertainty, explainability and validation evidence, plus the audit.
- **Biggest obstacle:** too few piston-specific papers. This is solved by the wider "small aircraft / UAV propulsion" scope plus a turbofan comparison stratum.
- **Next:** write the protocol (RQs, queries, criteria) this week, run the Scopus searches, and screen with two members.

### IMPLEMENTATION PAPER
- **Publishable potential: Low today, Medium-High after E1-E5.**
- **Defensible contribution:** calibrated, truth-blind detection and isolation for UAV piston engines, with a false-alarm rate measured on real flights and a semi-synthetic sim-to-real protocol.
- **Required improvements:** run on ACES, the baseline suite, the ablation harness, seeds and statistics.
- **Required experiments:** E1-E5 (E6 is cheap).
- **Biggest obstacle:** no real faulty-engine data. The answer is the semi-synthetic E3, plus honesty in the claims.
- **Next:** E1 (ACES false alarms) first, because it decides whether the headline claim survives.

### Category
**2. Research candidate.** On research merit alone, the implementation paper is the stronger output. Both papers are compulsory for the college (survey first, then implementation), so the plan is:
- the survey uses the scoping and trust-lens framing, the only version that is not redundant;
- the implementation paper is held until E1-E5 are done.

---

## Research supervisor's assessment

1. **Worth publishing?** Yes, but not as it stands. Today it is a strong engineering project with no baselines. With about 3-5 weeks of focused experiments it becomes a credible applied-AI paper.
2. **Both papers?** Yes, and both are compulsory. Write the scoping review first; it needs only literature work. Run E1-E5 in parallel so the implementation paper is ready by the time the survey is submitted. Expect the survey in a mid-tier venue and the implementation paper to depend on the experiment results.
3. **Strongest contribution:** false-alarm-controlled, calibrated detection and isolation for UAV piston engines, shown on real flight data (ACES) plus a semi-synthetic sim-to-real protocol, against standard baselines.
4. **Biggest novelty problem:** every component already exists in the literature, and the closest competitors (arXiv 2604.22777, IEEE TAES 2024, Aeronautical Journal 2026) already do simulation-driven or real-data piston / UAV engine diagnosis. Novelty must come from the evaluation and the evidence, not the architecture.
5. **What to do next, in two parallel tracks:**
   - **Track 1, survey (first deliverable, all four members):**
     - (s1) Write the scoping-review protocol: RQs, queries, criteria.
     - (s2) Run the Scopus searches and log them.
     - (s3) Two-reviewer screening, with a PRISMA-ScR flow diagram.
     - (s4) Extraction into the taxonomy and the evidence-class audit.
     - (s5) Write, mock review, revise, submit.
     - One survey paper for the whole team (not one per member). Its sections are divided so each member researches and drafts one part: M1 platform / data and validation evidence, M2 detection and false-alarm control, M3 diagnosis and explanation, M4 prognostics / uncertainty and the evidence-class audit.
   - **Track 2, implementation experiments (in parallel):**
     - (a) Run the detector on ACES and measure alarms per hour.
     - (b) Build the baseline and ablation harness.
     - (c) Run the semi-synthetic injection on ACES.
     - (d) Run the isolation vs classifier comparison under shift.
     - Owners: M2 Prasad (a, b, detection side); M3 Krushna (d, the isolation side of b); M1 Aayush (c, data pipeline and release); M4 Suyash (statistics, seeds, reports).
6. **Avoid wasting time on:**
   - 3D realism, new UI, more engines, federated / INT8 / OSA-CBM wiring;
   - copilot features;
   - chasing C-MAPSS state of the art;
   - the connectome reservoir (report it as a negative result, do not develop it);
   - generic DT / PdM surveys;
   - point-adjusted F1;
   - any sentence that presents simulation results as field performance.

---

## Sources checked for this evaluation (beyond the verified roster)

- Dasgupta, Sheehan, Stevens, Navlakha (2018), "A neural data structure for novelty detection", PNAS 115(51), 10.1073/pnas.1814448115: https://pmc.ncbi.nlm.nih.gov/articles/PMC6304992
- Li, Xu, Ding (2026), "An improved deep autoencoder framework for aviation piston engine unsupervised anomaly detection considering the real-life data characteristics", The Aeronautical Journal: https://www.cambridge.org/core/journals/aeronautical-journal/article/an-improved-deep-autoencoder-framework-for-aviation-piston-engine-unsupervised-anomaly-detection-considering-the-reallife-data-characteristics/5CEDFA8C7CA73DC4984E00EEE760AF63 (abstract only; DOI not yet fetched)
- "An Intelligent Fault Diagnosis Method for General Aviation Aircraft Based on Multi-Fidelity Digital Twin and FMEA Knowledge Enhancement", arXiv 2604.22777 (preprint): https://arxiv.org/abs/2604.22777
- Macer, Jennions, Avdelidis (2025), ontology-based digital twin review, Applied Sciences 15(20) 11136: https://www.mdpi.com/2076-3417/15/20/11136
- Conformal AD in industry (ESREL 2025, PolyU): https://research.polyu.edu.hk/en/publications/conformal-machine-learning-for-reliable-anomaly-detection-in-indu/
- Sim-to-real in PHM, "From Physics to Machine Learning and Back, Part II" (arXiv 2509.21207, preprint): https://arxiv.org/pdf/2509.21207

Not yet verified, so do not cite until checked:
- the RESS 2026 conformal framework;
- the JCDE aircraft-engine life-cycle review (10.1093/JCDE/QWAG023);
- foundational DOIs written from memory: none left. Dasgupta 2017, Saxena 2008 (10.1109/phm.2008.4711414), Angelopoulos and Bates (arXiv 2107.07511) and Kim et al. 2022 were checked on 23 Dec; see papers/Extra_Credible_Sources/README.md.
