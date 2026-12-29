# The ANUMAAN system architecture, explained from zero

This file explains the slide **System Architecture** box by box. Every technical word is explained when it first appears. You do not need to know anything about engines or AI before you start.

How this was written: the program on branch `Beta` was read and run on 29 December 2026. The numbers in the example come from that run. The file names in brackets show where each part lives in the code, in case somebody asks.

**Contents**

1. [The whole idea in one minute](#1-the-whole-idea-in-one-minute)
2. [How to read the diagram](#2-how-to-read-the-diagram)
3. [Input: where the readings come from](#3-input-where-the-readings-come-from)
4. [The engine readings](#4-the-engine-readings)
5. [Step 1: digital twin](#5-step-1-digital-twin)
6. [Step 2: anomaly detection](#6-step-2-anomaly-detection)
7. [Step 3: fault diagnosis](#7-step-3-fault-diagnosis)
8. [Step 4: remaining life](#8-step-4-remaining-life)
9. [Step 5: mission decision](#9-step-5-mission-decision)
10. [The server](#10-the-server)
11. [The screens](#11-the-screens)
12. [One real example with numbers](#12-one-real-example-with-numbers)
13. [What is not in the diagram, and why](#13-what-is-not-in-the-diagram-and-why)
14. [What we must not claim](#14-what-we-must-not-claim)
15. [Say it in two minutes](#15-say-it-in-two-minutes)

---

## 1. The whole idea in one minute

You have fever at 39 °C. How do you know that this is wrong? Because you know what is normal: about 37 °C.

An engine is harder. Its normal temperature changes all the time. In a climb it gets hotter. On a cold day it stays cooler. So one fixed limit is not enough.

ANUMAAN solves this with a **digital twin**. That is a computer model of the same engine in perfect health. The twin gets the same altitude, the same power and the same weather as the real engine, and calculates what a healthy engine would show **right now**. Then we subtract:

> difference = what the sensor measures − what the twin expects

If the difference is about zero, the engine is healthy, even if it is hot. If the difference grows, something is wrong, even if no limit is crossed yet.

Everything else in the diagram works with this difference: is it unusual, what causes it, how much time is left, and what should the operator do?

The technical word for this difference is **residual**.

---

## 2. How to read the diagram

Read it from top to bottom.

| Row | What it is | Everyday comparison |
|---|---|---|
| Three boxes on top | Where the readings come from | The patient |
| Grey bar | The list of readings | The measured values: temperature, blood pressure |
| Five boxes in the middle | The five steps of thinking | The doctor |
| Grey bar | The server that sends the result | The doctor's report |
| Four boxes at the bottom | The screens | What the patient and the family see |

The five steps always run in the same order, from left to right. Each step needs the result of the step before.

In the code, one function runs all five steps for each new set of readings (`ingest` in `backend/runtime/engine_runtime.py`). It does the same work no matter where the readings come from.

---

## 3. Input: where the readings come from

### Our simulator

A real UAV engine costs a lot of money, and nobody lets students break one. So we built engines in software. The simulator does not play back a recording. It **calculates** the engine with physics: how much air goes in, how much fuel burns, how much heat goes into the metal and how the coolant carries it away.

There are five engines:

| Engine | Type | Power | Fuel |
|---|---|---|---|
| Rotax 912 iS Sport | 4 cylinders, no turbo | 73.5 kW | Aviation petrol |
| Rotax 914 | with turbo | 84.5 kW | Aviation petrol |
| Rotax 915 iS | with turbo | 104 kW | Aviation petrol |
| Austro AE300 | turbo diesel | 123.5 kW | Jet fuel |
| VRDE/Jayem 2.2 L | turbo diesel | 134.2 kW | Jet fuel |

*Turbo* (turbocharger): a small pump, driven by the exhaust gas, that pushes more air into the engine. More air means more fuel can burn, so the engine is stronger. It also helps at high altitude, where the air is thin.

**Faults.** We can start 37 engine faults (F01 to F37, for example misfire, coolant loss, oil pressure loss) and 7 sensor faults (S01 to S07, for example a stuck or drifting sensor). An important detail: a fault never changes a reading directly. It changes a **cause** inside the model. For a coolant loss we reduce the coolant flow. Then the physics makes the engine hot by itself. So the readings behave like in a real failure.

**The AI never sees the answer.** The simulator knows which fault was started. The monitoring part gets only the sensor readings. An automatic test fails if any monitoring code can read the secret (`tests/test_no_truth_leak.py`). Without this rule, all our results would be worthless.

### Recorded flights

- **NASA flights:** NASA flew an unmanned aircraft with a (modified) Rotax 914 engine in a project called ACES. The recordings are public. We ran them through the same five steps. This is our only test with a real engine.
- **Our own recordings:** the app can record a simulated flight and play it again later.

### Live engine

In real aircraft and cars, the sensors and computers talk over a shared cable called **CAN bus** (Controller Area Network). ANUMAAN can listen to such a cable. We tested this with a second program that pretends to be an engine. **We have never connected a real engine.** The slide says so: "tested with a simulated one".

The link only listens. It never sends commands to an engine.

---

## 4. The engine readings

First, how the engine works, in five sentences. Inside each **cylinder** a **piston** moves up and down. Air and fuel come in, are squeezed, and burn. The hot gas pushes the piston down, and this turns a shaft. The shaft turns the propeller. Burning makes a lot of heat, so coolant and oil carry the heat away.

| Reading | Short name | What it tells us |
|---|---|---|
| Speed | RPM (revolutions per minute) | How fast the engine turns |
| Cylinder head temperature | CHT | How hot the metal around the burning gas is, one value per cylinder |
| Exhaust gas temperature | EGT | How hot the gas is that leaves each cylinder. It shows how the fuel burns |
| Coolant temperature | | How well the cooling works |
| Oil temperature and pressure | | Oil keeps the moving metal parts apart. No pressure means metal rubs on metal |
| Fuel flow | | How much fuel is used per hour |
| Manifold pressure | MAP | The pressure of the air before the cylinders. It shows how much air goes in |
| Vibration | | Broken or unbalanced parts shake |
| Voltage | | Health of the generator and battery |
| Altitude, air temperature, throttle | | The situation. The twin needs these |

*Throttle*: the power lever, 0 to 100 %.

Each set of readings is called a **frame**. We work with **one frame per second of engine time**. The live website runs about 20 times faster than real time, so a visitor does not have to wait 20 minutes to see an overheating engine.

---

## 5. Step 1: digital twin

**Question: What does healthy look like?**

### 5.1 Sensor check

Before we trust a reading, we check the sensor. A sensor can be broken while the engine is fine.

The check looks for five simple problems, once per second, for each reading:

| Problem | Example |
|---|---|
| Missing | No value arrives |
| Impossible | An oil temperature of 900 °C |
| Too fast | A temperature jumps by 80 °C in one second. Metal cannot heat up that fast |
| Frozen | The value has not moved for a long time, although the engine changed |
| Noisy | The value shakes much more than this sensor normally does |

A bad sensor is **set aside** (the technical word is *quarantined*). The next steps do not use it. If it is a **temperature** sensor (cylinder head, coolant, oil), the twin's own value takes its place, and the app marks it as an estimate. After 30 clean seconds the sensor is trusted again.

One problem cannot be found here: a sensor that is slightly wrong all the time (*bias*) or slowly gets wrong (*drift*). This looks exactly like a real fault. So step 3 decides about that.

(`backend/detect/sensor_fdi.py`. FDI means *fault detection and isolation*.)

### 5.2 Physics twin

This is the heart of the system. It answers: what would a healthy engine show at this moment?

It takes the **measured situation** (power lever, speed, altitude, air temperature, airspeed) and calculates with physics:

1. how much air enters the engine,
2. how much fuel burns with it,
3. how much heat goes into the cylinder heads, the coolant, the oil and the exhaust,
4. how hot each of them becomes. Metal and oil need minutes to heat up, and the model knows that.

**Each engine is a little different.** Two engines of the same type are never identical. So before a flight the twin gets to know *this* engine: about 15 minutes of healthy running at different powers and temperatures. It learns the small differences and also how much each reading normally shakes. This is called **calibration**.

The normal shaking is written as **sigma** (σ, the *standard deviation*). Example from our run: the head temperature of cylinder 1 has σ = 0.8 °C.

Then every difference is divided by its sigma:

> z = difference ÷ sigma

**z tells us how unusual a difference is.** z = 1 is nothing special. z = 5 is very unusual. The great thing is that z has no unit. So we can compare a temperature with a pressure.

(`backend/detect/reference.py`, `backend/detect/calibration.py`)

### 5.3 Kalman filter

Some things cannot be measured, but we can work them out. Example: *how well does the cooling of cylinder 2 work?* No sensor shows that.

A **Kalman filter** is a method that repeats two moves:

1. **Predict:** with the physics, guess the next temperatures.
2. **Correct:** look at the measured temperatures and adjust the guess.

If the real temperature is always higher than the guess, the filter concludes: the cooling must be weaker than I thought. In our coolant-loss example its value for the cooling of cylinder 1 went from about 1.0 (healthy) to 0.58 after five minutes.

It also balances trust. If the sensor is noisy, it trusts the physics more. If the physics is unsure, it trusts the sensor more.

**UKF** means *Unscented Kalman Filter*. It is the version for curved (non-linear) physics. Instead of one guess it sends a small group of slightly different guesses through the physics and looks at the results. It runs every five seconds.

(`backend/twin/sim_ukf.py`)

### 5.4 Virtual sensors

A **virtual sensor** is a formula that gives a value where no real sensor is installed. We calculate:

- **peak cylinder pressure**: the highest pressure when the fuel burns (about 38 bar in our example),
- **oil film thickness**: how thick the oil layer in the bearing is (about 2.8 thousandths of a millimetre),
- **power** made by the burning fuel,
- **turbine inlet temperature**, for engines with a turbo.

The app marks these values as estimates. Some inputs, for example the exact bearing size, are assumed. (`backend/twin/virtual_sensors.py`)

**Result of step 1:** for every reading, the difference between the real engine and the healthy twin.

---

## 6. Step 2: anomaly detection

**Question: Is the difference unusual?**

*Anomaly* means something that does not fit the normal pattern.

Small differences are normal. We need a rule that says when it is too much. Several methods look at the same differences. Each one is good at something else.

First the readings are packed into 13 numbers: average, highest, lowest and spread of the head temperatures, the same for the exhaust temperatures, and oil pressure, oil temperature, fuel flow, manifold pressure and speed. So the same method works for engines with 4 or 6 cylinders. All 13 are z values.

### 6.1 Mahalanobis distance

Imagine a cloud of dots. Each dot is one healthy second. A new second is a new dot. How far is it from the cloud?

The normal distance with a ruler is not good enough, because readings belong together. Hot oil **and** low oil pressure is normal, because hot oil is thin. Cold oil **and** low pressure is strange. The **Mahalanobis distance** knows these connections. It measures the distance from the cloud *in the shape of the cloud*.

It is a classic statistical method from 1936, and very hard to beat.

### 6.2 FlyHash, the fruit fly idea

A fruit fly has a tiny brain but knows at once if a smell is new. It turns the smell into a pattern of a few active nerve cells, like a fingerprint. Known fingerprint: calm. New fingerprint: attention.

We do the same with the 13 numbers:

1. Mix them at random into 520 artificial cells. Each cell listens to 6 inputs.
2. Only the strongest 5 % (26 cells) stay on. This is the fingerprint.
3. During healthy running we counted how often each cell was on.
4. If the cells that are on now were rarely on before, the pattern is new.

**What we changed:** the original fly idea ignores how *strong* the signal is. A small and a big deviation give the same fingerprint. For an engine this is bad, because a small deviation is noise and a big one is a fault. We added fixed comparison inputs, so the pattern now also depends on size. In our simulator the share of noticed faulty readings went from 9 % to 41 %.

Be honest here: that is **as good as** Mahalanobis (also 41 %), not better.

### 6.3 Largest deviation

The simplest method: look at the biggest single z value. Good for a fault that moves only one reading. The app calls it `Max Abs Z`.

### 6.4 Autoencoder

An **autoencoder** is a small neural network that learns to copy its input. The trick: in the middle it is very narrow. In our case 13 numbers go through only 4. So it cannot simply pass everything on. It has to learn how healthy readings belong together.

After training on healthy data, it can rebuild healthy patterns well. When it sees something it does not know, the copy is bad. A bad copy means: this is new.

It has its own alarm, separate from the other three.

### 6.5 Where does the alarm start?

Each method gives a score. But is a score of 7 high? We need a limit for each method.

**Conformal limits:** we take healthy data that was *not* used for learning, calculate the scores, and set the limit so that only about 1 of 100 healthy seconds is above it. No complicated theory is needed about how the data is spread. This only holds as long as the engine runs under similar conditions as in the healthy data.

(For the autoencoder we use a related method, *extreme value theory*, made for very rare values.)

### 6.6 The alarm rule: 3 of the last 5 checks

The engine is checked once per second. A check is *unusual* if at least one of the three methods (Mahalanobis, FlyHash, largest deviation) is above its limit. One unusual second can be chance, so we wait: the alarm starts when **at least 3 of the last 5 checks** are unusual.

Example, one letter per second (N = normal, U = unusual):

| Last 5 checks | Unusual | Alarm? |
|---|---|---|
| N N U N N | 1 | No. One short jump is ignored |
| N U U N N | 2 | No |
| N U U N U | 3 | **Yes** |

### 6.7 CUSUM, the watcher for slow drift

Some faults grow so slowly that no single second looks unusual. **CUSUM** (*cumulative sum*) works like a savings box. Every second it puts the small deviation into the box and takes a little out. If the deviations are random, they cancel each other and the box stays empty. If the reading is always a little too high, the box fills up. When it is full, CUSUM gives a warning.

In our example CUSUM was the first to notice the coolant loss, after 54 seconds. The main alarm followed after 65 seconds.

(`backend/detect/scorers.py`, `autoencoder.py`, `detector.py`, `cusum.py`)

**Result of step 2:** an alarm, and the list of readings that are unusual. The main alarm, the autoencoder alarm or the drift warning can each start step 3.

---

## 7. Step 3: fault diagnosis

**Question: What is the cause?**

### 7.1 Bayesian ranking

Each fault leaves its own trace. A coolant loss makes all cylinder heads hot. A clogged injector changes only one cylinder. We call this trace the **signature**. We measured the signature of every fault in our simulator.

Now we compare. For each possible fault we ask two questions:

1. How well does its signature fit what we see now?
2. How common is this fault in general?

**Bayes' rule** (Thomas Bayes, 18th century) combines the two into one probability. A doctor thinks in the same way: fever and cough fit the flu *and* a rare disease. The flu is much more common, so it is more likely.

The result is a list with probabilities, for example: coolant loss 90 %, blocked radiator 10 %.

More details, if somebody asks:

- "Nothing is wrong" is also on the list, because alarms can be false.
- We do not know how strong the fault is, so the method tries all strengths.
- If two faults leave almost the same trace, they are shown as a group. We say honestly that we cannot separate them.
- For each fault the app shows which readings speak **for** it and which speak **against** it.

(`backend/diagnose/isolator.py`)

### 7.2 Is it only a wrong sensor?

A wrong sensor is always one of the possible causes. How do we tell the difference? A real fault moves several readings together. If the oil is really hotter, it is also thinner, so the oil pressure changes too. If only one reading moves and everything else fits a healthy engine, the sensor is more likely to be wrong.

### 7.3 Second opinion from the fly-inspired memory

A second, independent method looks at the same differences. It stores examples of faults as fingerprints, like the fly stores smells. It says one of three things: I know this, it is the same fault. I know this, but it is a different fault. I have never seen this.

It learns: when a technician confirms a repair in the app, this case becomes a new example.

It gives **advice only**. It cannot change the alarm or the status. Why is it useful? In our simulator, when the ranking was sure *and* the memory agreed, the diagnosis was right in 95 to 98 % of the cases. When the memory disagreed, it was only 40 to 81 %. So a disagreement is a warning: look closer.

(`backend/diagnose/fly_memory.py`)

Do not mix up the two fly parts. **FlyHash** in step 2 asks: is this pattern new? **Fly memory** in step 3 asks: which fault does this pattern belong to?

### 7.4 Repair advice

For each of the 44 faults there is a fixed text: what happens, what to do in flight, what the workshop should check. The program picks the text of the leading fault. No AI writes it, so it cannot invent a repair step. (`backend/diagnose/directive.py`, `configs/faults.json`)

**Result of step 3:** the likely causes, each with a probability, the evidence and what to check.

---

## 8. Step 4: remaining life

**Question: How long do we have?**

There are two very different times. Do not mix them up in the presentation.

| | Time to limit | Remaining life |
|---|---|---|
| Question | When does a reading cross its red line in this flight? | How many hours until the engine is worn out? |
| Unit | Minutes | Hours, over many flights |
| Method | Trend line | Boosted trees |

### 8.1 Time to limit

The manual gives limits, for example coolant at most 120 °C (Rotax 912 manual). If the difference to the twin keeps growing, we draw a line through the last minutes and look where it meets the limit. We use a method that is not disturbed by single wild values (the *median* of all slopes, called **Theil-Sen**). If the growth is speeding up, we use a curve instead of a line.

The result is a range: "in about 13 minutes, at least 11". Small random trends are ignored.

(`backend/prognose/trends.py`)

### 8.2 Boosted trees for the remaining life

**RUL** means *remaining useful life*.

A **decision tree** asks simple questions: Is the engine more than 300 hours old? Is the oil temperature too high? At the end of the questions stands a number. One tree is not very good. **Boosting** builds many small trees, one after the other, and each new tree corrects the mistakes of the ones before.

**How it learned:** nobody has published data of these engines running until they are worn out. So we simulated 120 engines per type, each wearing at its own speed, until the end. The trees see the differences to the twin and the hours flown, and learn how many hours were left.

**A range, not one number:** "300 hours left" sounds exact but is not. We give a range that should contain the true value in 95 of 100 checks. We set its width with a method called **conformal prediction**: look at how wrong the model was on engines it had never seen, and make the range wide enough.

**Test:** 100 new simulated engines, 20 of each type. The true value was inside the range in 94 to 97 of 100 checks.

**Weak point:** the ranges are wide. For a healthy Rotax 912 the app said 786 hours, with a range of 181 to 1,391. A healthy young engine gives few hints about when it will wear out. And the wear speeds in our simulator are assumed.

(`backend/prognose/rul_model.py`, `rul_service.py`)

### 8.3 Wear of each part

How fast is each part being used up, compared with a healthy engine in the same flight? 1 is normal, 2 is twice as fast. We use published laws of materials: oil gets old faster when it is hot, and metal gets cracks from heating and cooling. In our example, one cylinder head was used up about 8 times faster than normal after five minutes of coolant loss. (`backend/prognose/life_use.py`)

**Result of step 4:** the time until a limit, the remaining life as a range, and which part suffers most.

---

## 9. Step 5: mission decision

**Question: What should we do?**

### 9.1 Monte Carlo: 4,000 simulated missions

We know: the limit is reached in about 13 minutes, but maybe in 11, maybe much later. The mission takes 18 hours. What is the chance to finish it?

**Monte Carlo** (named after the casino) means: try it many times with random numbers and count. We play the rest of the mission 4,000 times. Each time we draw another possible moment for the limit, taken from the predicted range. Then we count how often no limit was reached before the end.

> chance = missions without reaching a limit ÷ 4,000

In our example it is 0 %: with a coolant loss, no engine lasts 18 hours. The app repeats this calculation every 30 seconds.

**Know its weak point:** it uses only the predicted times to a limit. If no reading moves towards a limit, all 4,000 missions succeed and the result is 100 %. So 100 % means "we see no limit coming", not "nothing can happen". For the chance of a sudden failure we show a separate number for Rotax engines, from an official Australian safety report (ATSB AR-2013-107): 1.56 power losses in 10,000 flight hours.

(`backend/mission/outlook.py`, `reliability.py`)

### 9.2 Glide range

If the engine stops, the UAV is a glider. How far can it get? With a **glide ratio** of 13.5 it moves 13.5 km forward for each kilometre it goes down. From 9,000 feet (2.7 km) that is about 37 km. The app compares this with the airfields on its list and says which ones can be reached. (`backend/mission/glide.py`)

### 9.3 Status and work order

All results become one word that the operator understands:

| Status | Meaning | Example |
|---|---|---|
| **GO** | Everything normal | |
| **ADVISORY** | Something to know | A sensor is wrong, or a mild fault is suspected |
| **CAUTION** | Act soon | A limit will be reached during the mission |
| **NO-GO** | Act now | A red line of the manual is crossed |

A NO-GO does not disappear by itself. The operator has to confirm it, and the cause must be gone. If the diagnosis is at least 70 % sure, the app also writes a **work order** for the workshop: which fault, what to check.

(`backend/status/evaluator.py`)

---

## 10. The server

The five steps run in one program on a server. It is written in **Python**.

- **FastAPI** is a Python toolkit for programs that answer requests over the internet.
- **WebSocket** is a connection that stays open. With a normal web page the browser asks and the server answers. With a WebSocket the server can send new data at any time. A phone call instead of letters.
- **20 times per second** the server sends one message with everything: readings, status, causes, time left. All screens show the same message, so they can never contradict each other.
- **Docker** packs the program with everything it needs into one box, so it runs the same way on every computer.

The main server is a small free cloud computer. If it does not answer, the website switches to a second server by itself.

---

## 11. The screens

| Screen | What it shows | Built with |
|---|---|---|
| **Live console** | Status, readings, causes, time left, work orders | React and TypeScript |
| **3D engine** | The engine in 3D. The affected part lights up | Three.js |
| **AI assistant (RAG)** | You ask in normal language, typed or spoken | Gemini, or a model on your own computer |
| **Mission and replay** | Route, glide range, recorded flights | React |

*React* is a toolkit for web pages that change all the time. *TypeScript* is JavaScript with extra checks. *Three.js* draws 3D in the browser.

### The assistant in detail

A **language model** (LLM, *large language model*) such as Gemini or ChatGPT is trained on huge amounts of text and predicts the next word. It writes very well, but it can invent things. This is called a **hallucination**.

**RAG** (*retrieval-augmented generation*) means: search first, then answer. Like an exam where you may open the book. For every question the program gives the model:

1. the live state of the engine at this moment,
2. the best matching passages from the manuals and our documentation.

**Semantic search:** a small embedding model (all-MiniLM-L6-v2) turns each passage into a vector of 384 numbers, called an **embedding**. Texts with a similar meaning get similar vectors. So "engine too hot" also finds a passage about "overheating". We have 900 passages and compare the question with all of them (cosine similarity). That takes less than a millisecond, so we do not need a vector database.

**Function calling (tool use):** if the LLM needs more, it can call one of our functions, for example "history of this reading" or "search the documents". A question uses at most three model calls. This makes it a small *agent*, but one that can only read.

**The safety check:** before a sentence is shown, the program checks it. If the sentence contains a number that is not in the data, it is not shown. If the sentence says the engine is fine while the status is CAUTION, it is not shown. The check compares numbers, not meaning. So a right number about the wrong reading could still pass.

**The assistant cannot decide or control anything.** It explains. If no AI model is available, a simple text is built from the live data.

(`backend/agent/`, `backend/knowledge/`)

---

## 12. One real example with numbers

We ran the program on 29 December 2026: Rotax 912 iS, 60 % power, 9,000 feet, 10 °C outside. Then we started a full coolant loss. The monitoring part was not told.

| Time after the start | Head temp. cylinder 1: measured | The twin expects | Difference | z | What the system says |
|---|---|---|---|---|---|
| before | 87.5 °C | 88.1 °C | −0.6 | −0.7 | GO |
| 20 s | 88.5 °C | 88.1 °C | +0.4 | +0.5 | GO. Nothing to see yet |
| 54 s | | | | | CUSUM warns first. Coolant loss 74 % → **ADVISORY** |
| 60 s | 90.6 °C | 88.1 °C | +2.5 | +3.1 | Coolant loss 90 %, blocked radiator 10 % |
| 65 s | | | | | Main alarm: 3 of the last 5 checks unusual |
| 144 s | | | | | Coolant loss 100 % → **CAUTION** |
| 5 min | 104.0 °C | 88.2 °C | +15.9 | +19.8 | Coolant limit (120 °C) in about 13 minutes. Chance to finish 18 hours: 0 % |
| 25 min | 130.1 °C | 88.2 °C | +41.9 | +52.4 | Still CAUTION. Coolant 107 °C, limit not reached yet |

What to learn from this table:

- **The twin's value does not move** (88 °C all the time), because power, altitude and weather did not change. Only the real engine gets hot.
- **The system was right after 54 seconds**, when cylinder 1 was only about 2 °C too warm. A normal limit of 120 °C for the coolant would not have said anything even after 25 minutes.
- **The time to the limit is only a forecast.** After five minutes it said 13 minutes, but 20 minutes later the limit was still not reached, because the heating slowed down. The range was 11 to 119 minutes, and that was honest.
- It is a **simulated** engine. We cannot say that it works equally well on a real one.

---

## 13. What is not in the diagram, and why

The repository contains more folders than the diagram. They are older experiments or ideas, and the running program does not load them. So do **not** say that we use them:

federated learning, rainflow counting and Miner's rule, crank-angle analysis, an ECU emulator, a graph database, edge computing on the aircraft, MAVLink.

If somebody asks: "We looked at it, but it is not part of the running system. It is a next step."

Three things do run but are left out to keep the slide readable: a check of how trustworthy the twin itself is, a slow adjustment to an ageing engine while everything is normal, and a second learning detector (*reservoir*) for the engine that is being watched.

---

## 14. What we must not claim

| Do not say | Say |
|---|---|
| "It works on real engines" | "We tested it on real NASA recordings of a healthy engine. We have not connected a real engine" |
| "It finds all faults" | "In our simulator the first guess was right for 221 of 284 faults" |
| "Our fly AI is better" | "It is as good as a standard statistical method" |
| "The AI decides" | "Rules and statistics decide. The language model explains" |
| "The engine has 300 hours left" | "Between 8 and 61 hours" (always a range) |
| "Almost no false alarms" | "On 17 hours of real flights the main alarm was silent 99.8 % of the time. It came 5 times by mistake, the drift warning 9 times. Our target is one in ten hours" |
| "It is certified" | "It is a research prototype and only gives advice" |

---

## 15. Say it in two minutes

> "On top you see where the data comes from: our own simulator with five engines, recorded flights, for example from NASA, or a live engine. All of them deliver the same readings: speed, pressures, temperatures and so on.
>
> Then five steps run, always in this order. First the **digital twin** calculates what a healthy engine would show right now. We subtract, and from here on we only look at the difference. Second, **anomaly detection** asks if this difference is unusual. It checks every second and waits until three of the last five checks are unusual, so one short jump does not cause an alarm. Third, the **diagnosis** compares the difference with the pattern of every known fault and gives each one a probability. It also asks if just a sensor is wrong. Fourth, we calculate **how much time is left** until a limit is reached, and how many hours the engine still has. Fifth, we simulate the rest of the **mission** 4,000 times and turn everything into one status, from GO to NO-GO.
>
> The server sends the result to all screens 20 times per second: the live console, the 3D engine, the AI assistant and the mission view.
>
> Everything on this slide really runs. You can open it at www.midnight-ciphers.in."
