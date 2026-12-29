# Slide guide: Prasad Bhalerao

How to explain every slide of [your presentation](Seminar_Presentation_Prasad_Bhalerao.pptx). The same text is in the speaker notes of the PowerPoint file.

**How to use it.** Do not learn it by heart. Read the part *Say it like this* two or three times and then say it in your own words. For a paper slide, always keep the same order: whose paper it is, the idea, what they did, what came out, the weak point, why it matters for ANUMAAN, what we took.

**Your part:** Anomaly Detection (M2). **Your question:** Is this difference real, and when should an alarm sound?

**Time:** 26 slides are too many for a short talk. Slides 8 to 12 and 19 are yours alone, everything else is the same for all four. If you present together, each shared slide is shown only once.

---

## Slide 1: Title

**Say it like this**

> Good morning. I am Prasad Bhalerao. Our group built ANUMAAN, a digital twin that watches the piston engine of a UAV. My part is anomaly detection.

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

> We divided the work along the way that a reading takes through the system. Aayush answers: what does healthy look like? Prasad: is the difference real, and when do we raise an alarm? Krushna: what is the cause? And Suyash: how long do we have, and what should we do? Each of us studied the papers for one step. I am responsible for anomaly detection.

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

## Slide 8: Paper 1, Predicting normal values

**Machine Learning Baselines of Engine Fuel Flow and Exhaust Gas Temperature Validated on Unseen Boeing 747-400F Flights**  
Erdem et al. 2026, *Aerospace*, 10.3390/aerospace13121156

### How to explain it, step by step

1. **The paper.** This paper is by Erdem and others, in the journal Aerospace, 2026.
2. **The idea.** Before you can call a reading wrong, you need the expected value. So how well can machine learning predict what a healthy engine should show, and how do you test it honestly?
3. **What they did (follow the drawing).** They take real flight recorder data of four Boeing 747 flights and train seven regression models, from linear regression to LSTM. The models get altitude, speed, weight and so on and predict fuel flow and exhaust temperature. The test is leave-one-flight-out: train on three flights, test on the fourth.
4. **What came out (point at the chart).** Look at the two bars. It is the same model. If seconds of the same flight are in the training, the error is 48 kilograms per hour. On a flight it has never seen it is 115. This is data leakage: neighbouring seconds are almost identical, so a random split makes the test too easy. For comparison, an engine burns about 1,850 kilograms per hour in cruise.
5. **Weak point.** Only four flights, and all engines were healthy.
6. **Why it matters for ANUMAAN.** It is relevant because our detector needs the same thing: a healthy value for every reading, so that there is something to compare with.
7. **What we took.** We took the order: first calculate the healthy value, then score the difference. And we split by engine: we test only on engines that the system has never seen.

### What is written on the slide

| Part of the slide | Text |
|---|---|
| The problem | Before you can call a reading wrong, you need to know what it should be. How well can ML predict that? |
| Drawing | Real 747 flights (flight recorder) → ML model (learns normal) → Expected value (for this moment) → Difference (measured minus expected) |
| Chart: Error of the same model for fuel flow (kg/h) | Same flight in training: **48**, Flight never seen: **115**. *For comparison: in cruise, one engine burns about 1,850 kg per hour.* |
| Central idea | Seven models, from linear regression to LSTM, learn the normal fuel flow and exhaust temperature of real Boeing 747 flights. Each model is then tested on a complete flight it has never seen. |
| What came out | The models can predict what is normal. But when seconds of the same flight were in training and test, the error looked less than half as big as it really was. This is data leakage. |
| Weak point | Only four flights, and all engines were healthy. |
| Why it is relevant for us | Our detector needs the same thing: a healthy value for every reading, so that it has something to compare with. |
| What we took from it | Our twin first calculates the healthy value, and the detector then scores the difference. We test only on engines that the system has never seen. |

Terms, technical details and likely questions: [01_Erdem2026_Expected_Value](Paper_Notes/01_Erdem2026_Expected_Value.md)

---

## Slide 9: Paper 2, AI on a real jet engine

**Distributed digital twins for health monitoring: resource constrained aero-engine fleet management**  
Hartwell et al. 2024, *The Aeronautical Journal*, 10.1017/aer.2024.23

### How to explain it, step by step

