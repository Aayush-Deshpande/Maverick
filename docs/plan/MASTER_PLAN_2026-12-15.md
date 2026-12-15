# ANUMAAN — master plan to "everything done" (Beta only; main/deploy only on "GO TO MAIN")

## Context
Goal: production-grade DRDO demo. Inject a fault from anywhere (web, Tactical GCS, phone, Blender) and every
connected screen shows the same correct telemetry, detection, diagnosis, calculations and the right REAL part lit,
fast, on all 5 engines; ultra-realistic engines (no new/placeholder geometry: D47, memory feedback-no-placeholder-
geometry); every claim backed by code; deployed visitors isolated (operator's own server/tunnel = shared). Two audits
(15 Dec) + Gemini review found: backlog cards open, invented values on Tactical screens, a reachable truth-leaking
legacy copilot (via /api/debrief, /api/cbm building EngineStateService), dead code/endpoints, silent 422 buttons,
3D mapping gaps, stale docs claims. Order below avoids throwaway work (migrate first, then retire, then isolate).
Every step: tests first, no weakened tests, commit per working unit (no AI attribution), RESUME HERE in
PROGRESS_2.txt at each commit, web search before using any library/API (D39), downloads only to D:.

## Phase 1 — Baseline
Run full backend suite, tsc, Vitest; record the real counts (AGENTS.md says 1 known failure; Q1-b
`test_calibration_is_per_tail` and the CPU-load timing test are also known) and fix any new regression.
Commit `scripts/verify/boot_probe.py` (Render-like boot memory/ready probe, now only in scratchpad).

## Phase 2 — Tactical GCS natively on /api/v1 + /ws/v1 (same look), no invented values
- New `frontend/src/utils/v1ToTactical.ts`: map the v1 StateMessage (readings, derived, virtual_sensors,
  vibration_orders, residuals, hypotheses, prognostics, status, alerts, maintenance, highlights) to the Tactical
  panels' shape; App.tsx feeds the Tactical tabs from `useEngineRuntime`/engineStore (focus engine) and drops
  `useTelemetrySocket` (fake DEFAULT_STATE, /ws/telemetry, 200 ms poll, fake "latency", ngrok header).
- Controls → v1: faults (registry ids), levers, START/STOP, missions (`configs/missions/*` replaces the 422
  SET_REGIME buttons), errors shown.
- Remove fallbacks: PropulsionEngineerPanel (`?? 32/4.2/26/14.7`, vib 0.05/0.15/0.08, `?? 0`, 912 redline
  literals → limits from `/api/v1/engines/{id}/config`), MaintenanceDashboardPanel RUL 500/650/800,
  MissionReadinessCard/CalculationsPanel (`?? 18` → mission profile hours, residual→0, p50 null), ReadingsPanel,
  EngineControls (`|| 18500/-22/LADAKH`, OAT 0 bug), Header THEATER, SubsystemHealthCard (missing→1.0),
  UnifiedCopilot (injected-fault name, "Phrased by Ollama" default), CommandPalette fault ids → registry.
- Fix claims in text: "14 channels", fixed "20 Hz" (config), "500-sample Monte Carlo" (runtime uses 4000),
  "Navier-Stokes", "encrypted datalink".
- `tests/dynamic/scan.py`: add exemption for `*.test.ts(x)` (tests may name engines, AGENTS rule 5).
Done: Tactical tabs render from /ws/v1 only (one socket), T-DYN-1 + ratchet pass, Vitest + tsc, browser check.

## Phase 3 — Retire legacy (M8-02, M0-08)
`git mv` to `archive_tracked/` after replacements pass (D12, ports per D38): `engine_service.py` + MissionCopilot
answer path (keep `guardrail_denial`), `legacy_adapter.py`, `/api/state|control`, `/ws/telemetry`, `/ws/blender`,
`/api/debrief`, `/api/cbm/*`, `/api/replay/*` (+ replay_engine), `/api/copilot/flight-command`, `/api/ai/*` (Tactical
copilot calls `/api/v1/copilot/ask`), `/api/voice/*` (only dead VoiceCopilot uses it; offline voice stays an optional
local feature documented, not served), `standalone_fault_diagnostic_app.py`, dead frontend (DiagnosticCard,
VoiceCopilot, studio/), legacy report writers (keep `reports/sortie_report.py`; fix mission_bundle fallbacks or
archive), unreferenced backend modules from the audit. Blender client: `/api/engines/select` → `PUT /api/v1/focus`;
survey `/api/engines/*` adapter → v1 then retire `engine_api.py`.
Done: subsystem scan re-run with zero unexplained modules; Render-like boot memory re-measured; archive independent.

## Phase 4 — Isolation: private session per visitor
`ANUMAAN_ISOLATION=shared` (local/tunnel) | `session` (deployed). `backend/runtime/sessions.py`: registry, idle
eviction, capacity banner; per session clone ONLY engines the visitor subscribes to (lazy), sharing immutable heavy
objects across clones (EngineConfig, RULService model bundle, glide polar, calibrated detector reference tables,
reservoir weights) and a smaller per-session tick buffer. ContextVar via HTTP middleware (`X-ANUMAAN-Session`) + WS
query; Broadcaster per client session; per-session work orders/recordings under `var/sessions/<id>/`. Frontend
`src/api/session.ts`; QR carries session in session mode, plain origin in shared mode; remove hardcoded backend URL
fallbacks in ConnectionModal/localStorage. Blender `ANUMAAN_SESSION`.
Done: `tests/api/test_sessions.py` (A never leaks to B; same id joins), memory for 1/3/5 sessions measured with the
probe, `max_sessions` set from the numbers.

## Phase 5 — 3D correctness (no geometry changes)
Remap in `configs/faults.json`/`configs/components/*` to EXISTING nodes only: 915 F17→turbocharger, F20→
coolant_hoses, F28→gearbox; 914 F32→crankcase (generator), F10→intake_manifold; re-check 912 mappings (F01/F02/
F30/F31, F03, F26, F05/F07) against the real node list; no match → unlit + label. Parity test over 5 engines.
Prop/flange spin only where a real separate node with a usable pivot exists (inspect GLB nodes/pivots first; 912/915
have none → skip). Done: parity test, inject-anywhere re-run, 0 wrong highlights.

## Phase 6 — Realism (materials/lighting only; Prasad approval gate, D53)
Before-renders (Blender + web) of 5 engines; PBR materials, textures, HDRI/studio light, render settings on
`_work.blend` + web material tuning; if GLBs are re-exported: node-name parity test + Draco/WebP to current sizes.

## Phase 7A — Demo-critical evidence
UX-05 latency p50/p95 sensor-to-screen; AI-04 RAG eval (recall@5, MRR); AI-07 golden copilot answers (F01/F06/F23/
S03); AI-02 create `configs/llm.json`; M5-03 T-MIS-2; honest wording for anything not built (D17).

## Phase 7B — Research track (after core is stable)
Connectome E19 re-run (5 engines, ≥5 seeds, controls) → D80 switch only if it holds, then re-run acceptance;
datasets in `D:/AI/datasets`: real loaders, ACES real-flight check of the 914 (REAL_FLIGHT, nominal), C-MAPSS/CWRU/
IMS/ALFA benchmarks (PUBLIC_PROXY); SHAP or reword M3-06; edge/federation wired+measured or reworded as roadmap.

## Phase 8 — Product completeness
UX-02 what-if side-by-side; copilot conversation memory on v1 agent; `deploy/nginx.conf`; UX-03 fleet wall; UX-04
Hindi labels; M6-03 energy Sankey; M4-05 exposure scheduling; M6-06 accessibility pass.

## Phase 9 — Quality gates
M6-07 Playwright (authorised; browsers on D:\AI\ms-playwright): landing/film, Tactical tabs, inject → right part,
5 models, two-device sync, session isolation, desktop + phone; M8-06 CI (pytest, tsc, Vitest, Playwright smoke);
M8-03 pin all requirements; M8-04 ratchet/timing tests.

## Phase 10 — Docs, slide, final
M8-05 docs_site rewrite (drop DO-178 / 99.2 % / AES-256 claims), DECISIONS_2 D80+, corrected slide. M9-01:
Render-like boot, full suite, acceptance, e2e, demo script ×3, backup video, tag. Then Prasad decides GO TO MAIN.

## Approval gates (AGENTS.md "stop and ask")
Phase 6 renders; any new dependency beyond Playwright; anything on main/deploy.

## Verification (every phase)
Phase tests + full backend suite, tsc, Vitest; `scripts/verify/boot_probe.py` after server changes (Render-like
venv `D:/AI/venvs/render313`); browser check of changed screens; results and numbers in PROGRESS_2.
