# Paper 3: Learn faults in a simulator, find them on a real engine

**Data-driven torsional vibration-based fault diagnosis of large internal combustion engines without real fault data.** A. Karhinen and others (Aalto University and Wärtsilä), *Engineering Applications of Artificial Intelligence* (Elsevier), vol. 164, 2026. DOI 10.1016/j.engappai.2025.113342. Indexed in Scopus.

## In one minute

You cannot destroy a huge engine again and again to collect data. So the authors simulate the faults and train a network with them. Directly on the real engine it is almost guessing (58 %). Then they add something cheap: recordings of the real engine **when it is healthy**. Now it finds the real fault every time. This is exactly our plan.

## Terms you need

| Term | Meaning |
|---|---|
| Torsional vibration | The shaft twists a little and springs back with every explosion in a cylinder. You see it as tiny changes of speed |
| Encoder | A sensor that measures the exact turning angle of the shaft |
| Misfire | A cylinder does not burn |
| Knocking | The fuel explodes at the wrong moment, like small hammer blows |
| CNN | Convolutional network. Small kernels with shared weights slide over the input, so few parameters are needed. On time series the kernel slides along time (1D-CNN) |
| Sim-to-real gap | The difference between simulator and reality |
| Domain randomization | Vary noise and parameters of the simulation at random, so the real system looks like just one more variation |
| Feature alignment | Make the distributions of simulated and real features match, here with min-max normalization |
| Semi-supervised | Labelled data (simulated faults) plus real data without fault labels (known healthy) |

## The problem

Fault data of big engines does not exist, because tests would be dangerous and expensive. And normal monitoring needs up to 40 sensors, each of which can fail.

## How it works, step by step

1. **Engine:** a real gas engine with 20 cylinders (V20).
2. **One sensor** instead of 40: the encoder at the flywheel. If one cylinder does not burn, the shaft slows down for a moment at exactly this angle.
3. **Simulate 61 cases:** healthy, and for each of the 20 cylinders misfire, heavy knocking and overpressure.
4. **Train a CNN** with the simulated data.
5. **Close the gap** step by step:
   - scale both signals to 0 to 1,
   - smooth them and add noise,
   - add real **healthy** recordings to the training.
6. **Test on the real engine:** healthy and one real fault, a misfire in cylinder 1. They got it by switching off the fuel of this cylinder.

## The results, and what the numbers mean

| Training | Fault found on the real engine | Meaning |
|---|---|---|
| Simulation only | **58 %** | Almost guessing. There are two answers, healthy or faulty, so guessing gives 50 % |
| Plus scaling and noise | **92 %** | Without any real data |
| Plus healthy real data | **100 %** | Every time, average of 20 trained networks |

They also asked *which* fault in *which* cylinder: 95.7 % right in the best case. But careful: noise **alone** did not help (50 %). It worked only together with the scaling.

## Deeper: how it works technically

- **Model:** WDCNN, a deep 1D-CNN with a **wide first kernel**. The wide kernel works like a low-pass filter against noise.
- **Labels:** 61 classes = healthy + 20 cylinders × 3 faults.
- **Simulator:** multi-body model in GT-SUITE. It gets a pressure curve per cylinder and calculates the speed of the flywheel at 750 rpm.
- **Where the healthy real data goes:** into the training set and into the validation set for the hyperparameter search. The validation set matters: it picks the model that works on real data.
- **Ablation:** noise alone 50 %, simulation alone 58 %, min-max per signal plus noise 92 %, min-max plus healthy real data 100 %.
- All values are means of 20 trainings, so it is not one lucky run.

## Weak points

- Only **one** real fault was tested. Knocking and overpressure were never tested on the real engine.
- One engine, one speed, one power.
- For another engine they need a new simulation.

## Our slide, part by part

- **Drawing:** simulated faults (from a physics model) → CNN (one sensor is enough) → add noise and normalize → add healthy data of the real engine → real engine with 20 cylinders.
- **Chart with three bars:** 58 → 92 → 100 %. Read it from top to bottom as a story.
- **"Guessing would give 50 %"**: say this, otherwise 58 % sounds like more than half right.

**You can say:** "This paper has our problem. You cannot destroy a real engine again and again. So they simulate the faults. Directly on the real engine, the network gets 58 percent, and guessing would already give 50. Then they add recordings of the healthy real engine, and it goes up to 100 percent. Healthy data is easy to get, every engine produces it every day. To be fair, they could test only one real fault."

## What it has to do with ANUMAAN

- **The same plan:** faults from a simulator, healthy data from the real engine.
- **What we have:** the simulator with 44 faults. The program can already learn "normal" from recorded healthy flights (we did it with the NASA flights).
- **What is missing:** healthy flights of the real engine that we want to monitor, and one confirmed fault to check. This is our next step.

## Questions that may come

1. **Why does healthy data help to find faults?** The network learns how the real engine and its sensor look. Then it no longer thinks that every real signal is strange.
2. **Is 100 % realistic?** Only for this one fault on this engine. The authors say it themselves.
3. **Do you train a CNN with simulated faults?** No. We measure the pattern of each fault in the simulator and compare with Bayes. The idea is the same.
4. **What is the difference between detection and classification?** Detection: is something wrong? Classification: what is it?
5. **Why only one sensor?** All cylinders push the same shaft. So the shaft carries the information of all of them.

## If you remember only one sentence

Simulated faults plus healthy recordings of the real engine can be enough to find a real fault.
