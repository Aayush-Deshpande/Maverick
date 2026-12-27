# Fault Diagnosis and Isolation

Detection says *something is wrong*. Isolation says *what, where, how badly, and how sure we are*. ANUMAAN isolates faults with a Bayesian comparison of every candidate explanation against the physics-informed residual (see [Residual Analysis](08-residual-analysis.md)). It then turns the leading explanation into a directive taken word for word from the fault registry.

---

## 1. Candidate explanations

For one engine, the isolator compares:

| Hypothesis | What it predicts in the residual vector $\bar z$ |
|---|---|
| **Nominal** | Nothing: $\bar z \sim \mathcal N(0, vI)$ |
| **Engine fault** $f$ at location $\ell$ (each applicable registry fault F01–F37; each cylinder for cylinder faults) | Its signature scaled by an unknown severity: $\bar z \sim \mathcal N(s\,m_{f,\ell}, vI)$, $s \sim \mathcal U[0, S]$ |
| **Sensor offset** on channel $c$ (bias or slow drift, S02/S03) | Only that sender moves: $\bar z \sim \mathcal N(b\,e_c, vI)$, $b \sim \mathcal U[-B, B]$ |

$\bar z$ is an exponential average of the per-frame residual over about ten frames.

**Signatures** $m_{f,\ell}$ are measured, not written by hand. For each engine and fault, two training tails are calibrated and the fault is injected at half and at full strength. The residual is recorded until the engine fails or settles. A cylinder fault is measured on one cylinder; for the others the cylinder channels are swapped. The signatures are stored as CALIBRATED configuration (`configs/diagnose/signatures/`).

**One fault has several faces.** Lost oil pressure first shows as low pressure, then as hot oil, then as a slowing engine. Each clearly different pattern, in direction or in size, is stored as a *phase* of the same fault. The phases share one prior, and their probabilities are added, so a fault does not gain by having many faces.

**A stopped engine is not diagnosed.** Its readings describe a stopped engine, not the fault. The last diagnosis made while it ran stays on the screen.

**Sensor offsets on model inputs.** Engine speed and oil temperature are also *inputs* of the nominal model. A biased oil-temperature sender therefore shifts the predicted oil pressure too, and that coupled pattern is computed for each frame by finite difference. A genuinely hotter oil does not shift the oil-pressure residual, and this is what separates the two. When one sender offset explains every reading, a fault that is known by that one reading alone (a blocked oil cooler) gives way to it.

---

## 2. Posterior

Each hypothesis is scored by its marginal likelihood, with the unknown severity integrated out in closed form:

$$
p(\bar z \mid f,\ell) = \frac{1}{S}\int_0^S \mathcal N(\bar z;\, s\,m, vI)\,ds
= \frac{1}{S}\,\sqrt{\tfrac{2\pi}{a}}\;e^{-\frac12\left(c-\frac{b^2}{a}\right)}\left[\Phi\!\big(\sqrt a(S-\hat s)\big)-\Phi\!\big(-\sqrt a\,\hat s\big)\right]
$$

where $a = \|m\|^2/v$, $b = \bar z\cdot m/v$, $c=\|\bar z\|^2/v$ and $\hat s=b/a$ is the most likely severity. The bracket is the *Occam factor*: a hypothesis that could explain almost anything pays for that flexibility.

$$P(f,\ell \mid \bar z) \propto P(f)\; p(\bar z \mid f,\ell)$$

**Priors** come from the FMECA occurrence rating of the fault's failure mode (MIL-STD-1629A-style table, `docs/reliability/fmeca.json`). Each registry fault is mapped to one of the FMECA modes. While an alarm is active, "nominal" keeps a prior advantage, because alarms can be false and the model must earn its call.

**Ambiguity groups.** Two faults whose signatures point the same way (cosine ≥ 0.95) cannot be told apart by the available channels. They are reported as one group with their individual posteriors instead of a forced pick. Examples are a coolant leak vs a blocked radiator (both raise every head temperature) and an oil-pressure loss vs an oil-pressure sender offset (only one channel moves).

Each published hypothesis carries its posterior, cylinder or channel, estimated severity, ambiguity group, and the channels that **support** it ($z_i m_i > 0$) or **contradict** it (the signature expects a clear move that is absent).

---

## 3. From hypothesis to action

The leading hypothesis is turned into a directive from the fault registry only (no generated text):

- **root cause:** the registry's physics explanation, with the cylinder filled in;
- **in-flight mitigation** and **maintenance action**, each with its source;
- the **ATA chapter**;
- the **status level** the registry assigns at full severity. The status evaluator uses it: an engine fault raises its registry level, while a sensor offset raises ADVISORY, because the engine itself is not implicated;
- **alternatives** in the same ambiguity group or with a comparable posterior.

Each fault also names the parts it loads and why (`configs/reliability.json`). Nothing downstream reads which fault was injected in the simulator.

---

## 4. Results (evidence class: SIMULATION)

