# Paper 2: Learning engine faults from very few examples

**Research on a Small-Sample Fault Diagnosis Method for UAV Engines Based on an MSSST and ACS-BPNN Optimized Deep Convolutional Network.** S. Li and others (Army Engineering University, China), *Processes* (MDPI), vol. 12, 2024. DOI 10.3390/pr12020367. Indexed in Scopus.

## In one minute

The authors break a **real UAV piston engine** on purpose, for example they unplug an injector, and record the vibration. They turn the vibration into a picture. Then they use a network that already knows millions of photos (ResNet-18) and teach it only the last step: which picture belongs to which fault. So a few examples are enough. This is called transfer learning.

## Terms you need

| Term | Meaning |
|---|---|
| Vibration sensor | Measures how the engine shakes, here 20,000 times per second |
| Injector | Sprays fuel into the cylinder |
| Igniter, spark plug | Makes the spark that starts the fire |
| Time-frequency image | A picture of a sound: time from left to right, pitch from bottom to top, brightness = strength. Like music notes |
| MSSST | The method they use to make this picture very sharp |
| ResNet-18 | CNN with 18 layers and skip connections (output = F(x) + x), which make deep networks trainable |
| ImageNet | More than a million labelled photos. Networks learn general seeing with it |
| Transfer learning | Reuse a network trained on task A for task B. Usually the early layers are frozen and only the head is trained again |
| Freeze a layer | Its learning rate is 0, so its weights stay as they were pretrained |
| Hyperparameter | Set before the training and not learned: learning rate, batch size, number of epochs |
| ACS-BPNN | Their search method for the settings. It copies how cuckoos look for nests |

## The problem

Deep learning normally needs thousands of examples per fault. Nobody has thousands of broken UAV engines. Vibration is also hard to read for a person.

## How it works, step by step

1. **Engine:** real UAV engine, 4 cylinders, 75 kg, on a test stand, at 3,000 revolutions per minute.
2. **Four faults and healthy:**
   - injector unplugged (no fuel in cylinder 4),
   - spark plug cap removed (no spark in cylinder 4),
   - voltage too low (8 instead of 13 to 14 volts),
   - one of two ignition systems switched off.
3. **Record** 120 seconds of vibration for each.
4. **Picture:** cut into pieces and turn each into a time-frequency image. 50 images per state: 35 to learn, 10 to check, **5 for the test**.
5. **Network:** ResNet-18, already trained on photos. All layers are frozen, only the last one learns new.
6. **Search** the best settings automatically.

## The results, and what the numbers mean

| Version | Correct |
|---|---|
| Simplest version | 93.5 % |
| With both improvements | **97.2 %** |

## Deeper: how it works technically

- **MSSST:** multi-synchrosqueezing S-transform. A time-frequency method that moves the blurred energy back to the true frequency, several times, so the lines get sharp.
- **Pipeline:** vibration (20 kHz) → MSSST → 224 × 224 colour image → ResNet-18 with frozen convolutions → new fully connected layer with 5 outputs.
- **ACS-BPNN:** training a CNN for every setting is slow. So a small neural network (BPNN) learns to predict the accuracy from the settings (learning rate, batch size, epochs), and adaptive cuckoo search looks for the best point on this cheap surrogate.
- **Ablation:** better images alone 95.4 %, better search alone 96.1 %, both 97.2 %, none 93.5 %.
- **Statistics:** 25 test images. One mistake is already 4 percentage points.

## Weak points

- Only 5 test images per state, cut from the **same recording** as the training images. So the network may have learned this one recording. With 25 test images, one mistake is already 4 %.
- One engine, one speed, one power setting.
- The faults are very clear (a cylinder completely off). Real faults often start small.

## Our slide, part by part

- **Drawing:** break it on purpose (real UAV engine) → vibration becomes an image → ResNet-18 already knows photos → name the fault: healthy or one of 4 faults.
- **Photo:** from the paper. The yellow circles show the unplugged parts.
- **Key word: transfer learning.** Explain it with bicycle and motorbike.

**You can say:** "Here they really broke a UAV engine. You see it in the photos: they unplugged an injector and an ignition cable. Then a trick: they turn the vibration into an image and use ResNet, a network that already knows millions of photos. Only the last layer learns something new. So a few examples are enough. 97 percent sounds great, but the test had only five images per fault, from the same recording."

## What it has to do with ANUMAAN

- **Very close to us:** real UAV piston engine, real faults. Such studies are rare.
- **What we took:** you can work with very little fault data if you bring knowledge from somewhere else. For them this is ImageNet. For us it is **physics**: our simulator knows how a fault moves the readings.
- **Difference:** they need a fast vibration sensor. We use the normal engine readings that every aircraft already has.

## Questions that may come

1. **Why does a photo network understand vibration?** The first layers find edges, lines and textures. These exist in every picture.
2. **Do you use ResNet?** No.
3. **Do you use vibration?** Our simulator gives vibration at some typical frequencies, and the detector can use it if the engine has such a sensor. We do not analyse the raw vibration signal.
4. **Is 97 % proven?** Only for this engine and this recording.
5. **Why are the settings searched with cuckoos?** It is a search method inspired by nature. It is not important for the main idea.

## If you remember only one sentence

A network that already knows photos can learn engine faults from a handful of examples, but the test here was very small.