1. **The paper.** This paper is by Hartwell and others from the University of Sheffield, together with Rolls-Royce, in The Aeronautical Journal, 2024.
2. **The idea.** A jet engine produces much more data than an aircraft can send. So put a small digital twin on the engine computer and send only the data that surprises it.
3. **What they did (follow the drawing).** The twin is a small CNN. It predicts each signal and also its own uncertainty, so it has two outputs, mean and standard deviation. The novelty score is the squared error divided by the variance. If it is high, this piece of data goes to the ground. There the twin is trained again, and the better version goes back to the engine. That is the dashed arrow.
4. **What came out (point at the chart).** They used real data of 116 flights, the first 60 of them for training. It found the known engine fault, and similar signs were already there six flights earlier. The existing monitoring system had not reported them. It runs with at most 20 percent of a small processor.
5. **Weak point.** It is one engine and one confirmed fault. And it says that something is strange, but not what.
6. **Why it matters for ANUMAAN.** It is relevant because it is one of the few papers where a digital twin runs on a real aircraft engine. So the idea works in practice.
7. **What we took.** We took the principle of the score: difference divided by what is normal. In our system this is the z value, and our detectors work with it.

### What is written on the slide

| Part of the slide | Text |
|---|---|
| The problem | A jet engine produces far more data than an aircraft can send. How do you find the few seconds that matter? |
| Drawing | Jet engine (live signals) → Small CNN on board (predicts the signal) → Surprised? (novelty score) → Send to ground (only what matters) → Update the twin (and send it back) |
| Central idea | A small neural network runs on the engine computer itself. It predicts every signal and says how sure it is. If a reading surprises the network, this piece of data gets a high novelty score and is sent to the ground. |
| What came out | It found a real engine fault in flight data from Rolls-Royce. Similar signs were already there six flights earlier, and the existing monitoring system had not reported them. |
| Weak point | One engine and one confirmed fault. It says that something is strange, but not what. |
| Why it is relevant for us | It is one of the few papers where a digital twin runs on a real aircraft engine. It shows that our idea can work in practice. |
| What we took from it | Our detector works in the same way. It gives a high score when a reading is far away from the value that the twin expected. |

Terms, technical details and likely questions: [02_Hartwell2024_Distributed_Twins](Paper_Notes/02_Hartwell2024_Distributed_Twins.md)

---

## Slide 10: Paper 3, A piston engine like ours

**Multi-modal LSTM network for anomaly prediction in piston engine aircraft**  
Khattak et al. 2024, *Heliyon*, 10.1016/j.heliyon.2024.e25120

### How to explain it, step by step

1. **The paper.** This paper is by Khattak and others from NUST in Pakistan, in Heliyon, 2024.
2. **The idea.** A piston engine can stop in the air if it overheats. So predict the temperature two minutes ahead and warn the pilot early.
3. **What they did (follow the drawing).** The input is a window of the last two minutes with 15 signals. There are two LSTM branches: one reads the raw signal, the other one a smoothed version, so the network does not overfit to noise. The two branches are combined, and the network predicts the next 120 seconds step by step.
4. **What came out (point at the chart).** A decision tree has an error of 22, this LSTM 0.5. The tree looks at one moment, the LSTM sees where the temperature is going. After two minutes the prediction gets worse, because it uses its own outputs as input and the errors add up.
5. **Weak point.** Only eleven flights, and a flameout means here that a temperature limit was crossed.
6. **Why it matters for ANUMAAN.** It is relevant because it is a six-cylinder piston engine in a small aircraft. Most other papers use jet engines.
7. **What we took.** We took the view over time. CUSUM watches slow drift, and a trend calculates when a reading will reach its limit. We do not use an LSTM for that, because we have no recorded failures to train it.

### What is written on the slide

| Part of the slide | Text |
|---|---|
| The problem | A piston engine can stop in the air if it overheats. Can deep learning see it coming? |
| Drawing | Last 2 minutes (15 signals, e.g. temperatures) → Raw and smoothed (two inputs) → Two LSTM branches (network with memory) → Next 2 minutes (predicted temperature) → Early warning (before it overheats) |
| Chart: Prediction error for the cylinder head temperature (lower is better) | Decision tree: **22.0**, This LSTM: **0.5**. *A small number means the prediction is close to the real temperature.* |
| Central idea | The network looks at the last two minutes of 15 signals, such as temperatures and airspeed. One LSTM branch reads the raw signal, a second one reads a smoothed version. Together they predict how the temperatures will continue. |
| What came out | It can warn up to two minutes before the engine gets too hot. Simple methods such as a decision tree were far less accurate, because they do not see how the signal develops. |
| Weak point | Only 11 flights. A flameout means here that a temperature limit was crossed. |
| Why it is relevant for us | This is a six-cylinder piston engine in a small aircraft. Most other papers use jet engines, so this one is close to ours. |
| What we took from it | We also look at how a reading develops over time. One method (CUSUM) watches for slow drift, and another one calculates when a reading will reach its limit. |

Terms, technical details and likely questions: [03_Khattak2024_Piston_LSTM](Paper_Notes/03_Khattak2024_Piston_LSTM.md)

---

## Slide 11: Paper 4, Neural network with engine physics

**A Physics-Guided Spatio-Temporal Attention Graph Network for Unsupervised Aircraft Engine Anomaly Detection**  
Yan et al. 2026, *Mathematics*, 10.3390/math14183413

