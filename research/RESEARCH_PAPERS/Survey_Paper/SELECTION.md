# Survey selection record

28 December 2026 | [Active plan and selected studies](FINAL_PLAN.md) | [All decisions](PAPER_SCREENING.csv) | [Implementation boundary](NOVELTY_AUDIT.md)

## Decision

The selection contains 30 papers. There are 28 local PDFs, one additional full text online and one publisher record awaiting full text. Anchor the survey in software decisions a reader can test. How was the expected behaviour learned? What did the model flag? Which evidence supported the diagnosis? Did the assistant use the right evidence, and could it decline to answer? Keep engine mechanics to the minimum needed to interpret a label or a dataset.

| Section | Papers | Comparison |
|---|---:|---|
| 5.1 | 4 | Updating state, handling irregular inputs, connecting predictions to tools and separating generated reports from control |
| 5.2 | 7 | Expected behaviour, anomaly scores, threshold calibration and alarm burden |
| 5.3 | 6 | Learned features, probabilistic ranking, SHAP and the quality of fault labels |
| 5.4 | 7 | Retrieval, tool use, evidence checks, conflicting explanations and oversight |
| 5.5 | 6 | Data provenance, missing inputs, split sensitivity, interval coverage and decisions based on predicted life |

Counts and IDs come from the section column in PAPER_SCREENING.csv. The title describes the application. Some evidence comes from other domains. Identify those domains in prose and tables. A physical bearing test, a UAV flight and a text question about a UAV support different conclusions.

## How the pool was narrowed

The register combines the member roster (45), the additional survey list (34) and Extra Credible Sources (25). The initial pool had 104 distinct records, including 81 PDFs under research/papers and 23 catalogue entries without a local PDF. Adding S12 and S13 brings the register to 106 distinct records. The 28 earlier team picks, 35 previous survey entries and the supplied 25 plus seven backups overlap those collections. The membership columns preserve that overlap. The historical plan is in commit 79605ce. The original order of the supplied papers is preserved by user_25_order and user_backup_order.

Screening used title, publication type, local access and task fit first. For shortlisted studies, inspect the data, evaluation or limitations in the extracted text to decide what the paper can support. This pass establishes fit. Detailed extraction, independent PDF checks and study-level result verification belong to the writing pass. Records without accessible full text received a scope decision only. The two raw search exports contain 902 distinct keys combined. They were searched for leads, not counted as screened full papers. This is a purposive sample.

Apply these priorities in order.

1. Require an identifiable journal article and readable full text for evidence extraction. Track pending access separately. Distinguish an author copy from the publisher version.
2. Prefer a direct UAV or piston-engine task with a useful test. Inspect the actual dataset, even when the title mentions UAVs.
3. Admit a different domain when it supplies a missing comparison, such as rules versus agents, claim verification or continuous-run calibration.
4. When roles overlap, prefer stronger controls, distinct evaluation data or a closer software question. Keep foundational work only when needed to understand an included method.
5. Exclude hardware implementation, CAN security, detailed mechanics and general-purpose infrastructure as research topics. Do not assume papers excluded for scope are poor studies.

## Reconciliation with the supplied list

The final set keeps 15 of the proposed 25, adds Khattak and Lang from the backups, and uses 11 other local papers plus the two additions below. It overlaps 22 of the previous 35 and 15 of the former team picks. These figures can be reproduced by filtering each membership column to rows with a section other than out.

| Proposed items left out | Decision |
|---|---|
| Khattach, Kim, Jang | Streaming, visualisation and intrusion prevention are useful implementation references. Reis and Wu cover data handling and the application-facing twin. |
| Simon and Rinehart | Strong engine reference for implementation. Conference proceedings fall outside this journal collection. |
| Nogueira | Best alarm-persistence reserve if detection delay becomes a central question. |
| ReAct and RAG | Keep for the implementation bibliography. Xie and Zhu cover how retrieval and tools are actually evaluated in maintenance. |
| Qi | No local full text. Di Maggio provides a readable review of maintenance agents. |
| Diao | Lang covers the gap between window-level coverage and individual engines. Use Diao if a calibration-method comparison is needed. |
| Dasgupta 2017 | Keep the novelty-detection paper from 2018. The earlier hashing method belongs with the implementation experiments. |

**High-value additions.** Phoulady separates annotated sensor and valve signatures. Yan tests on both benchmark and recorder data. Sezgin measures alarms by operating time. Fahim tests rules alone and audits the reports. Maione distinguishes detection from tool use. Galitsky and Rybalov test competing explanations. Keep both reviews for positioning. A software contribution needs this combination of evidence more than another algorithm leaderboard.

**Added for Section 5.5.** Paper 29, [He et al., Section 3.1](https://www.mdpi.com/2504-446X/10/9/705), describes a physical UAV engine run-to-failure test. Its random split does not establish transfer to another engine. Paper 30, [Faizanbasha A. and U. Rizwan](https://doi.org/10.1016/j.ress.2025.110919), adds a question about how a life prediction informs a decision. Full text is pending. Do not include its findings in the manuscript or evidence denominators until checked.

## Verification notes

- Matched journal DOIs to [Crossref works metadata](https://www.crossref.org/documentation/retrieve-metadata/rest-api). The register uses registered titles, including the publisher spelling of HybirdRAG. Where supplied arXiv identifiers describe conference work, the record retains the arXiv ID. Article identity is separate from evidence quality.
- Used the existing [project coverage record](../../verification/Journal_Scopus_Coverage.md) and the [Elsevier source list](https://downloads.ctfassets.net/o78em1y1w4i4/7xtaTxNiNcWRTeZkV86eNy/4ef1461c78a8526fda60d56a5ed75b37/ext_list_Nov_2026.xlsx) linked from [Scopus content](https://www.elsevier.com/products/scopus/content). All 30 selected papers matched journal sources by ISSN with the publication year covered. Live source search was blocked. Source coverage does not establish a separate Scopus article record or a citation count. Blank coverage on excluded records means unchecked here.
- [Wei, Section 7.9 and Table 6](https://www.sciencedirect.com/science/article/pii/S1000936126005388) includes a real-data comparison absent from N17.txt. Distinguish class-level agreement and augmentation of real training data from a simulator-only system deployed unchanged. No result should be copied between versions.
- Crossref identifies journal works, while the local Kapteyn manuscript identifies the study by title and authors. Use the journal reference. Check page-specific numbers in the version cited.

## Next writing pass

1. **5.4** Keep AGT-1 through AGT-7. Exclude AGT-8 and AGT-9 from the survey. The comparison should move from evidence retrieval to tool output to claim checking. Preserve the distinction between the diagnostic cohort and the sampled reports in Fahim.
2. **5.3** Use K01, K02, K03, N17 and N18 for the comparison. Position N19 as a review in the introduction. An attribution explains which input affected a model. It cannot by itself confirm a physical cause.
3. **5.5 and 5.1** Use XC3 as the dataset description. Count S04 once in 5.1 even if discussed in 5.5.
4. **5.2** Retain DET-1, DET-2 and DET-4. Set aside DET-3, DET-5 and DET-7. Add P12, N24, P11 and XA1. Recompute all counts. Remove the old generalisation about missing hourly alarms.
5. **6** Join rows by normalized DOI to the selected records. Use a separate eligibility flag per question. Reviews, foundations, datasets and demonstrations can appear in the comparison without entering inappropriate denominators. Use "no" for absent reporting. Record an explicit negative result separately from missing evidence. Do not rank dissimilar tasks by raw percentages.
