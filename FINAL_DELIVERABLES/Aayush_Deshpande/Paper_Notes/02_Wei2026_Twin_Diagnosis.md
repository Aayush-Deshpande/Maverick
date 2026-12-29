# Paper 2: Comparing with a healthy copy beats a bigger network

**An intelligent fault diagnosis method for general aviation aircraft based on multi-fidelity digital twin** (published title continues: with LLM-driven multi-agent calibration and hybrid-provenance failure-mode knowledge injection). Z. Wei and others (Beihang University), *Chinese Journal of Aeronautics*, 2026. DOI 10.1016/j.cja.2026.104600. Indexed in Scopus. **We read the manuscript version**, so numbers in the final version may differ a little.

## In one minute

This paper is very close to our project: a small aircraft with a piston engine, and no recordings of broken engines. The authors simulate the same flight twice, once with a fault and once healthy. The **difference** of the two flights goes into a small neural network that names the fault. The main result: which input you use matters about five times more than which network you use.

## Terms you need

| Term | Meaning |
|---|---|
| General aviation | Small private and training aircraft. Here a Cessna 172 |
| JSBSim | A free flight simulator for engineers |
| FMEA | Failure mode and effects analysis: a list of everything that can break, why, and what happens then |
| Residual | Measured minus healthy. The most important word for our project |
| Classifier | Model that outputs a probability for each class (softmax), here 19 faults plus healthy |
| 1D-CNN | CNN whose kernels slide along time. Here three blocks with kernel size 7 and 64, 128 and 256 channels |
| GRU | Like an LSTM but with two gates and no separate cell state. Fewer parameters, similar results |
| Surrogate model | A fast learned model that approximates a slow simulation |
| Macro F1 | F1 per class, then the plain average. Rare classes count as much as frequent ones |

## The problem

Nobody has data of broken aircraft engines. And in the raw readings a fault is hard to see, because climb, speed and weather change the readings much more than a small fault does.

## How it works, step by step

1. **Simulated aircraft:** a Cessna 172 flies for 300 seconds. 23 readings, among them engine speed, four head and four exhaust temperatures, oil pressure and oil temperature.
2. **19 faults** are built in: cooling (6 kinds of damaged air guides), oil, air intake, compression and general problems. A fault changes a **cause**, for example the cooling, and the readings follow by physics. That is the same as in our simulator.
3. **Paired mirror:** for every flight they simulate the same flight again without a fault. Same altitude, same speed, same noise. Subtract the two, and only the fault remains.
4. **Fast version for real use:** in reality there is no mirror flight. So a GRU network learns what is normal and predicts it.
5. **Naming the fault:** the difference and the raw readings go into a 1D-CNN. Output: one of 20 classes (19 faults and healthy).
6. **Report:** a language model (DeepSeek) writes a report from the result, the readings and the list of known fault chains.

## The results, and what the numbers mean

| Input to the same network | Macro F1 |
|---|---|
| Difference with the mirror flight | **0.96** |
| Difference with the fast GRU copy | 0.955 |
| Raw readings | 0.91 |
| Difference to the value one moment before | 0.73 |

- **"Five times":** if you change the input, the score moves by 0.246. If you change the network (six types), it moves only by 0.048. 0.246 ÷ 0.048 ≈ 5.
- The fast copy is 4.3 times faster and almost as good.
- Two classes are hard: "healthy" and "needs maintenance", because the signs are very weak. The other 18 are almost perfect.

## Deeper: how it works technically

- **Fault injection in three layers:** fault state (crack length, leak rate) → flight physics → engine physics (cooling efficiency, compression, mixture, friction). No offset is ever added to a sensor directly.
- **Data:** 80 flights per class, 50 Hz, 300 s. 1,120 for training, 480 for the test. Classifier window: 1,500 steps = 30 s.
- **Input:** 46 channels = 23 residuals + 23 raw readings.
- **GRU surrogate:** 2 layers, 256 units, trained to predict several steps ahead. With one step it would only learn to copy the last value.
- **24 combinations:** 4 feature types × 6 classifiers (1D-CNN, LSTM, ResNet, Transformer, SVM, random forest).
- **LLM report:** prompt with the top-k classes, the residual evidence and the matching FMEA chains. That is RAG over a fault knowledge base.

## Weak points

- Everything is simulated, training **and** test. On a real aircraft the score would be lower.
- The mirror flight is ideal: it has even the same noise. That does not exist in reality.
- The faults are strong and appear one at a time.

## Our slide, part by part

- **Drawing:** flight with fault → same flight, healthy → residual (the difference) → 1D-CNN names the fault → LLM writes the report.
- **Chart:** raw data 0.91, residual 0.96. High is good. It looks like a small step, but the mistakes fall from 9 to 4 of 100.
- **Weak point on the slide:** "We read the manuscript version." Say it openly if somebody asks.

**You can say:** "This paper has the same problem as we have: nobody has data of broken engines. So they simulate the same flight twice, once with a fault and once healthy, and subtract. This difference is called the residual. The interesting result is that the right input matters five times more than the choice of the network. That is why our whole system works with the difference to the twin."

## What it has to do with ANUMAAN

| In the paper | In our system |
|---|---|
| Mirror flight | The physics twin runs next to the engine |
| Residual | The same. All steps after the twin use only this |
| 19 faults | 37 engine faults and 7 sensor faults |
| 1D-CNN names the fault | Bayesian ranking with fault patterns |
| LLM writes the report | LLM explains, but fixed rules decide |

## Questions that may come

1. **Why no neural network for the diagnosis?** Our ranking also gives the reasons and a probability, and it always considers a wrong sensor. And it needs no thousands of examples.
2. **Is your twin the same as their mirror?** Better for real use: ours needs only the measured situation and not a second flight with the same noise.
3. **What is the difference between a residual and an error?** The error is a mistake of the model. The residual is what remains when the healthy part is taken away. In a healthy engine it is almost zero.
4. **Did they use LLM agents?** The published title mentions them for the calibration. In the manuscript we read, the LLM writes the report.
5. **Is 0.96 good?** Yes, but only in simulation.

## If you remember only one sentence

A good healthy reference helps more than a more complicated network.
