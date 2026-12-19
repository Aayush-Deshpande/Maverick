# Research pack: RESUME HERE

Branch `research` only. Update this block at every commit and at the end of every session. Rules: [AGENTS.md](AGENTS.md). Project state and results: [context.md](context.md). Instructions: handoff/RESEARCH_PACK_PLAYBOOK.md (local, gitignored).

## Resume here (last updated 19 Dec 2026)

| Field | Value |
|---|---|
| Phase | 2 (docs 08-15) in progress; Phase 3 Checkpoint 2 (paper picks) waiting |
| Last commit | see `git log -3` |
| Waiting on Prasad | (1) results from other AI agents' paper search (prompt given in chat 19 Dec); (2) top 5 papers per member |
| Exact next step | When agent results arrive: verify every paper (Crossref, not retracted, Scopus Sources by title and ISSN with screenshots, PDF matches), add passing ones to papers/<Member>/ and PAPERS.md, then Prasad picks 5 per member; run scripts/renumber_papers.py with the ORDER picks, then verify_papers.py, build_roster.py, build_member_lists.py, build_verification_folders.py |
| Then | Phase 4: study notes, dossiers, deck outlines, figure crops for the 20 picks; then Phases 5-6 deliverables; Checkpoint 3 (venues); Phase 7 papers |

## Status

| Phase | State |
|---|---|
| 1 Project understood, context.md | done |
| Checkpoint 1 (team, guide, modules) | done |
| 2 docs 00-07 | done |
| 2 docs 08-14 | in progress (08, 09 written 19 Dec) |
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
