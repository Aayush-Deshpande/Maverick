# Validation and Experiments

What has been tested, on what, and with what result. ANUMAAN is a research prototype. It is **not** certified to DO-178C, CEMILAC or any other airworthiness standard, and it has never been connected to a live engine.

## Three kinds of evidence

| Label | Meaning | What it can show |
|---|---|---|
| SIMULATION | Our own simulated engines | The code does what we meant |
| PUBLIC_PROXY | Real or benchmark data from another machine | The method works outside our simulator |
| REAL_FLIGHT | Recorded flights of a real aircraft | Behaviour on real sensors, mostly healthy flights |

A result keeps its label wherever it is quoted. Simulator accuracy is never presented as field performance.

## Results

| Question | Evidence | Result | Report |
|---|---|---|---|
| How often is a healthy real engine called faulty? | REAL_FLIGHT, 17.1 h | **0.35 main alarms per hour** (95 % range 0.13 to 0.76) and 0.23 slow-drift alarms per hour. Our goal is 0.1 each | `docs/verification/bench_aces_app_2026-12-30.md` |
| How often does a healthy real engine get a confident fault name? | REAL_FLIGHT, 17.1 h | 0.2 % of the time for an engine fault, 3.3 % with sensor faults (before: 6.8 % and 9.2 %) | same report |
| Are the manual's limits crossed in normal flight? | REAL_FLIGHT, 36.0 h | No temperature or speed limit was crossed | `docs/verification/bench_aces_2026-12-26.md` |
| Is a slow change in one reading found? | Real flights with an added change | Coolant and head temperature +20 °C: 6 of 7 days each. Oil temperature +20 °C: 5 of 7. Oil pressure -1 bar: 4 of 7 | same report |
| Is a real engine event noticed? | REAL_FLIGHT, two stretches without combustion | **Both,** 48 s before the exhaust fell below 400 °C. Two events are too few for a rate | same report |
| Is the right fault named? | SIMULATION, 284 faults on unseen engines | In the first three for 246, first for 221 | [Fault diagnosis](11-fault-diagnosis.md) |
| Does the name stay while the fault lasts? | SIMULATION, 568 held faults | 92 % of the time | `scripts/verify/held_faults.py` |
| Is a healthy engine left alone in cold and hot weather? | SIMULATION, 4 unseen engines of each type, 8 hours | 0 false alarms per hour on four engine types, 0.12 on the 915 iS | [Engineering decisions](24-engineering-decisions.md), 6d |
| Is a stated confidence true on another machine's real faults? | PUBLIC_PROXY, marine diesel | Too confident before adjustment: 93 % stated, 57 % right. 82 % right once the noise was learned from recorded faults | branch `research`, `experiments/real_faults` |
| Is the remaining-life interval true? | SIMULATION, 100 unseen engines | 94 to 97 % per engine type at a 95 % target | [Remaining life](14-remaining-useful-life.md) |
| Does the remaining-life method work on other data? | PUBLIC_PROXY, C-MAPSS | Better than always guessing the average; the 95 % interval held 91 to 95 % | `docs/verification/bench_cmapss_2026-12-16.md` |
| Is it fast enough? | Measured on a PC | 2.4 ms from state to screen (95th percentile), 209 MB at start | `docs/verification/perf_2026-12-16.md` |

## How it is tested

- **Automatic tests.** More than 800 for the backend, 65 for the interface, 24 in a real browser. They run on GitHub at every push.
- **Physics sweep.** 111 slow tests check that every fault moves the readings it should, on every engine it applies to.
- **Separate engines for learning and testing.** Simulated engines used for testing are never used for fitting.
- **No peeking.** A test fails if monitoring code can reach the injected fault.
- **Baselines.** A method is compared with a simple one. Several of ours only tied, and we say so.

## What simulator tests did not catch

Running the unchanged application on real flights found faults that every simulator test had passed: healthy sensors switched off because steady readings do not jitter, invented vibration values, a stop above 36,089 ft, and a wrong rule for cold oil. [Engineering Decisions](24-engineering-decisions.md) explains each fix and its cost.

Recording one complete run, instead of checking single moments, found two more: the outlook became good again once a limit had been passed, and there was no caution before a limit unless a mission was planned.

## Next validation steps

- **Real faults of these engines.** No recordings are public; the operator's own records would allow this test.
- **More healthy flights.** The present figure comes from flights we had looked at while improving the software. At least 30 further hours are needed to show 0.1 per hour.
- **Remaining life on overhaul records.** Today it is learned from simulated engines, whose wear speeds are assumptions.
- **The engine's own bus and flight hardware.** The link has been shown with a simulated engine as a separate program.

The [Deployment Roadmap](25-deployment-roadmap.md) puts these steps in order.

## Related Systems

- [Engineering Decisions](24-engineering-decisions.md)
- [Fault Diagnosis](11-fault-diagnosis.md)
- [Remaining Useful Life Estimation](14-remaining-useful-life.md)
- [End to End Demonstration](22-end-to-end-demonstration.md)
