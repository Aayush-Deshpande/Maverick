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
