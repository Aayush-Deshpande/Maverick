# Slide guide: Suyash Deshmukh

How to explain every slide of [your presentation](Seminar_Presentation_Suyash_Deshmukh.pptx). The same text is in the speaker notes of the PowerPoint file.

**How to use it.** Do not learn it by heart. Read the part *Say it like this* two or three times and then say it in your own words. For a paper slide, always keep the same order: whose paper it is, the idea, what they did, what came out, the weak point, why it matters for ANUMAAN, what we took.

**Your part:** Remaining Life and Decision (M4). **Your question:** How long will it last, and what should we do?

**Time:** 26 slides are too many for a short talk. Slides 8 to 12 and 19 are yours alone, everything else is the same for all four. If you present together, each shared slide is shown only once.

---

## Slide 1: Title

**Say it like this**

> Good morning. I am Suyash Deshmukh. Our group built ANUMAAN, a digital twin that watches the piston engine of a UAV. My part is remaining life and the decision.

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

> We divided the work along the way that a reading takes through the system. Aayush answers: what does healthy look like? Prasad: is the difference real, and when do we raise an alarm? Krushna: what is the cause? And Suyash: how long do we have, and what should we do? Each of us studied the papers for one step. I am responsible for remaining life and the decision.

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

## Slide 8: Paper 1, How to test a life model

**Interpretable ensemble remaining useful life prediction enables dynamic maintenance scheduling for aircraft engines**  
Özcan 2025, *Scientific Reports*, 10.1038/s41598-025-23473-2

### How to explain it, step by step

1. **The paper.** This paper is by Özcan, in Scientific Reports, 2025.
2. **The idea.** Predict the remaining useful life with an ensemble of boosted trees. But the interesting part for us is how it was tested.
3. **What they did (follow the drawing).** The data is NASA C-MAPSS, simulated jet engines that run until they fail. LightGBM, CatBoost and gradient boosting are combined. He tests them twice: with the official split that everybody uses, and with a strict time split with a gap, so that no neighbouring samples are on both sides.
4. **What came out (point at the chart).** In the official test the average error is 5 flights. In the strict test it is 85. And if you always guess the average, it is 57. So the clever model is worse than a constant guess.
5. **Weak point.** The engines are simulated, and the strict test is very hard, because it asks for the late life after training on the early life.
6. **Why it matters for ANUMAAN.** It is relevant because we use the same type of model for the remaining life. With an easy test we could believe that it works although it does not.
7. **What we took.** We took the strict way of testing. We test only on whole engines that the model has never seen, and we always compare with the simple guess.

### What is written on the slide

| Part of the slide | Text |
|---|---|
| The problem | Many papers show tiny errors for remaining useful life (RUL). Does that hold in a strict test? |
| Drawing | Engine histories (NASA C-MAPSS) → Boosted trees (three models together) → Flights left (the prediction) → Two tests (official and strict) |
| Chart: Average error in flights | Official test: **5**, Always guess the average: **57**, Strict test: **85**. *85 means: on average, the prediction was wrong by 85 flights.* |
| Central idea | An ensemble of boosted trees predicts how many flights an engine has left. The author tests it twice: with the official test that everybody uses, and with a strict one that keeps a time gap between training and test data. |
| What came out | In the official test the model looks brilliant. In the strict test it is worse than simply guessing the average every time. |
| Weak point | Simulated jet engines. |
| Why it is relevant for us | We use the same type of model for remaining life. With an easy test, we could believe that it works although it does not. |
| What we took from it | We test our life model only on engines it has never seen, and we compare its error with a simple guess of the average life. |

Terms, technical details and likely questions: [01_Ozcan2025_Strict_Test](Paper_Notes/01_Ozcan2025_Strict_Test.md)

---

## Slide 9: Paper 2, How sure is the prediction?

**Multi-Sensor Ensembles With Uncertainty-Adaptive Conformal Calibration for Aero-Engine Remaining Useful Life Prediction**  
Lang et al. 2026, *IEEE Access*, 10.1109/access.2026.3751338

### How to explain it, step by step

