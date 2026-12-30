# The whole app on real flights: NASA ACES (2026-12-30)

Evidence class: **REAL_FLIGHT**. Script: `scripts/verify/bench_aces_app.py`. Calibrated before each test day on all earlier days (21169 to 39746 readings), tested on 7 later days, 17.1 healthy airborne hours, all altitudes (up to 50,000 ft). The engine is a modified Rotax 914 (extra turbo, fuel injection).

| Measure | Result | Target |
|---|---|---|
| False alarm episodes per flight hour | **0.35** (6 in 17.1 h, 95 % range 0.13 to 0.76) | 0.1 |
| Time in a confirmed alarm | 0.24 % | 1 % |
| Slow-drift alarm: share of time | 12.44 % | 1 % |
| Slow-drift alarm episodes per flight hour | 0.23 (95 % range 0.06 to 0.60) | 0.1 |
| Status, share of time | ADVISORY 73.9 %, CAUTION 16.8 %, GO 9.3 % | no NO-GO |
| Reasons for CAUTION and NO-GO | TIME_LIMIT map_kpa 14.9 %, COOLED_BELOW_MINIMUM oil_t 1.0 %, TIME_TO_LIMIT oil_t 0.7 %, TIME_TO_LIMIT map_kpa 0.3 %, HYPOTHESIS F33 0.1 %, HYPOTHESIS F16 0.0 % | |
| Reasons for ADVISORY | LIMIT_CAUTION_LOW oil_t 88.0 %, HYPOTHESIS S02 3.2 %, HYPOTHESIS F04 0.1 %, SENSOR_QUARANTINED fuel_flow 0.1 %, SENSOR_QUARANTINED egt[1] 0.1 %, HYPOTHESIS S03 0.1 % | |
| Reading that caused the slow-drift alarm | cht_1 6.1 %, oil_t 5.8 %, egt_2 0.6 %, oil_p 0.0 % | none |
| Confident fault names (all wrong here) | SENSOR_BIAS 3.1 %, IGNITION_LANE_FAILURE 0.1 %, VOLTAGE_REGULATOR_FAULT 0.1 %, SENSOR_DRIFT 0.0 %, COOLANT_LOSS 0.0 %, RADIATOR_BLOCKAGE 0.0 % | none |
| Sensors switched off | fuel_flow 0.1 %, egt_1 0.1 % | none |

To show a rate below 0.1 per hour with 95 % confidence takes at least 30 healthy flight hours without a single false alarm.

## Slow changes added to real flights (SEMI_SYNTHETIC)

One reading changes by the size shown over 30 minutes, then holds for 30. Found = an alarm that names this reading, on 7 days.

| Reading | Size | Found | Median time | Median size when found |
|---|---|---|---|---|
| coolant_t | +20 | 6 of 7 | 21 min | +13.7 |
| oil_t | +20 | 5 of 7 | 19 min | +12.4 |
| cht | +20 | 6 of 7 | 30 min | +19.8 |
| egt_2 | +80 | 7 of 7 | 22 min | +57.8 |
| oil_p | -1 | 4 of 7 | 35 min | -1.0 |
| fuel_flow | +4 | 2 of 7 | 16 min | +2.2 |

## Real engine events in these flights

At the start of two descents from above 44,000 ft the exhaust of every cylinder fell below 400 C while the engine kept turning, then recovered. The cause is not documented. These stretches are not counted as healthy flight.

| Day | Lasted | First alarm, seconds after the exhaust passed 400 C |
|---|---|---|
| 090 | 760 s | -48 |
| 091 | 530 s | -51 |

Counting everything as healthy, as before this was found: 11 alarms in 17.9 h, 0.62 per hour.

| Day | Healthy hours | False alarms | In alarm | Drift alarm |
|---|---|---|---|---|
| 089 | 1.4 | 1 | 0.3 % | 0.0 % |
| 090 | 2.2 | 1 | 0.3 % | 25.7 % |
| 091 | 4.8 | 1 | 0.2 % | 14.8 % |
| 093 | 3.9 | 0 | 0.0 % | 21.7 % |
| 094 | 2.3 | 0 | 0.0 % | 0.0 % |
| 095 | 0.9 | 1 | 0.2 % | 0.0 % |
| 096 | 1.6 | 2 | 1.0 % | 0.0 % |
