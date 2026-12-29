# Paper 3: Predicting an overheating piston engine two minutes ahead

**Multi-modal LSTM network for anomaly prediction in piston engine aircraft.** W. R. Khattak and others (NUST, Pakistan), *Heliyon* (Elsevier), vol. 10, 2024. DOI 10.1016/j.heliyon.2024.e25120. Indexed in Scopus.

## In one minute

Most papers study jet engines. This one studies a **piston engine** in a small aircraft, like ours. If it gets too hot, it can stop in the air. The authors give a neural network with memory (LSTM) the last two minutes of 15 readings. It predicts the next two minutes of the head and oil temperature. So the pilot gets a warning before the limit is reached.

## Terms you need

| Term | Meaning |
|---|---|
| Piston engine | An engine with cylinders, like in a car |
| CHT | Cylinder head temperature |
| EOT | Engine oil temperature |
| Flameout | The engine stops burning. In this paper it is counted when a temperature crosses its limit: 450 °F (232 °C) for the head, 210 °F (99 °C) for the oil |
| Time series | Values in time order, one per second |
| LSTM | Recurrent network with a cell state. Three gates (forget, input, output), each a small sigmoid layer, control what is deleted, written and passed on. That avoids the vanishing gradient of a plain RNN |
| Multi-modal | Here: two kinds of input, the raw signal and a smoothed signal |
| SSA | Singular spectrum analysis. A method that takes the noise out of a signal and keeps the main trend |
| Overfitting | Low training error, high error on new data. Typical with many parameters and little data |
| RMSE, MAE | Two ways to give the typical size of the mistake |
| r² | 1 means the prediction follows reality perfectly, 0 means it is no better than the average |

## The problem

Pilots of small aircraft have no ejection seat. A warning only when the limit is already crossed is late. Simple models look at one moment and do not see where the temperature is going. And there is little data, so big networks overfit.

## How it works, step by step

1. **Data:** flight recorder of an aircraft with a Lycoming IO-540 (six cylinders). 11 flights of 30 to 65 minutes: 5 for training (healthy), 5 for the test (with crossed limits), 1 to choose the settings.
2. **15 inputs:** six head temperatures, oil temperature, three speeds, engine speed, fuel flow, three altitudes.
3. **Two branches:** one LSTM branch reads the raw signals, the other one the smoothed signals. The smooth version stops the network from chasing noise.
4. **Together:** both results are combined and give two outputs: CHT of cylinder 6 and oil temperature.
5. **Two minutes ahead:** the network predicts the next second, adds this prediction to its input, predicts the next one, and so on, 120 times.

## The results, and what the numbers mean

Average over the five test flights, for the head temperature of cylinder 6, complete flights:

| Model | RMSE | Meaning |
|---|---|---|
| Decision tree | 22.0 | Often far away |
| Random forest | 20.7 | |
| Simple neural network | 15.9 | |
| Normal LSTM | 4.1 | Memory helps a lot |
| **Their LSTM with two branches** | **0.5** | Very close to the real curve |

The paper does not write the unit in the table. The limits are given in °F, so probably °F.

- **Speed:** 0.6 seconds on a small aircraft-type computer (Jetson). Fast enough.
- **Limit of the method:** after two minutes it gets worse, and at five minutes it is not usable. Small mistakes add up, because the network uses its own predictions as input.

## Deeper: how it works technically

- **Shapes:** input 120 time steps × 15 features. 13,657 training windows in the main test. Output: 2 values.
- **Each branch:** three LSTM layers, the first two with a skip connection. Both branches are concatenated and go into dense layers.
- **SSA:** builds a matrix from shifted copies of the signal, does an SVD and keeps only the first component.
- **Autoregressive prediction:** the output of second t+1 becomes the input for t+2. After 120 steps the errors have accumulated. That explains why five minutes do not work.
- **Training:** 50 epochs, batch size 32, learning rate 0.001.
- **Features** were chosen by correlation: 15 of 31.

## Weak points

- Only 11 flights of one engine type.
- "Flameout" means here: limit crossed. The paper does not describe a real engine stop.
- r² of 0.99 is very good for so little data. We cannot check it, because the data is only given on request.

## Our slide, part by part

- **Drawing:** last 2 minutes → raw and smoothed → two LSTM branches → next 2 minutes → early warning.
- **Chart:** 22.0 (decision tree) against 0.5 (this LSTM). It is an error, so **small is good**.
- **Why is the tree so bad?** It looks at one moment. It does not see if the temperature is rising or falling.

**You can say:** "This paper is close to our project, because it is about a piston engine and not a jet engine. The network looks at the last two minutes and predicts the next two. It has memory, so it sees where the temperature is going. A simple decision tree has an error of 22, this network 0.5. The weak point is the data: only eleven flights."

## What it has to do with ANUMAAN

- **Same goal:** see the limit coming.
- **Different method:** we do not use an LSTM here. We calculate a trend of the difference to the twin and look when it meets the limit (`trends.py`). That needs no training data, works for every engine and can look further ahead.
- **What we took:** the development over time matters. CUSUM finds slow drift, and the trend gives the time to the limit.

## Questions that may come

1. **Why didn't you use an LSTM?** It needs many recorded failures. We have none of our engines. Our trend method needs only the physics twin.
2. **What are the gates in an LSTM?** Forget, input and output gate: what to delete, what to store, what to pass on.
3. **Why two branches?** The smooth one gives the trend, the raw one the details. Together they overfit less.
4. **Is two minutes enough?** Enough to reduce power or change the mixture, not enough to reach an airport.
5. **What is the difference between CHT and EGT?** CHT is the metal around the cylinder, EGT is the gas that leaves it.

## If you remember only one sentence

The last two minutes of a temperature tell you a lot about the next two.
