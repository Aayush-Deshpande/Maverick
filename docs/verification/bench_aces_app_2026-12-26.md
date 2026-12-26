# The whole app on real flights: NASA ACES (2026-12-26)

Evidence class: **REAL_FLIGHT**. Script: `scripts/verify/bench_aces_app.py`. Calibrated before each test day on all earlier days (21169 to 39746 readings), tested on 7 later days, 17.1 healthy airborne hours, all altitudes (up to 50,000 ft). The engine is a modified Rotax 914 (extra turbo, fuel injection).

| Measure | Result | Target |
|---|---|---|
| False alarm episodes per flight hour | **0.53** (9 in 17.1 h, 95 % range 0.24 to 1.00) | 0.1 |
| Time in a confirmed alarm | 0.82 % | 1 % |
| Slow-drift alarm: share of time | 9.47 % | 1 % |
| Slow-drift alarm episodes per flight hour | 0.53 (95 % range 0.24 to 1.00) | 0.1 |
| Status, share of time | ADVISORY 87.9 %, GO 9.7 %, CAUTION 2.4 % | no NO-GO |
| Reasons for CAUTION and NO-GO | COOLED_BELOW_MINIMUM oil_t 1.0 %, HYPOTHESIS F33 0.8 %, TIME_TO_LIMIT oil_t 0.6 %, TIME_TO_LIMIT map_kpa 0.2 % | |
| Confident fault names (all wrong here) | SENSOR_BIAS 3.2 %, RADIATOR_BLOCKAGE 1.2 %, VOLTAGE_REGULATOR_FAULT 0.7 %, COMBUSTION_INSTABILITY 0.1 %, COOLANT_LOSS 0.0 %, COMPRESSION_LOSS 0.0 % | none |
| Sensors switched off | fuel_flow 0.1 %, egt_1 0.1 % | none |

To show a rate below 0.1 per hour with 95 % confidence takes at least 30 healthy flight hours without a single false alarm.

## Slow changes added to real flights (SEMI_SYNTHETIC)

One reading changes by the size shown over 30 minutes, then holds for 30. Found = an alarm that names this reading, on 7 days.

| Reading | Size | Found | Median time | Median size when found |
|---|---|---|---|---|
| coolant_t | +20 | 6 of 7 | 26 min | +16.8 |
| oil_t | +20 | 6 of 7 | 19 min | +12.7 |
| cht | +20 | 4 of 7 | 29 min | +18.1 |
| egt_2 | +80 | 7 of 7 | 21 min | +55.5 |
| oil_p | -1 | 3 of 7 | 36 min | -1.0 |
| fuel_flow | +4 | 3 of 7 | 13 min | +1.8 |

## Real engine events in these flights

At the start of two descents from above 44,000 ft the exhaust of every cylinder fell below 400 C while the engine kept turning, then recovered. The cause is not documented. These stretches are not counted as healthy flight.

| Day | Lasted | First alarm, seconds after the exhaust passed 400 C |
|---|---|---|
| 090 | 760 s | -48 |
| 091 | 530 s | -39 |

Counting everything as healthy, as before this was found: 11 alarms in 17.9 h, 0.62 per hour.

| Day | Healthy hours | False alarms | In alarm | Drift alarm |
|---|---|---|---|---|
| 089 | 1.4 | 1 | 0.2 % | 12.6 % |
| 090 | 2.2 | 0 | 0.0 % | 19.7 % |
| 091 | 4.8 | 1 | 0.0 % | 7.0 % |
| 093 | 3.9 | 3 | 2.9 % | 17.3 % |
| 094 | 2.3 | 0 | 0.0 % | 0.0 % |
| 095 | 0.9 | 2 | 0.5 % | 0.0 % |
| 096 | 1.6 | 2 | 1.1 % | 0.0 % |
