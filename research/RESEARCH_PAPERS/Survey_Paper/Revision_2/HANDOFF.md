# Second revision handoff | 29 December 2026

**Status. The revision has been built and checked.** Read ANUMAAN_Revision_Report.md first. Continue with final issue checks, independent source review and author decisions. The original plan below records completed work. The checklist is now Table X. Edit audit/body.txt directly. Skip the historical migration script audit/v2.py. Its version 1 inputs were retired. Run build.py, export.py, check.py and qa.py from this directory using the audit/ prefix. The packaging script protects changed root copies. Compare them before updating.

Start in research/RESEARCH_PAPERS/Survey_Paper on branch research. Revision_2 is the only maintained manuscript. No push. Read research/AGENTS.md and the two saved briefs here. Use the academic review, Word and PDF guidance. The shorter brief sets priorities.

1. Check He et al. Section 3.1 and the displayed target equation against the PDF. Separate normalized life, start index, sampling interval and independent engines. Fix all prose, Figures 1 and 4, Table II, evidence matrix and chart together. Resolve the closed mission-policy paper explicitly without claiming its results.
2. Reconcile PAPER_SCREENING.csv with the bibliography by DOI. Separate membership from role. Add research-question and access tables. Verify Qi metadata and flag remaining publisher checks.
3. Put computer science first. Compare state updates, data quality, simulation, calibration and evaluation across studies. Introduce the four dimensions of the proposed framework and Table VIII in Section 1.6. Preserve the existing alarm plot and diagnostic discussion. Keep mission planning conditional.
4. Add paired software tests for stale and missing telemetry, unknown faults, calibration drift, human decisions and end-to-end timing. Keep project experiments separate. Avoid mechanical background beyond the signal interpretation needed.
5. Build Word from audit/body.txt using library IDs, never manuscript citation numbers. audit/build.py renumbers citations in order. Run audit/export.py via Microsoft Word, audit/check.py and audit/qa.py. Inspect rendered pages and update the report. Never use the old revise.py or package.py on v2. They contain v1 assumptions.
6. Review ANUMAAN_Revision_Report.md for completion status and remaining work. Work from Revision_2, not the older Manuscript folder. Verify byline order and contact with authors before submission. Do not invent missing history or an email.

## Execution plan for the software revision

Work in three passes. First reconcile the target equation, citations and evidence rows. Next connect source-aware ingestion, state estimation, ML and agent checks through a single flight example. Finally regenerate the deliverables, verify the rendered pages and record unfinished checks. Use the revision report as the current status once available. Keep engine physics limited to explaining labels, residuals and transfer limits.
