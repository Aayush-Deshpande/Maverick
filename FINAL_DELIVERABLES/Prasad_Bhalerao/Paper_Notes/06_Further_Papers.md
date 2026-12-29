# Three more papers we used

These are on the slide **We Also Used**. One or two sentences each are enough in the talk.

## 6. Nogueira et al. 2026: how long should an alarm wait?

**Anomaly Detection in Wind Turbines: Persistence-Based Alarm Confirmation for False-Alarm Mitigation and Detection-Latency Trade-Offs.** *Sensors*, vol. 26, 2026.

**What it is.** They train four detectors only on healthy data of wind turbines: isolation forest, one-class SVM, moving-window PCA and an autoencoder. Then they do not compare the detectors but the **alarm rule**: how many unusual results in a row (n) are needed? Tested in simulation and on a real turbine with a documented bearing fault.

- n = 1: early detection but many false alarms from single peaks.
- medium n: far fewer false alarms, faults are still found.
- very large n: weak faults are lost.

**What we took.** The alarm rule is a design decision of its own. Our rule: one check per second, main alarm if 3 of the last 5 checks are unusual.

**Difference:** they need n results **in a row**. We allow normal checks in between (3 **of** 5), because a noisy fault can look normal for a moment.

**Say it:** "They tested how many unusual results should count as an alarm. Too few gives false alarms, too many hides weak faults. We check every second and take 3 of the last 5."

## 7. Mudasir et al. 2026: an alarm limit with a promise

**RBC-AD: conformal anomaly detection with explicit false-alarm control for the Tennessee Eastman Process.** *Connection Science*, vol. 38, 2026. The Tennessee Eastman Process is a famous simulated chemical plant for testing fault detection.

**What it is.** A temporal convolutional network predicts the next values. The score combines the prediction error with a frequency part. The limits come from **conformal prediction**: take held-out healthy data and use its quantile, so the false alarm rate is controlled. There are three states: normal, uncertain and anomaly.

**The important warning:** the promise holds only for similar conditions. When the plant ran in a way that was not in the calibration data, false alarms rose from 3.6 % to 34.3 % of the healthy windows.

**What we took.** The same way to set the limits. And because of the warning we calibrate over cold and hot, low and high conditions. Before we did this, a healthy diesel in our simulator raised false alarms on cold days.

**Say it:** "Conformal prediction gives an alarm limit with a controlled false alarm rate, but only under conditions it knows. We use the same method and calibrate on cold, hot, low and high flights."

## 8. Hundman et al. 2018: NASA watches its spacecraft

**Detecting Spacecraft Anomalies Using LSTMs and Nonparametric Dynamic Thresholding.** ACM KDD 2018. NASA Jet Propulsion Laboratory.

**What it is.** One LSTM per telemetry channel predicts the next value of the SMAP satellite and the Curiosity rover. The limit is **dynamic**: it is calculated again and again from the recent errors, without assuming a normal distribution. Then comes **pruning**: small error peaks that are not clearly higher than the others are removed. With pruning the precision rose from 49 to 88 %.

**What we took.** A short or small peak is not a fault. We reach the same effect with the 3 of 5 rule.

**Say it:** "NASA watches its spacecraft with LSTMs. After they ignored small error peaks, 88 of 100 alarms were right instead of 49. Our detector also ignores short peaks."
