# Paper 3: AI as a sensor where no sensor can survive

**Virtual sensing-enabled digital twin framework for real-time monitoring of nuclear systems leveraging deep neural operators.** R. Hossain and others (University of Illinois), *npj Materials Degradation* (Nature portfolio), vol. 9, 2025. DOI 10.1038/s41529-025-00557-y. Indexed in Scopus.

## In one minute

In a nuclear reactor, hot water flows through a big pipe. Inside it is too hot and too radioactive for many sensors. But engineers want to know the pressure and flow everywhere. The authors train a neural network on physics simulations. Afterwards it needs only one easy measurement, the speed at the entrance, and gives the values for the whole pipe in a fraction of a second. This is a **virtual sensor**.

## Terms you need

| Term | Meaning |
|---|---|
| Virtual sensor | A calculation that gives a value where no real sensor is |
| Hot leg | The pipe that carries the hot water from the reactor to the steam generator |
| CFD | Computational fluid dynamics: simulating how a liquid or gas flows. Very exact and slow |
| Turbulence | Chaotic swirls in a flow. *Turbulence kinetic energy* says how strong they are |
| Operator | A mapping from a function to a function. Here: inlet condition → complete pressure field |
| DeepONet | Two sub-networks. The branch net encodes the input function, the trunk net the coordinate. Their dot product is the value at this coordinate |
| Inference | Using a trained network. Training is slow, inference is fast |
| Relative L2 error | The mistake compared with the size of the true value, in percent |

## The problem

The physics simulation is exact, but one run takes 200 seconds. For live monitoring that is too slow. And real sensors do not survive everywhere.

## How it works, step by step

1. **Make examples:** 5,000 simulations of the pipe with different inlet speeds (0.63 to 0.83). 4,000 for learning, 1,000 kept secret for the test.
2. **DeepONet has two parts:**
   - the **branch** network reads the situation (inlet speed),
   - the **trunk** network reads the place (where in the pipe).
   Both results are multiplied and give the value at this place. So you can ask for any point.
3. **Three outputs:** pressure, speed and turbulence at 11,340 points.
4. **Small improvement:** an extra layer for each of the three outputs. It cut the error to about half.
5. **Use:** measure the inlet speed, get the full picture.

## The results, and what the numbers mean

| | Time for one answer |
|---|---|
| Physics simulation | 200 seconds |
| Neural network | 0.135 seconds, about **1,400 times faster** |

| Value | Average error |
|---|---|
| Pressure | about 2 % |
| Speed | about 5 % |
| Turbulence | about 10 % |

Turbulence is the hardest, mostly near the bend of the pipe, where the flow changes suddenly. Training took almost 20 hours on a strong graphics card, but only once.

## Deeper: how it works technically

- **DeepONet:** G(u)(y) ≈ Σ b_k(u) · t_k(y). u is the inlet condition (branch), y the coordinate in the pipe (trunk).
- **Size:** 3 hidden layers with 512 neurons each, plus one linear layer per output. The version without these layers had about twice the error with a similar number of parameters.
- **Training:** 4,000 simulations, min-max scaling, Adam, 5-fold cross-validation, hyperparameters with Optuna. 19 h 38 min on one NVIDIA A100.
- **Why not a PINN?** A physics-informed network must be trained again for every new condition. An operator network learns the whole family.
- **Speed comparison** on the same laptop-class computer: 200 s against 0.135 s.

## Weak points

- Trained **and** tested with simulated data. It learned the simulation and not the real pipe.
- Only the inlet speed changed. Outside this range nobody knows how good it is.

## Our slide, part by part

- **Drawing:** operating conditions (speed at the inlet) → DeepONet (learned from physics) → virtual sensor (value at every point) → digital twin (live monitoring).
- **Chart:** 200 seconds against 0.14 seconds. Lower is better.
- **"Operator"** is the word that people ask about. Say: it does not learn one number, it learns the whole picture.

**You can say:** "How do you measure something where a sensor would melt? You let AI calculate it. The network learned from 4,000 physics simulations. Now it needs only the speed at the entrance and gives the pressure in the whole pipe, more than a thousand times faster than the simulation. In our engine it is similar: nobody puts a pressure sensor into every cylinder of a UAV. So our twin calculates this value."

## What it has to do with ANUMAAN

- **What we took:** the idea of virtual sensors and that they must be marked as estimates.
- **What we calculate:** peak cylinder pressure, oil film thickness in the bearing, power made by the burning fuel and, with a turbo, the temperature before the turbine.
- **Important difference:** ours are **physics formulas** and not a neural network. Do not say "we use DeepONet".

Example, peak cylinder pressure: from the pressure before the cylinder and the compression ratio we get the pressure of the squeezed air. From the fuel we get the heat and the extra pressure. Together about 38 bar in our test run.

## Questions that may come

1. **Why not a neural network in your virtual sensors?** For these values good formulas exist. They are fast, need no training and can be explained.
2. **How do you know that your virtual values are right?** We do not have a measured pressure to compare. That is why the app marks them as estimates.
3. **Difference between DeepONet and a normal network?** A normal network learns number to number. DeepONet learns a whole field and can be asked at any point.
4. **Why is it 1,400 times faster?** The simulation solves equations step by step. The network only does a few multiplications.
5. **Why nuclear in a UAV project?** Both have places that cannot be measured. We take the idea.

## If you remember only one sentence

A virtual sensor calculates a value that nobody can measure, and it must always be marked as an estimate.
