# Paper 4: A neural network that knows engine physics

**A Physics-Guided Spatio-Temporal Attention Graph Network for Unsupervised Aircraft Engine Anomaly Detection.** S. Yan, Y. Zhang and X. Gong, *Mathematics* (MDPI), vol. 14, 2026. DOI 10.3390/math14183413. Indexed in Scopus.

## In one minute

In an engine, everything is connected. More fuel means more heat and more speed. This network draws the sensors as a **graph**: points and lines. A line exists only where physics says that two sensors belong together. It learns only healthy data and rebuilds it. If it cannot rebuild a new piece of data, something is wrong. It was the best of nine models. But on real airline flights every model got worse.

## Terms you need

| Term | Meaning |
|---|---|
| Graph | Points (*nodes*) connected by lines (*edges*). Like a map of friends |
| Graph neural network (GNN) | Message passing: each node updates its feature vector from its own features and a weighted sum over its neighbours in the adjacency matrix |
| Attention | Weights from a softmax over similarity scores. The output is a weighted sum, so the model decides per sample what matters |
| Spatial / temporal | Between sensors / over time |
| Spurious correlation | Two things move together by chance, without a real reason |
| Unsupervised | No fault labels in the training. Only healthy data is used, and anything far from it counts as an anomaly |
| Reconstruction error | Mean squared difference between the input and the output of an autoencoder-like network |
| Transformer | Self-attention over the whole sequence: every time step compares itself with every other one. Parallel and good for long dependencies, but the cost grows with the square of the length |
| Precision | Of all alarms, how many were right |
| Recall | Of all faults, how many were found |
| F1 score | One number that combines both. 1 is perfect |
| N-CMAPSS | NASA data of simulated jet engines |
| QAR | Quick access recorder: real airline flight data |

**F1 with an example:** 10 real faults. The system raises 12 alarms, and 9 are right. Precision = 9/12 = 0.75. Recall = 9/10 = 0.9. F1 = 0.82.

## The problem

Normal networks learn connections only from data. They may connect two sensors that only move together by chance. In another situation the connection is gone and the network makes mistakes.

## How it works, step by step

1. **Physics map:** 14 sensors. Two get a line if a physical law connects them, for example compression (pressure and temperature), burning (fuel and heat) or a shaft (turbine and compressor).
2. **Data weights:** how strongly do these two sensors move together in healthy data? That gives the thickness of the line.
3. **Combine:** no line in physics means no line at all, even if the data shows a correlation.
4. **Spatial attention:** at every moment, the network decides which neighbours matter most.
5. **Time attention:** a short one for quick changes and a long one (a small Transformer) for slow wear.
6. **Squeeze and rebuild:** like an autoencoder. The rebuilding error is the anomaly score.
7. **Limit:** chosen on separate data, then fixed.

## The results, and what the numbers mean

| Test | F1 of this network | Best of the other eight (TranAD) |
|---|---|---|
| Simulated NASA engines | **0.994** | 0.971 |
| Real airline flights | **0.855** | 0.816 |

- 0.994 to 0.855 sounds small, but think of the errors: 1 minus F1 goes from 0.006 to 0.145, more than 20 times as much.
- **What does each part bring?** Without the graph the F1 falls from 0.994 to 0.972. Without the physics map (all sensors connected) to 0.986. So physics helps, but the biggest part comes from the graph itself.
- **Speed:** 0.32 milliseconds per sample.

## Deeper: how it works technically

- **Graph:** A_mask = M_physics ⊙ |Pearson correlation|. M_physics is 0 or 1. The product is 0 wherever physics allows no connection.
- **Attention with a physics prior:** score e_ij + γ·A_mask,ij, and −∞ where A_mask is 0. After the softmax these neighbours have weight 0. γ is learned.
- **Short-term part:** 1D-CNN attention over time. **Long-term part:** Transformer with 2 layers and 4 heads. Bottleneck: 32 dimensions.
- **Loss:** Huber loss, which is quadratic for small and linear for large errors, so single outliers do not dominate.
- **Data split** by engine, five random seeds, 1.88 million training windows.
- **Threshold:** maximizes F1 on the validation set. That needs labelled anomalies, so the *decision* is not fully unsupervised.

## Weak points

- The real data had only 10 abnormal flights, 5 to choose the limit and 5 for the test. All had the same problem: vibration of one shaft.
- In the simulated data the last 20 % of an engine's life is simply called abnormal. That is a decision of the authors.
- The limit was chosen with abnormal examples. In real life you often have none.

## Our slide, part by part

- **Drawing:** sensors (nodes) → links (physics and data) → attention → rebuild the data → large error means anomaly.
- **Chart:** 0.99 in simulation, 0.86 on real flights. It is a score, so **high is good**, 1.0 is perfect.
- The message is the **gap** between the two bars.

**You can say:** "In an engine everything is connected. This network knows that. Every sensor is a point in a graph, and a line exists only where physics allows it. It rebuilds healthy data, and if the copy is bad, something is wrong. It was the best of nine models. But look at the bars: 0.99 in simulation and 0.86 on real flights. That is why we always say where a result was tested."

## What it has to do with ANUMAAN

- **Same thought:** combine physics and AI.
- **Different way:** they put the physics **into** the network. We put it **before** the AI: the twin calculates what physics explains, and the AI sees only the rest. That is simpler, needs less data and is easier to explain.
- **Also similar:** our autoencoder uses the reconstruction error in the same way, only much smaller (13 numbers through 4).

## Questions that may come

1. **Do you use a graph network?** No. We have a physics twin plus small detectors.
2. **What does unsupervised mean?** It never sees a fault during learning. It learns only what healthy looks like.
3. **Why do models get worse on real data?** Real sensors are noisy, some are missing, engines are repaired, and flights differ.
4. **What is attention?** A weight that the network calculates for each neighbour at each moment.
5. **Difference to an autoencoder?** It is one, but with a graph and attention inside.

## If you remember only one sentence

Physics helps the network to look at the right connections, but every model gets worse on real flights.
