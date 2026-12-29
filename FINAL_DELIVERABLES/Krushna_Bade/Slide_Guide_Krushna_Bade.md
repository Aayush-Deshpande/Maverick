# Slide guide: Krushna Bade

How to explain every slide of [your presentation](Seminar_Presentation_Krushna_Bade.pptx). The same text is in the speaker notes of the PowerPoint file.

**How to use it.** Do not learn it by heart. Read the part *Say it like this* two or three times and then say it in your own words. For a paper slide, always keep the same order: whose paper it is, the idea, what they did, what came out, the weak point, why it matters for ANUMAAN, what we took.

**Your part:** Fault Diagnosis and AI Assistant (M3). **Your question:** What is the cause, and can we trust the explanation?

**Time:** 26 slides are too many for a short talk. Slides 8 to 12 and 19 are yours alone, everything else is the same for all four. If you present together, each shared slide is shown only once.

---

## Slide 1: Title

**Say it like this**

> Good morning. I am Krushna Bade. Our group built ANUMAAN, a digital twin that watches the piston engine of a UAV. My part is fault diagnosis and the AI assistant.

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

> We divided the work along the way that a reading takes through the system. Aayush answers: what does healthy look like? Prasad: is the difference real, and when do we raise an alarm? Krushna: what is the cause? And Suyash: how long do we have, and what should we do? Each of us studied the papers for one step. I am responsible for fault diagnosis and the AI assistant.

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

## Slide 8: Paper 1, Sensor fault or engine fault?

**Retrospective Detection and Temporal Localization of Sensor-Fault and Valve-Sticking Signatures in Piston Aircraft Flight Logs**  
Phoulady and Phoulady 2026, *IEEE Access*, 10.1109/access.2026.3715214

### How to explain it, step by step

1. **The paper.** This paper is by Phoulady and Phoulady, in IEEE Access, 2026.
2. **The idea.** A strange temperature can mean a broken sensor or a sticking valve. Both look similar in the data. Can a network tell them apart, and say exactly when it happened?
3. **What they did (follow the drawing).** They start with more than 30,000 real flight logs of piston aircraft. Three simple rules filter out 501 suspicious flights. A trained person marks the exact seconds. Then a TCN and a U-Net learn to label every single second as normal, sensor fault or sticking valve. So it is segmentation, like in medical images, but over time.
4. **What came out (point at the chart).** Counted by second the F1 score is 0.93. Counted by complete events it is only 0.69, because the network cuts one long event into several pieces.
5. **Weak point.** One person made the labels, and no repair record confirms them.
6. **Why it matters for ANUMAAN.** It is relevant because this is our first question too: is the engine sick, or is the sensor lying?
7. **What we took.** We took this order. First the sensor check removes clearly broken sensors. And when the system ranks the causes, a wrong sensor is always one of them.

### What is written on the slide

| Part of the slide | Text |
|---|---|
| The problem | A strange temperature can mean a broken sensor or a sticking valve. Both look similar. How do you tell them apart? |
| Drawing | 30,000 flight logs (real piston aircraft) → Simple rules (find strange flights) → Expert (marks the seconds) → TCN and U-Net (learn the labels) → Sensor or valve? (for every second) |
| Chart: Score of the best network (1.0 is perfect) | Counted by second: **0.93**, Counted by event: **0.69**. *One event is one complete problem, from its first to its last second.* |
| Central idea | Simple rules search more than 30,000 real flight logs for suspicious flights. A trained person marks the exact seconds of the problem. Neural networks then learn to label every second as normal, sensor fault or sticking valve. |
| What came out | The network finds the right seconds very well. But it often cuts one long event into several pieces, so the score drops when complete events are counted. |
| Weak point | One person made the labels, and no repair record confirms them. |
| Why it is relevant for us | In our example a temperature rises. The first question is always the same: is the engine sick, or is the sensor lying? |
| What we took from it | Our system checks the sensors first. When it lists the possible causes, a wrong sensor is always one of them. |

Terms, technical details and likely questions: [01_Phoulady2026_Sensor_Or_Valve](Paper_Notes/01_Phoulady2026_Sensor_Or_Valve.md)

---

## Slide 9: Paper 2, Real faults, very little data

**Research on a Small-Sample Fault Diagnosis Method for UAV Engines Based on an MSSST and ACS-BPNN Optimized Deep Convolutional Network**  
Li et al. 2024, *Processes*, 10.3390/pr12020367

### How to explain it, step by step

