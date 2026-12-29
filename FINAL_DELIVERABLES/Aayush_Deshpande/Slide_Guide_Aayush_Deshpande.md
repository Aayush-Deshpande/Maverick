# Slide guide: Aayush Deshpande

How to explain every slide of [your presentation](Seminar_Presentation_Aayush_Deshpande.pptx). The same text is in the speaker notes of the PowerPoint file.

**How to use it.** Do not learn it by heart. Read the part *Say it like this* two or three times and then say it in your own words. For a paper slide, always keep the same order: whose paper it is, the idea, what they did, what came out, the weak point, why it matters for ANUMAAN, what we took.

**Your part:** Digital Twin and Fly-Inspired AI (M1). **Your question:** What should a healthy engine look like right now?

**Time:** 26 slides are too many for a short talk. Slides 8 to 12 and 19 are yours alone, everything else is the same for all four. If you present together, each shared slide is shown only once.

---

## Slide 1: Title

**Say it like this**

> Good morning. I am Aayush Deshpande. Our group built ANUMAAN, a digital twin that watches the piston engine of a UAV. My part is the digital twin and the fly-inspired AI.

**What the terms on this slide mean**

| On the slide | Meaning |
|---|---|
| ANUMAAN | Hindi for inference: you conclude something that you cannot see from something that you can measure |
| Digital twin | a computer model of one real machine that is updated with its data |

---

## Slide 2: Index

**Say it like this**

> I start with the problem and our team, then my five papers, and then what we built and how well it works.

---

## Slide 3: Introduction

**Say it like this**

> Our project is about MALE UAVs. MALE means medium altitude, long endurance. They stay in the air for many hours, for surveillance and defence missions, and many of them are driven by a piston engine. In a normal aircraft the pilot hears a rough engine or smells hot oil. In a UAV nobody is on board. The operator sees only numbers, and if the engine fails, the mission is over and the aircraft may be lost. Today's monitoring waits until a fixed limit is crossed. It does not say what is wrong or how much time is left. Our goal is to notice the change earlier, find the cause and estimate the time left, while the aircraft can still return. On the right you see one of our engines, the Rotax 912, as a 3D model in our application.

**What the terms on this slide mean**

| On the slide | Meaning |
|---|---|
| MALE | Medium Altitude Long Endurance: roughly 10,000 to 30,000 feet, up to a day or more in the air |
| Reactive | acts after the problem, the opposite of predictive |
| Rotax 912 iS Sport | a real four-cylinder aircraft engine with 73.5 kW, our reference engine |

**Questions that may come**

- **How often do such engines fail?** For Rotax engines in light aeroplanes, the Australian Transport Safety Bureau counted 87 engine failures and malfunctions from 2009 to 2014, about one in 6,400 flight hours (report AR-2013-107). These aircraft had a pilot. We found no public rate for UAVs.
- **Why piston engines and not jets?** Many MALE UAVs use them: they need little fuel, which gives long endurance.
- **Which UAVs?** Our five engines are used or planned for such aircraft, for example the Rotax 914 in this class and the VRDE 2.2 litre engine as an Indian development.

---

## Slide 4: The Problem in One Flight

**Say it like this**

> Let us take one example. A UAV climbs, and the engine gets hotter. It is still below the limit, so there is no alarm. But is it only the climb? Is the sensor broken? Or is it a real fault? If it is real, what is the cause, and how long do we have? Please remember this example, we come back to it. Four things make it hard. Normal values change all the time. Too many false alarms make people ignore the system. There are very few recordings of real faults. And a red light alone gives no reason.

**What the terms on this slide mean**

| On the slide | Meaning |
|---|---|
| 1 to 6 | the six questions in the order in which our system answers them |
| Normal changes | climb, speed, weather and power move every reading, also in a healthy engine |
| Few faults | class imbalance in its extreme form: almost only healthy data exists |

**Questions that may come**

- **Why not simply lower the limit?** Then it alarms in every climb. The problem is not the height of the limit but that it is fixed.

---

## Slide 5: Our Idea: ANUMAAN

**Say it like this**

> This is our idea. The real engine sends its readings. Next to it runs a digital twin, a physics model of the same engine in perfect health. It gets the same altitude, the same power and the same weather. Then we compare. Example one: the UAV climbs, the engine gets hotter, and the twin gets hotter too. Both agree, so there is no alarm. Example two: the engine gets hotter but the twin stays cooler. The climb cannot explain this, so something is wrong, even if no limit is crossed. Then the AI finds the cause and the time left, and the operator sees what to do.

