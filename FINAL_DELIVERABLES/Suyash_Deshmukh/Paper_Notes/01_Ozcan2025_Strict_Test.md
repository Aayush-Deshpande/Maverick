# Paper 1: The same model, brilliant or useless

**Interpretable ensemble remaining useful life prediction enables dynamic maintenance scheduling for aircraft engines.** H. Özcan, *Scientific Reports* (Nature portfolio), vol. 15, 2025. DOI 10.1038/s41598-025-23473-2. Indexed in Scopus.

## In one minute

The author predicts how many flights an engine still has, with several boosted tree models together. In the official test the model is wrong by only 5 flights. Then he makes the test stricter, so that nothing from the test can leak into the training. Now the same model is wrong by 85 flights. Simply guessing the average would be better (57). So: **how** you test decides everything.

## Terms you need

| Term | Meaning |
|---|---|
| RUL | Remaining useful life: how many hours or flights are left |
| C-MAPSS | NASA data: simulated jet engines that run until they fail. The standard test for RUL |
| Cycle | One flight |
| Decision tree | Splits the feature space with thresholds (x₃ > 40?). Each leaf holds a constant prediction |
| Gradient boosting | Trees are added one after the other. Each new tree is fitted to the negative gradient of the loss, which for squared error is just the residual error of the model so far |
| LightGBM, CatBoost | Fast implementations of gradient boosting on histograms. LightGBM grows leaf by leaf, CatBoost uses symmetric trees |
| Ensemble | Several models are combined, by averaging or by a small model on top (stacking). That reduces the variance |
| MAE | Mean absolute error: how far off the prediction is on average |
| R² | 1 is perfect, 0 is as good as guessing the average, below 0 is worse than guessing |
| Null model | The simplest guess: always say the average |
| Data leakage | Information from the test set reaches the training, so the score is too good. In time series it happens easily: neighbouring samples are nearly identical (autocorrelation), and a random split puts them on both sides |
| Embargo | A time gap between training and test, so that no neighbours are on both sides |
| SHAP | Shapley values from game theory: how much each feature pushes this one prediction away from the average |

## The problem

Many papers show tiny errors for RUL. But the seconds and flights of one engine are very similar. If some of them are in the training and their neighbours in the test, the model only has to remember.

## How it works, step by step

1. **Data:** all four parts of NASA C-MAPSS, 21 sensors.
2. **Models:** more than ten models and combinations. The best are combinations of LightGBM, CatBoost and gradient boosting.
3. **Official test:** the split that everybody uses.
4. **Strict test:** sort by time, train on the earlier part, leave out 10 cycles as a gap, test on the later part.
5. **Null model:** always guess the average, as a comparison.
6. **Explain:** SHAP shows the important sensors.
7. **Use:** plan the maintenance when fewer than 15 flights are left.

## The results, and what the numbers mean

LightGBM on the first data set (FD001):

| Test | Average error | Meaning |
|---|---|---|
| Official | **5.0 flights** | Looks brilliant |
| Always guess the average | **57.4 flights** | No model needed |
| Strict | **85.1 flights** | Worse than guessing |

It was the same on all four data sets. The author says clearly: the models do not learn the wear over time well enough.

## Deeper: how it works technically

- **Purged group time series split:** groups are engines, the order is time. Window 30, horizon 1, 5 splits, embargo 10 cycles.
- **R² of the strict test:** −27.5. Negative means worse than predicting the mean of the test set.
- **Stacking:** the predictions of the base models go into a ridge regression. It is trained on out-of-fold predictions, so it does not see leaked values.
- **24 features** from 21 sensors and the operating settings.
- **Best official score:** LightGBM + CatBoost with RMSE 6.62 on FD001.
- **Ours:** `HistGradientBoostingRegressor` with features = mean residual z-vector of the last window plus engine hours. Validation by whole engines, 120 per type, five folds.

## Weak points

- Simulated jet engines.
- The strict test is very hard: the model is trained on early life and has to predict late life, which it has never seen. So 85 is maybe too pessimistic, but 5 is certainly too optimistic.
- The headline of the paper still shows the good numbers.

## Our slide, part by part

- **Drawing:** engine histories (NASA C-MAPSS) → boosted trees (three models together) → flights left → two tests, official and strict.
- **Chart with three bars:** 5, 57, 85 flights of error. Lower is better. The middle bar is the simple guess.
- **Key sentence:** the clever model loses against a simple guess.

**You can say:** "This paper taught us the most about testing. In the official test the model is wrong by five flights. Fantastic. Then the author makes a gap between training and test, so that nothing can leak. Now the same model is wrong by 85 flights. And if you always guess the average, you are wrong by 57. So the clever model loses against a simple guess. Whenever you see a great number, ask how it was tested."

## What it has to do with ANUMAAN

- **Same model family:** we also use boosted trees for the remaining life (`HistGradientBoostingRegressor`).
- **What we took:**
  1. We test only on complete engines that the model has never seen. Not single moments, but whole engines.
  2. We compare with the simple guess. Example Rotax 912 (simulated): typical error 173 hours, the simple guess 308 hours. So ours is better than guessing, but not exact.

## Questions that may come

1. **Why did you use trees and not deep learning?** They need less data, train in minutes, run on a small server, and on our data size they are as good.
2. **Is your test strict enough?** We test on new engines. But training and test come from the same simulator. A real engine would be the really strict test.
3. **What does a negative R² mean?** Worse than always guessing the average.
4. **What is SHAP?** It shows for one prediction which input pushed it in which direction.
5. **What is a time gap (embargo) for?** So that the last training second is not the neighbour of the first test second.

## If you remember only one sentence

The same model can look brilliant or useless. It depends on how you test it.
