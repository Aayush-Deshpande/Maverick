# Paper 2: A range that is honest for every engine

**Multi-Sensor Ensembles With Uncertainty-Adaptive Conformal Calibration for Aero-Engine Remaining Useful Life Prediction.** L. Lang and others, *IEEE Access*, vol. 14, 2026. DOI 10.1109/ACCESS.2026.3751338. Indexed in Scopus.

## In one minute

"50 flights left" sounds exact, but nobody knows how sure it is. The authors predict a **range**. Several networks (Mamba) give their opinion. If they disagree, the range gets wider. A calibration step makes the range honest. The surprise: a standard method that promised 80 % was right on average, but for one engine only 35 % of the values were inside. That is no help for the one engine you fly.

## Terms you need

| Term | Meaning |
|---|---|
| Prediction interval | A range: "between 40 and 70 flights" |
| Coverage | How often the true value is inside the range |
| 80 % interval | A range that should contain the true value in 80 of 100 cases |
| Mamba | State space model (SSM) with input-dependent parameters. It keeps a hidden state like an RNN but trains in parallel. The cost grows linearly with the length, for a Transformer quadratically |
| Transformer | Self-attention over the whole sequence: every time step compares itself with every other one. Parallel and good for long dependencies, but the cost grows with the square of the length |
| Ensemble | Several models are combined, by averaging or by a small model on top (stacking). That reduces the variance |
| Uncertainty from the data | Noise that nobody can remove (*aleatoric*) |
| Uncertainty of the model | The model has seen too little (*epistemic*). Then the networks disagree |
| Conformal prediction | Compute the errors on held-out calibration data and take their (1 − α) quantile as the width of the range. Works with any model, assumes only that new data is exchangeable with the calibration data |
| CQR | A standard conformal method. It adds the same amount above and below |
| Marginal / conditional | Right on average over all engines / right for each single one |

## The problem

A neural network does not know when it is wrong. And even a good method usually promises only the **average** over all engines.

## How it works, step by step

1. **Smooth the signals** in several strengths. A strongly smoothed signal shows slow wear, a lightly smoothed one shows quick changes.
2. **Train several Mamba networks**, for different smoothings and different random starts.
3. **Each gives three numbers:** low, middle, high.
4. **Average them.** How much they disagree shows the uncertainty.
5. **Calibrate:** on engines kept aside, stretch or shrink the range. **Upper and lower end separately**, and more where the networks disagree.

## The results, and what the numbers mean

- They tested 24 cases (four data sets, three promised levels, two kinds of network). In **22 of 24** the range kept its promise.
- The ranges were up to 43 % narrower than the standard ones. Narrow and honest at the same time is the goal.
- **The important table, one single engine (unit 11), promised 80 %:**

| Method | Really inside |
|---|---|
| Promised | 80 % |
| Standard method (CQR) | **35 %** |

Why? For this engine the true values were always **below** the range. The standard method treats both ends in the same way and cannot correct only the lower end. Their method calibrates each end separately and repairs this.

## Deeper: how it works technically

- **Quantile head:** trained with the pinball loss, L = max(τ(y − q), (τ − 1)(y − q)). For τ = 0.1 the network learns a value that is exceeded in 90 % of the cases.
- **Gaussian head:** predicts μ and σ with the negative log-likelihood.
- **Ensemble disagreement** = standard deviation of the medians. It is the signal for how much to stretch.
- **CQR score:** E = max(low − y, y − high). The (1 − α) quantile of E is added at **both** ends. That is why it fails when all errors are at one end.
- **Their fix:** separate factors for the lower and the upper end, each a linear function of the disagreement, fitted with the Winkler score (width plus penalty for misses).
- **Ours:** score s = |y − ŷ| / ŷ-scale per sample, weighted so that every engine has the same total weight 1/(K+1) (hierarchical conformal prediction, Lee, Barber and Willett 2023). With α = 5 % you need at least 19 calibration engines.

## Weak points

- Simulated engines (NASA C-MAPSS and N-CMAPSS).
- The authors say it themselves: their method gives no guarantee for a single engine either.
- For the second data set only two engines were left for the calibration.

## Our slide, part by part

- **Drawing:** sensor history → several Mamba models → do they agree? if not, wider range → calibration, each end separately → life as a range.
- **Chart:** promised 80 %, standard method 35 %, for **one** engine. Say "one engine" clearly, on average it was fine.
- **Everyday example:** a weather app that says 80 % rain should be right on 8 of 10 such days.

**You can say:** "A weather app does not say it will rain. It says 80 percent. Remaining life should work like that too. This paper gives a range instead of one number. Now the interesting part. A standard method promised 80 percent, and on average that was fine. But for one engine only 35 percent of the values were inside. If that is the engine in your UAV, the average does not help you."

## What it has to do with ANUMAAN

- **What we took:** never one number, always a range. And look at each engine and not only at the average.
- **How we do it:**
  - point value from boosted trees,
  - range from conformal prediction,
  - **every engine counts once**, no matter how long it lived. 15 checks of one engine are not 15 engines.
- **Our result (simulated):** 100 new engines. The true life was inside the range in 94 to 97 of 100 checks. Target 95.
- **Our weak point:** the ranges are wide. For a healthy Rotax 912 the app said 786 hours, range 181 to 1,391.

## Questions that may come

1. **Why are your ranges so wide?** A healthy engine gives few hints about when it will wear out. A narrow range would be a lie.
2. **What does 95 % mean in your system?** You look at a new engine once: in 95 of 100 such looks the true life should be inside. Not: it is right at every moment of its life.
3. **Do you use Mamba?** No. Boosted trees.
4. **What is conformal prediction in one sentence?** Measure your mistakes on data you have not learned from, and make the range that wide.
5. **When does it fail?** When the new engine is very different from the ones used for the calibration.

## If you remember only one sentence

A range that is right on average can still be badly wrong for the one engine you fly.