**What the terms on this slide mean**

| On the slide | Meaning |
|---|---|
| Digital twin | here a physics model, not a neural network and not only the 3D picture |
| Compare | measured minus expected. This difference is called the residual and is the input of all later steps |

**Questions that may come**

- **Why physics and not a neural network as the twin?** We have no large data sets of these engines. Physics needs none, works for new situations and can be explained.
- **Is it really the real engine?** Today it is our simulator, recorded NASA flights and a test program on the data bus. A real engine is the next step.

---

## Slide 6: Team and Division of Work

**Say it like this**

> We divided the work along the way that a reading takes through the system. Aayush answers: what does healthy look like? Prasad: is the difference real, and when do we raise an alarm? Krushna: what is the cause? And Suyash: how long do we have, and what should we do? Each of us studied the papers for one step. I am responsible for the digital twin and the fly-inspired AI.

**What the terms on this slide mean**

| On the slide | Meaning |
|---|---|
| M1 | sensor check, digital twin, Kalman filter, virtual sensors and the fly-inspired detector |
| M2 | Mahalanobis distance, autoencoder, alarm limits, the alarm rule with 3 of the last 5 checks, and CUSUM for slow drift |
| M3 | Bayesian ranking, sensor or engine, second opinion, repair advice and the RAG assistant |
| M4 | time to a limit, remaining life, Monte Carlo, glide range, status and work order |

---

## Slide 7: Literature Survey

**Say it like this**

> This table gives an overview of my five papers. All of them are in journals that are indexed in Scopus. You see what they did, what they found and the weak point of each one. I will now go through them one by one, so please do not read everything.

**What the terms on this slide mean**

| On the slide | Meaning |
|---|---|
| Scopus | a large database of checked scientific journals. The proof for each journal is in the folder Scopus_Verification |

**Questions that may come**

- **How did you choose the papers?** From a documented search for our survey. These five are the strongest ones for my step: relevant for a UAV piston engine, recent, or a basis of the method.

---

## Slide 8: Paper 1, Digital twin of a UAV

**A probabilistic graphical model foundation for enabling predictive digital twins at scale**  
Kapteyn et al. 2021, *Nature Computational Science*, 10.1038/s43588-021-00069-0

### How to explain it, step by step

1. **The paper.** This paper is by Kapteyn, Pretorius and Willcox from MIT and UT Austin, published in Nature Computational Science in 2021.
2. **The idea.** Most digital twins are built by hand for one project. They want one mathematical model that describes any twin. They use a probabilistic graphical model. That means the aircraft, the sensor data, the twin and the decision are random variables, and the arrows show what depends on what.
3. **What they did (follow the drawing).** They did it for a real UAV. First they matched the twin to this one aircraft: they measured the wing, bent it and let it vibrate. Then, in a simulated flight, new strain readings arrive at every step. The twin updates its belief about the damage with Bayes, and then it chooses the next manoeuvre.
4. **What came out (point at the chart).** The wing gets damaged during the mission. The twin notices it from the noisy sensors and changes from 3g turns, that is three times the normal load on the wing, to softer 2g turns.
5. **Weak point.** The damage in flight was only simulated, and it is about the wing and not about the engine.
6. **Why it matters for ANUMAAN.** For us it is relevant because an engine has the same problem. A part wears out inside, you cannot see it, and the sensors only give hints.
7. **What we took.** We took two things. One twin per engine: ours learns how this engine differs from the average. And the update loop: we use a Kalman filter, which is the same idea of predict and correct.

### What is written on the slide

| Part of the slide | Text |
|---|---|
| The problem | Most digital twins are custom built for one project. Can we describe any twin with one mathematical model? |
| Drawing | Real UAV (wing is measured) → Digital twin (matched to this wing) → New sensor data (strain in flight) → Belief update (how much damage?) → Decision (softer turns) |
| Central idea | The UAV and its twin are written as one probabilistic graphical model. First the twin is matched to the real wing. Then every new strain reading in flight updates its estimate of the damage, and the twin uses this estimate to choose the next manoeuvre. |
| What came out | They simulated wing damage during a mission. The twin noticed it from the sensor data and changed from sharp turns (3g, three times the normal weight on the wing) to softer ones (2g). |
| Weak point | The damage in flight was only simulated, and it is about the wing, not the engine. |
| Why it is relevant for us | An engine has the same problem as the wing. A part wears out inside, nobody can see it, and the sensors only give hints. |
| What we took from it | We also make one twin for each engine and not one for all. It learns how each engine differs from the average and updates the values nobody can measure with a Kalman filter. |

