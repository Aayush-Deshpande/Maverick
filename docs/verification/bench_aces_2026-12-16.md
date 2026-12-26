# Rotax 914 limits on real flights: NASA ACES (2026-12-16)

> **Superseded by [bench_aces_2026-12-26.md](bench_aces_2026-12-26.md).** This run counted some recorded hours twice (second issues in the archive): the airborne time is 36.0 h, not 39.2 h. The conclusions did not change.

Evidence class: **REAL_FLIGHT**, nominal flights only (no faults in ACES). Script: `scripts/verify/bench_aces.py`. 70 one-hour engine files; 140981 airborne engine-running seconds (39.2 h). Limits: `configs/engines/rotax_914.json` (BRP-Rotax 914 OM). Units and channel matching ASSUMED (configs/datasets.json aces.channels). The ACES engine had an extra HP turbo stage, so induction limits (MAP) are not compared; the core temperatures and speed are.

| Channel (deg C) | Samples | Dropouts excluded | p5 / p50 / p95 / max | Normal band | In normal band | Warning high | Above warning high | Warning low | Below warning low |
|---|---|---|---|---|---|---|---|---|---|
| egt_1 | 140981 | 0 | 601 / 702 / 730 / 756 | - | - | 950 | 0.00 % | - | - |
| egt_2 | 140981 | 0 | 608 / 712 / 741 / 756 | - | - | 950 | 0.00 % | - | - |
| egt_3 | 140981 | 0 | 593 / 705 / 741 / 756 | - | - | 950 | 0.00 % | - | - |
| egt_4 | 140981 | 0 | 579 / 698 / 730 / 749 | - | - | 950 | 0.00 % | - | - |
| cht | 140981 | 0 | 80 / 95 / 103 / 127 | - | - | 135 | 0.00 % | - | - |
| coolant_t | 140981 | 0 | 49 / 77 / 84 / 96 | - | - | 120 | 0.00 % | - | - |
| oil_t | 140981 | 0 | 59 / 71 / 91 / 102 | 90-110 | 6.76 % | 130 | 0.00 % | 50 | 0.66 % |

Engine speed: p50 4660 rpm, 2.62 % of airborne seconds above the 5500 rpm maximum continuous speed (take-off power is time-limited, not a fault).


Reading: on 39 h of real airborne running no core temperature or speed limit was crossed (EGT max 756 C vs 950, CHT max 127 C vs 135, coolant max 96 C vs 120), so limit-based NO-GO gives no false alarms on healthy real flight. Oil temperature, however, sat BELOW the OM's 90-110 C normal band 93 % of the time (median 71 C at cruise altitude). The status evaluator raised CAUTION for any below-normal reading, so a healthy real 914 would have shown amber for most of its flight. Fixed (16 Dec): configs/engines/rotax_912is.json and rotax_914.json oil_t below_normal_level = ADVISORY (the 50 C minimum stays NO-GO; low oil PRESSURE stays CAUTION); test tests/status/test_evaluator.py::test_cool_oil_in_flight_is_advisory_not_caution.
