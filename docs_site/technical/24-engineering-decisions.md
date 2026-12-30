# Engineering Decisions and What They Cost

This page explains the design choices behind ANUMAAN: the problem, the options, what was chosen, and the price. The full log with dates is in `DECISIONS.md` and `DECISIONS_2.md`; the numbers in brackets (D93) point there.

Evidence is marked **SIM** (our simulator), **PROXY** (public data from another machine) or **FLIGHT** (real flights).

---

## Part 1. System design

### 1. One simulation owner, many viewers (D3, D52)
**Problem.** If every browser started its own simulation, ten viewers would cost ten simulations and see ten different engines.
**Choice.** One process owns the engines. Browsers subscribe over one WebSocket. Each client has a queue that keeps only the newest message.
**Why it works.** For a live display an old reading is worthless, so a slow client skips messages instead of slowing the others.
**Cost.** A client on a poor connection does not see every frame. The recorder keeps them.

### 2. The monitoring code cannot see the truth (D17)
**Problem.** In a simulator the injected fault is known. If the detector could read it, even by accident, every accuracy figure would be worthless.
**Choice.** Two separate objects: a `Frame` holds only what a sensor could measure, a `TruthRecord` holds what the simulator knows. A test scans the monitoring packages and fails if one of them mentions the truth.
**Cost.** More plumbing. In return the same code runs on a real engine, because it only ever needed a `Frame`.

### 3. Engines are data, not code
**Problem.** Five engines with different cylinders, fuels, turbos and limits.
**Choice.** One JSON file per engine. Every value carries where it came from: a manual, public data, a calibration, or an assumption. A test counts engine names in the code, and the count may only go down.
**Cost.** The configuration files are long, and a wrong value there is as harmful as a bug. That is why each has a source.

### 4. Detection, diagnosis, status and advice are separate steps
**Problem.** One model that goes from readings to "do not fly" cannot be checked or argued with.
**Choice.** Residual, alarm, ranked faults, status, action: each step has its own module and tests, and shows its evidence. A language model may explain the result; it never decides (D31).
**Cost.** An error early in the chain travels down it, so each step must be able to say "no evidence".

### 5. Missing means missing
**Problem.** The easy way to handle an absent reading is a default value. A default looks exactly like a measurement.
**Choice.** Missing data stays empty, and the screen shows NO DATA. A quarantined sensor gives no evidence to any step.
**Cost.** Every consumer has to handle "no value". See decision 8 for what happens when this rule is broken.

### 6. Graphics must not freeze the page (D90)
**Problem.** Without a graphics card one 3D frame took 2 to 6 seconds, and every click waited for it.
**Choice.** The 3D view measures its own frame time and lowers its resolution, then rests between frames.
**Result.** A fault click went from 4.3 s to 0.07 s without a graphics card, with no change where there is one.

### 6a. The server image: build each part separately, change as little as possible (D101)
**Problem.** The server runs on small machines, and every update has to be built, uploaded and started there. In the first image, any code change read all manuals again, because that step came last.
**Choice.** One stage per part: packages, calibrated engines, our code. The manual index is made beforehand and stored with the code. Each sees only the files it needs. The final image is a stack of independent layers (`COPY --link`), from rarely to often changed.
**Result (measured, amd64).**

| | Before | After |
|---|---|---|
| Image size | 1.03 GB | 0.86 GB |
| Build from nothing | 193 s | 139 s |
| After changing one line of code | | 6 s, about 7 MB to upload |
| After changing a config | | 3 s, 1 of 15 layers |
| CPU while running | 90 to 890 % | **33 %** |