Terms, technical details and likely questions: [01_Kapteyn2021_Digital_Twin_UAV](Paper_Notes/01_Kapteyn2021_Digital_Twin_UAV.md)

---

## Slide 9: Paper 2, Diagnosis with a twin

**An intelligent fault diagnosis method for general aviation aircraft based on multi-fidelity digital twin with LLM-driven multi-agent calibration and hybrid-provenance failure-mode knowledge injection**  
Wei et al. 2026, *Chinese Journal of Aeronautics*, 10.1016/j.cja.2026.104600

### How to explain it, step by step

1. **The paper.** This paper is by Wei and others from Beihang University, in the Chinese Journal of Aeronautics, 2026.
2. **The idea.** In raw sensor data a fault is hidden, because climb and weather change the readings much more. So do not look at the raw data. Compare with a healthy copy of the same flight and look only at the difference, the residual.
3. **What they did (follow the drawing).** They simulate a small Cessna with a piston engine. Every flight runs twice, once with one of 19 faults and once healthy. They subtract the two. The residual goes into a 1D-CNN that names the fault, and an LLM writes the report from the result and a fault knowledge base.
4. **What came out (point at the chart).** With raw data the F1 score is 0.91, with residuals 0.96. And they tested 24 combinations: changing the input moves the score about five times more than changing the network. So the good reference is more important than the model.
5. **Weak point.** Everything is simulated, also the test. And we read the manuscript version.
6. **Why it matters for ANUMAAN.** It is relevant because they have exactly our situation: a light aircraft, a piston engine and no recordings of broken engines.
7. **What we took.** We took the residual as the basis of the whole system. After the twin, every step in ANUMAAN sees only measured minus healthy.

### What is written on the slide

| Part of the slide | Text |
|---|---|
| The problem | Real fault data of light aircraft is rare. Can a digital twin create the data and also help with the diagnosis? |
| Drawing | Flight with fault (19 engine faults) → Same flight, healthy (the digital twin) → Residual (the difference) → 1D-CNN (names the fault) → LLM (writes the report) |
| Chart: Score for naming the right fault (1.0 is perfect) | Raw sensor data: **0.91**, Residuals: **0.96**. *1.0 would mean that every fault is named correctly.* |
| Central idea | They fly a simulated light aircraft twice: once with a fault, once healthy. The difference between the two flights, the residual, goes into a small neural network (1D-CNN) that names one of 19 faults, for example in cooling or lubrication. A language model then writes the report. |
| What came out | Residuals clearly beat raw sensor data. And the choice of input mattered about five times more than the choice of network. Even a simple model did well when it got the residuals. |
| Weak point | Everything is simulated. We read the manuscript version of this paper. |
| Why it is relevant for us | They have the same problem as we do: a light aircraft with a piston engine, and no recordings of broken engines. |
| What we took from it | We work with the residual too. In ANUMAAN every step after the twin sees only the difference between measured and healthy. |

Terms, technical details and likely questions: [02_Wei2026_Twin_Diagnosis](Paper_Notes/02_Wei2026_Twin_Diagnosis.md)

---

## Slide 10: Paper 3, Virtual sensors

**Virtual sensing-enabled digital twin framework for real-time monitoring of nuclear systems leveraging deep neural operators**  
Hossain et al. 2025, *npj Materials Degradation*, 10.1038/s41529-025-00557-y

### How to explain it, step by step

1. **The paper.** This paper is by Hossain and others from the University of Illinois, in npj Materials Degradation, 2025.
2. **The idea.** Some places are too hot or too radioactive for a sensor. So let a neural network calculate the value there. They call it a virtual sensor.
3. **What they did (follow the drawing).** The example is the hot pipe of a nuclear reactor. They run 5,000 flow simulations and train a DeepONet. That is a network that learns an operator: one part reads the condition, here the speed at the inlet, the other part reads the position in the pipe. Together they give the value at any point.
4. **What came out (point at the chart).** One physics simulation takes 200 seconds. The network needs 0.14 seconds, so it is more than a thousand times faster and can run live inside a digital twin. The pressure is about 2 percent off, turbulence about 10 percent.
5. **Weak point.** It was trained and tested only on simulated data.
6. **Why it matters for ANUMAAN.** For us it is relevant because the pressure inside each cylinder would tell us a lot, but nobody installs such a sensor in every cylinder of a UAV engine.
7. **What we took.** We took the idea of virtual sensors. Ours are physics formulas and not a neural network. We calculate the peak cylinder pressure and the oil film thickness, and the app marks them as estimates.

### What is written on the slide

