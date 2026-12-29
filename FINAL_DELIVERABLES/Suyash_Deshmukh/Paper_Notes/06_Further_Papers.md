# Three more papers we used

These are on the slide **We Also Used**. One or two sentences each are enough in the talk.

## 6. Arias Chao et al. 2021: NASA's data of complete engine lives

**Aircraft Engine Run-to-Failure Dataset under Real Flight Conditions for Prognostics and Diagnostics** (N-CMAPSS). *Data* (MDPI), 2021. NASA and ETH Zurich.

**What it is.** The new version of the famous C-MAPSS data. 128 simulated jet engines fly until they fail. Two improvements: the flight conditions come from **real recorded flights** of an airliner, and the damage grows depending on **how** the engine was flown. The data also contains the health state and the fault class.

**What we took.** The way to make training data when no real failures exist: a fleet of simulated engines, each different, each running to its end. Ours: 120 engines per type with their own wear speed and cruise power.

**Say it:** "NASA and ETH simulated 128 jet engines that fly real routes until they fail. We built our own fleet of piston engines in the same way."

## 7. Diao et al. 2026: repairing a range that is too narrow

**Turbofan Engine Remaining Useful Life Prediction with Reliable Prediction Intervals via LSTM-Based Quantile Regression and Conformal Calibration.** 2026.

**What it is.** An LSTM gives three values: low, middle and high. The range should contain 80 % of the true values. In the test it contained only 59 %. After conformal calibration (CQR) it was 80 %. The middle value stays the same, only the width is corrected.

**What we took.** Never trust the range that a model gives by itself. Calibrate it on engines that were kept aside, then test it on others.

**Say it:** "The range of the LSTM should be right in 80 of 100 cases, but it was only 59. Conformal calibration fixed it. We calibrate our range in a similar way."

## 8. Wang et al. 2026: LLM against LSTM

**Bearing Remaining Useful Life Prediction and Maintenance Decision Support Using a Large Language Model.** 2026.

**What it is.** A fine-tuned LLM reads vibration features and predicts the health stage and the remaining life of bearings. Fixed rules turn that into a maintenance recommendation. Comparison with seven normal models: over all samples the LSTM had the smallest error (0.134). Counted per bearing, one version of the LLM was best (0.174). So there is no clear winner, but the LLM needed more than ten seconds per answer.

**What we took.** For numbers we use small, fast models. The LLM explains.

**Say it:** "They compare an LLM with an LSTM for the life of bearings. There was no clear winner, but the LLM needed over ten seconds per answer. We use small tree models for the numbers and keep the LLM for the explanation."
