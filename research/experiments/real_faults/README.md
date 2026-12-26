# Our methods on real engine faults

**Evidence: PUBLIC_PROXY.** Real faults on a real three-cylinder **marine diesel**, not one of our engines. 26 Dec 2026. Rules fixed beforehand in [PLAN.md](PLAN.md); nothing in A to C was tuned on this data. D and E were planned after A to C were known.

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

## D. Alarms that follow slow drift: not solved
Rules in PLAN.md (Plan 2), fixed before the run. Mahalanobis detector; the others behave the same way.

| Way | False alarms, last healthy quarter | Healthy reference steps | Detected in fault sections | Slow fault over 64 h missed (semi-synthetic) |
|---|---|---|---|---|
| Fixed (the app) | 20 % | 34 % | 71 % | 2 of 13 |
| Wider noise | 12 % | 31 % | 67 % | 3 of 13 |
| Adaptive threshold (Gibbs and Candes) | 0 % | 0 % | **0 %** | **13 of 13** |
| Following (30 min) | 10 % | 28 % | 52 % | **12 of 13** |
| Following with a limit | 11 % | 29 % | 65 % | 3 of 13 |

- **No way passes** (limit: 5 % false alarms). The lowest useful one is the largest gap with wider noise: 2 % and 8 %, but it detects 31 % where the fixed version detects 47 %.
- **The adaptive threshold is unsafe here.** It holds single alarms at 1 % as promised, also during a fault (1.0 % healthy, 1.0 % faulty), because nobody tells it which alarms were real. Our 3-of-5 rule then removes nearly all of them. This corrects our earlier suggestion to use it.
- **Plain following learns slow faults as normal.** The limit prevents most of that.
- **Likely cause of the remaining false alarms:** the healthy part used for fitting is only 10 to 64 minutes long, so the detector has not seen normal variation. More healthy hours are needed, not a cleverer threshold. Still to be tested, on flights.

## E. Honest confidence: works with real fault examples
| Confidence from | Claimed | Right | Brier score (lower is better) | States 80 % or more in | Then right |
|---|---|---|---|---|---|
| The app (simulator noise) | 93 % | 57 % | 0.381 | 85 % | 56 % |
| **Real noise** | **85 %** | **82 %** | **0.126** | 68 % | 88 % |
| Temperature | 56 % | 57 % | 0.172 | 32 % | 62 % |
| Real noise + temperature | 77 % | 82 % | 0.157 | 57 % | 87 % |
| Constant (baseline) | 52 % | 57 % | 0.312 | 0 % | |

*Real noise* sets the noise of every reading from how much the same fault differs between runs at other loads.
- **All readings: passes the rule set beforehand.** Brier minus constant -0.186 (95 % range -0.294 to -0.065).
- **Without the direct readings: 33 % to 70 % right, claimed 73 %, but does not pass** (Brier range -0.148 to +0.041).
- Gain in right answers over the app: +2 to +51 points, so real but of uncertain size.

Exploratory checks, added after seeing the result (`checks.py`):
- Shuffled fault labels: p = 0.005. The method is not finding patterns in chance.
- The gain comes from a separate noise for each reading. One larger number for all gives 61 %.
- **Healthy data alone does not give it (56 %).** It needs examples of real faults from the engine.
- Pump cavitation at 60 % load is missed by all seven methods; only one other cavitation run is left to learn from.
- This is a known statistical idea (close to linear discriminant analysis, 64 % here), not a new method.

## What this means for the app
1. **Do not trust a stated confidence on a real engine** until it is calibrated on that engine. Softening it with one number makes it honest but not more often right.
2. Do not use an adaptive threshold without confirmed alarms, and never let the normal value move without a limit.
3. Noise settings must come from the real engine. For diagnosis that means recorded faults, not only healthy running: ask DRDO for them.
4. "Works on our simulator" did not predict any of this.

## Limits
One engine, one laboratory, induced faults, few runs. The detectors here see raw readings, without the physics model that removes load and weather in the app. Faults last hours here, not hundreds of hours. The choice of "direct" readings is ours.

## Reproduce
`python detect.py`, `python diagnose.py`, `python uncertainty.py`, `python confidence.py`, `python checks.py` (under 4 minutes together) and `python drift.py` (3 minutes on 6 cores). Needs the dataset in ANUMAAN_DATASETS_DIR (default D:/AI/datasets) and the Beta worktree for the fly memory.