| Part of the slide | Text |
|---|---|
| The problem | Some places are too hot or too hard to reach for a sensor. Can AI estimate the value there? |
| Drawing | Operating conditions (speed at the inlet) → DeepONet (learned from physics) → Virtual sensor (value at every point) → Digital twin (live monitoring) |
| Chart: Seconds for one answer | Physics simulation: **200 s**, Neural network: **0.14 s**. *The network answers more than 1,000 times faster.* |
| Central idea | A deep operator network (DeepONet) learns from physics simulations how pressure and flow behave inside a hot reactor pipe. After training it only needs the operating conditions, and it returns the values for every point of the pipe. |
| What came out | The answer comes in a fraction of a second instead of minutes. So the network can run live inside a digital twin and act as a sensor in a place where a real one would not survive. |
| Weak point | It was trained and tested on simulated data. Turbulence was harder to predict than pressure. |
| Why it is relevant for us | The pressure inside each cylinder would tell us a lot, but nobody installs a pressure sensor in every cylinder of a UAV engine. |
| What we took from it | The idea of virtual sensors. Our twin calculates peak cylinder pressure and oil film thickness, and the app always marks them as estimates. |

Terms, technical details and likely questions: [03_Hossain2025_Virtual_Sensors](Paper_Notes/03_Hossain2025_Virtual_Sensors.md)

---

## Slide 11: Paper 4, From simulation to reality

**Magnetic control of tokamak plasmas through deep reinforcement learning**  
Degrave et al. 2022, *Nature*, 10.1038/s41586-021-04301-9

### How to explain it, step by step

1. **The paper.** This one is by Degrave, Felici and others, from Google DeepMind and EPFL in Switzerland, in Nature 2022.
2. **The idea.** A fusion reactor holds extremely hot plasma with magnets. You cannot let an AI practise on it. So let it practise in a simulator and then use it on the real machine without retraining. That is called zero-shot transfer.
3. **What they did (follow the drawing).** They use reinforcement learning with an actor and a critic. The reward says which shape the plasma should have. And this is the key: the simulator also copies the sensors, their noise and the delays, and it varies unknown parameters, so the policy becomes robust. The actor is a small network that controls 19 magnet coils ten thousand times per second.
4. **What came out (point at the chart).** It worked on the real reactor at the first try, with many different plasma shapes. It even held two separate plasmas at the same time.
5. **Weak point.** It needed an excellent simulator, and a reactor is a very different machine from an engine.
6. **Why it matters for ANUMAAN.** For us it is relevant because we cannot break real engines either. Our faults also come from a simulator, and the big question is whether this works on a real machine.
7. **What we took.** We took the lesson about the simulator: it has to copy the sensors and not only the machine. Ours adds sensor noise and makes every engine a little different. And we check the result on real NASA flights. We do not use reinforcement learning.

### What is written on the slide

| Part of the slide | Text |
|---|---|
| The problem | An AI that learned only in a simulator usually fails in the real world. Can this gap be closed? |
| Drawing | Simulator (practise safely) → Reward (right plasma shape) → Trained network (controls the magnets) → Real reactor (no retraining) |
| Central idea | They use reinforcement learning. The AI practises in a simulator of the reactor and gets a reward when the plasma has the right shape. The simulator also copies sensors, magnets and delays. After training, the network goes straight to the real reactor. |
| What came out | It controlled real plasma without any retraining, in many different shapes. It even held two separate plasmas in the reactor at the same time. This is called zero-shot transfer from simulation to reality. |
| Weak point | It needed an excellent simulator, and a reactor is a very different machine. |
| Why it is relevant for us | We cannot break real engines to train an AI, so our faults also come from a simulator. The big question is whether this can work on a real machine. |
| What we took from it | Our simulator also copies the sensors and not only the engine. It adds sensor noise and small differences between engines, and we check the result on real NASA flights. |

Terms, technical details and likely questions: [04_Degrave2022_Sim_To_Real](Paper_Notes/04_Degrave2022_Sim_To_Real.md)

---

## Slide 12: Paper 5, The brain of a fruit fly

**A neural data structure for novelty detection**  
Dasgupta et al. 2018, *Proceedings of the National Academy of Sciences*, 10.1073/pnas.1814448115

### How to explain it, step by step

