# Plan, written before any result (26 Dec 2026)

**Data:** Marine Engine Fault Dataset 1.0 (10.5281/zenodo.19857425, CC BY 4.0). A real three-cylinder marine diesel; faults induced by the authors. Not our engine.

**Question A, detection.** Do our detectors, with the settings used in the app, separate real faults from healthy running?
- For each run with a healthy section (13 runs): the first half of the healthy section fits the detector, the next quarter sets the threshold (1 % target), the last quarter measures false alarms, and the fault section measures detection. No tuning.
- Detectors: fly-inspired (app version), Mahalanobis, largest gap, nearest neighbour.
- Control for time drift: the same split on runs of the healthy reference file, with an equally long "fault" section that is healthy. If this control also alarms, detection is not evidence of a fault.
- Repeated without the reading that measures the fault directly.

**Question B, diagnosis at an unseen load.** Faults: air filter, air cooler, turbine, water pump.
- A window's pattern is the change from the run's own healthy section, in healthy noise units. Leave one load level out; learn from the others.
- Methods, settings fixed beforehand: Bayes with one signature per fault (the app's formula), fly memory (app settings), nearest neighbour, and a random forest as the common baseline.
- The unit is the RUN, not the window: windows of one run are not independent. 13 runs is small, so only large effects can show.

**Question C, trust signal.** Is Bayes right more often when the fly memory agrees? Compared with taking the same number of windows by Bayes' own confidence.

**A result against us is reported like one for us.**

**Deviations.** (1) The reference file has no stretch as long as a fault section: it is a ladder of load steps. The time-drift control uses each steady step of at least 20 minutes, split like a healthy section. Its waiting time is shorter than in the fault runs, so it can understate drift. Decided before any detector was run.

---

# Plan 2, written before any result of parts D and E (26 Dec 2026)

Parts A to C are known when this is written, so D and E are not blind to the data. Settings below come from the literature, from the app, or from round numbers, and are not changed after seeing results.

**Question D. Can an alarm follow slow healthy drift without learning a slow fault as normal?** Same split as A. The same detectors, with five ways to handle drift:
1. *fixed*: the app today.
2. *wider noise*: the noise of each reading also includes how far its 5-minute averages move in the fitting part. The simple baseline.
3. *adaptive threshold*: adaptive conformal inference (Gibbs and Candes 2021) with the paper's step 0.005 and the last scores as reference. Nobody labels alarms in flight, so every alarm counts as false.
4. *following*: the normal value follows the readings with a time constant of 30 minutes and pauses while there is an alarm.
5. *following with a limit*: like 4, but the normal value of a reading may never move further than its 5-minute averages moved in the fitting part.

Measured: false alarms on the last healthy quarter and on the healthy reference steps; detection in the fault sections; and a **slow-fault test**: the run's own developed fault pattern grows linearly from zero over 1, 4, 16 and 64 hours on top of that run's healthy noise (steady trend removed, drawn in 5-minute blocks). This part is semi-synthetic and is labelled so. Reported: fault size at the first alarm that lasts 5 minutes, or "missed".

*Success, fixed now:* false alarms at most 5 % on both healthy sets, detection at most 10 points below *fixed*, and no more missed slow faults than *fixed*. Otherwise it is reported as not solved.

**Question E. Can the stated confidence be made honest?** Same leave-one-load-out as B. The fault named by the app's formula, with the confidence from:
1. *app*: the simulator's noise setting.
2. *real noise*: noise of each reading taken from how much the same fault differs between the training runs.
3. *temperature*: one number that softens the app's confidence, fitted by a second leave-one-load-out inside the training runs.
4. *real noise + temperature*.
5. *constant*: always states the share right in that inner test. The baseline that carries no information per case.

Measured with every run counting once: claimed against right, Brier score, share of windows stated at 80 % or more and how many of those are right; ranges from drawing whole runs again.

*Success, fixed now:* claimed within 10 points of right, and a Brier score better than *constant* with the whole 95 % range on the good side.