**The CPU line was a surprise.** The mathematics library started one thread per processor core for tiny matrices, and the cores mostly waited for each other. One thread does the same work.
**Two trade-offs.** The base image is pinned to an exact fingerprint, so every build is the same; Docker's own guide warns that this also stops security fixes, so a monthly proposal to update it is automatic. And we do not count on a download cache: on fresh build machines it is empty, so we use a faster installer instead.
**Sources.** Docker: [building best practices](https://docs.docker.com/build/building/best-practices/), [cache optimisation](https://docs.docker.com/build/cache/optimize/), [Dockerfile reference](https://docs.docker.com/reference/dockerfile/); Astral: [uv in Docker](https://docs.astral.sh/uv/guides/integration/docker/).

### 6b. A measured speed must be measured over time (D101)
**Problem.** The screen said 22 to 28 times real time on a server that ran at 18 to 20.
**Cause.** It averaged the speed of single ticks. With uneven ticks, short intervals count too much: 10 ms and 90 ms in turn give 55 instead of 20.
**Choice.** Simulated time divided by wall time over the last five seconds.

### 6c. A fault must keep its name while it lasts (D102)
**Problem.** On a server, a loss of oil pressure was named correctly and turned into "bad speed sensor" four simulated minutes later. Our tests had only checked the first detection.
**Cause.** A lasting fault changes its face: first low pressure, then hot oil, then a slowing engine. We had stored the late face only if the engine survived for 30 minutes, so the faults that destroy an engine had none. And after the engine stopped, the program went on naming faults.
**Options.** Freeze the first name (then a wrong first name can never be corrected), or teach the later faces.
**Choice.** Teach them, at half and at full strength, as phases of one fault. After a stop, the last name made while running stays.
**Result (SIM, engines not used for learning).**

| | Before | After |
|---|---|---|
| Once found, the right name stays (568 held faults) | 87.8 % of the time | **92.0 %** |
| A wrong name with 70 % confidence or more | 10.2 % of the time | **5.0 %** |
| Right first guess (284 single faults) | 197 | **221** |
| In the first three | 222 | **246** |

**A side effect, and how it was solved.** With its larger pattern, a blocked oil cooler could also explain a drifting oil-temperature sensor. The twin separates them: it predicts oil pressure from oil temperature, so a wrong sensor makes the pressure look wrong too, and really hot oil does not.
**Still confused.** Some faults look the same in the readings we have, for example unstable combustion and an exhaust leak at the same cylinder (F02 and F31).

### 6d. Learn on cold days too (D103)
**Problem.** A repeat of our November evaluation showed 41 false alarms per hour for a healthy AE300. The November report said 0.25.
**Cause.** Two things together. Every point of the calibration run was on a day warmer than standard, so in colder air the program had to guess. And a diesel's full-load fuel is limited by the injectors in cold air, but by the available air in warm air. Where that changes depends on how well *this* engine breathes, which the program had learned only for petrol engines. The exhaust came out 4 °C off, where 1 °C is normal scatter.
**Options.** Accept larger errors everywhere (then real faults are missed too), or calibrate where the engine will fly.
**Choice.** The same number of points and the same duration, now from 15 °C colder to 20 °C warmer than standard, low and high. And the breathing of a diesel is learned from where its fuel limit changes: within 1 % of the true value on 10 unseen engines.
**A wrong turn on the way.** The cold points alone removed the alarms, but moved the error: one healthy engine then read 3 to 4 °C hot in ordinary cruise and was given a fault name. A second check, on diagnosis, found it.
**Result (SIM, 4 unseen engines, 8 hours each).** AE300: 41 false alarms per hour before, **none** after. The normal scatter did not grow, so nothing was made less sensitive.
**Lesson.** A measured number belongs to the version it was measured on. The same holds for a real engine: healthy flights for calibration must include cold and hot days.

### 6e. Listen to an engine, never talk to it (D104)
**Problem.** The simulator lived inside the application. Some values reached the analysis without crossing the CAN bus, which no real engine could do.
**Choice.** A separate mode. The engine is another program, all readings cross the bus with the engine's own clock, and the application only receives. Commands are refused, silence is reported, and a missing message leaves a gap. It is off by default, so the demonstrator behaves as before.
**Result.** 1,500 message sets, none lost; the engine was learned over the bus, and a fault that only the engine program knew about was named.
**What it buys.** For a real engine the message list and the map are exchanged, not the code.

### 6f. A repaired engine is still hot (D106)
**Problem.** After a fault was cleared, the program named a fault for another 3 to 6 minutes, on every engine. The engine was healthy and only cooling down.
**Options.** Wait longer before judging (then a new fault is missed too), or let the twin cool down with the engine.
**Choice.** After a repair the twin starts from the temperatures the engine has at that moment. Both then return to normal together.
**Lesson.** Every automatic test had passed. It was found by switching between engines in the browser and looking.

---

## Part 2. What real flights taught us

In December 2026 the whole application was run on flights of a real Rotax 914, recorded by NASA. It had passed every simulator test. On the real engine it was in alarm 69 % of the time.

| Measure (FLIGHT) | Before (11.1 h) | After (17.1 h) | Target |
|---|---|---|---|
| False alarms per hour | 5.5 | **0.53** (95 % range 0.24 to 1.00) | 0.1 |
| Time in a confirmed alarm | 69 % | 0.8 % | 1 % |
| Time at CAUTION | 99.8 % | 1.7 % | |

The fixes were designed after looking at these flights, so other flights are needed to confirm the result.

### 7. A steady reading is not a broken sensor (D93)
**Problem.** The sensor check called a reading frozen when it did not move for 10 seconds. Our simulated sensors always jitter. A real recorder rounds, so in steady flight healthy readings stand still. Fuel flow was switched off 99.8 % of the time.
**Options.** Loosen the limit (then real failures are missed), remove the check, or learn what is normal for this engine.
**Choice.** Learn, for each sensor, its longest stand-still on healthy flights. It is frozen after three times that. It is also frozen when the twin expects the value to have moved and it has not.
**Why three.** On the calibration days, one day's longest stand-still was at most 2.58 times that of all the other days.
**Cost.** A sensor that sticks in calm flight can go unnoticed for minutes, until the engine changes.

### 8. No invented vibration (D93)
**Problem.** With no vibration sensor, the application generated a waveform from the engine speed and showed its spectrum as readings.
**Choice.** Vibration appears only when the source measured it.
**Lesson.** The code was written so that a panel would never be empty. An empty panel is information.

### 9. Count alarms, not seconds (D95)
**Problem.** The alarm level allowed 1 % of *seconds*. That is 36 seconds of alarm in every hour, while an operator counts *alarms*.
**Choice.** The level is raised until the held-out healthy flights contain no more alarm *events* than 0.1 per hour. Alarms less than a minute apart are one event.
**Cost.** Higher levels miss more small faults. A 1 bar loss of oil pressure over 30 minutes is found on 3 of 7 days.
**Why not an adaptive threshold?** We tested the published method (Gibbs and Candès, 2021) on a real marine diesel. It kept single alarms at 1 % during faults too, because nobody tells it which alarms were real. With our 3-of-5 rule it found nothing (PROXY).

### 10. A drift alarm must know what normal drift is (D95)
**Problem.** The slow-drift detector (CUSUM) adds up small deviations. Healthy engines wander over tens of minutes, so the sum always grew.
**Choice.** Each reading gets an allowance as large as its largest healthy five-minute average. The sum is capped, so the alarm ends soon after the drift does.
**Our mistake.** The first version looked better: the alarm was on for only 5 % of the time. But one engine event in the learning data (decision 12a) had raised the allowance above anything a reading can reach, so for temperatures the alarm was simply off. A slow coolant rise was found on 2 of 7 days.
**Result.** With such events left out: 9 % of the time, and the same coolant rise is found on 6 of 7 days (FLIGHT). Our goal is 1 %.
**Lesson.** Fewer alarms is not better detection. Measure both.

### 10a. Judge a flight only by what other flights taught (D126)
**Problem.** Two weak points had one cause. The drift alarm was often on in healthy flight, and the diagnosis named faults with confidence on a healthy engine. Both had learned what is normal from flights the model already knew.
**Choice.** Each healthy flight is left out once and judged by a model of the others. The differences found this way set the drift allowance, and the diagnosis treats them as noise, including which readings usually move together.
**Result (FLIGHT, 17.1 h).** Confident wrong names of engine faults fell from 6.8 % to 0.2 % of the time. Slow-drift alarms fell from 0.53 to 0.23 per hour, and more of the added slow faults were found (30 instead of 27 of 42).
**Not solved.** When the drift alarm comes, it stays on: 12.4 % of the time, against 9.5 % before and a goal of 1 %. The rest are long flights above 40,000 ft, and only three such flights were available to learn from.
**Lesson.** A model that is asked about its own homework always looks good.

### 11. Recalibrate after each healthy flight
**Problem.** By the later test days the engine ran two to three noise widths warmer than in the first week.
**Choice.** `EngineRuntime.calibrate_from` learns from all earlier flights that ended without a finding.
**Risk.** A slow fault could be learned as normal. A flight may therefore be used only after someone has signed the aircraft off as healthy.

### 12. Cold oil is not an emergency (D94)
**Problem.** Oil below 50 °C gave NO-GO and the advice to reduce power, which cools the oil further.
**Choice.** The Rotax manuals give 50 °C as the condition for applying power after a start. It is an advisory at warm-up speed, NO-GO only when power is applied too early, and a caution when oil cools in a long descent. Low oil *pressure* stays NO-GO.
**Lesson.** The number was right and its meaning was wrong. Read the procedure, not only the table.

### 12a. "Healthy flights" were not all healthy (D100)
**Problem.** We, and our documents, called the NASA flights healthy. While looking for the source of a strange threshold we found an engine turning without combustion: at 44,000 ft the exhaust fell from 710 to 146 °C, the coolant to 22 °C, and both recovered lower down. A search found the same on four flights, each at the start of the descent, for 3 to 13 minutes.
**What we know.** NASA's report calls this engine one of a kind with relatively low reliability. It does not say whether these stops were intended.
**Choice.** They are left out of the learning data and of the healthy hours, and are not given a fault name. The two on test days became the only real engine events we can test on: the application raised an alarm on both, 48 seconds before the exhaust fell below 400 °C.
**Lesson.** A label like "healthy" is a claim. Check it like any other.

---

## Part 3. Replacing numbers we had made up

### 13. Mission reliability (D97)
**Problem.** The screen showed a survival percentage computed carefully from failure rates we had chosen ourselves.
**What we found.** NASA/CR-2001-210647 publishes a Weibull curve for light-aircraft engines. Its plot shows 864 events from 33 aircraft: part repairs, each treated as a separate engine's life. Used as a failure probability it would make engines look far too safe. **Rejected.** The Australian Transport Safety Bureau counted real in-flight failures against hours flown: for Rotax, 87 in six years, 1.56 per 10,000 hours. **Used,** for Rotax only.
**Choice.** Two separate answers. The chance that no engine limit is reached, from this engine's own trends. And the chance of no power loss for an average healthy engine, where a rate is published. The second disappears when a fault is suspected, because an average no longer describes this engine.
**Cost.** The two diesel engines have no survival figure.

### 14. How fast each part is used up (D97)
**Problem.** Damage was computed for cylinder 1 and copied to the others, with a fixed 120 °C limit for all engines. A healthy head was "used up" in about 29 hours.
**Choice.** Published material laws, as a *rate* against the healthy engine in the same flight condition. A ratio cancels what nobody has published for these engines: stress, geometry and absolute life.
**Cost.** We can say "nine times faster", not "40 hours left".

### 15. Remaining life: the engine is the unit (D99)
**Problem.** The 95 % interval was calibrated on samples. Fifteen samples of one engine are not fifteen engines.
**Choice.** Hierarchical conformal prediction (Lee, Barber and Willett, 2023): each calibration engine has the same weight, however many samples it has. All 120 engines are used, each scored by a model that never saw it.
**Result.** On 100 unseen simulated engines, 94 to 97 % for each engine type. Setting 24 engines aside for calibration also worked, but made the interval 40 to 60 % wider.
**What stays open.** The engines that wear out are simulated, with assumed wear speeds. The interval is honest about the simulator, not about a real engine.

---

## Part 4. Things we tried that did not help

- **The fly-inspired detector** ties with simple statistical methods; it does not beat them (SIM). It stays as a second opinion: when it disagrees with a confident diagnosis, that diagnosis is right much less often (D92).
- **The physics model on the NASA aircraft** did not reduce false alarms compared with a plain regression. That engine has an extra turbo and fuel injection, so our model describes a different one (FLIGHT).
- **Softening the diagnosis confidence with one number** made it honest, not more often right. Learning the noise of each reading from recorded faults did both: from 57 % to 82 % right on a real marine diesel (PROXY). It needs recorded faults.

## Rules we would keep on any project

1. Reproduce the failure before fixing it.
2. Write the target down before looking at the result.
3. A number has a source, or it is not shown.
4. Check the source against itself. Two published tables turned out to be unusable, and one "healthy" dataset was not.
5. Passing tests on your own simulator says the code does what you meant, not that you meant the right thing.

## Related Systems

- [Validation and Experiments](21-validation-and-experiments.md)
- [Residual Analysis](08-residual-analysis.md)
- [Mission Reliability Enhancement](17-mission-reliability.md)
