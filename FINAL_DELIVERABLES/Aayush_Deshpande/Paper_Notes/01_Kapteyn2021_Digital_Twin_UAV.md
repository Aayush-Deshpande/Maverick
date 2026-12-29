# Paper 1: A digital twin of a UAV that keeps learning

**A probabilistic graphical model foundation for enabling predictive digital twins at scale.** M. G. Kapteyn, J. V. R. Pretorius and K. E. Willcox (MIT and University of Texas at Austin), *Nature Computational Science*, vol. 1, 2021. DOI 10.1038/s43588-021-00069-0. Indexed in Scopus.

## In one minute

Many people think a digital twin is a 3D model. This paper shows that it is much more: a **mathematical copy of one single machine** that updates itself with every new measurement and helps to decide. The authors build a twin of a real UAV wing. In a simulated flight the wing gets damaged. The twin notices it from the sensors and flies softer turns.

## Terms you need

| Term | Meaning |
|---|---|
| Digital twin | A computer model of one real machine that is updated with its data |
| State | A description of the condition. *Physical state*: how the wing really is. *Digital state*: what the twin believes |
| Strain | How much a material is stretched. A strain gauge is a small sensor glued to the wing |
| Probability distribution | Not one number, but "probably 60, maybe 50 to 70" |
| Prior and posterior | What you believed **before** the measurement, and **after** it |
| Bayes' rule | posterior ∝ likelihood × prior |
| Graphical model | Nodes are random variables, edges are conditional dependencies. The joint probability factorizes along the graph |
| Calibration | Adjusting the model until it behaves like the real machine |
| Load factor (g) | 1g is normal weight. In a 3g turn the wing carries three times the weight |

**Bayes in daily life:** you think rain is 30 % likely (prior). You see dark clouds (evidence). Now you say 80 % (posterior). Tomorrow you start again from what you know.

## The problem

Most digital twins are built by hand for one project. The next project starts from zero. The authors want **one mathematical description** that fits every twin: a UAV, a bridge, a wind turbine.

## How it works, step by step

They describe every twin with six things:

| Thing | In the UAV example |
|---|---|
| Physical state | The real condition of the wing |
| Observations | 24 strain sensors on the wing |
| Digital state | The numbers inside the twin, for example how much damage |
| Quantities of interest | What we want to know, for example the strain everywhere |
| Control | What we decide: a 2g or a 3g turn |
| Reward | How good the result is: safe wing, fast mission |

These six are connected with arrows, and the drawing repeats for each moment in time. This is the graphical model. It works in two phases.

**Phase 1, get to know this UAV (real aircraft):**
1. Measure the shape of the wing.
2. Hang weights on it and measure how far it bends. Result: this wing is 0.73 % stiffer than the plan said.
3. Pull the wing, let it go and measure how it vibrates.

**Phase 2, in flight (simulated):**
1. New strain readings arrive.
2. The twin updates its belief about the damage.
3. It calculates what this means for the wing.
4. It chooses the next turn. Then everything starts again.

## The results, and what the numbers mean

- While the damage was small, the twin chose the faster **3g** turn. When its damage value reached 60 (on a scale from 0 to 100), it changed to the softer **2g** turn.
- It reacted within **two time steps** after the real (simulated) damage needed it. The twin did not know the true damage.
- A second damage place could not be estimated well, because the sensors gave little information about it. The twin showed this by itself: its uncertainty was large.

## Deeper: how it works technically

- **Model:** dynamic decision network = dynamic Bayesian network plus decision nodes. It is unrolled over time.
- **Factorization:** the joint probability of all digital states, quantities and rewards is a product over time of p(D_t | D_t−1, u_t−1, o_t) · p(Q_t | D_t) · p(R_t | D_t, Q_t, u_t, o_t). The first factor is the twin update.
- **Markov assumption:** the next state depends only on the present one.
- **Decision:** a control policy is computed before the flight by maximizing the expected reward (health against speed). Result: fly 3g until the damage parameter z₁ reaches 60.
- **Same family as our Kalman filter:** if all distributions are Gaussian and the model is linear, exactly this update becomes the Kalman filter.

## Weak points

- The damage in flight was only simulated. Only the calibration used a real UAV.
- It is about the wing and not the engine.
- The physics models need a lot of computing power.

## Our slide, part by part

- **Drawing:** real UAV → digital twin → new sensor data → belief update → decision. The dashed arrow goes back: the next flight data update the twin again. **This loop is the most important part.** Without it, it is only a model and not a twin.
- **3g and 2g:** explain it. In a sharp turn everything becomes heavier. 3g means the wing carries three times its normal load.
- There is no chart, because the paper gives a method and not one score.

**You can say:** "When people hear digital twin, they think of a 3D model. This paper from MIT shows it is more. The twin belongs to one aircraft, and every new measurement changes what it believes. In the example the wing gets damaged. The twin notices it and changes from sharp 3g turns to softer 2g turns, so that the wing lasts longer. We do the same for an engine."

## What it has to do with ANUMAAN

| In the paper | In our system |
|---|---|
| One twin per aircraft | One twin per engine: it learns the small differences of this engine |
| Belief update with Bayes | The Kalman filter. It is the same idea for values that change all the time |
| Damage of the wing | Weak cooling of a cylinder, which nobody can measure |
| Decision 3g or 2g | Status from GO to NO-GO |

**Difference:** their twin can steer the aircraft. Ours only gives advice.

## Questions that may come

1. **What makes a model a digital twin?** It belongs to one real machine, it is updated with its data, and it helps to decide.
2. **What is the difference to a simulation?** A simulation shows a general machine. A twin follows this one.
3. **Do you use the same graphical model?** No. We use the idea. Our mathematics is a physics model, a calibration and a Kalman filter.
4. **Why probabilities?** Sensors are noisy, and the damage cannot be seen. An honest twin also says how sure it is.
5. **What is a Kalman filter compared with this?** It is a special case: a graphical model for continuous values with bell-shaped uncertainty.

## If you remember only one sentence

A digital twin belongs to one machine, updates itself with every measurement and helps to decide.
