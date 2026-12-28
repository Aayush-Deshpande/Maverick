# Survey paper protocol (scoping review)

One survey paper for the whole team (M1-M4), written before the implementation paper. This protocol is fixed **before** searching, so the review is reproducible. Any later change goes in the change log at the bottom, with the date and the reason.

Reporting standard: PRISMA-ScR, the PRISMA extension for scoping reviews (Tricco et al. 2018, Annals of Internal Medicine; verify the DOI before citing). Background and justification: [../../docs/EVAL_Research_Merit_and_Publication_Strategy.md](../../docs/EVAL_Research_Merit_and_Publication_Strategy.md), Phase 5.

> **Scope change, 23 Dec 2026 (team decision).** The survey is built on a chosen core of 28 papers ([FINAL_PICKS.md](../../papers/FINAL_PICKS.md)), including credible sources that are not Scopus-indexed. That makes it a **structured literature survey, not a scoping review**: the paper must say the papers were selected, and must not claim PRISMA-ScR, exhaustive coverage or percentages "of the field". The research questions (section 3), charting form (section 8) and synthesis (section 9) still apply. Sections 4 to 7 (database search and screening) apply only if the team later upgrades to a full scoping review.

## 1. Working title

Pick one at the end; the content does not depend on the choice.

1. Trustworthy AI for Health Monitoring of Small Aircraft and UAV Propulsion: A Scoping Review of False-Alarm Control, Uncertainty, Explainability and Validation Evidence
2. From Thresholds to Calibrated Inference: A Scoping Review of AI-Based Anomaly Detection and Diagnosis for Piston and Small UAV Engines
3. How Real Is the Evidence? Validation Practices in AI-Driven Engine Health Monitoring for UAVs and General Aviation

## 2. Why a scoping review

