# ANUMAAN: completion plan any agent can execute (Beta only; main/deploy only on Prasad's "GO TO MAIN")

## Context
Goal: a production-grade, **fast and efficient** DRDO demo of the 5-engine digital twin. Phases 1-5 are committed on
Beta (70b6d69, ba4947e, 881a173, ccf441d). Phase 7A work is finished but **uncommitted**. Prasad's scope decisions
of 16 Dec:
- Phase 6 realism is done LAST.
- Deferred to "later": what-if, fleet wall, Hindi labels, Sankey, M4-05 exposure scheduling.
- Copilot memory is IN, with the last 5 exchanges.
- Live speed stays 20x (D80).

This plan is written so any agent (Claude Code, Codex, Gemini) can resume it from PROGRESS_2.txt RESUME HERE.

## Rules every step follows (from AGENTS.md / DECISIONS; do not re-derive)
**Git and safety**
- Branch Beta only. No push, no deploy, no main (D79).
- No AI attribution in commits (D24).
- Never delete .blend files.
- Downloads go to D: only.
- Don't bypass the guard hook.

**Tests and truthfulness**
- Tests first. Never weaken a test.
- Readings and limits come from configs, never literals.
- Ids appear only in configs/ and tests/.
- Evidence classes: SIMULATION, PUBLIC_PROXY, REAL_FLIGHT. Every claimed result needs a baseline and ≥ 5 seeds.

**Workflow**
- Web-search the current docs before using any library or API, and record the URL and version in PROGRESS_2 (D39).
- New dependency: Playwright is pre-authorized. Anything else, ask Prasad.
- Commit per working unit as `<card>: <what>`, and update RESUME HERE at every commit.
- Full backend suite: `python -m pytest -q -p no:cacheprovider`, about 13 min.
- Known accepted failures:
  - `test_calibration_is_per_tail` (Q1 b)
  - `test_runtime_hub` 5-engine concurrent load (CPU timing)

## Efficiency principles (Prasad: "efficient and fast", "most optimal system design")
- **One simulation owner:** a single process (D52). Clients read the state stream. Per-visitor sessions are lazy clones that share the immutable heavy objects.
- **Pay only for what is watched:**
  - Unwatched engines tick at `idle_tick_divisor`.
  - Heavy layers run on the staggered `UKF_EVERY` cadence.
  - The broadcaster sends latest-only.
- **In-memory, bounded state for hot paths:** use an LRU or `deque(maxlen)`, never per-request disk or database I/O. The copilot memory follows the same pattern.
- **Server-side context:** never trust client-supplied history.
- **Budgets enforced as tests or probes (Phase 9 gate):**

| Measure | Budget |
|---|---|
| Boot to `/ready` | ≤ 30 s |
| Memory, 1 visitor | ≤ 230 MB |
| Memory, 5 visitors | ≤ 320 MB |
| Latency build→screen p95 | ≤ 10 ms on localhost |
| Message rate | ≥ 15 msg/s, 0 dropped |
| Focus-engine tick cost | measured and recorded |
| Frontend initial JS | measured, with 3D lazy-loaded |
| GLB sizes | ≤ the 15 Dec sizes |

## Step 0: finish and commit Phase 7A + copilot memory (IN PROGRESS)
**Already done (uncommitted):**
- latency_probe, RAG eval, `configs/llm.json`, golden answers.
- `/health` ready fix.
- S03 drift-vs-bias (isolator `_is_drift`, `isolation.json` `drift_trend`, `tests/diagnose/test_isolator.py`).
- T-MIS-2 (`tests/mission/test_time_scale_invariance.py`).
- Measured `time_scale` in the state message (schema and TS types regenerated).
- D80 and the PROGRESS_2 entry.
- Copilot memory backend:
  - `backend/agent/memory.py`: LRU keyed by (session, engine, conversation_id).
  - `configs/llm.json` `memory` block (turns 5, max 200 conversations, 600 chars).
  - `orchestrator.answer(..., history=)`.
  - `/api/v1/copilot/ask` accepts an optional `conversation_id`.
  - Tests in `tests/agent/test_copilot_memory.py`.

**Remaining:**
1. `tests/agent/` passes: 12 passed, including golden answers and memory.
2. Frontend: [UnifiedCopilot.tsx](frontend/src/components/UnifiedCopilot.tsx) (both fetches, ~L161, L356) and [CopilotPanel.tsx](frontend/src/components/CopilotPanel.tsx) (L60) send `conversation_id`.
   - Use one `crypto.randomUUID()` per chat, held in `useRef`. A new id on "clear chat" or an engine change.
   - Then run `npx tsc --noEmit` and Vitest.
3. Run the full backend suite again. The earlier background run started before later edits, so its result is invalid.
4. Commit `PH7A: ...`. Add the copilot-memory line to PROGRESS_2.

## Phase 7B: research evidence (datasets are downloaded but unused today)
Datasets are on `D:/AI/datasets` (see `SOURCES.txt`): aces, cmapss, cwru, ims, alfa.

**Loaders**
- Today `backend/datasets/*.py` are SYNTHETIC generators (D35). Rename them `*_synthetic_*` (M4-07) and fix their importers, e.g. `tests/test_data_and_federation_stack.py`.
- Add real loaders in `backend/datasets/real/<name>.py`. The root comes from the `ANUMAAN_DATASETS_DIR` env var (default `D:/AI/datasets`), and a missing directory returns UNAVAILABLE.
- Data-dependent tests carry a `needs_datasets` marker, deselected in CI only. Document that this is not a weakening.