1. **The paper.** This paper is by Dasgupta, Sheehan, Stevens and Navlakha, in PNAS 2018. It is about the brain of a fruit fly.
2. **The idea.** A fly knows at once if a smell is new. The authors show that its brain works like a Bloom filter, the data structure that answers: have I seen this before?
3. **What they did (follow the drawing).** A smell activates about 50 neurons. They are connected at random to 2,000 others, so it is a random projection into a higher dimension. Then only the strongest 5 percent stay active. This sparse code is the fingerprint. Every cell that was active before gives a weaker answer the next time. So a known smell gives a weak response and a new one a strong response.
4. **What came out (point at the chart).** The model fits the measured reactions of real flies, and as an algorithm it was better than older filters. The chart is our own result: with the original idea we noticed 9 percent of the faulty readings in our simulator, with our change 41 percent.
5. **Weak point.** The fingerprint ignores how strong the signal is. For an engine that is bad, because a small deviation is noise and a big one is a fault.
6. **Why it matters for ANUMAAN.** It is relevant because our question is the same: is this pattern familiar or new? And it needs no training with faults, which we do not have.
7. **What we took.** We took FlyHash as one of our detectors and added the size of the deviation. It is now as good as the Mahalanobis distance, not better. We say that honestly.

### What is written on the slide

| Part of the slide | Text |
|---|---|
| The problem | A fruit fly has a tiny brain, yet it knows at once if a smell is new. How does it do that, and can we copy it? |
| Drawing | Smell (50 neurons) → Spread out (2,000 neurons, random) → Fingerprint (strongest 5 %) → Seen before? (compare with memory) → New! (strong response) |
| Chart: Faults caught by our own version (in our simulator) | Original fly idea: **9 %**, With size added: **41 %**. *41 % means: 41 of 100 faulty readings were noticed.* |
| Central idea | A smell activates about 50 neurons. They are connected at random to about 2,000 others, and only the strongest 5 % stay active. This pattern is the fingerprint of the smell. If the fly has met it before, the response is weak. If it is new, the response is strong. |
| What came out | The model matched recorded brain responses of real flies. As an algorithm, this fly Bloom filter also beat earlier filters on several data sets, and no network has to be trained. |
| Weak point | The fingerprint ignores how strong the signal is, and nobody had tried it on engines. |
| Why it is relevant for us | Our engine asks the same question: is this pattern familiar, or have we never seen it? And we have too few faults to train a big network. |
| What we took from it | FlyHash is one of the detectors in our system. We added the size of the deviation to the fingerprint, because a growing fault keeps the same pattern. It now finds about as many faults as a standard statistical method. |

Terms, technical details and likely questions: [05_Dasgupta2018_Fruit_Fly_Memory](Paper_Notes/05_Dasgupta2018_Fruit_Fly_Memory.md)

---

## Slide 13: Comparing the Five Papers

| Paper | AI method | Data | Real machine? | What we took |
|---|---|---|---|---|
| Kapteyn et al. 2021 | Probabilistic graphical model | UAV wing | Yes, damage simulated | One twin per engine |
| Wei et al. 2026 | Residuals, CNN and an LLM report | Simulated light aircraft | No | Compare with healthy |
| Hossain et al. 2025 | Deep operator network | Reactor simulations | No | Virtual sensors |
| Degrave et al. 2022 | Reinforcement learning | Simulator, then reactor | Yes, without retraining | Learn in simulation |
| Dasgupta et al. 2018 | Hashing like the fly brain | Fly recordings, data sets | Biology | Memory for patterns |

**Say it like this**

> Here are the five papers side by side. The most important column is the last one: what we took from each of them for ANUMAAN.

---

## Slide 14: We Also Used

- **Vaxenburg et al. 2025:** Janelia and Google DeepMind rebuilt a complete fruit fly in a physics simulator. Neural networks control it, so it walks and flies like a real one. *What we took:* It gave us the idea to look at the fly. We use one small part of its brain, the way it recognizes smells.
- **Reis and Reis 2025:** UAV telemetry often arrives late or with gaps. They rebuild it with B-splines and detect faults on a Raspberry Pi in less than a twentieth of a second. *What we took:* We also estimate missing readings, but we mark them as estimated, so nobody takes them for real measurements.
- **Wu et al. 2025:** A digital twin of a jet engine. A Transformer predicts its condition, and a 3D engine changes colour to show it. *What we took:* Our 3D engine works the same way: the part that causes the problem lights up.

More about these three: [06_Further_Papers](Paper_Notes/06_Further_Papers.md)

**Say it like this**

> We also used three more papers. I will say one sentence about each: what it is and what we took from it.

---

## Slide 15: Problem Statement

**Say it like this**

