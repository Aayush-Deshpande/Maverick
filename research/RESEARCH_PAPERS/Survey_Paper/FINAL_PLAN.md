# Survey paper: final plan (28 December 2026)

This file wins over HANDOFF.md, OUTLINE.md and PROTOCOL.md where they differ. One single paper, not divided between people.

## 1. Decisions
- **Title**  Digital-Twin-Enabled AI for UAV Engine Health Monitoring: A Survey of Detection, Diagnosis, Prognostics and LLM-Assisted Maintenance
- **Question**  When a system moves from a sensor reading to a diagnosis and then to advice, which of those steps did the authors actually test?
- **Contribution**  A comparison of the data, held-out units, decision tasks and checks on generated advice, followed by a reporting checklist. Treat the twin as software connecting observations, model state and tools. Leave hardware design, thermodynamics and detailed mechanics outside the review.
- **Scope**  The 30 selected journal papers in Section 3 include background and reviews. Stay within 20 to 30 papers in total. Use the selection log and [novelty audit](NOVELTY_AUDIT.md) to keep implementation evidence separate.
- **Selection**  Targeted screening of the local collection and earlier OpenAlex and Crossref lists. Source coverage checked by ISSN. Describe findings as applying to the papers reviewed. No systematic review or PRISMA claim.
- **Length**  6,000 to 8,000 words. Use IEEE references. Assign numbers after the text is stable.
- **ANUMAAN**  One disclosed sentence under Future Scope. Reserve the implementation, experiments and original results for the separate paper. No claim that the project was built from the later papers.

## 2. Format (given by the college, keep this order and these names)
| Section | Content |
|---|---|
| 1 Title | above |
| 2 Abstract | 150 to 250 words: topic, objective, review approach, major findings with numbers, conclusion. Written last |
| 3 Keywords | UAV engine health monitoring; anomaly detection; fault diagnosis; remaining useful life; LLM agents; digital twin |
| 4 Introduction | What the topic is, why it matters, what problem, objective. Then: how papers were chosen, and how this survey differs from Wang 2026 and Di Maggio 2025 (review) |
| 5 Literature Review | 5.1 digital twins and data; 5.2 anomaly detection (drafted) with a short part on brain-inspired detection; 5.3 fault diagnosis; 5.4 AI agents and assistants; 5.5 remaining useful life |
| 6 Comparative Analysis | Big table: method, technology, advantages, limitations, **tested on**, unseen machine or flight yes/no, false alarms per hour yes/no, uncertainty yes/no. Then counts and one chart |
| 7 Research Gaps and Challenges | Each gap backed by a count from section 6 |
| 8 Future Scope | One direction per gap, and the reporting checklist |
| 9 Conclusion | Answers, and limits of this survey |
| 10 References | IEEE style, every DOI checked |

## 3. Selected papers

For papers 01 to 28, use the ID to open `var/survey_text/<ID>.txt` from the project root. Use the [library index](README.md) for 29 and 30. Paper 30 is pending full text. Exclude it from results, counts and citations until checked. [PAPER_SCREENING.csv](PAPER_SCREENING.csv) gives exact titles, identifiers, PDF paths, source coverage and prior list membership. [SELECTION.md](SELECTION.md) records the selection method, exceptions and draft reconciliation.

