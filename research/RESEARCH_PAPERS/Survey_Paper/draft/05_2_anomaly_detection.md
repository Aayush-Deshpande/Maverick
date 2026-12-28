# 5.2 Anomaly detection and alarm thresholds (first draft)

> Draft of 28 December 2026 for Prasad's section. Every number comes from the rows M2-1 to M2-7 of [charting.csv](../charting.csv), which name the table or section. Prasad checks each one in the PDF before it is used. Still missing: Dasgupta 2018 (PDF not on disk). IEEE reference numbers are set at the end.

An anomaly detector answers one question: does the engine behave as it should right now? Most methods learn or model the healthy behaviour, compare it with the measurement, and raise an alarm when the difference passes a threshold. The studies differ in three choices: where the expected value comes from, how the threshold is set, and how many exceedances make an alarm.

**Where the expected value comes from.** Simon and Rinehart (2014) use a physics model of a turbofan and watch the difference between measured and calculated values. On a real engine with two valve faults introduced on purpose, both faults were found. This worked only after the model had been fitted to that particular engine. With the original model, healthy and faulty running could not be told apart reliably. The other studies learn the healthy behaviour from data. Grigore-Muler and Costea (2026) train an autoencoder on simulated flights of a Cessna 172S, the aircraft in this group closest to a small piston-engine UAV. Erdem et al. (2026) predict fuel flow and exhaust gas temperature on four real Boeing 747-400F flights.

**How the threshold is set.** The simplest way is a high percentile of the healthy error, as in Grigore-Muler and Costea, who measure 0.97 % false alarms per time step on held-out simulated flights. Two simpler detectors reach nearly the same, 1.02 % and 0.92 %. Zheng et al. (2026) use extreme value theory. Mudasir et al. (2026) use conformal prediction, which promises a chosen false-alarm rate as long as new data resemble the calibration data. Their detector meets its 5 % target on healthy runs (3.98 %). When the healthy stretch before each fault is also counted, 34.3 % of the normal windows raise an alarm. Erdem et al. show a related limit on real flights: intervals calibrated for 90 % covered 86 to 90 % on average, but only 57 % of the exhaust gas temperature on one flight.

**When an exceedance becomes an alarm.** Nogueira et al. (2026) require several exceedances in a row. Three to five remove most false alarms. The price is a later alarm or none at all. On a real wind turbine with a slowly growing bearing fault, the best of the methods found 27 % of the samples labelled faulty even without this rule, and waiting longer did not improve the balance of missed and false alarms.

**What the evidence supports.** Three patterns appear in these six studies.

1. *The way of testing changes the result.* A random split made the error of one model look 1.7 to 2.4 times smaller than a test on unseen flights (Erdem et al.). The conformal detector falls from an F1 of 0.999 on selected windows to 0.877 on complete runs (Mudasir et al.).
2. *Natural faults are rare.* Only one of the six tests on a fault that developed by itself, and it is a wind turbine. One uses faults introduced on a real turbofan. The others use simulated faults, injected sensor errors or no faults.
3. *None reports false alarms per operating hour.* Rates are given per time step or per window. At one sample per second, 1 % per time step means about 36 seconds of alarm in every hour, which is not visible in the percentage.

None of the six detects a real fault in a piston engine. "UAV" in a title is no guide either: the UAV study of this group uses magnetometer, gyroscope and accelerometer readings and no engine data.