1. **The paper.** This paper is by Li and others from the Army Engineering University in China, in Processes, 2024.
2. **The idea.** Deep learning needs thousands of examples, but nobody has thousands of broken UAV engines. So use transfer learning: take a network that already knows images and teach it only the last step.
3. **What they did (follow the drawing).** They broke a real UAV engine on purpose. You see it in the photos: an injector and an ignition cable are unplugged. They record the vibration and turn it into a time-frequency image. ResNet-18, pretrained on ImageNet, reads the image. All convolution layers are frozen, only the last layer is trained.
4. **What came out (point at the chart).** The network named the engine state correctly in 97 percent of the cases, healthy or one of four faults, with only 35 training images per state.
5. **Weak point.** The test had only five images per state, from the same recording and the same engine.
6. **Why it matters for ANUMAAN.** It is relevant because it is one of very few studies with real faults on a real UAV piston engine.
7. **What we took.** We took the lesson that little fault data can be enough if you bring knowledge from somewhere else. For them it is ImageNet. For us it is physics: our simulator gives the pattern of every fault.

### What is written on the slide

| Part of the slide | Text |
|---|---|
| The problem | Deep learning needs thousands of examples. Nobody has thousands of broken UAV engines. |
| Drawing | Break it on purpose (real UAV engine) → Vibration (becomes an image) → ResNet-18 (already knows photos) → Name the fault (healthy or one of 4 faults) |
| Photo | From the paper |
| Central idea | They broke a real UAV engine on purpose, for example by unplugging an injector. The vibration becomes an image, and ResNet-18, a network that already knows millions of photos, learns to read it. Only its last layer is trained again. This is transfer learning. |
| What came out | The network named the engine state correctly in 97 % of cases, although there were only a few examples of each fault. |
| Weak point | The test was tiny and came from the same engine. |
| Why it is relevant for us | It is one of very few studies with real faults on a real UAV piston engine. |
| What we took from it | A model can learn a fault from very few examples. We have no recordings of a broken engine, so we create the fault patterns in our simulator. |

Terms, technical details and likely questions: [02_Li2024_UAV_Engine_Transfer](Paper_Notes/02_Li2024_UAV_Engine_Transfer.md)

---

## Slide 10: Paper 3, Learning from simulated faults

**Data-driven torsional vibration-based fault diagnosis of large internal combustion engines without real fault data**  
Karhinen et al. 2026, *Engineering Applications of Artificial Intelligence*, 10.1016/j.engappai.2025.113342

### How to explain it, step by step

1. **The paper.** This paper is by Karhinen and others from Aalto University and the engine maker Wärtsilä, in Engineering Applications of Artificial Intelligence, 2026.
2. **The idea.** You cannot destroy a big engine again and again to collect data. So learn the faults in a simulation and then close the gap to the real engine.
3. **What they did (follow the drawing).** The engine is a real gas engine with 20 cylinders. They simulate misfire, knocking and overpressure in every cylinder and train a CNN with only one sensor, the speed of the flywheel. Then they close the gap step by step: normalization and noise, and then recordings of the real healthy engine in the training.
4. **What came out (point at the chart).** Read the bars from top to bottom. Only simulation: 58 percent, and guessing would give 50. With normalization and noise: 92. With healthy real data: 100 percent.
5. **Weak point.** Only one real fault was available, a misfire in one cylinder.
6. **Why it matters for ANUMAAN.** It is relevant because it is exactly our plan: faults from a simulator, then a real engine.
7. **What we took.** We took our next step from it. We need healthy recordings of one real UAV engine. They are easy to get, because every normal flight produces them.

### What is written on the slide

| Part of the slide | Text |
|---|---|
| The problem | You cannot destroy a big engine just to collect data. Can AI learn from simulated faults instead? |
| Drawing | Simulated faults (from a physics model) → CNN (one sensor is enough) → Add noise (and normalize) → Add healthy data (of the real engine) → Real engine (20 cylinders) |
| Chart: Fault detected on the real engine | Simulation only: **58 %**, Plus noise: **92 %**, Plus healthy data: **100 %**. *The answer is only healthy or faulty, so guessing would give 50 %.* |
| Central idea | A physics model simulates faults of a large gas engine, and a CNN learns from them. Then they close the gap to reality step by step: first with normalization and noise, then by adding recordings of the real, healthy engine. |
| What came out | Straight from the simulator the network was almost guessing on the real engine. With the healthy recordings it detected the real fault every time. |
| Weak point | Only one real fault was available, a misfire in one cylinder. |
| Why it is relevant for us | We have the same plan: learn the faults in a simulation, then use the system on a real engine. |
| What we took from it | Our next step: record healthy flights of one real engine and add them to our simulated data. Healthy data is easy to get, because every normal flight produces it. |

Terms, technical details and likely questions: [03_Karhinen2026_Sim_To_Real_Engine](Paper_Notes/03_Karhinen2026_Sim_To_Real_Engine.md)