### How to explain it, step by step

1. **The paper.** This paper is by Yan, Zhang and Gong from Harbin, in the journal Mathematics, 2026.
2. **The idea.** In an engine everything is connected. A network that learns the connections only from data also learns wrong ones. So give it the physics.
3. **What they did (follow the drawing).** Every sensor is a node in a graph. There is an edge only where a physical law connects two sensors, and the weight comes from the correlation in healthy data. Graph attention decides which neighbours matter, temporal attention decides which moments matter. The model is trained only on healthy data and rebuilds it. A large reconstruction error means anomaly.
4. **What came out (point at the chart).** It was the best of nine models. On simulated NASA engines the F1 score is 0.99, on real airline flights 0.86. Every model lost when it moved to real data.
5. **Weak point.** The real data had only ten abnormal flights, all with the same problem, and there was no test on another engine type.
6. **Why it matters for ANUMAAN.** It is relevant because our sensors are connected in the same way: more fuel means more heat and more speed. So you cannot judge one sensor alone.
7. **What we took.** We also combine physics and AI, but in another place. They put the physics into the network. We put it before the AI: the twin removes what physics can explain, and the detectors see only the rest.

### What is written on the slide

| Part of the slide | Text |
|---|---|
| The problem | Sensors in an engine depend on each other. Most networks ignore that, or learn wrong connections. |
| Drawing | Sensors (nodes of a graph) → Links (physics and data) → Attention (what matters now?) → Rebuild the data (as if healthy) → Large error (anomaly) |
| Chart: Score for finding anomalies (1.0 is perfect) | Simulated engines: **0.99**, Real airline flights: **0.86**. *1.0 would mean: every anomaly found, and no false alarm.* |
| Central idea | Every sensor is a node in a graph. The links between them come from engine physics and from healthy data. An attention mechanism learns which sensors and which moments matter. The network rebuilds healthy data, so a large error means that something is wrong. |
| What came out | It was the best of nine models, in simulation and on real airline flights. But even the best model lost a lot when it moved from simulated to real data. |
| Weak point | Only ten abnormal real flights, and no test on an engine it had not seen. |
| Why it is relevant for us | In an engine everything is connected: more fuel means more heat and more speed. So we cannot judge one sensor alone. |
| What we took from it | We combine physics with AI as well. The twin removes everything that physics can explain, for example a climb or a hot day, and the AI looks only at the rest. |

Terms, technical details and likely questions: [04_Yan2026_Physics_Graph_Network](Paper_Notes/04_Yan2026_Physics_Graph_Network.md)

---

## Slide 12: Paper 5, Federated learning and false alarms

**Federated Flight Anomaly Detection with Self-Supervised Forecasting: A Flight-Disjoint Evaluation**  
Sezgin 2026, *Sensors*, 10.3390/s26206376

### How to explain it, step by step

1. **The paper.** This paper is by Sezgin, in the journal Sensors, 2026.
2. **The idea.** There are two ideas. First, federated learning: several sites train one model together without sharing flight data. Second, do not raise the alarm at once, but wait a moment and see if the problem stays.
3. **What they did (follow the drawing).** The data is ALFA, real UAV flights with failures that were started on purpose. Each client trains an LSTM locally and sends only the weights. The server averages them. The LSTM predicts the next telemetry values, and the prediction error is the anomaly score.
4. **What came out (point at the chart).** The federated model was as good as training with all data in one place, AUC 0.908 against 0.904. And look at the bars: an alarm at once gives 66 false alarms per hour, more than one per minute. With half a second of waiting it is 8. The price: the alarm comes about three seconds later.
5. **Weak point.** There were only eleven normal flights, and the clients are simulated.
6. **Why it matters for ANUMAAN.** It is relevant because an operator switches off a system that gives false alarms all the time.
7. **What we took.** We took the waiting. Our system checks the engine once per second and raises the main alarm only if at least 3 of the last 5 checks are unusual. We do not use federated learning, that is a next step.

### What is written on the slide

| Part of the slide | Text |
|---|---|
| The problem | Flight data often cannot leave the operator. And a detector that alarms all the time gets switched off. |
| Drawing | Each site (trains on its own data) → Share the weights (not the flights) → Common LSTM (predicts next readings) → Still high? (wait half a second) → Alarm (only if it stays) |
| Chart: False alarms per hour | Alarm at once: **66**, Wait half a second: **8**. *66 per hour is more than one false alarm every minute.* |
| Central idea | Each site trains an LSTM on its own UAV flights and shares only the weights of the network, never the flight data. This is federated learning. The LSTM predicts the next readings, and an alarm is raised only if the error stays high for a moment. |
| What came out | Learning together was as good as putting all data in one place. And waiting only half a second removed most of the false alarms. |
| Weak point | Few healthy flights, and the failures were triggered on purpose. |
| Why it is relevant for us | An operator will switch off a system that gives false alarms every few minutes. In defence it also helps that flight data can stay at the base. |
| What we took from it | The short wait before an alarm. Our system checks the engine once every second. It raises an alarm only if at least 3 of the last 5 checks look unusual, so one short jump in a reading is ignored. |

