# The whole app on real flights: NASA ACES (2026-12-27)

Evidence class: **REAL_FLIGHT**. Script: `scripts/verify/bench_aces_app.py`. Calibrated before each test day on all earlier days (21169 to 39746 readings), tested on 7 later days, 17.1 healthy airborne hours, all altitudes (up to 50,000 ft). The engine is a modified Rotax 914 (extra turbo, fuel injection).

| Measure | Result | Target |
|---|---|---|
| False alarm episodes per flight hour | **0.29** (5 in 17.1 h, 95 % range 0.09 to 0.68) | 0.1 |
| Time in a confirmed alarm | 0.17 % | 1 % |
| Slow-drift alarm: share of time | 9.51 % | 1 % |
| Slow-drift alarm episodes per flight hour | 0.53 (95 % range 0.24 to 1.00) | 0.1 |
| Status, share of time | ADVISORY 70.4 %, CAUTION 19.9 %, GO 9.7 % | no NO-GO |
| Reasons for CAUTION and NO-GO | TIME_LIMIT map_kpa 14.9 %, HYPOTHESIS F04 2.5 %, COOLED_BELOW_MINIMUM oil_t 1.0 %, TIME_TO_LIMIT oil_t 0.7 %, HYPOTHESIS F03 0.6 %, HYPOTHESIS F16 0.4 % | |
| Confident fault names (all wrong here) | IGNITION_LANE_FAILURE 4.8 %, SENSOR_BIAS 2.4 %, RADIATOR_BLOCKAGE 1.1 %, DETONATION_KNOCK 0.5 %, WASTEGATE_STUCK_CLOSED 0.3 %, COMPRESSION_LOSS 0.1 % | none |
| Sensors switched off | fuel_flow 0.1 %, egt_1 0.1 % | none |

To show a rate below 0.1 per hour with 95 % confidence takes at least 30 healthy flight hours without a single false alarm.

## Slow changes added to real flights (SEMI_SYNTHETIC)

One reading changes by the size shown over 30 minutes, then holds for 30. Found = an alarm that names this reading, on 7 days.

| Reading | Size | Found | Median time | Median size when found |
|---|---|---|---|---|
| coolant_t | +20 | 6 of 7 | 27 min | +17.8 |
| oil_t | +20 | 5 of 7 | 19 min | +12.4 |
| cht | +20 | 4 of 7 | 28 min | +17.7 |
| egt_2 | +80 | 7 of 7 | 22 min | +57.8 |
| oil_p | -1 | 3 of 7 | 43 min | -1.0 |
| fuel_flow | +4 | 2 of 7 | 16 min | +2.2 |

## Real engine events in these flights

At the start of two descents from above 44,000 ft the exhaust of every cylinder fell below 400 C while the engine kept turning, then recovered. The cause is not documented. These stretches are not counted as healthy flight.

| Day | Lasted | First alarm, seconds after the exhaust passed 400 C |
|---|---|---|
| 090 | 760 s | -48 |
| 091 | 530 s | -32 |

Counting everything as healthy, as before this was found: 8 alarms in 17.9 h, 0.45 per hour.

| Day | Healthy hours | False alarms | In alarm | Drift alarm |
|---|---|---|---|---|
| 089 | 1.4 | 1 | 0.3 % | 12.9 % |
| 090 | 2.2 | 1 | 0.3 % | 19.7 % |
| 091 | 4.8 | 0 | 0.0 % | 7.1 % |
| 093 | 3.9 | 0 | 0.0 % | 17.2 % |
| 094 | 2.3 | 0 | 0.0 % | 0.0 % |
| 095 | 0.9 | 1 | 0.2 % | 0.0 % |
| 096 | 1.6 | 2 | 1.0 % | 0.0 % |
