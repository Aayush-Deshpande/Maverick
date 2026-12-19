# Deep dive: residual detection and Bayesian fault isolation

The core of ANUMAAN is the path from a sensor frame to "something is wrong" (detection, M2) and then to "it is probably this part" (isolation, M3). This document explains that path step by step, with the file for each step and the setting it uses. Numbers marked ASSUMED are design constants in the configs, not measured values.

## 1. Why residuals, not raw readings

A cylinder head at 130 °C can be normal on a hot day at full power and alarming on a cold day at cruise. A fixed red line cannot tell the two apart. So ANUMAAN first asks a model what this engine *should* read right now, and looks only at the difference:

```
residual = measured value - value the nominal engine model expects at this operating point
```

Altitude, throttle, outside air temperature and thermal lag are explained by the model, so what remains is the part nothing normal explains.

## 2. Step by step

| Step | What happens | File | Key setting |
|---|---|---|---|
| 1. Sensor validation | Each channel is checked on its own: out of range, too fast a change, frozen (no variation for 10 frames), too noisy, two ECU lanes disagreeing. A bad channel is quarantined and replaced by the observer's estimate, so a broken sender is not read as a broken engine | backend/detect/sensor_fdi.py | configs/detect.json `fdi` |
| 2. Nominal model | Predicts every channel from the measured inputs (air path, fuel, ECU schedules, thermal network, oil pump, propeller) | backend/detect/reference.py | engine config |
| 3. Per-engine calibration | On healthy frames of this one engine ("tail"), a ridge regression learns the small offset between measured and predicted. Every channel then becomes a z-score: how many typical deviations away from normal it is. Different engines and conditions end up on the same scale, so one detector serves all five | backend/detect/calibration.py | healthy frames only |
| 4. Features | Per-cylinder channels are summarised by mean, max, min and std, so 4- and 6-cylinder engines both give the same 13-feature vector | backend/detect/calibration.py | 13 features |
| 5. Three scorers | FlyHash familiarity (fly-brain expand-and-sparsify memory of healthy patterns), Mahalanobis distance with Ledoit-Wolf shrinkage, and the largest absolute z | backend/detect/scorers.py | FlyHash: 20x expansion, fan-in 6, 5 % active |
| 6. Conformal thresholds | Each scorer's threshold is a quantile of its scores on held-out healthy frames. With target alpha, the false-alarm rate on healthy frames of the same engine and conditions is at most alpha (finite-sample guarantee). It does not hold under a change of conditions the calibration never saw | backend/detect/detector.py | alpha = 0.01 per scorer (engine_runtime.py) |
| 7. Persistence gate | A raw alarm becomes a confirmed alarm only if it fires in 3 of the last 5 frames, which removes one-frame noise at the cost of a few seconds | backend/detect/detector.py | k = 3, n = 5 (ASSUMED) |
| 8. Side channels | Two-sided CUSUM catches slow drifts that never cross a one-frame threshold. An autoencoder (16-unit hidden layer) with an extreme-value (Generalized Pareto) threshold is reported as evidence only, because on a healthy hour it still fires on the diesels | backend/detect/cusum.py, autoencoder.py | CUSUM k = 0.5 sigma (ASSUMED) |
| 9. Evidence | Every alarm lists its top channels by z, so it is explainable without a model | backend/detect/detector.py | |

## 3. Isolation: which fault explains the evidence?

The isolator (backend/diagnose/isolator.py) compares the averaged residual vector (exponential average over 10 frames) with a library of fault signatures.

1. **Signatures are measured, not written by hand.** For every fault in the registry (37 engine faults F01-F37, 7 sensor faults S01-S07), the simulator injects it at severity 1 and records the residual pattern it causes (configs/diagnose/signatures/<engine>.json). Cylinder faults are measured at one cylinder and permuted for the others.
2. **Hypotheses.** No fault; each process fault at each location; a single-channel sensor offset on each channel.
3. **Likelihood.** For a process fault the residual should look like severity x signature plus noise. Severity is unknown, uniform between 0 and 1.5, and integrated out in closed form. This also penalises hypotheses that could explain anything (an Occam penalty).
4. **Sensor or engine?** A real engine fault moves several physically linked channels together; a sensor fault moves only its own channel. They are told apart by the other channels, not by the size of the offset. A sensor offset that keeps growing steadily is reported as drift (S03), one that ramps in and holds as bias (S02).
5. **Priors** come from the FMECA occurrence ratings (docs/reliability/fmeca.json). "No fault" starts with prior log odds 2.0 while an alarm is active, because alarms can be false.
6. **Posterior** over all hypotheses = softmax(log prior + log marginal likelihood). The top 5 are published with supporting and contradicting channels.
7. **Ambiguity.** Signatures with cosine similarity above 0.95 cannot be told apart by the sensors available, so they are reported as one ambiguity group instead of a guess.
8. **Directive.** The winning hypothesis looks up its root cause, mitigation and maintenance steps (ATA chapter) in the registry (backend/diagnose/directive.py). No text is generated by a language model.

The supporting and contradicting channels are an exact per-channel breakdown of the evidence, which is why the project does not add SHAP: the explanation is already exact and costs nothing at run time.

## 4. Truth-blindness

Detection, isolation, status and 3D highlights read only the Frame and the configs. They never see the injected fault list or the simulator's hidden state. `tests/test_no_truth_leak.py` scans these packages and fails if any of them reaches the truth.

## 5. What it achieves (SIMULATION)

Inject-anywhere acceptance, 18 Dec 2026 (docs/verification/inject_anywhere_2026-12-18.csv): 142 fault injections over 5 engines; true fault in the top 3 hypotheses 131/142 (92.3 %), top 1 102/142 (71.8 %); median detection time per engine 13-21 simulated seconds. All of this is simulation; no real faulty-engine data exists for these engines.

## 6. Known limits

- Conformal guarantees cover healthy frames like the calibration set, not new conditions.
- Signatures come from the same simulator family that generates the test faults; real faults may look different (sim-to-real gap).
- No baseline detector or classifier has been run on the same set yet (gaps G1, G2 in [01](01_Paper_Enhancement_Strategy.md)).
- The per-tail calibration acceptance criterion fails narrowly (19.6 % vs 20 %) and is left failing on purpose (D60).