The literature is mixed: different engines, datasets, tasks and metrics, so results cannot be pooled (no meta-analysis). The aim is to **map** what methods exist, how trustworthy their evaluation is, and where the gaps are. That is what a scoping review is for (Arksey and O'Malley framework; JBI scoping review guidance).

## 3. Objective and research questions

**Objective:** map AI-based health monitoring methods for small-aircraft and UAV propulsion, and assess how they handle false alarms, uncertainty, explanation and validation evidence.

| RQ | Question |
|---|---|
| RQ1 | Which AI/ML/statistical methods are used for anomaly detection, fault diagnosis and prognostics (RUL) in small-aircraft and UAV propulsion, and on what data? |
| RQ2 | How are alarm thresholds set (fixed, statistical, EVT, conformal), and how many studies report a false-alarm rate or a guarantee? |
| RQ3 | How is uncertainty quantified and reported (none, intervals, Bayesian, conformal)? |
| RQ4 | How are decisions explained, and do studies separate sensor faults from engine faults? |
| RQ5 | What validation evidence is used (simulation, public proxy dataset, real flight healthy, real fault), and is simulation ever presented as field performance? |
| RQ6 | Which open problems recur (sim-to-real gap, scarce fault data, edge constraints, missing baselines), and what research agenda follows? |

## 4. Eligibility (PCC framework)

| Element | Included | Excluded |
|---|---|---|
| **Population (asset)** | Piston (spark or diesel), rotary (Wankel) and small turbine aero engines; UAV propulsion; general-aviation engines. **Comparison stratum:** turbofan / aero gas-turbine studies, only if they address false alarms, uncertainty, explanation or sim-to-real (RQ2-RQ5) | Ground vehicles, ships, power-plant turbines, pure electric drones (unless they include an engine), airframe-only or structural PHM |
| **Concept (method)** | AI, ML, deep learning, Bayesian, statistical or hybrid physics + data methods for detection, diagnosis, prognostics or maintenance decision support, with at least one quantitative result | Pure physics, CFD, combustion or materials studies; hardware-only papers; papers with no evaluation |
| **Context** | Any data source (simulation, test bench, flight) | none |
| **Publication type** | Peer-reviewed journal articles and conference papers indexed in Scopus | Preprints, theses, book chapters, editorials, patents. Reviews are not charted but are used for snowballing |
| **Years** | 2015 to the search date | Before 2015 (foundational works are cited, not screened) |
| **Language** | English | Other languages |
| **Integrity** | n/a | Retracted papers; predatory or hijacked journals; full text not obtainable |

Open decision for the team: conference papers are included because the piston/UAV niche is small. If the college or guide requires journals only, change this row and log it.

## 5. Information sources

| Source | Role | Access |
|---|---|---|
| **Scopus** | Primary search (required) | Scopus **search** needs a subscription: ask the college library for access. Scopus Preview (free) only checks journals on scopus.com/sources |
| IEEE Xplore | Secondary search | Free search, PDFs through library |
| ScienceDirect | Secondary search | Free search |
| SpringerLink | Secondary search | Free search |
| Backward and forward snowballing | On every included paper | Google Scholar / Semantic Scholar "cited by" |

If Scopus search access is not available, run the strings in the secondary databases and confirm each included paper's journal or proceedings on scopus.com/sources (research/verification/HOW_TO_CHECK.md). Record which route was used.

## 6. Search strings (Scopus syntax)

Run each string, record the date and the hit count in `search_log.csv`, and export results as RIS or CSV. Adjust only if the hit count is unmanageable (> 1,500) or clearly too small (< 50), and log every change.

**S1. Piston, rotary and small aero engines**
```
TITLE-ABS-KEY (
  ( "piston engine*" OR "reciprocating engine*" OR "rotary engine*" OR wankel
    OR "aviation piston" OR "aircraft piston" OR "general aviation" OR "light aircraft"
    OR "heavy fuel engine*" OR "aero diesel" OR "aircraft diesel" )
  AND ( "anomaly detection" OR "fault detection" OR "fault diagnos*" OR "fault isolation"
    OR "health monitoring" OR "condition monitoring" OR prognos* OR "remaining useful life"
    OR "predictive maintenance" OR "misfire" )
  AND ( "machine learning" OR "deep learning" OR "neural network*" OR "artificial intelligence"
    OR bayesian OR "data-driven" OR "digital twin" OR autoencoder OR "support vector"
    OR "random forest" OR "kalman" OR "statistical" )
)
AND PUBYEAR > 2014
AND ( LIMIT-TO ( DOCTYPE , "ar" ) OR LIMIT-TO ( DOCTYPE , "cp" ) )
AND LIMIT-TO ( LANGUAGE , "English" )
```
Note: "piston engine" also returns car engines; screening removes them by the asset rule.

**S2. UAV propulsion**
```
TITLE-ABS-KEY (
  ( uav OR uas OR "unmanned aerial vehicle*" OR "unmanned aircraft" OR drone* OR rpas )
  AND ( engine* OR propulsion OR powerplant OR "power plant" )
  AND ( "anomaly detection" OR "fault detection" OR "fault diagnos*" OR "health monitoring"
    OR prognos* OR "remaining useful life" OR "predictive maintenance" )
  AND ( "machine learning" OR "deep learning" OR "neural network*" OR "artificial intelligence"
    OR bayesian OR "data-driven" OR "digital twin" )
)
AND PUBYEAR > 2014
AND ( LIMIT-TO ( DOCTYPE , "ar" ) OR LIMIT-TO ( DOCTYPE , "cp" ) )
AND LIMIT-TO ( LANGUAGE , "English" )
```

**S3. Comparison stratum: aero gas turbines with trust aspects**
```
TITLE-ABS-KEY (
  ( "aero engine*" OR "aero-engine*" OR aeroengine* OR "aircraft engine*" OR turbofan
    OR "gas turbine engine*" OR "c-mapss" OR cmapss )
  AND ( "anomaly detection" OR "fault diagnos*" OR "remaining useful life" OR prognos* )
  AND ( "false alarm*" OR conformal OR "uncertainty quantification" OR "prediction interval*"
    OR explainab* OR interpretab* OR "sim-to-real" OR "domain adaptation" OR "digital twin" )
)
AND PUBYEAR > 2019
AND ( LIMIT-TO ( DOCTYPE , "ar" ) )
AND LIMIT-TO ( LANGUAGE , "English" )
```
S3 is limited to journals from 2020 on because turbofan work is very large. It is a comparison stratum, not the core.

The IEEE Xplore, ScienceDirect and SpringerLink versions use the same three blocks with each site's syntax; write the exact string used into `search_log.csv`.

## 7. Selection process

1. **Collect:** import all exports into one library (Zotero, free) and remove duplicates by DOI, then by title. Record counts before and after.
2. **Pilot:** all four members screen the same 30 random records by title and abstract. Discuss disagreements and sharpen section 4 if needed (log it).
3. **Title/abstract screening:** each record is screened by **two** members independently (Rayyan, free, blind mode; or a shared sheet with hidden columns). A third member resolves conflicts. Report Cohen's kappa.
4. **Full-text screening:** same two-reviewer rule. Every exclusion gets one reason code: `E1 wrong asset`, `E2 no AI/statistical method`, `E3 no quantitative evaluation`, `E4 wrong publication type`, `E5 not English`, `E6 retracted or predatory`, `E7 no full text`, `E8 duplicate`.
5. **Snowballing:** backward and forward on included papers, screened with the same rules, counted separately in the flow diagram.
6. **Check:** every included paper passes the DOI and Scopus checks in research/verification/HOW_TO_CHECK.md.

AI tools: the `sr-screener` skill can act as a second screener only if a member checks every AI decision. Its use is declared in the paper's methods and AI-use disclosure, as journals require.

## 8. Data charting form

One row per included study in `charting.csv`. Two members chart the first 10 studies independently to check that the form is understood the same way; after that one member charts and another checks.

| Field | Values |
|---|---|
| id, authors, year, title, venue, DOI, doc type | free text |
| asset | piston spark / piston diesel / rotary / small turbine / turbofan / UAV unspecified |
| task | detection / diagnosis / prognostics / decision support (multiple allowed) |
| model family | physics residual / data-driven / hybrid |
| method | e.g. autoencoder, LSTM, CNN, random forest, Bayesian network, Kalman, LLM |
| data source | simulation / test bench / real flight healthy / real flight with faults / public dataset (name) |
| evidence class | SIMULATION / PUBLIC_PROXY / REAL_FLIGHT / REAL_FAULT |
| fault types covered | list |
| threshold method | fixed / statistical (sigma) / EVT / conformal / learned / none |
| false-alarm rate reported | yes (value + unit) / no |
| uncertainty | none / interval / Bayesian / conformal / ensemble |
| explanation | none / attribution (SHAP, LIME) / evidence decomposition / rule-based / LLM narrative |
| sensor vs engine fault separated | yes / no |
| baseline compared | yes (which) / no |
| seeds or folds reported | number / no |
| main metric and value | as written, with the table or figure number |
| edge or compute cost reported | yes / no |
| code or data released | yes (link) / no |
| stated limitations | quote or short summary |
| charted by, checked by | initials |

No quality score is required in a scoping review. The yes/no fields (false-alarm rate, baseline, seeds, release, evidence class) form the **evidence-class audit**, which is this survey's own contribution.

## 9. Synthesis

- **Numbers:** counts and percentages per field, cross-tabs (e.g. evidence class x asset, threshold method x year).
- **Taxonomy figure:** asset, task, model family, threshold, uncertainty, explanation, evidence class.
- **Narrative per RQ**, with representative studies.
- **Evidence-class audit:** share of studies that are simulation-only, have no baseline, report no false-alarm rate, etc.
- **Gaps and agenda** (RQ6), each gap backed by counts from the charting.

## 10. Paper structure and owners

One paper; each member drafts the sections for their part, Prasad merges. The structure follows the college survey format (Title, Abstract, Keywords, Introduction, Literature Review, Comparative Analysis, Research Gaps and Challenges, Future Scope, Conclusion, References), with a short "Review method" subsection added to the Introduction. Section-by-section content, owners and lengths: [OUTLINE.md](OUTLINE.md).

Screening load: split the records into four equal piles; each pile is screened by its owner plus one rotating second reviewer.

## 11. Timeline (target, adjust with the guide)

| Week | Work |
|---|---|
| 1 | Approve this protocol with the guide; get Scopus access; optional registration on OSF Registries |
| 2 | Run searches, export, remove duplicates, pilot screening |
| 3-4 | Title/abstract screening |
| 5-6 | Full-text screening and snowballing |
| 6-7 | Charting |
| 8-9 | Synthesis, figures, draft |
| 10 | Mock peer review (academic-paper-reviewer skill), revise, final checks |
| 11 | Venue chosen with the guide (Checkpoint 3), format, submit |

The implementation experiments (E1-E5 in the evaluation doc) run in parallel and do not block the survey.

## 12. Files this review produces

| File | Content |
|---|---|
| `search_log.csv` | database, date, exact string, hit count, export file |
| `exports/` | raw RIS/CSV exports (keep untouched) |
| `screening_ta.csv`, `screening_ft.csv` | record id, reviewer 1, reviewer 2, decision, reason code |
| `charting.csv` | section 8 form |
| `prisma_flow.md` | counts for the PRISMA-ScR diagram |
| `CHANGELOG` section below | every protocol change |

## 13. Protocol change log

| Date | Change | Reason |
|---|---|---|
| 2026-12-21 | Protocol v1 written | n/a |
| 2026-12-22 | Section 10 now follows the college survey format; details moved to OUTLINE.md | College format received |
| 2026-12-23 | Structured survey on a 28-paper core; credible non-Scopus sources allowed; database search and PRISMA screening now optional | Team wants about 25 papers (minimum 20) |
| 2026-12-28 | Charting form: field "tested on unseen unit" (another engine, aircraft or flight) added; charting of module 2 started | It decides how far a result can be trusted |