1. **The paper.** This paper is by Lang and others, in IEEE Access, 2026.
2. **The idea.** A single number like 50 flights is not enough. The model should give a range and say how sure it is, and this range must be honest.
3. **What they did (follow the drawing).** Several Mamba networks read the sensor history. Mamba is a state space model, an alternative to the Transformer whose cost grows only linearly with the length. If the networks disagree, the range gets wider. Then conformal calibration corrects the range on engines that were kept aside, the lower and the upper end separately.
4. **What came out (point at the chart).** On average the ranges were right. But look at one single engine: a standard conformal method promised 80 percent, and only 35 percent of the true values were inside.
5. **Weak point.** The engines are simulated, and even their own method gives no guarantee for one single engine.
6. **Why it matters for ANUMAAN.** It is relevant because an operator decides about one specific engine. The average over a fleet does not help there.
7. **What we took.** We show the remaining life as a range and not as one number. We calibrate it with 120 simulated engines, every engine counts once, and we test it on new engines.

### What is written on the slide

| Part of the slide | Text |
|---|---|
| The problem | Saying 50 flights are left sounds exact. A decision needs to know how sure the model is. |
| Drawing | Sensor history (long sequences) → Several Mamba models (an ensemble) → Do they agree? (if not, wider range) → Calibration (each end separately) → Life as a range (not one number) |
| Chart: How often the true life was inside the range (one engine) | Promised: **80 %**, Standard method: **35 %**. *The true life should be inside in 80 of 100 cases. Here it was only 35.* |
| Central idea | Several Mamba networks read the sensor history. Mamba is a newer alternative to the Transformer that handles long sequences with less work. If the networks disagree, the range gets wider. A calibration step then corrects both ends of the range. |
| What came out | On average, the ranges were right. But for one engine, a standard method held the true life in only 35 of 100 cases, although it had promised 80. |
| Weak point | Simulated engines, and even their method gives no guarantee for one engine. |
| Why it is relevant for us | An operator has to decide about one specific engine. A range that is only right on average does not help. |
| What we took from it | We show remaining life as a range and not as one number. We set the width of the range with 120 simulated engines and then test it on new ones. |

Terms, technical details and likely questions: [02_Lang2026_Honest_Ranges](Paper_Notes/02_Lang2026_Honest_Ranges.md)

---

## Slide 10: Paper 3, Prediction with a failed sensor

**A deep learning framework for remaining useful life prediction of turbofan engines with partial sensor failure**  
Tang 2026, *PLOS One*, 10.1371/journal.pone.0347312

### How to explain it, step by step

1. **The paper.** This paper is by Tang, in PLOS One, 2026.
2. **The idea.** Models for remaining life assume that all sensors work. In real flights sensors fail. So rebuild the lost signal first.
3. **What they did (follow the drawing).** He uses a GAN. The generator, an LSTM, fills in the missing signal from the other sensors. The discriminator checks if it looks real. Then a CNN with an LSTM predicts the remaining life. Both parts are trained together, so the generator repairs mainly what matters for the prediction.
4. **What came out (point at the chart).** Without the repair the error is 16.9 flights, with the repair 12.2. So a dead sensor makes the prediction 39 percent worse if you do nothing.
5. **Weak point.** The system has to know which sensor has failed. And the engines are simulated.
6. **Why it matters for ANUMAAN.** It is relevant because a dead temperature sensor must not turn our forecast into nonsense.
7. **What we took.** We took the plan for failed sensors, but without a GAN. Our sensor check finds the bad sensor and sets it aside. If it is a temperature sensor, the value of the twin takes its place, and the app marks it as an estimate.

### What is written on the slide

| Part of the slide | Text |
|---|---|
| The problem | Life models assume that all sensors work. In flight, sensors fail. What happens to the prediction? |
| Drawing | Sensor dies (signal is lost) → GAN (rebuilds the signal) → Life model (CNN and LSTM) → Remaining life (still usable) |
| Chart: Prediction error in flights (RMSE) | Without repair: **16.9**, With repair: **12.2**. *The prediction is typically wrong by 17 flights, with the repair by 12.* |
| Central idea | A GAN, a kind of generative AI, learns how the sensors of an engine belong together. If one sensor dies, the generator rebuilds its signal from the others. A second network then predicts the remaining life. Both learn together, so the repair serves the prediction. |
| What came out | With the rebuilt signal the prediction stayed good. Without the repair the error was 39 % higher. |
| Weak point | The system has to know which sensor failed, and the engines are simulated. |
| Why it is relevant for us | Sensors fail in real flights. A dead temperature sensor must not turn our life forecast into nonsense. |
| What we took from it | Our sensor check also finds failed sensors and sets them aside. If it is a temperature sensor, the value of the twin takes its place, and the app marks it as an estimate. |

Terms, technical details and likely questions: [03_Tang2026_Dead_Sensor](Paper_Notes/03_Tang2026_Dead_Sensor.md)

---