---

## Slide 11: Paper 4, AI assistant with document search

**An intelligent guided troubleshooting method for aircraft based on HybirdRAG**  
Xie et al. 2025, *Scientific Reports*, 10.1038/s41598-025-02643-2

### How to explain it, step by step

1. **The paper.** This paper is by Xie and others, in Scientific Reports, 2025.
2. **The idea.** An LLM can hallucinate, and in aircraft repair that is dangerous. So use RAG, but with better retrieval than only vector search.
3. **What they did (follow the drawing).** For every question they search in three ways: vector search for the meaning, BM25 for exact words like fault codes, and a knowledge graph that links faults and causes. A reranker, a cross-encoder, sorts the results. The best ten passages go into the prompt, and the LLM may answer only from them.
4. **What came out (point at the chart).** With normal vector RAG the hallucination rate was 35 percent, with HybridRAG 17. The rate is an average over 100 questions, scored by an LLM as a judge.
5. **Weak point.** 17 percent is still too much for aircraft repair, and it needs strong hardware.
6. **Why it matters for ANUMAAN.** It is relevant because a technician will ask our system questions too, and an invented repair step would be dangerous.
7. **What we took.** Our assistant is also a RAG system. In every prompt it gets the live state of the engine and the best passages from the manuals by semantic search. We do not use a knowledge graph, because our fault list already links each fault with its cause and repair.

### What is written on the slide

| Part of the slide | Text |
|---|---|
| The problem | An LLM can sound convincing and still invent facts. In aircraft repair that is dangerous. |
| Drawing | Question (from the technician) → Three searches (vector, keyword, graph) → Best passages (after reranking) → Language model (uses only these) → Answer (with a source) |
| Chart: Hallucination rate (lower is better) | Normal RAG: **35 %**, HybridRAG: **17 %**. *Average score for 100 questions. An LLM judge compared each answer with the right one.* |
| Central idea | HybridRAG gives the LLM an open-book exam. For each question it combines vector search, keyword search and a knowledge graph that links faults and causes. The LLM may answer only from the retrieved passages. |
| What came out | The answers got better, and hallucinations were cut in half compared with normal RAG. |
| Weak point | 17 % is still too much to trust it blindly in aircraft repair. |
| Why it is relevant for us | A technician will ask our system questions too. An invented repair step would be dangerous. |
| What we took from it | Our assistant is also a RAG system. Before it answers, it gets the live engine state and the best passages from the manuals by semantic search. |

Terms, technical details and likely questions: [04_Xie2025_HybridRAG](Paper_Notes/04_Xie2025_HybridRAG.md)

---

## Slide 12: Paper 5, Checking reports written by AI

**Bearing Fault Diagnosis with Tool-Augmented LLM Agents: A Rule-Verified Multi-Agent System for Collaborative Manufacturing**  
Fahim et al. 2026, *Information*, 10.3390/info17121197

### How to explain it, step by step

1. **The paper.** This paper is by Fahim and others from the University of Texas at El Paso, in Information, 2026.
2. **The idea.** Everybody builds LLM agents, but are they better than simple rules, and is what they write true? That is what they tested.
3. **What they did (follow the drawing).** Five agents with one LLM diagnose bearings. They call seven real tools, for example for the frequency spectrum and a CNN. But a fixed rule verifies every fault claim, and unclear cases go to a technician. Afterwards the authors check the statements in the reports against the tool results.
4. **What came out (point at the chart).** The rules alone found the right place in 66 percent of the cases, with the agents 67. So the agents add almost nothing. And now the surprise: nearly all quoted numbers were right, but 79 of 100 reports had a false statement. The report quotes the number correctly and then interprets it wrongly.
5. **Weak point.** It is about bearings, with one small LLM and without real technicians.
6. **Why it matters for ANUMAAN.** It is relevant because we also use an LLM. This paper shows which part of the work we should not give to it.
7. **What we took.** We took the division of work: statistics and fixed rules decide, the LLM explains. Before an answer is shown, its numbers are checked against the live data. That check compares numbers and not meanings, so the diagnosis never comes from the LLM.

### What is written on the slide

| Part of the slide | Text |
|---|---|
| The problem | AI agents write very convincing diagnosis reports. But is what they write true? |
| Drawing | Vibration (of a bearing) → LLM agents (call real tools) → Fixed rules (check the fault) → Report (is it true?) → Technician (unclear cases) |
| Chart: Correct diagnoses | Rules alone: **66 %**, Rules plus AI agents: **67 %**. *The AI agents solved only about one more case in 100.* |
| Central idea | Several LLM agents study the vibration of a bearing. They can call real analysis tools. Fixed rules check every fault they claim, and unclear cases go to a technician. Then the authors check whether the written reports are true. |
| What came out | The agents were hardly better than the simple rules alone. Nearly every number in the reports was right, and still 79 of 100 reports contained a false statement. |
| Weak point | Bearings, not engines, and no test with real technicians. |
| Why it is relevant for us | We also use an LLM in our project. This paper shows which part of the work we should not give to it. |
| What we took from it | In ANUMAAN, statistics and fixed rules find the fault. The language model only explains it, and the numbers in its answer are checked against the live data. |

