# Plan, written before any result (26 Dec 2026)

**Question.** What does the whole app (physics model, detector, diagnosis, status) say about a healthy real engine in flight? No simulator in the loop.

**Data:** NASA ACES, Altus II unmanned aircraft with a Rotax 914, August 2002, one reading per second. Airborne, engine running. Files that repeat another hour are used once. The engine is not standard: it has an extra high-pressure turbo and fuel injection, and flies to 50,000 ft.

**Split by day, in time order:** days 080 to 088 for calibration, days 089 to 096 for the test (same split as `fly_detector`). The app's own calibration code then uses its first 70 % for the model and the rest for the thresholds.

**Three versions of the same app:**
1. *shipped*: calibrated on our simulated engine, then connected to the real one.
2. *calibrated*: calibrated on the real healthy days.
3. *calibrated, no physics*: the same, but the physics model predicts nothing, so only the regression on throttle, altitude and air temperature is left. The baseline that shows whether the digital twin earns its place.

**Measured on the test days:** size of the error per reading in real units; share of time with a confirmed alarm; alarm episodes per flight hour (gaps under 60 s joined); share of time at each status; confident fault names (posterior at least the app's own limit) and work orders, all of which are false here; sensors wrongly switched off.

**Target, fixed now:** at most 0.1 alarm episodes per flight hour, a confirmed alarm in at most 1 % of the time, and no NO-GO. Missing it means "not ready", whatever the reason.

**Adapter decisions.** The aircraft reports one head temperature; the app needs one per cylinder, so it is repeated four times. Bus voltage and fuel pressure are left out: a 28 V aircraft and an injected engine, not our 14 V carburetted one. Units: temperatures in F except outside air (C), pressures in psi and inHg, fuel in lb/h.

**Deviations, recorded before the full run.** A trial on the first 400 seconds of every day (test days included) showed that the app's "frozen sensor" check switches off most healthy sensors, because recorded readings are rounded and stay still in steady flight. Two versions are added: *calibrated* and *calibrated, no physics* with **stillness learned**: a reading counts as frozen only after staying unchanged longer than its longest unchanged stretch on the calibration days. Nothing else changes. To save time the calibration uses every third second (about 21,000 readings; the app uses 900); the test uses every second.

**Second deviation.** The first full run stopped before giving any result: the app's atmosphere model ends at 11 km (36,089 ft) and raises an error above it. Calibration and test use only readings at or below 36,000 ft. The hours above are reported as "not covered by the app".