Test tails use seeds 1001 and 1002; signature tails use seeds 11 and 12. Faults are injected at a cruise point (70 % lever, 8,000 ft) after the tail has settled. The registry's ramp plus its detection window plus 120 s is then observed.

| Engine | False alarms per flight hour (ours / engine-manual limits only) | Faults detected in the window (ours / limits only) | Median detection time | Median ROC AUC | Isolation top-1 / top-3 |
|---|---|---|---|---|---|
| Austro AE300 | 0.00 / 0.00 | 67 / 10 of 124 | 24 s | 0.98 | 79 % / 87 % |
| Rotax 912 iS | 0.00 / 0.75 | 31 / 9 of 96 | 46 s | 1.00 | 72 % / 82 % |
| Rotax 914 | 0.00 / 0.00 | 58 / 18 of 104 | 22 s | 0.99 | 77 % / 89 % |
| Rotax 915 iS | 0.25 / 0.00 | 72 / 12 of 120 | 29 s | 1.00 | 72 % / 80 % |
| VRDE 2.2 L | 0.00 / 0.00 | 67 / 0 of 124 | 32 s | 0.98 | 78 % / 86 % |

Each engine was tested with all applicable registry faults at severities 0.5 and 1.0 on two test tails.

- **Nominal runs.** Each test tail flew 2 hours of random legs: lever settings 45–95 %, altitudes 1,000–18,000 ft
  and ISA ±15 °C.
- **Noisier sensors.** With 1.5 times the datasheet noise, and calibrated on that, there was no false alarm on any engine.
- **Earlier than the limits-only baseline.** Where we detected a fault, we were earlier than the limits (or they never
  reacted) in almost every case: AE300 67 of 67, VRDE 67 of 67, 915 68 of 72, 914 54 of 58 and 912 29 of 31.
- **The 915 iS.** It is modelled with a constant-speed (governed) propeller, the usual MALE UAV installation. With
  the fixed-pitch installation used before, the engine ran into its ECU rev limiter at high lever settings, and its
  false-alarm rate was 16 per hour. Since December 2026 the Rotax 914 has this propeller too, and on both engines the
  governor holds the engine speed that the manual gives for each power setting: 5,500 rpm continuous, 5,800 rpm for take-off.

Measured 27 December 2026 (`reports/evaluation/summary_2026-12-27.md`).

**While a fault lasts.** 568 faults were held for ten minutes or until the engine failed. Once found, the right name stayed in front 92 % of the time. A wrong name was stated with 70 % confidence or more 5 % of the time. Pairs that look alike in the available readings account for most of it: unstable combustion and an exhaust leak at the same cylinder, or a weak voltage regulator and a wrong voltage sensor.

The full per-fault table (detection time, limits-only detection time, ROC AUC of the detector score against nominal frames, isolation rank) is generated by `python -m backend.evaluation.run_matrix` into `reports/evaluation/`.

**What the numbers mean.** Some registry faults leave no trace in the channels the residual covers today:
- oil quantity (F24) has no sensor;
- vibration-borne faults (propeller imbalance F28, mount F29, gearbox F27) show only in the vibration orders, so an engine without an accelerometer cannot show them;
- an electrical fault with a healthy alternator (F34) is masked on the bus voltage.

The table reports them as missed rather than hiding them.

---

## 5. Second opinion: a fly-inspired memory

A fruit fly recognises a smell by letting a small, sparse set of neurons fire and comparing that set with remembered
smells. ANUMAAN uses the same published circuit on the residuals of an alarm
([Dasgupta, Stevens, Navlakha 2017](https://doi.org/10.1126/science.aam9868)):

- The size of the deviation is divided out, so a mild and a severe case of one fault look alike.
- 2,000 simulated neurons each sample about 10 % of the inputs, and the most active 5 % fire.
- Every fault has its own memory. It starts from recorded simulator alarms and learns one more example each time a
  technician signs off a repair, without retraining and without changing the other memories.

The console then says *agrees with the diagnosis*, *check before acting*, or *not a familiar pattern*. This is advice:
it never changes the status, the alarms or the work orders.

**Measured (SIMULATION, 665 alarms on three simulated tails the memory never saw, five engine types).**

| When the main diagnosis is confident and the memory... | the diagnosis is right |
|---|---|
| agrees | 95 to 98 % |
| differs, or finds nothing familiar | 40 to 81 % |

**What it does not do.** On its own it is not better than the main diagnosis: 108, 89 and 93 correct first guesses out of
142 for strong faults, half-strength faults and another flight condition, against 101, 110 and 97. Simple
nearest-neighbour matching gives a similar agreement signal. It notices about half of the faults it was never taught.

## Related Systems

- [Residual Analysis](08-residual-analysis.md)
- [The AI and ML Architecture](09-ai-ml-architecture.md)
- [Bio-Inspired Sparse Novelty Coding](10-bio-inspired-sparse-novelty-coding.md)
- [Vibration Analysis and Order Tracking](12-vibration-analysis.md)
- [Mission Reliability Enhancement](17-mission-reliability.md)
