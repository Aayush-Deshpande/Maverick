# Survey paper outline (college format)

One survey paper for the whole team. It follows the college's survey format (10 sections), with one addition the journals expect: a short "Review method" subsection, so readers can see how the papers were found. The search and screening rules are in [PROTOCOL.md](PROTOCOL.md).

> **Changed 23 Dec 2026:** the survey now uses a chosen core of 28 papers ([FINAL_PICKS.md](../../papers/FINAL_PICKS.md)). Wherever this outline says scoping review, PRISMA or screening, write instead how the papers were selected (topic, credible source, year, relevance). The evidence audit counts "of the 28 papers reviewed", never "of the field".

Nothing in the paper is written until the papers are read and charted. This file says **what goes where**, who drafts it, and which protocol question (RQ) or data feeds it.

Length target: about 6,000-8,000 words plus tables, about 8-12 pages in IEEE two-column. Adjust to the venue chosen at Checkpoint 3.

| # | College section | What goes in it for our topic | Fed by | Draft owner | Target |
|---|---|---|---|---|---|
| 1 | **Title** | One of the three titles in PROTOCOL.md section 1; final choice after the results are known | Results | All | n/a |
| 2 | **Abstract** (150-250 words) | Topic (AI health monitoring of UAV and small-aircraft engines); objective (map methods and trust aspects); approach (scoping review of N papers, Scopus + 3 databases, years); 2-3 main findings with numbers (e.g. "x % of studies use only simulated data"); conclusion | Everything | M2 Prasad, written last | 200 words |
| 3 | **Keywords** (4-6) | Candidate set: UAV engine health monitoring; piston engine; anomaly detection; fault diagnosis; explainable AI; uncertainty quantification. Pick 6 matching the journal's keyword list | n/a | All | n/a |
| 4 | **Introduction** | What the topic is (single piston engine on MALE UAVs, loss of engine = loss of aircraft); why it matters; the problem (threshold-based reactive monitoring, little fault data, nuisance alarms); objective and the 6 RQs; what this survey adds over existing reviews (trust lens + evidence audit); paper organisation. **4.1 Review method** (short): databases, search strings, criteria, two-reviewer screening, kappa, PRISMA-ScR flow diagram | PROTOCOL sections 3-7, prisma_flow.md | M1 Aayush (intro), M4 Suyash (4.1 method) | 1,000 + 500 |
| 5 | **Literature Review** | What researchers proposed, grouped by the system pipeline so each member writes their own module: **5.1** platforms, digital twins and data pipelines (M1); **5.2** anomaly detection and alarm thresholds (M2); **5.3** fault diagnosis and explainability, including LLM maintenance assistants (M3); **5.4** prognostics / RUL, uncertainty and mission reliability (M4). Each subsection: the main approaches, representative papers, how they work in plain words | charting.csv: method, task, asset (RQ1, RQ2, RQ3, RQ4) | M1, M2, M3, M4 one subsection each | 4 x 800 |
| 6 | **Comparative Analysis** | **6.1** big comparison table: paper, asset, task, method, data, evidence class, threshold method, false-alarm rate reported, uncertainty, explanation, baseline, main result. **6.2** advantages and limitations per method family (deep learning vs physics-residual vs hybrid vs Bayesian vs LLM). **6.3** the evidence audit: counts and charts, e.g. share of simulation-only studies, share with no baseline, share reporting a false-alarm rate (RQ5). This is the survey's own contribution | charting.csv | M4 Suyash (6.3 audit, table merge), each member supplies rows for their subsection | 1,200 + table |
| 7 | **Research Gaps and Challenges** | Each gap backed by counts from section 6, not by opinion. Candidates (confirm with data): little real fault data and the sim-to-real gap; false alarms rarely measured on real flight; sensor faults rarely separated from engine faults; uncertainty rarely reported for UAV engines; few studies on piston and diesel aero engines; missing baselines and reproducibility; edge / onboard constraints | Section 6 numbers (RQ6) | M2 Prasad, input from all | 800 |
| 8 | **Future Scope** | One research direction per gap: e.g. semi-synthetic evaluation on real flight data, conformal / calibrated alarms, open benchmarks for piston aero engines, LLM assistants that only explain verified evidence, lightweight onboard models. Our implementation paper can be mentioned in one disclosed sentence | Section 7 | M3 Krushna | 600 |
| 9 | **Conclusion** | Answer each RQ in one or two sentences; the main message; limits of this review (Scopus-indexed and English only, date range, one screening round) | All | M3 Krushna | 300 |
| 10 | **References** | Every included study plus foundational works (residual-based fault detection, C-MAPSS, conformal prediction, fly hashing, PRISMA-ScR). Each one passes the DOI and Scopus check (research/verification/HOW_TO_CHECK.md). Style set by the venue (IEEE by default). Built with the citation-management skill / Zotero | Zotero library | M4 Suyash | 60-120 refs |

Figures and tables planned: PRISMA-ScR flow diagram (section 4.1); taxonomy figure (end of section 5 or start of 6); studies per year by task (section 6); evidence-class bar chart (6.3); big comparison table (6.1).

## Order of writing

1. Sections 5 and 6 first, straight from the charting (each member their subsection and rows).
2. Section 4.1 method, once the PRISMA counts are final.
3. Sections 7 and 8 from the section 6 numbers.
4. Section 4 introduction, then 9 conclusion.
5. Abstract, keywords and title last.
6. Mock peer review (academic-paper-reviewer skill), revise, humanizer pass, AI-use disclosure, format for the venue.

## Before any of this

The papers must be found, screened, read and charted (PROTOCOL.md sections 6-8). The 45 papers already verified for the seminar (research/papers/ROSTER.md) are a starting seed set: they go through the same screening, and they do not replace the protocol search.
