# Paper 3: What happens to the forecast when a sensor dies?

**A deep learning framework for remaining useful life prediction of turbofan engines with partial sensor failure.** D. Tang (Civil Aviation Flight University of China), *PLOS One*, vol. 21, 2026. DOI 10.1371/journal.pone.0347312. Indexed in Scopus.

## In one minute

Models for the remaining life assume that all sensors work. In real flights sensors fail. The author uses a GAN, a kind of generative AI, that rebuilds the lost signal from the other sensors. A second network then predicts the remaining life. With the rebuilt signal the error is 12.2 flights, without it 16.9, which is 39 % more.

## Terms you need

| Term | Meaning |
|---|---|
| Sensor failure | The signal is missing for a time or completely |
| Imputation | Filling in missing values |
| GAN | Generator G and discriminator D play a minimax game: D learns to separate real from generated data, G learns to fool D |
| LSTM | Recurrent network with a cell state. Three gates (forget, input, output), each a small sigmoid layer, control what is deleted, written and passed on. That avoids the vanishing gradient of a plain RNN |
| CNN | Convolutional network. Small kernels with shared weights slide over the input, so few parameters are needed. On time series the kernel slides along time (1D-CNN) |
| End-to-end | One loss is backpropagated through all parts, so the first part learns what the last part needs |
| RMSE | Root mean square error, √mean((y − ŷ)²). Same unit as the value itself. Large mistakes weigh more than in the MAE |
| C-MAPSS | NASA's simulated jet engines |
| Ablation | Take one part away and look how much worse it gets |

## The problem

Simple solutions are bad. Leaving out the sensor loses information. Filling in the average destroys the trend, and the trend is exactly what shows the wear. And if the repair and the forecast are two separate steps, the repair does not know what is important for the forecast.

## How it works, step by step

1. **Take healthy data** and remove parts of some sensors on purpose.
2. **Generator (with LSTM):** sees the remaining sensors and rebuilds the missing part. This works because sensors belong together: if the temperature behind the compressor rises, the pressure usually rises too.
3. **Discriminator:** tells the generator if the result looks real.
4. **Life model (CNN and LSTM):** gets the repaired data and predicts the flights left.
5. **Common training:** the error of the forecast also teaches the generator. So it repairs mainly what matters for the forecast.

## The results, and what the numbers mean

| Version | Error (RMSE, flights) |
|---|---|
| Without the repair | **16.9** |
| With the repair | **12.2** |
| Normal LSTM, for comparison | 14.5 |
| Transformer | Self-attention over the whole sequence: every time step compares itself with every other one. Parallel and good for long dependencies, but the cost grows with the square of the length |

16.9 is 39 % more than 12.2. Typically the forecast is wrong by 12 flights instead of 17.

## Deeper: how it works technically

- **Generator:** LSTM based. Input = the damaged multi-sensor sequence. A binary mask M marks the missing places.
- **WGAN-GP:** instead of "real or fake" the discriminator (critic) estimates the Wasserstein distance between real and generated data. A gradient penalty keeps it smooth. That makes the training much more stable than the original GAN.
- **Generator loss** = adversarial part + η · mean squared error at the masked places. η balances "looks real" against "is exact".
- Generator and life model are trained in one framework, so the repair becomes *task-oriented*.
- **Quality of the repair** was also measured with SSIM, a similarity measure from image processing.
- **Significance:** better than all five comparison models, p < 0.02.
- **Masked autoencoders** are the alternative: hide parts of the input and learn to fill them in. That is how many foundation models are pretrained.
- **Ours:** the unscented Kalman filter skips the bad channel in its update step. Its state still contains this temperature, predicted by the heat balance and corrected by the other sensors.

## Weak points

- The system must **know which sensor has failed**. The paper does not solve that.
- Simulated engines, and the failures were made by deleting data. Real sensors often do not disappear, they slowly show wrong values.
- If many sensors fail at once, there is nothing left to rebuild from.

## Our slide, part by part

- **Drawing:** sensor dies (signal is lost) → GAN rebuilds the signal → life model → remaining life, still usable.
- **Chart:** 16.9 without repair, 12.2 with repair. Lower is better, unit: flights.
- **Explain the GAN** with a forger and a detective: the forger paints, the detective checks, both get better.

**You can say:** "What if a sensor dies in the middle of the flight? Most models simply break. This paper uses a GAN, the same idea that creates fake images. Here it creates the missing sensor signal from the other sensors. Without this repair the error is 39 percent higher. One condition: the system must know which sensor has failed. In our system the sensor check does exactly that."

## What it has to do with ANUMAAN

| | In the paper | In our system |
|---|---|---|
| Which sensor failed? | must be known | the **sensor check** finds it: missing, impossible, frozen, too fast, noisy |
| New value | GAN from the other sensors | the **twin's** value from physics (Kalman filter) |
| For which sensors? | any | only temperatures: head, coolant, oil. Others are left out |
| Marked? | not discussed | yes, the app shows it as an estimate |

**Why physics instead of a GAN?** No training data needed, and we can explain every value.

## Questions that may come

1. **Do you use a GAN?** No. We use the physics twin.
2. **What if the sensor is only slightly wrong?** The sensor check cannot see that. The diagnosis then has "sensor offset" as one of the possible causes.
3. **Why only temperatures?** The Kalman filter follows the temperatures of heads, coolant and oil. For the other readings it has no value.
4. **Is an estimated value dangerous?** It is marked, and it never replaces the raw recording.
5. **What does adversarial mean?** Two opponents that make each other better.

## If you remember only one sentence

A lost signal can be rebuilt from the other sensors, so the forecast survives a dead sensor.
