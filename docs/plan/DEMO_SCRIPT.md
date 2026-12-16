# ANUMAAN demo script (about 8 minutes)

**Who this is for:** Prasad, presenting to a DRDO panel.

Rehearse it 3 times, and record one clean run as a backup video. Every claim made on stage below is backed by a report or a test, and that evidence is named in brackets.

## Before the panel (10 min before)

1. Start the backend: run `launch_backend_server.bat`. Wait until `http://localhost:8000/ready` shows `ready: true` (about 20–30 s).
2. Start the frontend: `cd frontend && npm run dev`, then open `http://localhost:5173`.
3. Open the same address on your phone using the QR code in the console. The phone joins the same simulation.
4. Run `npm run e2e` once if there is time. It should show 8 passed.

## 1. The problem (1 min), on the landing page

"A MALE UAV has one engine and no pilot to feel it fail. Fixed redlines alarm too late, or too often. We checked this on 39 hours of real Rotax 914 flight data: the manual's 'normal' oil-temperature band would have shown amber for 93 % of a healthy flight." [bench_aces]

## 2. The twin (1.5 min), in the engine console

- Pick the Rotax 912 iS. Readings, limits and the 3D engine are all live.
- Then say: "Every number comes from the simulation and the engine's published data, with its source. The simulation runs at 20x, and the results are identical at any speed." [T-MIS-2, D80]

## 3. Engine fault (2 min)

1. Inject **F23, oil pressure loss**.
2. Show three things:
   - Residuals rise before any redline.
   - The diagnosis reads "F23 suspected", with its supporting channels.
   - The oil system lights up in 3D on the laptop **and** the phone at the same moment. [e2e: two devices]
3. Ask the copilot "What is wrong and what do I do?". Then ask a follow-up, "and how long do I have?", to show that it remembers the conversation. [golden answers, copilot memory]

## 4. Sensor or engine? (1.5 min)

1. Clear the fault, then inject **S03, sensor drift on oil temperature**.
2. Say: "Only one channel moves, so it's the sender, not the engine. The offset keeps growing, so it's a drift, not a bias. No abort, just replace the sensor." [test_isolator drift vs bias]

## 5. Prognosis and mission (1 min)

- **RUL:** "This is a 95 % interval, and we measured that it really covers 95 % on our piston-engine simulator." [M4 RUL retrain] Only if asked about public benchmarks: "The same method also holds its coverage on NASA's turbofan run-to-failure data; that checks the method, not piston-engine accuracy." [bench_cmapss]
- **Mission:** show the glide reach on the map.

## 6. Engineering credibility (1 min)

Name these:
- 762 backend tests and 8 browser tests.
- Private simulation per visitor, in 222 MB.
- Explicit roadmap items (certification path, hardware CAN, fleet learning), which we do not claim as built.

## If asked

- **"Is this real time?"** "The live view is 20x accelerated simulated time; the algorithms run on simulated time, so results do not change with speed."
- **"Accuracy on real engines?"** "Real Rotax 914 flight data shows no false limit alarms in 39 h. Faults are simulated, because no public faulted aero-piston data exists, and we label those results SIMULATION."
- **"Why not deep learning?"** "Physics residuals generalise across altitude and weather. The learned classifier is a second opinion, not the decision."