| Section | ID | Study | Evidence or role | What to compare and what to check |
|---|---|---|---|---|
| 5.1 | XC1 | [Kapteyn 2021](https://doi.org/10.1038/s43588-021-00069-0) | Foundation | Connects observations, uncertainty and decisions. Wing calibration and simulated UAV damage do not establish engine performance. |
| 5.1 | A01 | [Papacharalampopoulos 2026](https://doi.org/10.3390/pr14142298) | Transfer | Compares twin supervision with and without generated reports. The process simulation separates decision logic from the language layer. |
| 5.1 | A02 | [Reis 2025](https://doi.org/10.3390/s25164944) | UAV | Links irregular flight telemetry to edge detection. Separate recorded cases from added anomalies in Section 6. |
| 5.1 | S04 | [Wu 2025](https://doi.org/10.1007/s40747-025-02027-z) | Engine benchmark | Links gas-path life estimates to a twin display. C-MAPSS tests and display timing answer different questions. |
| 5.2 | P01 | [Grigore-Müler 2026](https://doi.org/10.3390/technologies14120794) | Piston simulation | Closest simulated small-aircraft monitoring loop. Trace shared assumptions in fault generation and life labels in Section 7.10. |
| 5.2 | P02 | [Erdem 2026](https://doi.org/10.3390/aerospace13121156) | Engine flight | Tests expected fuel flow and exhaust temperature on held-out flights. A baseline error cannot establish alarm performance. |
| 5.2 | P12 | [Khattak 2024](https://doi.org/10.1016/j.heliyon.2024.e25120) | Piston flight | Grounds prediction in piston flight records. Inspect temperature-based flameout definitions before treating outcomes as confirmed failures. |
| 5.2 | N24 | [Sezgin 2026](https://doi.org/10.3390/s26206376) | UAV | Whole-flight separation and alarms per hour make alarm burden comparable. ALFA includes aircraft systems beyond engines. |
| 5.2 | P04 | [Mudasir 2026](https://doi.org/10.1080/09540091.2026.2707826) | Transfer | Contrasts calibrated windows with continuous process runs. Useful for identifying the denominator behind a false-alarm promise. |
| 5.2 | P11 | [Yan 2026](https://doi.org/10.3390/math14183413) | Engine flight | Pairs N-CMAPSS with civil aircraft recorder data. Check retraining and labels before describing the comparison as transfer. |
| 5.2 | XA1 | [Dasgupta 2018](https://doi.org/10.1073/pnas.1814448115) | Foundation | Explains familiarity and novelty scoring directly. Odour evidence supplies no engine accuracy. |
| 5.3 | K01 | [Li 2024](https://doi.org/10.3390/pr12020367) | UAV engine rig | A rare direct UAV engine study. Preset physical faults and vibration images support a small-sample comparison. Check whether runs overlap. |
| 5.3 | K02 | [Yuan 2026](https://doi.org/10.1038/s41598-026-36883-7) | Engine records | Bayesian ranking of causes from fault records. A random record split leaves transfer to a different engine open. |
| 5.3 | K03 | [Karkadakattil 2026](https://doi.org/10.2478/tar-2026-0007) | UAV simulation | Compare SHAP feature attribution with language explanations. Synthetic telemetry can show model behaviour, not confirmed engine causes. |
| 5.3 | N17 | [Wei 2026](https://doi.org/10.1016/j.cja.2026.104600) | Piston twin | Closest architectural overlap. Use publisher Sections 7.7 to 7.9 and Table 6 for reports, drift and NGAFID augmentation. Local copy differs. |
| 5.3 | N18 | [Phoulady 2026](https://doi.org/10.1109/access.2026.3715214) | Piston flight | Distinguishes sensor and valve signatures in retrospective logs. Annotated intervals lack independent maintenance confirmation. |
| 5.3 | N19 | [Wang 2026](https://doi.org/10.3390/electronics15235502) | Review | Closest competing review of general aviation anomaly evidence. Use in the introduction and separate abnormal operation from degradation. |
| 5.4 | K04 | [Zhu 2026](https://doi.org/10.3390/app16189247) | Transfer | Separates choosing a source, retrieving the right passage and answering a bearing question. Tables 7 and 10 use different tests. |
| 5.4 | N01 | [Fahim 2026](https://doi.org/10.3390/info17121197) | Transfer | Rules-only control and a separate claim audit expose failures hidden by location accuracy. Use Sections 5.1 and 5.2. |
| 5.4 | N03 | [Xie 2025](https://doi.org/10.1038/s41598-025-02643-2) | UAV | Troubleshooting from UAV records and manuals. Answer overlap on new cases gives no flight-level diagnostic accuracy. |
| 5.4 | K09 | [Di Maggio 2025](https://doi.org/10.3390/app152111515) | Review | Prior review of maintenance agents and delegated action. Compare its scope in the introduction. |
| 5.4 | K05 | [Di Maggio 2026](https://doi.org/10.3390/app16062812) | Demonstration | Shows repeatable signal analysis with saved tool outputs. No controlled diagnostic comparison in Sections 5 and 6. |
| 5.4 | N02 | [Maione 2026](https://doi.org/10.1016/j.oceaneng.2026.127078) | Transfer | Ship data with injected changes separates a detector from an agent calling tools. Detection delay alone cannot show operator benefit. |
| 5.4 | N05 | [Galitsky and Rybalov 2026](https://doi.org/10.3390/pr14020322) | Transfer | Tests rival explanations on synthetic process cases. Compare its logic checks with Fahim's direct tool checks. |
| 5.5 | S01 | [Özcan 2025](https://doi.org/10.1038/s41598-025-23473-2) | Engine benchmark | Tests how split choice changes remaining-life results and the apparent case for scheduling. |
| 5.5 | S06 | [Lang 2026](https://doi.org/10.1109/access.2026.3751338) | Engine benchmark | Distinguishes coverage across windows from the guarantee a maintainer would need for a particular engine. |
| 5.5 | S11 | [Tang 2026](https://doi.org/10.1371/journal.pone.0347312) | Engine benchmark | Tests missing sensor inputs in turbofan life prediction. Separate imposed missingness from physical sensor failures. |
| 5.5 | XC3 | [Arias Chao 2021](https://doi.org/10.3390/data6010005) | Dataset | Documents how flight profiles drive simulated degradation in N-CMAPSS. Use to classify downstream tests correctly. |
| 5.5 | S12 | [He et al. 2026](https://doi.org/10.3390/drones10090705) | UAV engine test | Compare a physical run-to-failure dataset with simulated turbofan benchmarks. Section 3.1 uses a random split. |
| 5.5 | S13 | [Faizanbasha A. and U. Rizwan 2025](https://doi.org/10.1016/j.ress.2025.110919) | Full text pending | Examine how a life estimate informs a maintenance or abort decision after full-text verification. Keep this as an application of prognostics. |

## 4. Extraction rules

For Wei use the [journal pre-proof](https://www.sciencedirect.com/science/article/pii/S1000936126005388) for the revised methods and NGAFID results. The local preprint covers a different version. For Kapteyn match the manuscript by title and authors. Check every number against its own version and cite the table or section. For Fahim keep the Table 5 subset separate from the report audit and the broader case count in Section 7.

In Section 6 give each fully reviewed paper a row. Filter by eligibility before computing each proportion. For example, alarm rates apply to detectors and unsupported claims apply to systems generating explanations. Keep missing reports as "no" in the chart and record applicability separately. An uncertainty interval on a study average is different from uncertainty supplied for a diagnosis. Do not pool event, window and flight results.

## 5. What makes a survey pass
| Rule | Source | How we meet it |
|---|---|---|
| Fresh conclusions from many recent papers, not summaries | IEEE Access, submission guidelines | The "tested on" table and its counts |
| Classify the literature, develop a perspective, evaluate trends | ACM Computing Surveys, author guidelines (long survey) | Classes by task, method and evidence |
| Avoid the six common reasons for rejection: weak motivation, weak concept, poor design, flawed method, too little new knowledge, poor writing | Kembro et al. 2025, 10.1108/ijpdlm-03-2025-0125 (abstract read) | Check the draft against each |
| Readable for people outside the specialty, few equations | IEEE Communications Surveys and Tutorials, guidelines | Simple English |
| A review that calls itself systematic must follow PRISMA | MDPI, article types | We do not call it systematic |

## 6. Order of work

1. Start the writing stage by reconciling the existing 5.4 draft with the selected agents in Section 3. The earlier draft remains on disk. Then chart and write 5.3, 5.5, 5.1 and finish 5.2, one section per turn. Use the existing DET schema, include advantages and limitations and read the full methods, data, tests and conclusions.
2. Follow [SELECTION.md](SELECTION.md) for which old rows to count. Do not silently delete earlier extraction work.
3. Write Section 6 from the filtered table, then 7, 8, 4, 9 and finally abstract, keywords and title.
4. Check every number in its source version. Run the mock review with .claude/skills/academic-paper-reviewer/SKILL.md. Prepare Survey_Paper.docx in the college format with an AI-use statement.

Commit after every completed section and update this list.

- [x] Original 5.4 draft
- [x] Paper selection and novelty audit
- [ ] 5.4 revised for the selected set
- [ ] 5.3
- [ ] 5.5
- [ ] 5.1
- [ ] 5.2 finished
- [ ] 6
- [ ] 7 and 8
- [ ] 4 and 9
- [ ] abstract, keywords and title
- [ ] number check
- [ ] mock review
- [ ] Word file
