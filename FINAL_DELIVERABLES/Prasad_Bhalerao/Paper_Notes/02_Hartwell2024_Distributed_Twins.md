# Paper 2: A small neural network on a real jet engine

**Distributed digital twins for health monitoring: resource constrained aero-engine fleet management.** A. Hartwell and others (University of Sheffield and Rolls-Royce), *The Aeronautical Journal*, vol. 128, 2024. DOI 10.1017/aer.2024.23. Indexed in Scopus.

## In one minute

A jet engine makes much more data than an aircraft can send to the ground. So which seconds are worth sending? The authors put a small neural network **on the engine computer**. It predicts what each sensor should show. If the reading surprises the network, this piece of data is sent. In real data from Rolls-Royce it found a known fault, and similar signs six flights earlier that the existing system had not reported.

## Terms you need

| Term | Meaning |
|---|---|
| Embedded computer | A small, weak computer inside a machine |
| Bandwidth | How much data you can send per second. A satellite link is slow and expensive |
| Digital twin | Here: a neural network that behaves like the healthy engine. One copy on the aircraft, one on the ground |
| CNN | Convolutional network. Small kernels with shared weights slide over the input, so few parameters are needed. On time series the kernel slides along time (1D-CNN) |
| Mean and standard deviation | The expected value, and how much it normally varies |
| Uncertainty | How unsure the network is about its own prediction |
| Novelty score | How surprising a reading is |
| Precursor | An early sign before the real fault |
| P30, T30, N1, TGT | Pressure and temperature behind the compressor, fan speed, turbine gas temperature |

## The problem

Sending everything is too expensive, so airlines throw most of the data away. Exactly the interesting seconds can get lost. The computer on the engine is weak, so a big AI model does not fit.

## How it works, step by step

1. **Many small models:** each network predicts one signal from a few others, for example the pressure from the speed and the fuel flow.
2. **Two outputs:** the expected value **and** how sure the network is. That is the clever part.
3. **Novelty score** = (measured − expected)² ÷ uncertainty². Divide by the uncertainty, because a mistake of 5 is nothing when the network is unsure, but a lot when it is very sure. (Mathematically this is a simple Mahalanobis distance.)
4. **Two reasons to send data:**
   - high novelty: something may be wrong,
   - high uncertainty: the network has never seen such a situation, for example a new route.
5. **Ranking:** the most interesting pieces go into a small memory and are sent when there is a connection.
6. **Learning loop:** on the ground the twin is trained again with the new data. The better version goes back to the engine.

They trained only with healthy flights: the first 60 of 116.

## The results, and what the numbers mean

| Result | Number | Meaning |
|---|---|---|
| Real data | 116 flights, one reading per second | From Rolls-Royce, one engine of a two-engine aircraft |
| Known fault | flight 113 | The network clearly noticed it |
| Earlier signs | three and six flights before | Same pattern as the fault, only without the first spike. The other engine did not show it. The existing system had not reported it |
| Speed | at most 20 % of a small processor | Four models can check up to 500 readings per second. Needed is one |

They also tested it on simulated NASA engines. The novelty score grew when the engines got worse.

## Deeper: how it works technically

- **Two output heads:** mean μ(x) and log standard deviation ln σ(x). Loss = Gaussian negative log-likelihood: ½·(y − μ)²/σ² + ln σ. So the network learns its own uncertainty.
- **Novelty:** d = (y − μ)² / σ². With independent models this is the squared Mahalanobis distance with a diagonal covariance.
- **Architecture:** a 1D convolution over time per signal (*temporal fold*), a 1×1 squeeze layer as in SqueezeNet, a convolution across signals (*spatial fold*), then dense layers with dropout 0.5 and skip connections.
- **Deployment:** TensorFlow Lite in C++ on a Xilinx Zynq with an ARM processor.
- **Accuracy:** for example 1.75 K average error for the turbine gas temperature.
- They tried lasso, ridge, elastic net and forests first. All were worse and gave no uncertainty.

## Weak points

- One engine and one confirmed fault. That is a case study and not a statistic.
- The early signs are "potential": nobody opened the engine to check.
- It says **that** something is strange, not **what**.
- Flight 111 also looked strange, but nobody knows if it was a fault.

## Our slide, part by part

- **Drawing:** jet engine → small CNN on board → surprised? → send to ground → update the twin. The dashed arrow goes back: the improved twin returns to the engine.
- There is **no chart**, because one number would not explain this paper.
- **"Novelty score":** explain it as surprise. You expect 20 °C outside. 22 °C is no surprise, 45 °C is one.

**You can say:** "This paper comes from Rolls-Royce and the University of Sheffield. A jet engine produces so much data that you cannot send it all. So a small neural network runs on the engine. It predicts every value and also says how sure it is. If the real value surprises it, this data goes to the ground. It worked on a real fault, and similar signs were already there six flights earlier."

## What it has to do with ANUMAAN

- **Same principle:** expected value, difference, divided by what is normal. In our system this is the **z value**: difference ÷ sigma. Our detectors then score all z values together.
- **Difference:** their twin is a neural network, ours is mainly physics. Their network runs on board, ours runs on a server.
- **What we took:** a high score means "far from what the twin expected".

## Questions that may come

1. **Why not send all data after landing?** At the airport you can send more, but during the flight only a little. And a ground crew needs the important part first.
2. **Why does the network give an uncertainty?** To separate "the engine is strange" from "I have never seen this situation".
3. **Is this federated learning?** No. The selected raw data goes to the ground.
4. **Do you also run on board?** No. That is a next step for us.
5. **Why a CNN and not an LSTM?** It needs less memory and computing power on the small computer.

## If you remember only one sentence

Predict the normal value, measure the surprise, and send only the surprising data.