> This is the official problem statement from DRDO, number 26054 in the Smart India Hackathon. The title says it all: an AI-enabled real-time digital twin for health monitoring, fault prediction and mission reliability of aero piston engines in MALE UAVs. What is at stake: an engine failure can mean mission abort or the loss of the aircraft. Where today's systems fail: they use fixed thresholds and react only after the abnormality has occurred. And DRDO asks for an indigenous digital twin that mirrors the real engine and works with ground control stations. The six boxes below are what the system must be able to do.

**What the terms on this slide mean**

| On the slide | Meaning |
|---|---|
| DRDO | Defence Research and Development Organisation of India |
| Threshold-based | one fixed limit per reading |
| Indigenous | developed in India |
| Ground control station | the place from which a UAV is operated |
| Replay | play a recorded flight again for the analysis |

**Questions that may come**

- **Do you fulfil all six?** Yes, as a research prototype: all six run in the application. The quality has been tested mostly in simulation.

---

## Slide 16: Objectives and Scope

**Say it like this**

> We had four objectives: know what is normal, notice problems early with few false alarms, explain the cause with evidence, and help the operator to decide. On the left is what ANUMAAN covers, on the right what it does not cover. It only gives advice and never controls the engine. It is not certified for flight. And we have not connected a physical engine yet.

**What the terms on this slide mean**

| On the slide | Meaning |
|---|---|
| Certification | official proof that software may be used in an aircraft, for example after the standard DO-178C. We do not have it |

**Questions that may come**

- **Why does it not control the engine?** A wrong command could cause the accident that we want to prevent. A person decides.

---

## Slide 17: How We Built It

**Say it like this**

> This is the order in which we worked. We read papers. We built five engines as a physics simulator, because nobody can give us real engines with faults. Then the twin, then the AI on top, then the application, and then the tests. Below are three rules that keep the tests fair. The AI never sees which fault was started, and an automatic test checks this. Engines used for the test were never used for learning. And every engine limit has a source.

**What the terms on this slide mean**

| On the slide | Meaning |
|---|---|
| Physics model | equations for air, fuel, combustion, heat, oil and the propeller, calculated in small time steps |
| The AI never sees the answer | no label leakage: the simulator writes the injected fault into a separate record that the monitoring code cannot import |
| Unseen engines | every simulated engine is a little different (volumetric efficiency, friction, sensor noise). Training and test use different ones |
| Every number has a source | each value in the configuration carries a label such as MANUAL, PUBLIC or ASSUMED |

**Questions that may come**

- **Isn't it easy to detect faults that you simulated yourself?** Easier than reality, yes. That is why we also ran it on real NASA flights, and there it was less good.

---

## Slide 18: System Architecture

**Say it like this**

> Read it from top to bottom. On top is where the data comes from: our simulator with five engines, recorded flights, for example from NASA, or a live engine through its data cable. All of them deliver the same readings. Then five steps run, always in this order. The digital twin calculates what healthy looks like. Anomaly detection asks if the difference is unusual. It checks every second and raises the main alarm if 3 of the last 5 checks are unusual. Fault diagnosis ranks all known faults with Bayes and checks if it is only a wrong sensor. Then we calculate how long we have. And at the end we simulate the mission 4,000 times and give one status from GO to NO-GO. The server sends the result to all screens 20 times per second. Everything on this slide really runs.

**What the terms on this slide mean**

| On the slide | Meaning |
|---|---|
| Every term | is explained in detail in Shared/Study_Guide/02_System_Architecture_Explained.md |
| Mahalanobis distance | distance from the healthy data that takes the correlation between the readings into account |
| FlyHash | sparse random code inspired by the fruit fly |
| Autoencoder | 13 values through a bottleneck of 4. Bad reconstruction means unknown pattern |
| CUSUM | cumulative sum of small deviations, finds slow drift |
| Bayesian ranking | posterior ∝ prior × likelihood for each fault pattern |
| Boosted trees | gradient boosting for the remaining life |
| Monte Carlo | 4,000 random runs of the rest of the mission |
| RAG | the assistant retrieves the live state and manual passages before the LLM answers |
| WebSocket | open connection, the server pushes new data |

**Questions that may come**

- **Where is the deep learning?** The autoencoder is a small neural network, the embeddings and the LLM are large ones. The rest is physics, statistics and trees on purpose: little data, a small server, and results that can be explained.
- **Is this agentic AI?** Only the assistant: the LLM can call functions, for example to look up the history of a reading. It can read but not control.

---

## Slide 19: My Part: Digital Twin and Fly-Inspired AI

**Say it like this**

