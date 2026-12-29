# Research pack: RESUME HERE

Branch `research` only. Update this block at every commit and at the end of every session. Rules: [AGENTS.md](AGENTS.md). Project state and results: [context.md](context.md). Instructions: handoff/RESEARCH_PACK_PLAYBOOK.md (local, gitignored).

## Resume here (last updated 29 Dec 2026)

| Field | Value |
|---|---|
| Phase | Survey manuscript revised, illustrated and checked. Author review pending. |
| Last commit | See git log -3. Everything is committed. |
| Exact next step | Survey: follow [PUBLISHING_NEXT_STEPS.md](RESEARCH_PAPERS/Survey_Paper/PUBLISHING_NEXT_STEPS.md). Seminar: the finished pack is in [FINAL_DELIVERABLES](../FINAL_DELIVERABLES/README.md), study from Shared/Study_Guide. |
| Survey paper, current | **Version 3 (29 Dec): ML and DL focus, title unchanged. Read [HANDOFF](RESEARCH_PAPERS/Survey_Paper/Revision_3/HANDOFF.md).** Version 2 is kept for reference |
| Survey version 2 | The latest master brief supersedes the older title and section order. See the [verification report](RESEARCH_PAPERS/Survey_Paper/Revision_2/ANUMAAN_Revision_Report.md). |
| Implementation paper | [Novelty audit](RESEARCH_PAPERS/Survey_Paper/NOVELTY_AUDIT.md). Test whether claims match the correct sensor, unit, engine, time and manual passage. This study is proposed. |
| Fly experiment | DONE 23 Dec (experiments/fly_detector/README.md): improved FlyHash 8.8 -> 40.8 % caught, ties Mahalanobis, slightly behind kNN; real ACES false alarms measured |
| Extra sources | papers/Extra_Credible_Sources/ (23 Dec): 25 papers from leading labs, Scopus not required (Prasad); A1 PDF must be saved by hand. Seminar picks stay Scopus-only |
| Datasets | docs/DATASETS_What_To_Use.md: use ACES (many more channels), NGAFID, Marine Engine Fault; skip bearings, ALFA, SKAB. First step after the Beta deploy: run the app on ACES with the simulator off |
| Real faults | DONE 26 Dec (experiments/real_faults): marine diesel. Diagnosis overconfident (93 % claimed, 57 % right), false alarms 13 to 20 % against 1 %. Then (Plan 2): following drift NOT solved (adaptive threshold misses every fault with our 3-of-5 rule); confidence made honest with real fault examples (85 % claimed, 82 % right), not with healthy data alone. Next: ACES flights |
| Real flights | DONE 26 Dec (experiments/aces_app): whole app on 11.1 h of healthy NASA flight, NOT ready. Fixed on Beta: 0.53 false alarms per hour (target 0.1); four flights are NOT healthy (no combustion for 3 to 13 min). As shipped 69 % of the time in alarm; best version 1.5 %, 0.54 false alarms per hour against 0.1. Physics model did not help on this modified engine. App faults to fix on Beta: frozen-sensor check, made-up vibration, stops above 36,089 ft, 39 h must read 36 h |
| Paper verdicts | DONE 26 Dec (docs/PAPER_VERDICTS.md): 25 keep, 3 swaps proposed, survey structure. Based on abstracts and searched passages, not full readings |
| Paper directions | docs/NOVELTY_AND_PAPER_DIRECTIONS.md (26 Dec): recommended implementation paper is trust signals for a simulation-built diagnosis on real data; closest competitors listed. Fly memory result: experiments/fly_memory |
| Remaining life | 26 Dec: invented wear speeds and failure rates found in the app. Redesign with published laws tested in experiments/life_physics (faults shorten the right part's life, SIM). Logic and validation of every step: docs/HOW_ANUMAAN_DECIDES.md. Sources: papers/Life_Physics_Sources. Next: settle the open points there, then build on Beta |
| Fly brain | Improved detector is in the app on Beta (D83), full-app results unchanged. Open: fly wiring with little training data (E19 follow-up) |
| Then | Phase 4: study notes, dossiers, deck outlines, figure crops for the 20 picks; then Phases 5-6 deliverables; Checkpoint 3 (venues); Phase 7 papers |

## Second survey revision (29 Dec 2026)

Use [Revision_2](RESEARCH_PAPERS/Survey_Paper/Revision_2/HANDOFF.md) and the new root v2 documents. Corrected the normalized life target and added the policy abstract. The register reconciles 30 core and nine additional records. Word and PDF checks passed. Review the remaining publisher and authorship questions in the revision report.

## Survey revision (28 Dec 2026)

Historical first revision. The superseded drafts and ZIPs were moved to the Recycle Bin on 29 December 2026. Use Revision_2. Revised the prose, redrew all five figures, checked the alarm comparison against Tables 9 and 10, and clarified the physical wear endpoint. Word and PDF agree on 364 text items over 26 pages. All 38 bibliography records and 30 chart mappings passed the local checks. The team byline and CSBS affiliation now follow context.md. Only the version 2 copies remain in the project root. Correspondence details and venue remain open.

## Survey manuscript (28 Dec 2026)

Reviewed relevant full-text passages for 28 local papers and one publisher article. Paper 30 remains metadata only. The structured narrative review includes nine supplementary references. The Word and PDF versions matched across 364 text items on 26 pages. The package includes the selection chart, evidence matrix, BibTeX, editable figures and verification report. No application files changed.

## Survey additions (28 Dec 2026)

Added S12 and S13 as 29 and 30 under Section 5.5. Survey title unchanged. Both have Crossref records and November Scopus source-list extracts, rows 12449 and 40299. Local PDF downloads unavailable. Use the online He article and defer extraction for S13 pending full-text access. No draft changes.

## Survey library (28 Dec 2026)

[Library index](RESEARCH_PAPERS/Survey_Paper/README.md) links 28 numbered PDF and PNG pairs. Original files unchanged. 14 author previews, 11 ISSN screenshots and 3 labelled extracts of the November Elsevier source list for 01, 11 and 28. Scopus blocked direct source pages. Verified matched stems and PDF copies. Writing order unchanged.

## Survey selection and novelty audit (28 Dec 2026)

Compared the supplied shortlist and backups with both older selections. PAPER_SCREENING.csv records 104 decisions including 81 local PDFs. Verified paths, identifiers, source-year coverage, links, counts and the 10 retained chart rows. Used Crossref REST works (https://www.crossref.org/documentation/retrieve-metadata/rest-api), Playwright 1.66.0 (https://playwright.dev/docs/api/class-page) and Elsevier's November 2026 source list (https://www.elsevier.com/products/scopus/content). Live Scopus search blocked. See SELECTION.md for the source list link and Wei version distinction. No draft, extraction rows, application code or experiments changed. Earlier survey counts and next steps below are historical.

## Survey section 5.4 (28 Dec 2026)

Charted N01, N02, N03, N05, K04, K05, K09, XD1 and XD2 from local full texts. Added advantages alongside limitations_stated. Keep ReAct and RAG as method references only. Separate the review from empirical tests. Fahim Table 5 covers 220 cases despite the broader wording in Section 7. Recheck against PDFs at the planned number check. Next is 5.3 under FINAL_PLAN.md.

## Status

| Phase | State |
|---|---|
| 1 Project understood, context.md | done |
| Checkpoint 1 (team, guide, modules) | done |
| 2 docs 00-07 | done |
| 2 docs 08-14 | in progress (08, 09 written 19 Dec); docs/EVAL_Research_Merit_and_Publication_Strategy.md (21 Dec): novelty, gaps, experiments E1-E6, venues |
| 2 doc 15, mental_model, research/README.md | after the paper picks (15 lists the anchor papers) |
| 3 Papers | 45 verified candidates (Crossref, PDF, journal-level Scopus for all; paper-level for 26); more coming from agent search |
| Checkpoint 2 | waiting |
| 4-7 | not started |

## Facts a fresh session needs

- Paper rules (Prasad): Scopus-indexed journals only, 2025-2026 (2024 only for UAV / piston engines), applied AI/ML, explainable by CS students, relevant to ANUMAAN and PS-26054.
- Scopus proof: journal level is enough (Prasad, 19 Dec); paper-level check stopped at 26/45.
- PDFs are gitignored (research/papers/**/*.pdf); everything else is committed.
- Skills for research and writing are in .claude/skills on this branch only; research/AGENTS.md says which to use.
- Dataset truth (for papers and docs): C-MAPSS used (RUL benchmark); NASA ACES used for a limit check only; CWRU, IMS, ALFA tried and dropped on Beta (PROGRESS_2.txt Phase 7B); others never downloaded. Some docs_site pages overclaim; trust code and docs/verification.
- Agreed Beta work (not here): use ACES to calibrate the 914 twin, measure false alarms, replay a real flight.
