# Feasibility and viability

## Technical feasibility: demonstrated
- The system exists and runs: 766 backend tests pass (two known, documented failures), 21 browser tests, five engines live (PROGRESS_2.txt, 18 Dec 2026).
- Runs on modest hardware: 220 MB memory, ready in 27.5 s on a Render-like Python 3.13 environment (docs/verification/perf_2026-12-16.md). On a free cloud tier (0.1 CPU, 512 MB) it still runs, at about 3.8x playback instead of 20x (docs/verification/render_free_tier_2026-12-17.md).
- Stack is mainstream and free: Python (FastAPI, NumPy, SciPy, scikit-learn), React with three.js, optional local LLM (Ollama) or Gemini.

## Economic feasibility
- Zero licence cost; public datasets (NASA ACES, C-MAPSS, CWRU, IMS, ALFA).
- Deployment on a laptop in the GCS or a small server; no GPU required for the core pipeline.

## Time feasibility for the research pack
- Literature and documents: Phases 2-6 of the playbook, about two to three weeks of part-time work for four members.
- Papers: the survey needs a PRISMA search (1-2 weeks); the implementation paper needs the missing baselines G1-G3 (docs/01) before submission.

## Risks and mitigation

| Risk | Effect | Mitigation |
|---|---|---|
| Reviewers reject simulation-only fault results | implementation paper rejected | label evidence classes; add PUBLIC_PROXY checks (CWRU, IMS, ALFA); state limitation plainly |
| Detector lacks a baseline | weak paper | add threshold and isolation-forest baselines (G1) |
| A paper fails Scopus verification late | roster change | keep 2-3 backups per module; verify venue before reading |
| Team members cannot explain parts | weak viva | plain notes, docs/11 curriculum, Q&A in docs/03 and every paper note |
| VRDE data mostly assumed | numbers questioned | present VRDE as a parametrised configuration, never as measured |

## Go / no-go
GO. The system and its numbers exist; the work left is literature, documentation, two missing baselines and honest writing.