> My part is the first step: the digital twin. First, the sensor check removes readings that are stuck, missing, noisy or impossible. Then the physics twin calculates what a healthy engine would show at this altitude, power and temperature. The Kalman filter estimates values that nobody can measure, for example how well the cooling of a cylinder works. Virtual sensors calculate the peak cylinder pressure and the oil film thickness. And FlyHash stores the healthy patterns as sparse codes and checks if a new pattern is known. The result is the residual for every reading. All other parts work with it.

**What the terms on this slide mean**

| On the slide | Meaning |
|---|---|
| Sensor check | five tests per reading and second: missing, out of range, too fast, frozen, noisy. After 30 clean seconds the sensor is trusted again |
| Physics twin | inputs: power lever, speed, altitude, air temperature, airspeed. It solves air flow, combustion and heat balances. The heat model has memory, so the twin heats up as slowly as real metal and oil |
| Calibration | from about 15 minutes of healthy running, a ridge regression learns the small offset of this engine and the noise σ of every reading. Then z = (measured − expected) / σ |
| Kalman filter (UKF) | state: head temperatures, coolant, oil and one cooling factor per cylinder, radiator and oil cooler. Predict with the heat model, correct with the measurement. Unscented means: it sends a set of sigma points through the nonlinear model |
| Virtual sensors | closed formulas, for example compression p·CRⁿ plus the heat of the burnt fuel. Marked as estimates |
| FlyHash | 13 whitened values plus 13 constants → 520 cells with 6 random inputs each → the 26 strongest stay on → how rare is this pattern in healthy data? |

**Questions that may come**

- **What is the difference between the twin and the Kalman filter?** The twin calculates the expected reading for the comparison. The filter follows the real engine and estimates hidden values such as the cooling. In our coolant loss test the cooling factor of cylinder 1 went from 1.0 to 0.58 within five minutes.
- **How exact is the twin?** For a healthy simulated Rotax 912 the head temperature differs by less than 1 °C.

---

## Slide 20: One Fault in Our Application

**Say it like this**

> This is our example again, now in our own application. We started a loss of coolant in the simulator. The system was not told. On the left, the parts that belong to the fault light up in 3D. On the right you see why: all three detectors are above their limit, and coolant loss is first on the list with 100 percent. The second opinion from the fly-inspired memory agrees.

**What the terms on this slide mean**

| On the slide | Meaning |
|---|---|
| 2.96x threshold | the score is almost three times the alarm limit |
| Fly Bloom | the name of the FlyHash detector in the app |
| Max Abs Z | the largest single deviation in standard deviations |
| cht_1 (10.00σ) | head temperature of cylinder 1 is at least 10 standard deviations too high (the display stops at 10) |
| F20 | number of the fault coolant loss in our list of 37 engine faults |
| est. severity 1.15 | the fault is about as strong as the full-strength pattern (1.0) |

**Questions that may come**

- **Is it live?** Yes, open www.midnight-ciphers.in and start a fault. It runs 20 times faster than real time.

---

## Slide 21: One Fault in Our Application (continued)

**Say it like this**

> This is what the operator sees. The status is CAUTION. They can ask the assistant in normal language: what is wrong and what should I do? It answers: we have a coolant loss, reduce power and land before the limit is reached. On the right you see the time: about 51 minutes until the coolant limit of 120 degrees. The planned mission of 18 hours cannot be finished without reaching a limit, so the chance is 0 percent. And the workshop already has a work order.

**What the terms on this slide mean**

| On the slide | Meaning |
|---|---|
| 42 to 60 min | the range of the forecast. The single value is 51 minutes |
| 34 h (8 to 61 h, 95 % band) | remaining life because of wear, if the coolant loss is repaired first |
| 7.7x normal | cylinder head 1 is being used up 7.7 times as fast as in a healthy engine |
| 0 % | share of the 4,000 simulated missions that end without reaching a limit |
| ATA 75 | chapter number of the aviation standard for maintenance documents |
| Sign off | the technician confirms the repair. Then the fly-inspired memory learns this case |

**Questions that may come**

- **Why 51 minutes and not less?** The coolant heats up slowly. The time is calculated from the trend of the difference and changes with the power setting.

---

## Slide 22: Results

**Say it like this**

> Four questions and honest answers. First, false alarms. We ran 17 hours of real NASA flights with a healthy engine through the system. The main alarm was silent 99.8 percent of the time and came 5 times by mistake. The slow drift warning came 9 times. Our target is one in ten hours. Second, the right fault. We started 284 faults in simulated engines that the system had never seen. The first guess was right in 221 cases, and in 246 the right fault was among the first three. Third, remaining life. The true value was inside our range in 94 to 97 out of 100 checks, but the ranges are still wide. Fourth, another machine. On recordings of a real ship engine the system was too sure of itself: 93 percent sure, 57 percent right. So before real use it needs data of real faults.

