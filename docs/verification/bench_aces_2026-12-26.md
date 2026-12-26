# Rotax 914 limits on real flights: NASA ACES (2026-12-26)

Evidence class: **REAL_FLIGHT**, no recorded faults (four stretches without combustion are included, see backend/datasets/real/aces.py). Script: `scripts/verify/bench_aces.py`. 65 one-hour engine files; 129719 airborne engine-running seconds (36.0 h). Limits: `configs/engines/rotax_914.json` (BRP-Rotax 914 OM). Units and channel matching ASSUMED (configs/datasets.json aces.channels). The ACES engine had an extra HP turbo stage, so induction limits (MAP) are not compared; the core temperatures and speed are.

| Channel (deg C) | Samples | Dropouts excluded | p5 / p50 / p95 / max | Normal band | In normal band | Warning high | Above warning high | Warning low | Below warning low |
|---|---|---|---|---|---|---|---|---|---|
| egt_1 | 129719 | 0 | 597 / 702 / 730 / 756 | - | - | 950 | 0.00 % | - | - |
| egt_2 | 129719 | 0 | 604 / 712 / 741 / 756 | - | - | 950 | 0.00 % | - | - |
| egt_3 | 129719 | 0 | 593 / 709 / 741 / 756 | - | - | 950 | 0.00 % | - | - |
| egt_4 | 129719 | 0 | 579 / 698 / 730 / 749 | - | - | 950 | 0.00 % | - | - |
| cht | 129719 | 0 | 80 / 95 / 103 / 127 | - | - | 135 | 0.00 % | - | - |
| coolant_t | 129719 | 0 | 49 / 77 / 84 / 96 | - | - | 120 | 0.00 % | - | - |
| oil_t | 129719 | 0 | 59 / 70 / 93 / 102 | 90-110 | 7.34 % | 130 | 0.00 % | 50 | 0.72 % |

Engine speed: p50 4632 rpm, 2.57 % of airborne seconds above the 5500 rpm maximum continuous speed (take-off power is time-limited, not a fault).

## What counts as flight exposure
An hour file is used once, by its standard name M<day><hour>; the archive also holds second issues of five hours (names ending in "a"). A second counts when the engine turns at idle speed or faster and the aircraft is more than 100 ft above ground. Temperatures at the logger's floor (below -40 C, no reading) are left out per channel.

Reading: no core temperature or speed limit was crossed. Oil ran below the manual's 90 to 110 C normal band for 93 % of the time, and below 50 C for 0.7 % (long descents). The manual gives 50 C as the condition for applying power after a start, so both are advisories or cautions in flight, not a reason to land (DECISIONS_2 D94).
