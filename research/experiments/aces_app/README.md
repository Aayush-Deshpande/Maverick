# The whole app on real flights: not ready

**Evidence: REAL_FLIGHT, no recorded faults.** 26 Dec 2026. NASA ACES, Altus II unmanned aircraft with a modified Rotax 914 (extra turbo, fuel injection). Rules and three recorded changes: [PLAN.md](PLAN.md). Calibrated on 13.3 h (days 080 to 088), tested on 11.1 h from seven later days, all at or below 36,000 ft. Every alarm here counts as false.

| Version | Confirmed alarm, share of time | Alarm episodes per hour | GO | CAUTION | NO-GO |
|---|---|---|---|---|---|
| Shipped (calibrated on our simulator) | 68.6 % | 5.5 | 0 % | 99.8 % | 0 % |
| Calibrated on real flights | 22.7 % | 6.6 | 0 % | 99.8 % | 0 % |
| Calibrated, no physics model | 4.7 % | 3.4 | 0 % | 99.8 % | 0 % |
| Calibrated, stillness learned | 2.9 % | 0.90 | 0 % | 0.4 % | 10.0 % |
| **Calibrated, no physics, stillness learned** | **1.5 %** | **0.54** | 0 % | 0.6 % | 10.0 % |
| Target, fixed beforehand | at most 1 % | at most 0.1 | | | 0 % |

The remaining time is ADVISORY. **No version meets the target.** The app never showed GO.

## After the fixes on Beta (26 Dec 2026, D93 to D100)

Same aircraft and test days, now at **all altitudes** (17.1 h without the engine events below), with a new calibration after each healthy day. Report on Beta: `docs/verification/bench_aces_app_2026-12-26.md`.

| Measure | Shipped (11.1 h) | Fixed (17.1 h) | Target |
|---|---|---|---|
| False alarm episodes per hour | 5.5 | **0.53** (95 % range 0.24 to 1.00) | 0.1 |
| Time in a confirmed alarm | 68.6 % | 0.82 % | 1 % |
| Slow-drift alarm, share of time | 99.8 % | 9.5 % | 1 % |
| CAUTION / NO-GO | 99.8 % / 0 % | 2.4 % / 0 % | |

**Slow changes added to one reading** are found on 6 of 7 days (coolant and oil +20 C), 4 of 7 (head +20 C), 3 of 7 (oil pressure -1 bar).

**These flights are not all healthy.** Four of them (days 085, 088, 090, 091) hold 3 to 13 minutes in which the engine turns without combustion, at the start of the descent from above 44,000 ft: exhaust down to 78 to 168 C, coolant to 27 C or lower, then recovery. NASA describes the engine as one of a kind with relatively low reliability (NTRS 20030069011); whether these stops were intended is not documented. The first part of this study counted them as healthy. The application raised an alarm on both that lie on test days, 48 and 39 s before the exhaust fell below 400 C. An intermediate version showed 0.34 false alarms per hour, partly because one of these events had switched the drift alarm off for temperatures.

**These test days are no longer untouched:** the fixes were designed after looking at them. A fair confirmation needs other flights.

## What we learned
1. **The "frozen sensor" check blinds the app.** Recorded readings are rounded and stay still in steady flight; the check expects our simulator's jitter. It switched off fuel flow 99.8 % of the time and exhaust temperatures over 91 %. The first three rows are therefore results of a half-blind app. Learning normal stillness from healthy flights fixes most of it.
2. **Calibrating on the real aircraft matters most** (68.6 % to 22.7 %, same app).
3. **The physics model did not help on this aircraft.** With stillness learned, the typical errors are about the same with and without it (head temperature 8.6 and 8.8 C, exhaust 1 59.9 and 59.2 C, oil 8.2 and 8.4 C). The alarm counts, 10 and 6 episodes, are too few to rank the two. The model describes a standard 914 and this engine is modified, so this does not show that physics is useless on a standard one.
4. **NO-GO for 10 % of the time comes from cold oil.** Oil fell below the manual's 50 C minimum (3.2 % of the time) and the warning then stayed latched (6.8 %). The manuals give 50 C as the condition for applying power after a start, not as a reason to land, so the rule was wrong (fixed, D94).
5. **The slow-drift alarm is on 60 to 66 % of the time** in three of the four calibrated versions (99.8 % as shipped, 0 % without physics while half-blind). It is not part of the confirmed alarms above. It is not usable on real data as it is.
6. **Wrong fault names on a healthy engine.** Best version: radiator blockage 14.3 % of the time, sensor bias 8.6 %, coolant loss 2.9 %.

## Faults found in the app itself
- The frozen-sensor check (point 1).
- With no vibration sensor, `OrderTracker` computes vibration values from engine speed and the app publishes them as readings. This breaks our rule against invented readings.
- Above 36,089 ft the atmosphere model raises an error and the app stops. About 11.6 h of the 36.0 h of flight is above 36,000 ft.
- The app cannot take an engine with a single head temperature.

## Correction to earlier work
Three NASA files are exact copies and a fourth repeats most of another hour. The airborne time is **36.0 h, not 39.2 h**. The earlier limit check and `fly_detector` (days before 089 only) included the copies; their test days did not contain any.

## Limits
One modified aircraft. No faults, so nothing here shows what the app would detect; a less sensitive detector would also give fewer alarms. The one head temperature is repeated four times. Sensor meanings and units are matched by us. Versions 4 and 5 were added after a short trial that included 400 s of each test day. In the best version engine speed is still switched off 24 % of the time, not yet explained.

## Reproduce
`python run_app.py` (21 minutes on 6 processes). Needs the dataset and the Beta worktree (commit 348af56).