## Slide 11: Paper 4, A real UAV engine, run until it was worn out

**A Multi-Sensor Fusion-Based Remaining Useful Life Prediction Model for UAV Engines**  
He et al. 2026, *Drones*, 10.3390/drones10090705

### How to explain it, step by step

1. **The paper.** This paper is by He and others, in Drones, 2026.
2. **The idea.** Almost all research on remaining life uses simulated jet engines. So take a real UAV engine and run it until it is worn out.
3. **What they did (follow the drawing).** You see the test stand in the photo. It is a small two-stroke engine with 17 signals, for example thrust, speed, temperature and vibration, recorded every second for about 82 hours. Convolutions with different kernel sizes find short and long patterns, and a Transformer connects them over time.
4. **What came out (point at the chart).** The network could follow the wear very precisely. So the wear is visible in normal sensors that sit outside the engine.
5. **Weak point.** It is only one engine, and training and test data come from this same engine. The result is a percentage and not hours.
6. **Why it matters for ANUMAAN.** This is the study closest to our project: a real UAV piston engine, run to its end.
7. **What we took.** We took the proof that normal sensors are enough to see wear. We have many engines, but simulated. They have one, but a real one. And we give the remaining life in hours, because a mission is planned in hours.

### What is written on the slide

| Part of the slide | Text |
|---|---|
| The problem | Almost all RUL research uses simulated jet engines. What about a real UAV engine? |
| Drawing | New UAV engine (on a test stand) → 82 hours (until it was worn out) → 17 signals (every second) → Transformer (learns the wear) |
| Photo | From the paper |
| Central idea | They put a small two-stroke UAV engine on a test stand and ran it for about 82 hours, until piston and cylinder were worn out. Every second, 17 signals such as thrust, speed and temperature were recorded. Convolutions and a Transformer learned to read the wear from them. |
| What came out | The wear is visible in normal sensors, and the network could follow it very precisely from new to worn out. |
| Weak point | It is one engine, and the test data come from the same engine. The result is a percentage, not hours. |
| Why it is relevant for us | This is the study closest to our project: a real UAV piston engine, run to its end. |
| What we took from it | It shows that normal sensors are enough to see the wear. We also give the remaining life in hours and not in percent, because a mission is planned in hours. |

Terms, technical details and likely questions: [04_He2026_Real_UAV_Engine_Life](Paper_Notes/04_He2026_Real_UAV_Engine_Life.md)

---

## Slide 12: Paper 5, The best moment for maintenance

**Predictive maintenance programs for aircraft engines based on remaining useful life prediction**  
Xue et al. 2025, *Scientific Reports*, 10.1038/s41598-025-19957-w

### How to explain it, step by step

1. **The paper.** This paper is by Xue and others, in Scientific Reports, 2025.
2. **The idea.** A forecast alone does not help. Somebody has to decide when to service the engine. Too early wastes life, too late risks a failure.
3. **What they did (follow the drawing).** A Transformer and an LSTM together predict the remaining life. If it falls below a threshold, the engine is serviced. The authors simulate whole missions with different thresholds, add up all costs and take the cheapest one.
4. **What came out (point at the chart).** For a mission of 1,000 hours, service on fixed dates costs 11,635 units, service by forecast 10,250. That is about 12 percent less, and the engine is available a little more often.
5. **Weak point.** The prices are assumed, and spare parts and staff are left out.
6. **Why it matters for ANUMAAN.** It is relevant because the operator of a UAV also needs a decision: fly on, come back or land.
7. **What we took.** We took the last step from forecast to decision. We simulate the rest of the mission 4,000 times with Monte Carlo, give a status from GO to NO-GO and write a work order. We do not calculate costs, because we have no real prices.

### What is written on the slide

| Part of the slide | Text |
|---|---|
| The problem | Too early wastes life, too late risks a failure. Where is the best point in between? |
| Drawing | Engine data (NASA C-MAPSS) → Transformer + LSTM (remaining life) → Below the limit? (too early, too late) → Service (at the best moment) |
| Chart: Cost of a 1,000 hour mission (assumed prices) | Fixed service dates: **11,635**, Service by forecast: **10,250**. *The prices are assumed, so look at the difference: about 12 % cheaper.* |
| Central idea | A Transformer and an LSTM together predict the remaining life. When the prediction falls below a limit, the engine is serviced. The authors simulate whole missions with different limits and add up all costs. |
| What came out | Service at the right moment was cheaper than service on fixed dates, and the engine was available a little more often. |
| Weak point | The prices are assumed, and spare parts and staff are left out. |
| Why it is relevant for us | After a forecast, somebody still has to decide: fly on, come back, or open the engine. |
| What we took from it | Our system also turns the forecast into a decision. It simulates the mission 4,000 times (Monte Carlo), gives a status from GO to NO-GO and writes a work order. |

