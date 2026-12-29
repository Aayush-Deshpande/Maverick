# Paper 1: Predicting the normal value of an engine

**Machine Learning Baselines of Engine Fuel Flow and Exhaust Gas Temperature Validated on Unseen Boeing 747-400F Flights.** B. Erdem and others, *Aerospace* (MDPI), 2026. DOI 10.3390/aerospace13121156. Indexed in Scopus.

## In one minute

Before you can say "this reading is wrong", you must know what it should be. The authors teach seven AI models what is normal for a Boeing 747 engine. The most important result is about **testing**: the same model looks twice as good if it has already seen a few seconds of the test flight. On a flight it has never seen, it is much worse.

## Terms you need

| Term | Meaning |
|---|---|
| Fuel flow | How many kilograms of fuel the engine burns per hour |
| EGT | Exhaust gas temperature: how hot the gas is that leaves the engine |
| Baseline | The normal, expected value. We call it "the healthy value" |
| Flight data recorder (FDR) | The "black box". It saves hundreds of readings every second |
| Data leakage | Information from the test set reaches the training, so the score is too good. In time series it happens easily: neighbouring samples are nearly identical (autocorrelation), and a random split puts them on both sides |
| RMSE | Root mean square error, √mean((y − ŷ)²). Same unit as the value itself. Large mistakes weigh more than in the MAE |
| N1, N2 | The speeds of the two shafts inside a jet engine |
| Conformal prediction | Compute the errors on held-out calibration data and take their (1 − α) quantile as the width of the range. Works with any model, assumes only that new data is exchangeable with the calibration data |

**The seven models**, from simple to complex:

- **Linear regression (LR):** a straight line through the data.
- **k-nearest neighbours (k-NN):** look for similar moments in the past and take their average.
- **SVR:** a curve with a tolerance band.
- **Random forest (RF):** many decision trees vote.
- **LightGBM:** many small trees, each corrects the ones before (*boosting*).
- **MLP:** a classic neural network.
- **LSTM:** a neural network with memory. It reads a sequence, here the last 30 seconds.

## The problem

Airlines compare an engine with its normal value to find problems early. AI can predict this value. But many studies test it in a wrong way: they mix all seconds of all flights and split them at random. Second 100 is in the training and second 101 in the test. These two are almost the same. So the model does not have to understand anything, it only has to copy its neighbour.

## How it works, step by step

1. **Data:** four real flights of four different Boeing 747-400F freighters. 18.4 hours, one row per second.
2. **Cleaning:** in two flights the temperatures were stored at half their real value. The authors noticed it and corrected it.
3. **Flight phases:** every second gets a label: taxi, take-off, climb, cruise, descent, approach or landing roll.
4. **Inputs:** altitude, speed, air temperature, weight and so on. In a second version also the shaft speeds N1 and N2.
5. **Targets:** fuel flow and EGT.
6. **Honest test, *leave one flight out*:** train on three flights, test on the fourth. Repeat until each flight was the test once.
7. **Comparison:** one model is also tested the easy way, with a random 80/20 split.

## The results, and what the numbers mean

| Result | Number | Meaning |
|---|---|---|
| Easy test, fuel flow | 48 kg/h | Typical mistake if seconds of the same flight were in the training |
| Honest test, same model | 115 kg/h | Typical mistake on a flight it has never seen |
| Ratio | 2.4 times | The easy test makes the model look more than twice as good |
| Best model for fuel flow | 89 kg/h (MLP) | In cruise, one engine burns about 1,850 kg/h, so this is about 5 % |
| Best model for EGT | 18.9 °C (LSTM) | |
| Range built for 90 % | about 87 % on average with the simple method | But much lower on one flight. The range is not equally good everywhere |

The differences between the best models were **not** significant. So do not say "LSTM is the best".

## Deeper: how it works technically

- **Leave-one-flight-out (LOFO)** is grouped cross-validation where the group is the flight. In scikit-learn: `GroupKFold` instead of `KFold`.
- **LSTM input:** a window of 30 seconds. All other models see single seconds.
- **Phase-aware models:** one model per flight phase made the neural networks 21 to 60 % **worse**, because each model gets less data. Giving the phase as an input feature changed almost nothing (up to 4 %).
- **Conformal range:** residuals from the other training flights give the width. With a constant per flight, the 90 % range held 92.5 % on average, with one pooled constant 87.2 %.
- **SHAP:** for the exhaust temperature, the shaft speeds N1 and N2 carry most of the prediction (N2 alone 60 to 71 %).

## Weak points

- Only four flights, each from another aircraft. So nobody can say if a difference comes from the flight or from the aircraft.
- All engines were healthy. The paper does not detect a fault.
- The factor 2 for the temperatures is inferred, not confirmed.

## Our slide, part by part

- **Drawing:** real flights → model learns normal → expected value for this moment → difference (measured minus expected). Say it with your finger from left to right.
- **Chart, two bars:** it is **the same model** (LightGBM). 48 is the easy test, 115 the honest test. Unit: kilograms of fuel per hour. Lower is better.
- **"Data leakage"** is the key word. Explain it with the exam: if you have seen the questions before, your mark says nothing.

**You can say:** "To notice a fever, you must know the normal temperature. This paper predicts the normal fuel flow and exhaust temperature of a Boeing 747. Look at the two bars. It is the same model. If it has already seen some seconds of the flight, the error is 48. On a flight it has never seen, the error is 115. So always ask: was the test really new?"

## What it has to do with ANUMAAN

- **Same idea:** first the expected value, then the difference. Our expected value comes mainly from physics (the digital twin) and not only from learned data.
- **What we took:** we test only on engines the system has never seen. In our code the test engines have other numbers (*seeds*) than the training engines.

## Questions that may come

1. **Why not just use the training error?** Because a model can learn data by heart. Only new data shows if it understood.
2. **Why is a random split wrong here?** Neighbouring seconds are almost equal. A random split puts one into the training and its twin into the test.
3. **Which model won?** MLP for fuel flow and LSTM for EGT, but the differences were not significant with four flights.
4. **Is a jet engine like our piston engine?** No. We take the method, not the model.
5. **Do they detect faults?** No. They say it themselves. It is the step before.

## If you remember only one sentence

A model that has already seen a part of the test flight looks more than twice as good as it really is.
