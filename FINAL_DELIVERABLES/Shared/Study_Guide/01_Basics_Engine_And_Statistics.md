# The basics: engine, flight and statistics

You know Python, machine learning and GenAI. What is missing for this project is the engine, the aircraft and some statistics. This file gives you exactly that. Read it once before the architecture guide.

## 1. The aircraft

- **UAV:** an aircraft without a pilot on board. Somebody controls it from a ground control station.
- **MALE:** Medium Altitude, Long Endurance. It flies for many hours, mostly for surveillance. Endurance is why many of them have a piston engine: it needs little fuel.
- **ISR:** intelligence, surveillance and reconnaissance. Our standard mission is an ISR flight of 18 hours at 28,000 feet.
- **Phases of a flight:** climb (high power), cruise or loiter (constant), descent (low power).
- **Glide ratio:** 13.5 means 13.5 km forward for 1 km down with a stopped engine.
- **Units:** 1 foot = 0.305 m. 9,000 ft ≈ 2.7 km. 1 knot = 1.85 km/h.

## 2. The four-stroke engine

One cylinder does this again and again. Four strokes are two turns of the shaft:

| Stroke | What happens |
|---|---|
| 1. Intake | The piston goes down, air (and fuel) comes in |
| 2. Compression | The piston goes up and squeezes the mixture |
| 3. Power | The spark lights it, the hot gas pushes the piston down. Only this stroke gives power |
| 4. Exhaust | The piston goes up and pushes the burnt gas out |

- **Compression ratio** 10.5 (Rotax 912): the mixture is squeezed to 1/10.5 of its volume.
- **Petrol engines** use a spark. **Diesel engines** squeeze only air. It gets so hot that the injected fuel burns by itself.
- **Turbocharger:** the exhaust gas drives a small turbine, and this presses more air into the engine. Important at altitude, where the air is thin.
- **Propeller governor:** changes the angle of the blades so that the speed stays constant.
- **ECU / FADEC:** the computer that controls fuel and ignition. Many aircraft engines have two independent *lanes*, in case one fails.

### Where does the energy go?

Very roughly, a third of the fuel energy becomes power, the rest is heat in the exhaust, coolant and oil. **That is why temperatures tell so much about an engine.**

### The readings and what they mean together

| If you see ... | it can mean ... |
|---|---|
| One cylinder has a much lower exhaust temperature | this cylinder does not burn (misfire) |
| All cylinder heads get hotter, coolant too | cooling problem: coolant loss, blocked radiator, weak pump |
| Oil hotter **and** oil pressure lower | hot oil is thin, so this fits together. Real oil problem |
| Only the oil pressure falls, everything else is normal | maybe only the pressure sensor |
| Fuel flow up, power the same | the engine got less efficient, or fuel is lost |
| Strong vibration at a fixed multiple of the engine speed | unbalanced propeller, gear or bearing |

This table is our whole diagnosis in small: a fault is a **pattern over several readings**.

### Words for faults

| Word | Meaning |
|---|---|
| Misfire | the mixture in a cylinder does not burn |
| Knocking (detonation) | it explodes at the wrong moment. Can destroy the piston |
| Injector clogged / stuck open | too little / too much fuel |
| Boost leak | the turbo's air escapes |
| Coolant loss | the cooling liquid is missing. The heads overheat within minutes |
| Oil pressure loss | the most dangerous one: metal rubs on metal, the engine can seize |
| Bearing wear | the shaft gets too much play |

## 3. The statistics you need

### Normal distribution, σ and z

Many small random errors together give a bell curve. **σ** is its width. 68 % of all values lie within ±1σ, 95 % within ±2σ, 99.7 % within ±3σ.

> z = (measured − expected) / σ

z = 3 happens by chance in about 3 of 1,000 cases. Example: head temperature 2.5 °C too high with σ = 0.8 °C → z = 3.1.

### Residual

Measured minus expected. In a healthy engine it is small and random. **Do not confuse it** with the residual connection of a ResNet.

### Correlation and covariance

- Correlation: do two values move together? From −1 to +1.
- The **covariance matrix Σ** contains this for all pairs. Mahalanobis uses its inverse.
- With little data the inverse of Σ is unstable. **Shrinkage** (Ledoit-Wolf) mixes Σ with a simple diagonal matrix and makes it stable.

### Bayes

> P(fault | data) = P(data | fault) · P(fault) / P(data)

| Part | Name | In our system |
|---|---|---|
| P(fault) | prior | how common is this fault? |
| P(data \| fault) | likelihood | how well does its pattern explain the differences? |
| P(fault \| data) | posterior | the percentage on the screen |

**Small example.** Two faults. A is common (prior 0.8), B is rare (0.2). The data fits A with 0.1 and B with 0.6. A: 0.8 · 0.1 = 0.08. B: 0.2 · 0.6 = 0.12. Divide by the sum 0.20: A 40 %, B 60 %. The evidence has beaten the prior.

### Precision, recall, F1, false alarms

- Precision: how many alarms were right. Recall: how many faults were found.
- **Why accuracy is useless here:** if 99 % of the time is healthy, "always healthy" has 99 % accuracy.
- For an operator only one number counts: **false alarms per hour**.

### Quantile and conformal prediction

The 99 % quantile of the healthy scores is the value that 99 % of them stay below. Take it as the alarm limit, and about 1 % of the healthy seconds will be above it. That is the whole idea of conformal limits.

For a range it is the same: measure how wrong the model was on engines it had not seen, take the 95 % quantile, and make the range that wide.

**Condition (exchangeability):** the new data must be like the calibration data. In other weather or on another engine the promise breaks.

### Theil-Sen slope

Take all pairs of points, calculate the slope of each, use the median. A single wild value cannot move it. Normal linear regression would follow the wild value.

### Monte Carlo

Try it many times with random numbers and count. With n = 4,000 the error of a probability is at most about ±1.6 percentage points (1.96 · √(0.25 / 4000)).

## 4. Five AI topics as they appear in our project

| Topic | Short |
|---|---|
| **Kalman filter** | predict with a model, correct with the measurement, weighted by the uncertainty of both. *Extended* linearizes the model, *unscented* sends a few chosen points through it |
| **Autoencoder** | learns to copy healthy data through a bottleneck. A bad copy means unknown |
| **Gradient boosting** | trees that correct each other. Strong on tables with little data |
| **Domain shift, sim-to-real** | the model learned in one world and is used in another one |
| **RAG and function calling** | the LLM gets retrieved text and live data in the prompt, and can call functions of our server |

## 5. Test yourself

1. The engine is hot in a climb. Why is that not enough for an alarm?
2. σ = 0.8 °C and the reading is 4 °C too high. What is z?
3. Why is the oil pressure lower when the oil is hot?
4. Why is the accuracy a bad number for fault detection?
5. What does "95 % range" mean, and what does it not mean?

**Answers:** 1. A healthy engine gets hot in a climb too. Compare with the twin. 2. z = 5. 3. Hot oil is thinner. 4. Healthy seconds are the great majority. 5. In 95 of 100 looks at new engines the true value is inside. It does not mean that it is right at every moment of one engine's life.
