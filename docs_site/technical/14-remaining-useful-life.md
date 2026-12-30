# Remaining Useful Life Estimation

Knowing that a component is degrading is different from knowing how much safe operating time remains. ANUMAAN answers
this in two layers. The first, *time to limit*, says when a reading will cross its engine-manual limit if the
present trend continues. The second, *remaining useful life* (RUL), says how many flight hours remain until a
wear process ends the engine's life, with a 95 % interval. Mission planning uses the lower end of that interval.

---

## Time to limit (in service now)

Before a full remaining-useful-life model, the twin answers a narrower question: *if this keeps going, when will a reading cross its engine-manual limit?*

- **What is trended.** The model-informed residual of each limited channel (coolant, oil and head temperatures, exhaust gas temperature, oil and fuel pressure), not the raw reading. A climb or a power change is explained by the engine model, so it does not look like a trend. Only drift the model cannot explain is extrapolated.
- **Slope.** Theil–Sen (the median of all pairwise slopes, robust to sensor spikes) over 10-minute and 1-hour windows, with its 95 % confidence interval. A trend is reported only when the whole interval points toward a limit **and** the reading has moved by at least two noise widths over the window. Temperatures wander slowly even on a healthy engine, so a clear slope alone is not enough.
- **Projection.** The gap is the limit minus the current value (a median of the last samples). A developing fault usually accelerates, for example a growing blockage. So when a quadratic fit of the window is accelerating it gives the point estimate; otherwise the straight line does. The interval spans both projections, the slope interval and the uncertainty of the current value. Nothing beyond 10 hours is reported.

**Measured (SIMULATION).** Slow faults (radiator blockage on the 914 and AE300, oil-cooler blockage on the 914) were ramped over 30 minutes at high power on a hot day, on test tails 1001 and 1002. A time-to-limit appeared before the limit was reached in every run. The true crossing time (the noise-free value) fell inside the predicted interval for **85 of 103 predictions (83 %)**; the acceptance target is 80 %.

**False trends (SIMULATION, five engines, three unseen tails each, 37 healthy hours).** Before the two-noise-width rule, 21.4 % of healthy minutes showed a trend and 43 work orders were opened for nothing. With it, 0.6 % and none. The price is a little warning: of 20 real limit crossings, 16 were announced in advance instead of 19, with a median lead of 29 minutes instead of 33.

## Remaining useful life (in service now)

**Why a simulated fleet.** We found no public run-to-failure data for aero piston engines, and engines are never run to
destruction in service. ANUMAAN therefore trains its RUL model on a *simulated* fleet in which the end of life is
known, and labels every result SIMULATION.

**The fleet.** Each trajectory is one tail with its own seed: its own build spread, sensor noise and wear-rate
multipliers.

- Slow wear processes (`backend/sim/wear.py`, `configs/wear.json`) drive registry faults: bearing wear, radiator and
  oil-cooler fouling, injector coking and turbo bearing wear, where they apply to the engine.
- Each tail draws a lognormal per-process rate multiplier, and the rate grows with load and oil temperature.
- Each tail flies its own cruise point (55 to 85 % lever, 5,000 to 14,000 ft, -5 to 25 C).
- Wear advances 50 flight hours at a time. The engine then runs for 15 minutes at that wear before the sample is taken,
  because in service the temperatures have always settled.
- End of life is the first wear process reaching full severity, or the engine no longer holding the cruise.
- The tail's residual detector is calibrated while healthy, exactly as in service.
- 120 tails per engine (seeds 5000 and up, disjoint from the signature tails 11/12 and the test tails 1001/1002).

**Features and model.** At every sample the model sees what the twin sees: the mean residual z-vector of the last
window and the flight hours so far. The label (hours to end of life) comes from the plant and is training data only;
it is never an input at runtime.

- The point estimate comes from gradient-boosted trees (`HistGradientBoostingRegressor`).
- The interval is calibrated **per engine**. Fifteen checks of one engine are not fifteen engines, so every engine has the
  same weight, however long it lived (hierarchical conformal prediction, Lee, Barber and Willett 2023).
- Every engine is used: five groups take turns, and each is scored by a model that never saw it. The final model learns from all 120.
- A second small model learns how far the estimate is usually off, so the interval is wide only where the estimate is poor.
- With this way of using all engines the 95 % is no longer a theorem, so it is **measured** on engines the models never saw.

**What 95 % means here.** You look at a new engine once. The true remaining life should be inside the interval 95 times in 100. It does *not* mean that the interval is right at every check of an engine's life; that holds for fewer engines and needs a wider interval.

**Measured (SIMULATION).** The third column is the test that counts: 20 further engines per type, never used before. Its range is the 95 % uncertainty from having only 20.

| Engine | Mean life (h) | Inside, 20 unseen engines | Inside, 8 random splits | Inside at higher power than trained on | Interval width (h) | Mean error (h) | RMSE / always answering the average (h) |
|---|---|---|---|---|---|---|---|
| Austro AE300 | 765 | 93.9 % (87 to 99) | 96.6 % | 93.7 % | 410 | 98 | 134 / 283 |
| Rotax 912 iS | 884 | 98.3 % (95 to 100) | 95.8 % | 99.1 % | 517 | 80 | 113 / 294 |
| Rotax 914 | 718 | 98.2 % (97 to 100) | 96.3 % | 97.0 % | 427 | 88 | 128 / 268 |
| Rotax 915 iS | 706 | 95.0 % (87 to 99) | 95.3 % | 95.9 % | 465 | 86 | 122 / 269 |
| VRDE 2.2 L | 736 | 94.8 % (90 to 99) | 95.9 % | 98.2 % | 392 | 87 | 129 / 272 |

**What the numbers mean.**

- Coverage lies between 94 and 98 % for every engine type.
- Until December 30 the interval simply grew with the predicted life. On the same unseen engines it was 575 h wide on average, now 442 h. In the last 200 hours of life it is about 15 % wider than before.
- "Higher power" trains on engines cruising below 77 % lever and tests on those above it.
- The intervals are still wide, about 55 to 65 % of the mean life. Early in life a healthy engine looks like any other, and the model says so.
- **These are simulated engines with assumed wear speeds.** The interval is honest about the simulator. It is not a measured engine life, and the screens say SIMULATION next to the hours.

**In service.** `backend/prognose/rul_service.py` loads the engine type's model (tracked in `data/models/`, or a newer local
retrain in `var/models/`) and builds the same features from the live residuals. It publishes the median of the last five
estimates: the point estimate, the lower and upper bound, and the coverage target.

- The model knows wear, not sudden faults. With another fault confidently diagnosed, the screen says that the wear life
  assumes that fault is repaired first.
- Without a trained model the RUL is reported as **UNAVAILABLE**, with the command that trains it. It never shows an
  invented number.
- The console's time-to-limit card shows the RUL with its band.
- To retrain an engine's model and refresh its report, run
  `python -m backend.evaluation.sim_rul <engine_id> 200`; the report goes to
  `reports/evaluation/sim_rul_<engine>_<date>.json`.

**Not yet built.** Two gaps:

- **A physical path in hours.** Published laws give how fast each part is used up ([Degradation Modeling](13-degradation-modeling.md)), but not hours, because no reference life is published.
- **Coverage per operating regime.** Each tail flies one cruise point for its whole life, and coverage is not yet
  reported per regime.

---

## Related Systems

- [Degradation Modeling and Wear Kinetics](13-degradation-modeling.md)
- [Mission Planning](16-mission-planning.md)
- [Mission Reliability Enhancement](17-mission-reliability.md)
- [Operator Ground Control Station](20-operator-gcs.md)
