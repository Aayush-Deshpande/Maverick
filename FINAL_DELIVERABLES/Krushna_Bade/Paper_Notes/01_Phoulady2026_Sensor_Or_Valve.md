# Paper 1: Is the sensor lying, or is the engine sick?

**Retrospective Detection and Temporal Localization of Sensor-Fault and Valve-Sticking Signatures in Piston Aircraft Flight Logs.** H. A. Phoulady and A. Phoulady (Embry-Riddle Aeronautical University and University of Connecticut), *IEEE Access*, vol. 14, 2026. DOI 10.1109/ACCESS.2026.3715214. Indexed in Scopus.

## In one minute

A strange temperature can have two reasons: a broken sensor or a real problem, here a sticking valve. Both look similar. The authors take more than 30,000 real flight logs of piston aircraft. Simple rules find the suspicious flights, a trained person marks the exact seconds, and a neural network learns to label every second: normal, sensor fault or sticking valve.

## Terms you need

| Term | Meaning |
|---|---|
| Flight log | The recorded readings of one flight |
| CHT / EGT | Temperature of the cylinder head / of the exhaust gas |
| Valve | A small door in the cylinder that opens and closes thousands of times per minute. It lets air in and exhaust out |
| Sticking valve | It does not close well any more. The cylinder burns badly, and its temperatures change |
| Retrospective | Looking back at old flights, not live |
| Segmentation | Labelling every single second, like colouring parts of a timeline |
| TCN | Temporal convolutional network: dilated 1D convolutions. The gaps between the kernel points grow from layer to layer (1, 2, 4, …), so the receptive field grows quickly |
| U-Net | Encoder and decoder with skip connections. The encoder sees the context, the skips keep the exact position. Known from image segmentation, here in 1D |
| Macro F1 | F1 per class, then the plain average. Rare classes count as much as frequent ones |
| Ablation | Taking parts away to see what is really needed |

## The problem

If you replace a good engine part because a sensor was broken, you waste money. If you replace the sensor but the valve is broken, it is dangerous. And in old recordings nobody has marked where the problem was.

## How it works, step by step

1. **Collect:** 30,318 flight logs. 28,178 are good enough to use.
2. **Three simple rules** search for suspicious flights:
   - one exhaust temperature is far away from all others,
   - one exhaust temperature shakes much faster than the others,
   - one head temperature moves strangely compared with the others.
   Result: 501 flights (1.8 %).
3. **Label:** a trained person marks the exact seconds in 379 flights with a special tool.
4. **Learn:** TCN and U-Net get four CHT, four EGT and the engine speed, in windows of 128 steps, and learn the label of every second.
5. **Test:** 76 flights kept aside.

## The results, and what the numbers mean

| Counting | Best score (macro F1) | Meaning |
|---|---|---|
| Every second | **0.93** | Almost every second has the right label |
| Complete events | **0.69** | Many events are cut into pieces or are too short |

**Why such a difference?** Imagine a problem from second 100 to 200. The network marks 100 to 150 and 160 to 200. By seconds, 90 % is right. By events, it reported two problems and not one.

- The two faults are rarely confused with each other. Most mistakes are at the edges: where does it start, where does it end.
- CHT and EGT **together** are needed. With only one of them the score is much lower. The engine speed adds almost nothing.

## Deeper: how it works technically

- **Best models:** binary (normal or not) a U-Net with F1 = 0.908, three classes a TCN with macro F1 = 0.933. Window 128, stride 2, input CHT and EGT.
- **Class imbalance:** only about 5 % of the points are abnormal. So the loss uses class weights 1:3:2.
- **Why accuracy is useless here:** always saying "normal" already gives 95 % accuracy.
- **IoU** (intersection over union): overlap of the marked and the true interval divided by their union. An event counts as found from IoU 0.1.
- **Normalization** per flight, but the four cylinders together. So the differences between cylinders survive.
- **Baseline:** XGBoost with hand-made features reached F1 = 0.886.

## Weak points

- One person made the labels. No repair record confirms them. So the network learned the opinion of an expert and not a proven truth.
- It looks back at old flights, not live.
- Only two kinds of problems.

## Our slide, part by part

- **Drawing:** 30,000 flight logs → simple rules (find strange flights) → expert (marks the seconds) → TCN and U-Net (learn the labels) → sensor or valve, for every second.
- **Chart:** 0.93 counted by second, 0.69 counted by event. High is good.
- The words **second** and **event** are the key. Use the example above.

**You can say:** "Your car shows a warning light. Is the engine broken or only the sensor? This paper asks that for piston aircraft, with more than thirty thousand real flights. The network labels every second. Counted by second the score is 0.93, but counted by complete events only 0.69, because one long problem is cut into pieces. So always ask how something was counted."

## What it has to do with ANUMAAN

- **Same first question:** before we blame the engine, we check the sensor.
- **How we do it, in two steps:**
  1. The sensor check finds clearly broken sensors: missing, impossible, frozen or noisy.
  2. The diagnosis always has "this sensor is wrong" on its list of causes. If only one reading moves and everything else fits a healthy engine, the sensor is more likely.
- **Difference:** they need thousands of labelled seconds. We compare with the twin and need no labels.

## Questions that may come

1. **How do you separate a sensor fault from an engine fault?** A real fault moves several readings together. A wrong sensor moves only itself.
2. **Can you be fooled?** Yes. A fault that shows in only one reading looks like a sensor fault. Then we show both with their probabilities.
3. **Why did they use rules first?** 98 % of the flights are normal. Nobody can look at 30,000 flights by hand.
4. **What is a U-Net?** A network that sees the big picture and the exact place at the same time.
5. **Is 0.69 bad?** For exact start and end times it is not good enough. For finding suspicious flights it helps.

## If you remember only one sentence

Before you blame the engine, check whether the sensor is lying.
