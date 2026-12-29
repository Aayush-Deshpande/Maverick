# Paper 4: Learned in a simulator, used on a real machine

**Magnetic control of tokamak plasmas through deep reinforcement learning.** J. Degrave, F. Felici and others (DeepMind and EPFL), *Nature*, vol. 602, 2022. DOI 10.1038/s41586-021-04301-9. Indexed in Scopus.

## In one minute

A fusion reactor holds extremely hot gas in place with magnets. One mistake, and the gas touches the wall. An AI cannot practise on that. So Google DeepMind let it practise in a **simulator** and then switched it on in the **real** reactor in Switzerland. It worked without any retraining. This is one of the best proofs that simulation can lead to reality.

## Terms you need

| Term | Meaning |
|---|---|
| Nuclear fusion | Joining small atoms gives energy, like in the sun |
| Plasma | Gas so hot that its atoms fall apart. It can be moved with magnets |
| Tokamak | A ring-shaped machine that holds plasma with magnets. Here: TCV in Lausanne |
| Coil | A wire that becomes a magnet when current flows. This machine has 19 to control |
| Controller | A program that measures and corrects all the time, like a thermostat |
| Reinforcement learning (RL) | An agent chooses actions, gets a reward and learns a policy that maximizes the expected sum of future rewards |
| Policy | The function π(action | state), here a neural network |
| Actor and critic | The actor is the policy. The critic estimates the expected future reward (Q-value) and tells the actor in which direction to improve. Only the actor is deployed |
| Sim-to-real gap | The difference between the simulator and reality |
| Zero-shot | Used on the target system without any training or fine-tuning there |
| 10 kHz | 10,000 decisions per second |

## The problem

Normally experts build many separate controllers, and for every new plasma shape they start again. That takes a lot of time. An AI could learn it, but it must not practise on the real machine.

## How it works, step by step

1. **Say what you want:** the experts describe the goal as a reward, for example "the plasma has this shape and this current". They do not say how.
2. **Practise in the simulator:** the AI tries millions of small actions and learns what brings reward.
3. **Make the simulator honest.** This is the key:
   - copy the **sensors** with their noise,
   - copy the **delays**,
   - change unknown physical values a little in every round, so the AI learns to live with surprises,
   - stop the practice when the plasma gets into areas where the simulator is known to be wrong.
4. **Small network for real use:** three layers with 256 cells. Input: 92 measurements and the targets. Output: the voltage of 19 coils. Small, because it must decide 10,000 times per second.
5. **Real reactor:** a normal controller starts the plasma, then the AI takes over.

## The results, and what the numbers mean

- The shape of the plasma was on average less than **1 cm** wrong in the basic test (allowed: 2 cm), in a chamber with a half width of 26 cm.
- It made many different shapes, also difficult ones.
- For the first time it held **two separate plasmas** in the machine at the same time.
- No retraining between simulator and reactor: **zero-shot**.

## Deeper: how it works technically

- **Algorithm:** MPO (maximum a posteriori policy optimization), an off-policy actor-critic method with a replay buffer.
- **Asymmetric networks:** the actor is a small MLP (3 × 256) that must run at 10 kHz. The critic is a much larger recurrent network and only exists during the training.
- **Interface:** 92 measurements and up to 132 target values in, 19 coil voltages out.
- **Simulator:** solves the Grad-Shafranov equation (balance of magnetic force and gas pressure) again and again.
- **Learned-region avoidance:** the episode ends with a penalty when the plasma enters states where the simulator is known to be wrong.
- **Two plasmas** were held for the whole planned 200 milliseconds.

## Weak points

- It needed an excellent simulator. For many machines nobody has one.
- The experiments are very short, only parts of a second to about two seconds.
- For a new goal the AI has to be trained again.

## Our slide, part by part

- **Drawing:** simulator (practise safely) → reward (right plasma shape) → trained network (controls the magnets) → real reactor (no retraining).
- No chart: the result is that it worked.
- The word to explain is **zero-shot**: like a pilot who has only trained in a flight simulator and then lands a real aircraft.

**You can say:** "This one is from Google DeepMind, published in Nature. You cannot let an AI practise on a fusion reactor. So it practised in a simulator, and then they switched it on in the real reactor, without any retraining. It worked, because the simulator also copied the sensors and the delays. Our situation is similar. We cannot break real engines, so we break simulated ones."

## What it has to do with ANUMAAN

- **What we took:** the simulator has to copy the sensors and not only the machine. Ours adds sensor noise and makes every simulated engine a little different.
- **What we do not do:** we do not use reinforcement learning, and we do not control anything. **Do not claim that.**
- **Honest difference:** they proved it on the real machine. We have not connected a real engine. We checked our system on recorded NASA flights, and there it is less good than in our simulator.

## Questions that may come

1. **Why is this paper in an engine project?** It is the strongest example that learning in simulation can work in reality, and it shows what is needed for it.
2. **Do you use reinforcement learning?** No. We take the lesson about simulators.
3. **What is the sim-to-real gap in your case?** Real sensors are noisier and real engines behave a little differently. On NASA flights the main alarm came 5 times by mistake in 17 hours.
4. **How do you make your simulator realistic?** Physics from the engine manuals, sensor noise, small differences between engines, faults as changed causes.
5. **What is domain randomization?** Changing unknown values in every practice round, so the AI does not rely on one exact value.

## If you remember only one sentence

An AI can learn in a simulator and work on the real machine, if the simulator also copies the sensors and the uncertainties.
