# Pitch deck corrections: docs/pitch/Project_ANUMAAN_DRDO_Pitch_Deck.pptx (16 Dec 2026)

**Who this is for:** Prasad, before the deck is shown to DRDO.

**Why:** 64 text runs in the deck claim things the code does not do or that were never measured. A DRDO panel will ask about them. The `.pptx` was not edited, because a text change can overflow a slide's layout and only a visual check catches that. Paste the replacements below and check each slide by eye.

**Rule:** every number on a slide must be in `docs/verification/` or be labelled as a target. Results from the simulator are SIMULATION and are never shown as field accuracy (D17).

## Replace

| Slide | Claim now | Replace with | Evidence |
|---|---|---|---|
| 1, 5, 6, 10, 11, 14 | "Real-time", "microsecond", "25 µs", "Microsecond Edge Determinism", "≤ 25 µs" | "Live: 20 Hz state stream, 2.6 ms p95 server-to-screen (20x simulated time)" | `scripts/verify/latency_probe.py`, D80 |
| 3 | "Extended Kalman Filter state observers" | "Unscented Kalman filter state observer" | D19, `backend/twin/ukf.py` |
| 3, 7, 9 | "Native SocketCAN, MAVLink, ARINC 429, ring buffers" | "J1939-style CAN frames with DBC decoding and an intrusion check, on a virtual bus. Hardware SocketCAN / ARINC 429 is roadmap" | D72 |
| 3, 6, 7, 11 | "TensorRT, cuSPARSE, NeMo, RAPIDS, Jetson Orin", "460x–2,000x faster", "NVIDIA FLARE" | Remove, or mark as "roadmap (not built)" | none: no GPU code exists |
| 3, 5, 6, 10, 15 | "DO-178C DAL-C alignment / certifiable", "CEMILAC / DGAQA traceability", "ASTM F3269-17" | "Built to be traceable (provenance-tagged configs, tests per requirement); certification is a later path, not a claim" | AGENTS.md P Part 0 |
| 6, 7, 10, 14 | "certified 95% RUL bounds", "Certified Confidence" | "95% conformal RUL intervals with measured coverage: 94.5–95.5% on our piston-engine simulator" (C-MAPSS is a turbofan: mention only as a method check, never as aero-piston evidence) | `bench_cmapss_2026-12-16.md` |
| 7, 10 | "Split-Conformal false alarm guarantee P(FA) ≤ 0.01", "Guarantees FAR ≤ 0.01" | "Detection threshold set for a target false-alarm rate; checked on real Rotax 914 flights: no limit crossed in 39 h" | `bench_aces_2026-12-16.md` |
| 7, 10 | "Zero Hallucinations Guaranteed" | "Copilot answers cite live tool results and registry text; numbers not in the live state are dropped (works without an LLM)" | `tests/agent/test_golden_answers.py` |
| 10, 11 | "FlyWire 139k topology", "FlyBloom 26 µs filters 99%", "Sparse Connectome Reservoirs detect microsecond whispers" | "Sparse reservoir classifier (tier 1); the fly-connectome start tied random controls (E19), so a random reservoir ships" | `backend/detect/reservoir.py` |
| 10, 11 | "Jev System 1 generates certified emergency checklists", "168-weight matrix in 4 µs on bare metal" | "Registry mitigation and ATA-chapter maintenance action for the diagnosed fault" | `configs/faults.json` |
| 11 | "LoRA adapters, FedRand, Differential Privacy ε ≤ 1.0" | Remove, or "Fleet learning: roadmap" | `backend/federation` is research, not wired |
| 14 | "reachability against terrain, radar cones" | "Glide reach from the aircraft's glide polar, live on the map" (radar cones: roadmap) | `glide` in the state message |
| 5, 13 | "guarantees total airframe loss", "zero false aborts", "certified 24-month roadmap" | "can end the mission", "fewer false aborts" (or no claim), "24-month roadmap" | none |
| 6 | "detects drift hours before metal yields" | "Drift shows as a residual before the redline; how early depends on the fault" | inject-anywhere acceptance |

## Add (measured, strong)

- **Aero-piston evidence:** real flights of a Rotax 914 (NASA ACES), plus faults simulated on 5 piston engines. No public dataset of faulted aero-piston engines exists, which is why faults are simulated and labelled SIMULATION.

- **Real flights:** 39 h of a real Rotax 914 (NASA ACES). No core limit was crossed. The check found and fixed a nuisance-alarm case: cool oil is now an advisory.
- **Golden copilot answers:** the copilot names the diagnosed fault, its mitigation and maintenance, and its sources, for F01, F06, F23 and S03.
- **Sensor vs engine:** the system tells a failing sensor from a failing engine, and a drift (S03) from a bias (S02).
- **Private simulation per visitor:** 222 MB for one visitor, 282 MB for three, inside Render's free tier.
- **End-to-end tested:** 8 Playwright browser tests cover two-screen sync, all 5 engines and accessibility. There are 762 backend tests.