Terms, technical details and likely questions: [05_Xue2025_Cost_And_Service](Paper_Notes/05_Xue2025_Cost_And_Service.md)

---

## Slide 13: Comparing the Five Papers

| Paper | AI method | Data | Key result | What we took |
|---|---|---|---|---|
| Özcan 2025 | Boosted tree ensemble | Simulated jet engines | Wrong by 5 flights, by 85 in a strict test | Test on new engines |
| Lang et al. 2026 | Mamba ensemble, conformal | Simulated jet engines | Range failed for one engine | Range per engine |
| Tang 2026 | GAN with LSTM | Simulated jet engines | 39 % more error without repair | Replace a dead sensor |
| He et al. 2026 | Convolution, Transformer | Real UAV engine | Wear seen over 82 hours | Normal sensors show wear |
| Xue et al. 2025 | Transformer and LSTM | Simulated jet engines | 12 % lower cost | From forecast to decision |

**Say it like this**

> Here are the five papers side by side. The most important column is the last one: what we took from each of them for ANUMAAN.

---

## Slide 14: We Also Used

- **Arias Chao et al. 2021:** N-CMAPSS from NASA and ETH Zurich: 128 simulated jet engines that fly real routes until they fail. *What we took:* The idea of learning from complete engine lives. We built our own fleet of simulated piston engines the same way.
- **Diao et al. 2026:** An LSTM predicts a range for the remaining life. The true life should be inside in 80 of 100 cases, but it was only 59. Conformal calibration fixed it. *What we took:* We calibrate our range in a similar way before we show it.
- **Wang et al. 2026:** A fine-tuned LLM against an LSTM for the life of bearings. Over all samples the LSTM was better, counted per bearing the LLM. But the LLM needed over ten seconds per answer. *What we took:* We use small tree models for remaining life and keep the LLM for explaining.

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

## Slide 19: My Part: Remaining Life and Decision

**Say it like this**

> My part is the last step: how long do we have, and what do we do? Time to limit follows the trend of each reading and says when it will cross its limit. For the remaining life, boosted trees predict how many hours are left, as a range. Monte Carlo simulates the rest of the mission 4,000 times, each time a little differently, and counts how often no limit is reached. The glide range shows which airfields the UAV can still reach if the engine stops. And at the end there is one status, GO, ADVISORY, CAUTION or NO-GO, and a work order for the workshop.

**What the terms on this slide mean**

| On the slide | Meaning |
|---|---|
| Time to limit | Theil-Sen slope: the median of all slopes between two points, so single outliers do not matter. If the growth accelerates, a quadratic curve is used |
| Remaining life (RUL) | gradient boosting on the mean differences and the engine hours. Trained on 120 simulated engines per type that ran until they were worn out |
| Range | conformal prediction, calibrated per engine, target 95 %. The screen shows for example 34 h (8 to 61 h) |
| Monte Carlo | for each predicted crossing a random time is drawn from its range (log-normal). The mission fails if one comes before the end. Repeated every 30 seconds |
| Glide range | altitude × glide ratio 13.5. From 9,000 feet about 37 km without wind |
| Status | a crossed red line gives NO-GO. A fault with at least 70 % probability gives ADVISORY or CAUTION, depending on its strength |

**Questions that may come**

- **What is the difference between time to limit and remaining life?** Time to limit: minutes in this flight until a red line. Remaining life: hours over many flights until the engine is worn out.
- **Why does a healthy engine show 100 %?** The Monte Carlo uses only the predicted times to a limit. No trend means no crossing. It does not mean that nothing can happen.
- **Why are the ranges so wide?** A healthy engine gives few signs of when it will be worn out. A narrow range would not be honest.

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
> IF YOU HAND OVER TO THE NEXT SPEAKER: And with that, the temperature from the first slide has become a decision. Thank you. We are happy to take your questions.

**Questions that may come**

- **What is new in your work?** Not the single methods, they are known. New is the complete chain for UAV piston engines in one running system: physics twin, detection, diagnosis, remaining life and mission decision, with honest tests.

---

## Slide 26: References

**Say it like this**

> These are the sources of my part. The numbers follow the order in this presentation. The survey paper has its own numbering.
