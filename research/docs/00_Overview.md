# ANUMAAN in plain language

## The problem in one paragraph

Large military drones of the MALE class (Medium Altitude, Long Endurance) stay in the air for 12 to 30 hours. Many of them fly on small piston engines, similar to a car engine but built for aircraft: the Rotax 912 and 914 families, the Austro AE300 diesel, and India's own VRDE 2.2 L diesel for the TAPAS drone. If that one engine fails in flight, the mission is lost and often the aircraft too. Today the ground crew watches a few numbers on a screen and a warning appears only when a number crosses a fixed red line. By then the fault has already happened. DRDO asked (Smart India Hackathon problem statement 26054) for a system that sees trouble coming instead.

## What ANUMAAN does

ANUMAAN (Sanskrit for "inference") is a software **digital twin**: a live copy of the engine that runs on a computer next to the real one. Every second it receives the engine's sensor readings (speed, temperatures, pressures, fuel flow, vibration) and does five things:

1. **Watches.** It knows what each reading *should* be right now, for this throttle, altitude and air temperature. The difference between "measured" and "expected" is called the **residual**. A healthy engine has small residuals.
2. **Detects.** When residuals grow in a pattern that a healthy engine does not produce, it raises an alarm, usually long before any red line is crossed.
3. **Diagnoses.** Each fault leaves its own fingerprint on the residuals (a blocked radiator heats all cylinders, a bad injector heats one). ANUMAAN compares the pattern with the known fingerprints and ranks the likely faults, with a probability for each.
4. **Predicts.** It estimates how much useful life is left (Remaining Useful Life, RUL) with an honest range, and the chance that the next mission finishes without an engine problem.
5. **Explains.** The operator sees a status (GO, ADVISORY, CAUTION, NO-GO), the faulty part glowing on a 3D model of the engine, the maintenance action, and can ask a copilot that answers from the real engine manuals.

## Where the data comes from

No one can hand students a real military drone engine and break it on purpose. So ANUMAAN includes an engine **simulator** that produces realistic sensor data for five engines, and can switch on 44 kinds of faults (a failing injector, a blocked radiator, a drifting sensor, and so on). We treat the simulator as a data source, the way a self-driving team uses a driving simulator. We also test on public real data: NASA's ACES flights of a real Rotax 914 and NASA's C-MAPSS engine-degradation benchmark.

A strict rule keeps the evaluation honest: the AI parts never see which fault was switched on. They only see the sensor readings, exactly as they would on a real aircraft. A test in the code checks this.

## What it looks like

A web application (React) shows each engine's live readings, the status, the alarms, the diagnosis and the 3D engine. A command palette (Ctrl+K) lets a demonstrator inject faults. A backend in Python (FastAPI) runs all five engines at once and streams their state to every open browser.

## How well it works (our measured numbers)

| What was measured | Result | Where it comes from |
|---|---|---|
| 142 faults injected across 5 engines | the true fault was in the top 3 suggestions 131 times (92.3 %), first 102 times (71.8 %) | simulator test, docs/verification/inject_anywhere_2026-12-18.csv |
| Time to detect | median 13 to 21 simulated seconds per engine | same file |
| 39 hours of real Rotax 914 flight | no false alarm from the engine limits | NASA ACES, docs/verification/bench_aces_2026-12-16.md |
| Remaining life on NASA C-MAPSS FD001 | error 21.9 cycles vs 43.0 for a naive guess; the 95 % range held the truth 91 % of the time | docs/verification/bench_cmapss_2026-12-16.md |
| Copilot finds the right manual page | 78 % of questions in the top 5 results, vs 4 % at random | docs/verification/rag_eval_2026-12-16.md |
| Speed | 2.4 ms from new data to screen (95th percentile) | docs/verification/perf_2026-12-16.md |

## What it is not

- It is not certified avionics and has not flown on a real drone.
- Its fault results come from the simulator; real faulty-engine data for these engines does not exist publicly.
- It does not replace the engine's own control unit; it advises the ground crew.

## The vision

One screen in the ground control station that tells the crew, for every engine in the fleet: is it healthy, what is going wrong, how long it can keep going, can today's mission be flown, and what the technician should do, all with the evidence shown.