Terms, technical details and likely questions: [05_Fahim2026_LLM_Agents](Paper_Notes/05_Fahim2026_LLM_Agents.md)

---

## Slide 13: Comparing the Five Papers

| Paper | AI method | Data | Key result | What we took |
|---|---|---|---|---|
| Phoulady and Phoulady 2026 | TCN and U-Net | Real piston aircraft logs | Good per second, weaker per event | A wrong sensor is a cause too |
| Li et al. 2024 | ResNet-18, transfer learning | Real UAV engine | 97 % correct, small test | Learn from few examples |
| Karhinen et al. 2026 | CNN, sim-to-real | Simulated, real gas engine | Found 58 %, later 100 % of the faults | Add healthy real data |
| Xie et al. 2025 | RAG with knowledge graph | Aircraft fault records | Hallucinations: from 35 % to 17 % | Search, then answer |
| Fahim et al. 2026 | LLM agents and rules | Bearings | 79 of 100 reports had an error | AI explains, rules decide |

**Say it like this**

> Here are the five papers side by side. The most important column is the last one: what we took from each of them for ANUMAAN.

---

## Slide 14: We Also Used

- **Karkadakattil 2026:** A random forest detects faults of a simulated UAV, and SHAP shows which sensor led to the decision. *What we took:* We also show the evidence: which readings speak for a fault and which speak against it.
- **Yuan et al. 2026:** A Bayesian network finds the root cause from 634 real fault records. The right cause was on top in about 82 % of cases. *What we took:* Bayesian ranking. We also give every possible fault a probability instead of one hard answer.
- **Shen et al. 2024:** They measure how well fault knowledge transfers between small piston aircraft engines. Moving to another engine was the hardest case. *What we took:* Our models are calibrated for each engine separately and not copied from one to the next.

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

## Slide 19: My Part: Fault Diagnosis and AI Assistant

**Say it like this**

> My part is the third step: find the cause. The Bayesian ranking compares the readings with the pattern of every known fault and gives each one a probability. A wrong sensor is always one of the possible causes. A second opinion comes from a fly-inspired memory that compares the case with earlier ones and learns from repairs. The repair advice comes from a fixed fault list and never from a language model. And the AI assistant is a RAG system: semantic search in the manuals plus the live engine data, then the LLM answers. Its numbers are checked before they are shown.

**What the terms on this slide mean**

| On the slide | Meaning |
|---|---|
| Bayesian ranking | posterior ∝ prior × likelihood. The prior is how common the fault is (from an FMECA table). The likelihood says how well the pattern explains the differences. The unknown strength of the fault is integrated out |
| Pattern (signature) | the vector of z values that a fault causes. Measured in our simulator for every engine and fault at half and full strength |
| Sensor or engine | a sensor fault moves only one reading, a real fault moves several that belong together |
| Second opinion | associative memory with sparse codes. Advice only, it cannot change the status |
| Repair advice | 44 entries (37 engine, 7 sensor faults) with cause, action in flight and action in the workshop |
| RAG | 900 passages, 384-dimensional embeddings (all-MiniLM-L6-v2), cosine similarity. The live state is always in the prompt |
| Checked numbers | a sentence with a number that is not in the data is held back, and also a sentence that calls the engine healthy during a CAUTION |

**Questions that may come**

- **What if two faults look the same?** Then we show them as a group with their probabilities. Example: coolant loss and blocked radiator after one minute were at 90 and 10 %.
- **What if a fault is not in the list?** The ranking can only name known faults. The fly memory then often says: not familiar. That is a sign to look closer.
- **Can the assistant start an action?** It can only show a button, for example to acknowledge an alert. A person has to press it.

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
> IF YOU HAND OVER TO THE NEXT SPEAKER: We know the cause now, and we can explain it. But the operator has one more question, the most important one: how long do I have? Suyash will answer that.

**Questions that may come**

- **What is new in your work?** Not the single methods, they are known. New is the complete chain for UAV piston engines in one running system: physics twin, detection, diagnosis, remaining life and mission decision, with honest tests.

---

## Slide 26: References

**Say it like this**

> These are the sources of my part. The numbers follow the order in this presentation. The survey paper has its own numbering.
