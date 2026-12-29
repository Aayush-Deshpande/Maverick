# Paper 4: A real UAV engine, run until it was worn out

**A Multi-Sensor Fusion-Based Remaining Useful Life Prediction Model for UAV Engines.** He and others, *Drones* (MDPI), vol. 10, 2026. DOI 10.3390/drones10090705. Indexed in Scopus.

## In one minute

Almost all papers about remaining life use simulated jet engines. This one takes a **real UAV piston engine**, puts it on a test stand and runs it for about 82 hours until the piston and cylinder are worn out. Every second, 17 readings are recorded. A network with convolutions and a Transformer learns to read the wear from them. It works very precisely, but only for this one engine.

## Terms you need

| Term | Meaning |
|---|---|
| Two-stroke engine | A simple piston engine that burns at every turn. Light and strong, but it wears faster than a four-stroke |
| Test stand | The engine is fixed to a frame with many sensors and a cage around the propeller |
| Run to failure | Running until the end of life |
| Thrust | The force that pulls the aircraft forward |
| Torque | The turning force of the shaft |
| Wear | Material is rubbed away. The piston no longer seals well |
| Sensor fusion | Using many sensors together |
| Multi-scale convolution | Parallel kernels of size 1, 3 and 5. Small ones see quick changes, large ones slower trends |
| Transformer, attention | Self-attention over the window: long-range dependencies without recurrence |
| Residual connection | Skip connection, output = F(x) + x. **Not the same as our residual (measured − healthy)!** |
| RMSE | Root mean square error, √mean((y − ŷ)²). Same unit as the value itself. Large mistakes weigh more than in the MAE |

## The problem

For real UAV engines there was almost no complete life recorded. Without such data nobody knows if normal sensors can show the wear.

## How it works, step by step

1. **Engine:** a two-stroke UAV engine with about 15 kW.
2. **17 readings:** vibration in three directions, head and exhaust temperatures, thrust, torque, speed, fuel flow, current and voltage.
3. **Run it:** 294,107 seconds, about 81.7 hours, until piston and cylinder were badly worn. Small problems at other parts were repaired on the way.
4. **Label:** at the start 100 % life, at the end 0 %, evenly in between.
5. **Split:** half of the data for training, half for the test, at random.
6. **Network:** filters of three lengths find patterns, attention picks the important ones, a Transformer connects long periods.
7. **Output:** remaining life in percent.

## The results, and what the numbers mean

- Error (RMSE): **1.29 percentage points**. If the true value is 50 %, the model typically says 49 to 51.
- R² = 0.986 (1 is perfect). Better than five other networks.
- Conclusion: the wear is visible in normal sensors that sit outside the engine.

## Deeper: how it works technically

- **AMR block:** three parallel depthwise separable convolutions (kernels 1, 3, 5), concatenation, CBAM attention over channels and time, skip connection. Three such blocks.
- **Then:** sinusoidal positional encoding, Transformer with residual attention, dense layers.
- **RUL label:** linear from 100 % to 0 % over the start-stop cycles.
- **Split:** random 5:5 of the engine-start cycles. Windows were cut after the split, so no window is on both sides. But both halves come from the same engine and the same life.
- **Engine:** 15 kW two-stroke with a generator as load. End of life: severe wear of cylinder and piston.
- **Why linear labels are a problem:** real wear is not linear, and nobody measured the true wear on the way.

## Weak points

- **One engine.** Training and test come from the same engine and are mixed at random. Think of paper 1 (Özcan): that makes the result look too good. The authors say that other engines were not tested.
- The result is a percentage and not hours.
- The sensors do not see the wear directly, only its effects.

## Our slide, part by part

- **Drawing:** new UAV engine on a test stand → 82 hours until it was worn out → 17 signals every second → Transformer learns the wear.
- **Photo:** the real test stand from the paper, with labels for the sensors.
- No chart, because the score of 1.29 would sound better than it is.

**You can say:** "This is the paper closest to our project. They took a real UAV engine, put it on a test stand and ran it for about 82 hours until it was finished. You can see it in the photo. Every second, 17 signals were recorded. The prediction is very accurate. But it is one engine, and the test data come from the same engine. Will it work for the next one? Nobody knows, and the authors say so themselves."

## What it has to do with ANUMAAN

- **Why it is so relevant:** the only one of our papers with a real UAV piston engine that ran to its end.
- **What we took:** normal sensors are enough to see wear. We use the same kind of readings: temperatures, speed, fuel flow, vibration.
- **Differences:** we have no real engine that ran to the end, so we simulated 120 engines per type. That means many engines but not real. They have one, but real. Both together would be ideal.
- We give **hours and a range**, because a mission is planned in hours.

## Questions that may come

1. **Why don't you use their data?** It is a different, small two-stroke engine, and one engine is not enough to learn from.
2. **Is their model better than yours?** We cannot compare. They test on the same engine, we test on new ones.
3. **82 hours is very short, isn't it?** Yes, small two-stroke engines wear out fast. Our engines are four-stroke aircraft engines and last much longer. In our simulator they live 530 to 880 hours on average, because we assumed fast wear.
4. **How do you see wear without looking inside?** Worn parts give less thrust for the same fuel, more vibration and other temperatures.
5. **What would you do with such a test stand?** Record one healthy phase for our twin, then the whole life of at least two engines.

## If you remember only one sentence

The wear of a real UAV engine is visible in normal sensors, but so far it was shown for only one engine.