**Benchmarks**
- One script per benchmark in `scripts/verify/bench_<name>.py`, one report per benchmark in `docs/verification/bench_<name>_<date>.md`.
- Each report has a baseline, ≥ 5 seeds or folds, and its evidence class.

| Dataset | Class | What it shows | Method vs baseline |
|---|---|---|---|
| ACES (Rotax 914 flights) | REAL_FLIGHT | Healthy flight on the real engine | Calibrate the 914 twin on the train days, test on disjoint days. Report per-channel residual RMS and the false-alarm rate. |
| C-MAPSS FD001 | PUBLIC_PROXY | RUL method | Our RUL pipeline vs constant-mean RUL: RMSE, NASA score, 95 % interval coverage (D18) |
| CWRU + IMS | PUBLIC_PROXY | Bearing detection | Our order or envelope detector vs an RMS threshold: detection rate, false alarms, lead time (IMS) |
| ALFA | PUBLIC_PROXY | UAV fault detection | Residual detector vs a threshold: detection rate and latency |

**Other 7B items**
- **Connectome E19:** reservoir from `configs/connectome` vs `Reservoir.random`, 5 engines, ≥ 5 seeds, plus a null control. Switch the runtime only if it wins (record as D81), then re-run the inject-anywhere acceptance.
- **SHAP:** the package is not installed, and a new dependency needs Prasad. Implement permutation importance in numpy instead, and word the UI and docs as "permutation importance" (M3-06).
- **Edge/federation:** audit the claims in UI, docs and slides. Keep only what is wired and measured; reword the rest as "roadmap".

**Done when:** each report exists with its numbers and is linked from PROGRESS_2, there are no SIMULATION results presented as field results, and the suite stays green.

## Phase 8 (reduced)
- **`deploy/nginx.conf`:** reverse proxy for `/api/v1` and `/ws/v1` with WebSocket upgrade headers, gzip/brotli for static assets, long cache headers for hashed assets and GLBs, and no cache on index.html.
  - Document it in STRUCTURE.txt.
  - Do not deploy.
- **M6-06 accessibility:**
  - Contrast on alert colours (D4).
  - Focus order and keyboard access to the fault matrix and command palette.
  - aria-labels on icon buttons.
  - Reduced motion respected.
  - Checked with axe through Playwright in Phase 9.

## Phase 9: quality and performance gates
- **M6-07 Playwright:**
  - Browsers go in `D:\AI\ms-playwright`, already set via `PLAYWRIGHT_BROWSERS_PATH`.
  - Tests live in `frontend/e2e/`.
  - Scenarios:
    - landing → console
    - all 5 models load
    - inject a fault → the right part lights and the diagnosis appears
    - two-device sync in shared mode
    - session isolation in session mode
    - Tactical tabs render
    - copilot follow-up keeps context
    - a phone viewport
    - an axe scan
- **M8-06 CI:** `.github/workflows/ci.yml` runs pytest (minus `needs_datasets` and the timing tests), tsc, Vitest and a Playwright smoke test.
  - Write the file only; do not push.
  - Check that Render/Vercel don't auto-build Beta (D30).
- **M8-03:** pin every requirement (`requirements.txt`, `requirements-optional.txt`, a frontend lockfile), checked against the current docs.
- **Performance gate:**
  - Add `scripts/verify/perf_gate.py`, which runs `boot_probe`, `session_probe` and `latency_probe` against the budgets above and writes `docs/verification/perf_<date>.md`.
  - Fix any budget miss before Phase 10. Candidate fixes:
    - Lazy-load the 3D bundle.
    - Code-split the Tactical tabs.
    - Profile the focus-engine tick with cProfile and move hot spots to vectorised numpy.
- **M8-04:** the ratchet and timing tests are deterministic, or documented as host-dependent.

## Phase 10: docs, slide, final
- **M8-05 docs_site rewrite:**
  - Remove unbacked claims (DO-178, 99.2 %, AES-256, Navier-Stokes, "real time"; speed is 20x accelerated per D80).
  - Every number links to its verification report.
- Update DECISIONS_2 with D81+ and correct the slide.
- **M9-01 final run:**
  - Render-like boot (`D:/AI/venvs/render313`).
  - Full suite, inject-anywhere acceptance, Playwright and the perf gate.
  - Demo script rehearsed 3 times; record a backup video.
  - Local tag `v1.0-beta`.
- **Then stop:** Prasad decides GO TO MAIN. Deploy note: set `ANUMAAN_ISOLATION=session` on Render.

## Phase 6 (last; needs Prasad's visual approval, D53)
- Realism changes materials and lighting only, never geometry.
- Use a studio HDRI with contrast. Today's renders look milky because polished metal reflects a flat cream world.
- Tune roughness and metallic per material.
- Make before/after renders, Blender and web, of all 5 engines.
- If GLBs are re-exported: run the node-name parity test, then Draco/WebP at or below current sizes.

## Deferred (Prasad, 16 Dec: "later")
- UX-02 what-if
- UX-03 fleet wall
- UX-04 Hindi labels
- M6-03 Sankey
- M4-05 exposure scheduling
- The 1/5/20/60x time-scale selector (D80)

## Verification (every phase)
- The phase's tests plus the full backend suite; `npx tsc --noEmit` and Vitest.
- `scripts/verify/boot_probe.py` after any server change.
- A browser check of changed screens.
- Numbers recorded in PROGRESS_2. RESUME HERE always names the next step.
