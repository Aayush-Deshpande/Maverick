# research/AGENTS.md: rules for the research pack (branch `research` only)

Work here: research/ (papers, notes, docs, deliverables). Outside it only non-breaking changes; the app must keep building, running and testing exactly as on Beta. State: context.md. Resume point: PROGRESS.md (read its RESUME HERE first; update it at every commit and at session end). Ignore the RESUME HERE in the root PROGRESS_2.txt: that is Beta's.

## Use the right skill without being asked
The skills live in `.claude/skills/` on this branch only. Pick them yourself from this table; the user should never have to name one. Load a skill only when the task needs it (they are long), and use the lightest one that fits.

| Task | Skill |
|---|---|
| Find papers, check a DOI, get metadata, build BibTeX, validate a reference list | `citation-management` |
| Plan and run a literature search, screen papers, synthesise a survey section | `literature-review` (light); `deep-research` for a full multi-source research pass |
| Systematic review screening with inclusion/exclusion rules and a PRISMA flow (the review paper) | `sr-screener` |
| Write or revise a paper section, abstract, outline, rebuttal, AI-use disclosure, format conversion | `academic-paper` |
| Check claims against evidence, consistency, reporting guidelines in a draft | `scientific-writing` |
| Review a draft the way journal reviewers will, before submitting | `academic-paper-reviewer` (full panel) or `peer-review` (lighter) |
| Run the whole flow research -> write -> integrity check -> review -> revise -> finalise | `academic-pipeline` |
| Remove AI-sounding style from prose (meaning, numbers and citations unchanged) | `humanizer`, as the last edit pass on any text a person will read |
| Make or edit Word, PowerPoint or PDF files (seminar report, deck, survey, synopsis) | `docx`, `pptx`, `pdf` |

## Rules that override any skill
- Never invent a paper, DOI, author or number. Every number names its table or figure in the PDF.
- Papers: Scopus-indexed journals only, checked on scopus.com/sources; see verification/HOW_TO_CHECK.md.
- Results from ANUMAAN keep their evidence class (SIMULATION, PUBLIC_PROXY, REAL_FLIGHT); never present simulation as field performance.
- Journals and the college require honest disclosure of AI assistance; `academic-paper` has a disclosure mode. The humanizer improves readability; it is not used to hide AI use.
- Skills that call paid or external services (OpenRouter figure generation, Parallel search, cross-model Codex checks) are skipped unless Prasad asks.
- No em dashes. No AI attribution in commits. Commit only when asked. Never push.

## Survey paper
One single paper, never divided between people. Continue from RESEARCH_PAPERS/Survey_Paper/FINAL_PLAN.md (it wins over HANDOFF.md). Tools without a skill loader (Codex) can read a skill as plain text in `.claude/skills/<name>/SKILL.md`, only when needed.