Terms, technical details and likely questions: [05_Sezgin2026_Federated_UAV](Paper_Notes/05_Sezgin2026_Federated_UAV.md)

---

## Slide 13: Comparing the Five Papers

| Paper | AI method | Data | Key result | What we took |
|---|---|---|---|---|
| Erdem et al. 2026 | Seven regression models | Real 747 flights | Error doubles on an unseen flight | Predict, then compare |
| Hartwell et al. 2024 | CNN with uncertainty | Real jet engine | Saw signs six flights earlier | Score what is unexpected |
| Khattak et al. 2024 | LSTM with two branches | Real piston aircraft | Two minutes of warning | Watch the trend |
| Yan et al. 2026 | Graph attention network | Simulated and airline | Weaker on real flights | Physics plus data |
| Sezgin 2026 | Federated LSTM | Real UAV flights | 66 false alarms per hour, then only 8 | Wait before the alarm |

**Say it like this**

> Here are the five papers side by side. The most important column is the last one: what we took from each of them for ANUMAAN.

---

## Slide 14: We Also Used

- **Nogueira et al. 2026:** Four anomaly detectors on wind turbines. They test how many unusual results in a row should count as an alarm. *What we took:* We check the engine every second and raise an alarm if 3 of the last 5 checks are unusual. A longer wait would hide weak faults.
- **Mudasir et al. 2026:** Conformal prediction sets an alarm limit with a guaranteed false alarm rate. In conditions it had not seen, false alarms still rose from about 4 to 34 in 100 healthy samples. *What we took:* We set our limits with the same method, and we calibrate on cold, hot, low and high flights.
- **Hundman et al. 2018:** NASA uses LSTMs to watch its spacecraft. After ignoring small error peaks, 88 of 100 alarms were correct. Before, it was only 49. *What we took:* Our detector also ignores short peaks in the readings.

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

## Slide 19: My Part: Anomaly Detection

**Say it like this**

> My part is the second step: decide if the difference is real. The Mahalanobis distance measures how far all readings together are from normal, including their correlation. The autoencoder rebuilds healthy patterns, and if it cannot rebuild one, the pattern is new. The conformal limits decide where the alarm starts. They are learned from healthy data of the same engine. The alarm rule: the engine is checked once per second, and if 3 of the last 5 checks are unusual, the alarm starts. And CUSUM adds up small differences, so it also finds a fault that grows very slowly. In our example CUSUM was the first to notice the coolant loss, after 54 seconds.

**What the terms on this slide mean**

| On the slide | Meaning |
|---|---|
| Mahalanobis distance | d = √((z − μ)ᵀ Σ⁻¹ (z − μ)). Σ is the covariance of the healthy data, estimated with Ledoit-Wolf shrinkage, because we have little data |
| Autoencoder | MLP with layers 13 → 16 → 4 → 16 → 13, trained only on healthy data. Score = mean squared reconstruction error. Its limit comes from extreme value theory |
| Conformal limits | take held-out healthy data, compute the scores, use the 99 % quantile. So about 1 % of healthy seconds are above it. Valid as long as the flight conditions are similar to the calibration |
| Alarm rule | a check is unusual if Mahalanobis, FlyHash or the largest deviation is above its limit. 3 of the last 5 checks must be unusual |
| CUSUM | g ← max(0, g + (z − k)), for both directions. k = 0.5 takes a little away every second, so random noise does not add up |

**Questions that may come**

- **Why several detectors?** They see different things. Mahalanobis: unusual combinations. Largest deviation: one single bad reading. Autoencoder: nonlinear patterns. CUSUM: slow drift.
- **Why not one big neural network?** We have only healthy data and little of it. And a statistical score can be explained: we can show which readings caused it.
- **Which one is the best?** In our simulator Mahalanobis and our FlyHash are equal, both notice about 41 % of the faulty seconds at 1 % false alarms.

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
> IF YOU HAND OVER TO THE NEXT SPEAKER: Now we know that something is wrong. But the alarm does not tell us what. Is it a sensor, an injector or the cooling? Krushna will find out.

**Questions that may come**

- **What is new in your work?** Not the single methods, they are known. New is the complete chain for UAV piston engines in one running system: physics twin, detection, diagnosis, remaining life and mission decision, with honest tests.

---

## Slide 26: References

**Say it like this**

> These are the sources of my part. The numbers follow the order in this presentation. The survey paper has its own numbering.
