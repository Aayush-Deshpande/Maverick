# Our methods on real engine faults

**Evidence: PUBLIC_PROXY.** Real faults on a real three-cylinder **marine diesel**, not one of our engines. 26 Dec 2026. Rules fixed beforehand in [PLAN.md](PLAN.md); nothing was tuned on this data.

**Data:** BahooToroody et al. (2026), Marine Engine Fault Dataset 1.0, 10.5281/zenodo.19857425, CC BY 4.0; preprint arXiv 2607.19444. 13 runs with a healthy section before the fault: air filter (AF), air cooler (AC), turbine (TD), water pump cavitation (CP), at 40 to 85 % load. We use 28 sensor readings and leave out the file's calculated values.

## A. Detection: faults are seen, but false alarms are far too many

| Detector (app settings) | Detected in fault sections | False alarms, target 1 % | Alarms on healthy reference steps |
|---|---|---|---|
| Fly-inspired | 69 % | 13 % | 25 % |
| Mahalanobis | 71 % | 20 % | 34 % |
| Largest gap | 47 % | 7 % | 19 % |
| Nearest neighbour (baseline) | 73 % | 16 % | 25 % |

Mean over runs, after the 3-of-5 rule. Two of 13 runs (TD85, CP60) are missed by every detector, AF85 by almost all.

**Why:** the healthy engine drifts slowly within an hour. The threshold is set on one stretch and used on the next, so the 1 % promise does not hold. Part of the "detection" may therefore be drift too. Our simulator never showed this.

## B. Diagnosis at an unseen load: confident and often wrong

| Method | Runs right (majority) | Mean share of windows right | Without the most direct readings |
|---|---|---|---|
| Bayes, the app's formula and settings | 7 of 13 | 57 % | 33 % |
| Fly memory | 7 of 13 | 50 % | 64 % |
| Nearest neighbour | 8 of 13 | 57 % | 53 % |
| Random forest | 8 of 13 | 63 % | 59 % |

Four faults; the training loads never include the tested one. With 13 runs, no method is shown to be better than another.

**The formula claims 93 % confidence and is right in 57 %** (95 % ranges over runs: 87 to 98 % claimed, 34 to 78 % right). Without the direct readings: 95 % claimed, 33 % right. Its noise setting comes from our simulator and is far too small for a real engine.

## C. Does a second opinion tell right from wrong?

| Bayes is right when the fly memory... | All readings | Without direct readings |
|---|---|---|
| agrees | 64 % | 58 % |
| differs | 47 % | 18 % |
| (same number of windows, picked by Bayes' own confidence) | 60 % | 41 % |

Every run counts once. Pooled over windows, the gain over own confidence is -1 point (range -29 to +26) with all readings and +49 points (+5 to +79) without the direct ones. **Not proven in general.** Nearest neighbour as the second method behaves the same.

## What this means for the app
1. **Do not trust a stated confidence on a real engine** until it is calibrated on that engine.
2. False alarms need a threshold that follows slow healthy drift. Candidate: adaptive conformal inference (Gibbs and Candes, extra source B5), checked so that it does not learn a slow fault as normal.
3. Noise settings must come from the real engine's healthy data.
4. "Works on our simulator" did not predict any of this.

## Limits
One engine, one laboratory, induced faults, few runs. The detectors here see raw readings, without the physics model that removes load and weather in the app. Faults last hours here, not hundreds of hours. The choice of "direct" readings is ours.

## Reproduce
`python detect.py`, `python diagnose.py`, `python uncertainty.py` (under 3 minutes together). Needs the dataset in ANUMAAN_DATASETS_DIR (default D:/AI/datasets) and the Beta worktree for the fly memory.