**What the terms on this slide mean**

| On the slide | Meaning |
|---|---|
| NASA flights | from the ACES project: an unmanned aircraft with a modified Rotax 914. 17.1 hours on 7 days that were not used for the calibration |
| 99.8 % silent | the main alarm was active in 0.17 % of the time |
| 284 faults | 142 cases in two flight conditions, all five engines |
| 94 to 97 out of 100 | the value depends on the engine type. The target is 95 |
| Ship engine | a public data set of a real three-cylinder marine diesel with four real faults, 13 runs. We tested our detectors and the ranking method on it at engine loads they had not seen |

**Questions that may come**

- **Only 78 % first guess?** 221 of 284. Some faults look almost the same, for example coolant loss and a blocked radiator. Then the right one is usually second. That is why we show a list.
- **Why does it work worse on real data?** Our fault patterns come from the simulator. Real sensors and engines behave a little differently. This is the sim-to-real gap.
- **Did you tune it on the NASA flights?** We looked at them while improving the software, so they are not completely untouched. We say that openly.

---

## Slide 23: Feasibility and Tech Stack

**Say it like this**

> Is it feasible? Technically it runs live today with five engines and needs only 200 megabytes of memory. Financially, everything is open source and runs on a free cloud server. In operation you only need a browser, and a new engine is a new data file. Below you see the stack: Python with NumPy, SciPy and scikit-learn for the engine and the AI, FastAPI and WebSocket for the server, React and Three.js for the screens, and an LLM with RAG and function calling for the assistant.

**What the terms on this slide mean**

| On the slide | Meaning |
|---|---|
| FastAPI | Python framework for APIs |
| Docker | container with the program and all libraries |
| React, TypeScript | web interface |
| Three.js | 3D graphics in the browser (WebGL) |
| Gemini / Ollama | LLM in the cloud / LLM on the own computer, for sensitive data |
| Function calling | the LLM asks our server for data, for example the history of a reading |

**Questions that may come**

- **Why no PyTorch?** Our models are small. scikit-learn is enough, starts fast and needs little memory.
- **What happens without internet?** The monitoring runs on the server without an LLM. The assistant can use a local model or answers with a fixed text from the live data.

---

## Slide 24: Limits and Next Steps

**Say it like this**

> Here are the limits. It has not been connected to a real UAV engine yet. The fault results come from our simulator, because real fault recordings of these engines are not public. On real NASA flights the main alarm came 5 times by mistake in 17 hours. It was silent 99.8 percent of the time, and our target is one in ten hours. And some engine data is not public, so we had to assume it. On the right you see how we want to continue. The most important step is the first one: healthy flights of one real engine.

**What the terms on this slide mean**

| On the slide | Meaning |
|---|---|
| Only listen | shadow mode: the system runs next to the real operation, but nobody acts on its advice |
| Correct how sure the system is | confidence calibration: 90 % sure should mean right in 90 % of the cases |
| Light version on board | edge deployment on a small computer in the aircraft |

**Questions that may come**

- **How long until it can be used?** We cannot say a date. The order is clear: healthy recordings, shadow mode, confirmed faults, then certification.

---

## Slide 25: Conclusion

**Say it like this**

> Let us go back to our UAV that climbs and gets hotter. A fixed limit reacts late and does not say what is wrong. The papers showed that AI has a method for every step of this decision. But they also showed that results fall on new data. One detector had an F1 score of 0.99 in simulation and 0.86 on real flights. And none of our 20 main papers tests the whole path. ANUMAAN connects all steps in one running system. In our simulator the first guess was right for 221 of 284 faults. On 17 hours of real NASA flights with a healthy engine there were 5 false alarms, and the system was silent 99.8 percent of the time. The next step is a real UAV engine: record healthy flights, calibrate the twin with them, and compare our warnings with what the workshop finds.
>
> IF YOU HAND OVER TO THE NEXT SPEAKER: So now we know what a healthy engine should look like, and we have the difference. But small differences are normal. When should we really worry? Prasad will take that.

**Questions that may come**

- **What is new in your work?** Not the single methods, they are known. New is the complete chain for UAV piston engines in one running system: physics twin, detection, diagnosis, remaining life and mission decision, with honest tests.

---

## Slide 26: References

**Say it like this**

> These are the sources of my part. The numbers follow the order in this presentation. The survey paper has its own numbering.
