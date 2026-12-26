# The whole app on real flights: NASA ACES (2026-12-26)

Evidence class: **REAL_FLIGHT**, healthy flights only. Script: `scripts/verify/bench_aces_app.py`. Calibrated before each test day on all earlier days (21806 to 41294 readings), tested on 7 later days, 17.9 airborne hours, all altitudes (up to 50,000 ft). The engine is a modified Rotax 914 (extra turbo, fuel injection).

| Measure | Result | Target |
|---|---|---|
| False alarm episodes per flight hour | **0.34** (6 in 17.9 h, 95 % range 0.12 to 0.73) | 0.1 |
| Time in a confirmed alarm | 0.44 % | 1 % |
| Slow-drift alarm: share of time | 4.95 % | 1 % |
| Slow-drift alarm episodes per flight hour | 0.67 (95 % range 0.35 to 1.17) | 0.1 |
| Status, share of time | ADVISORY 88.0 %, GO 9.7 %, CAUTION 2.2 % | no NO-GO |
| Reasons for CAUTION and NO-GO | COOLED_BELOW_MINIMUM oil_t 2.2 % | |
| Confident fault names (all wrong here) | SENSOR_BIAS 2.5 %, COMBUSTION_INSTABILITY 1.3 %, EXHAUST_LEAK_EGT_IMBALANCE 0.1 %, COOLANT_LOSS 0.1 %, RADIATOR_BLOCKAGE 0.0 %, IGNITION_MISFIRE 0.0 % | none |
| Sensors switched off | fuel_flow 0.1 %, coolant_t 0.1 %, egt_1 0.1 % | none |

To show a rate below 0.1 per hour with 95 % confidence takes at least 30 healthy flight hours without a single false alarm.

## Slow changes added to real flights (SEMI_SYNTHETIC)

One reading changes by the size shown over 30 minutes, then holds for 30. Found = an alarm that names this reading, on 7 days.

| Reading | Size | Found | Median time | Median size when found |
|---|---|---|---|---|
| coolant_t | +20 | 2 of 7 | 17 min | +11.6 |
| oil_t | +20 | 5 of 7 | 20 min | +13.5 |
| cht | +20 | 2 of 7 | 17 min | +11.5 |
| egt_2 | +80 | 6 of 7 | 35 min | +80.0 |
| oil_p | -1 | 1 of 7 | 56 min | -1.0 |
| fuel_flow | +4 | 3 of 7 | 19 min | +2.6 |

| Day | Hours | Episodes | In alarm | Drift alarm |
|---|---|---|---|---|
| 089 | 1.4 | 0 | 0.0 % | 0.0 % |
| 090 | 2.6 | 2 | 1.2 % | 13.9 % |
| 091 | 5.1 | 2 | 0.6 % | 2.5 % |
| 093 | 3.9 | 0 | 0.0 % | 8.9 % |
| 094 | 2.3 | 0 | 0.0 % | 1.0 % |
| 095 | 0.9 | 1 | 0.2 % | 0.5 % |
| 096 | 1.6 | 1 | 0.9 % | 1.0 % |
