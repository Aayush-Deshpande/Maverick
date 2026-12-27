# The Operator Ground Control Station

> ANUMAAN is a research prototype. It is not certified to DO-178C, CEMILAC or ASTM standards.

A pilot and a propulsion engineer look at the same engine and need different things. The pilot wants to know whether the flight can go on and where to land if it can't. The engineer wants the evidence. One screen for both would bury the pilot in detail or leave the engineer guessing, so the ground control station (GCS) gives each of them their own view of the same engine.

Every screen reads the same state message from the server. Two people looking at the same engine see the same status, the same diagnosis and the same numbers.

## The three workspaces

| Workspace | What it is for |
|---|---|
| **Engine runtime** | The main console: all five engines, status, diagnosis, controls, missions and maintenance |
| **3D twin** | The engine in 3D, with the affected parts lit up |
| **Tactical GCS** | A flight-deck layout for one engine, with tabs for the operator, the propulsion engineer, maintenance, the copilot and mission replay |

## The runtime console

Buttons at the top switch between views. The choice stays in your browser and is never sent to the server, so it doesn't change anyone else's screen.

| View | What it shows |
|---|---|
| **Operator** | Status, the five engines, key readings, the 3D view, levers, missions and recording, fault training, time to a limit, remaining life and the mission outlook |
| **Propulsion engineer** | Every reading against its expected value, the ranked faults with their evidence, the twin's health estimates, virtual sensors, vibration orders, ignition or injection timing, and thermal efficiency |
| **Maintenance** | The diagnosis and its evidence, time to a limit, remaining life, and the work orders |
| **Mission** | Levers and missions, a terrain route check with an altitude profile, an engine-out glide check with a divert button, and a map of both ([Missions](16-mission-planning.md)) |

![Operator view of the runtime console](/assets/playwright/08_console_operator_view.png)
*Figure 1: Operator view, Rotax 914 at cruise. SIMULATION evidence.*

![Engineer view: twin and residuals](/assets/playwright/09_engineer_twin_residuals.png)
*Figure 2: Engineer view. Residuals ranked by size, twin health parameters with intervals, virtual sensors and vibration orders.*

![Mission view: route, profile and glide](/assets/playwright/10_mission_route_glide.png)
*Figure 3: Mission view over the Leh tile. A powered route Leh to Thoise with the measured power factor, the altitude profile, an engine-out glide check from 20,000 ft (both airfields BLOCKED_BY_TERRAIN), and the plan view.*

## Status and alarms

The status is one of five words: ENGINE OFF, GO, ADVISORY, CAUTION or NO-GO. Red is used only for NO-GO, amber only for CAUTION and cyan only for ADVISORY, as on a flight deck.

A status is no use without a reason, so everything except GO says why, and every alert comes with a recommended action:

- A limit alert shows the reading and the limit it was compared with.
- A suspected fault takes its action from the fault registry, not from generated text.
- A NO-GO stays on the screen until its cause has cleared and somebody has acknowledged it.
- An alert can be shelved for 10 minutes. A NO-GO cannot.
- Warnings have a sound, which can be switched off.

If a value is missing, the screen says NO DATA. This happens while an engine is still being calibrated, or when it doesn't have that sensor.

## The 3D twin

The 3D view can show the engine solid, as an X-ray, in thermal colours or as a wireframe. When the diagnosis names a fault, the parts involved light up in the colour of the alert, even when other parts are in front of them. See [The 3D Digital Twin](18-3d-digital-twin.md).

For training, you can start a fault yourself. Its parts are then drawn in violet and marked INJECTED, so nobody mistakes the exercise for a diagnosis. The diagnosis itself is never told what was started.

## The copilot

You can talk with the copilot, Maverick, by typing or by voice, the way you would talk with a flight engineer. "Why?" or "and what do I do?" is enough: it remembers the conversation, and it is the same conversation on every screen.

**What it knows.** With every message it gets a fresh picture of the engine: status and its reasons, the diagnosis and how likely it is, every reading with its limits, how the readings were 5, 15 and 60 minutes ago, what happened since, the forecast, the mission, the glide range and the open work orders. It can also search the engine manuals and this documentation, look at another engine, and look back at one reading.

**How it answers.** Short and plain, or as steps, a table or a report when you ask for one. When it uses a manual, it names the page.

**How it stays honest.**

- Every sentence is checked before it is shown. A sentence with a number, an oil grade or a standard that is in none of its data is held back, and so is any claim that the engine is fine while the status says otherwise.
- It says so when something is not known, for example the fuel on board.
- It says that it is an AI when you ask.
- It can't move controls or start faults. It can offer a button, for example to start a recording; nothing happens until you press it.
- It is never told which fault was started for training.

**Hands-free.** Press **Talk** and speak. It answers aloud, listens again, and speaks up when the engine status changes. You can cut in at any time. The browser provides the voice and the listening; Microsoft Edge has the most natural voices.

**Without an AI model** (no internet, or the free quota is used up) it still answers, from the same live data, and the screen says so. A model on your own computer can be used instead of the cloud.

## How the copilot finds the right page

The manuals are cut along their sections, so a procedure or table stays together with its heading. A small model on our server turns every passage, and every question, into a list of numbers that stands for its meaning; the passages closest to the question win. This takes about 5 milliseconds and needs no database.

| Right page among the first five | Earlier word search | Now |
|---|---|---|
| 59 questions used while choosing the method | 53 % | 88 % |
| 40 questions kept aside until the end | 50 % | 80 % |

By chance it would be 8 %. We also tried mixing in word search (81 to 85 %) and a second model that sorts the results (93 %, but over one second per question); the simplest method won.

## Missions and replay

A sortie can be recorded and played back at 1, 2, 5 or 10 times speed. Markers on the timeline show when the status changed, when a fault was first detected and when it was diagnosed. Each recording is sealed with a SHA-256 fingerprint, so a later change to the file is noticed. How recordings are checked: [Missions, Recording and Replay](16-mission-planning.md).

## Quick controls

- **Ctrl+K** opens a command palette for switching engines, views and power settings, starting or clearing a fault, and opening the CAN inspector.
- **A phone or tablet** can join by scanning a QR code. There is nothing to install, and it shows the same engine as the main screen.

## How fast it is

The server sends up to 20 updates a second. On a PC, a new state reached the screen in 2.4 ms (95th percentile, `docs/verification/perf_2026-12-16.md`). Over the internet, the connection adds its own delay.

If the main server stops answering, the website moves to a backup server and says so.

## Checked in a real browser

Automated tests open the application in a real browser. They start faults on all five engines, wait for the diagnosis, clear them again, press the buttons on every screen, and try phone, tablet and laptop sizes. Results: [Validation and Experiments](21-validation-and-experiments.md).

## Related systems

- [System Architecture](04-system-architecture.md)
- [Fault Diagnosis](11-fault-diagnosis.md)
- [Mission Reliability](17-mission-reliability.md)
- [The 3D Digital Twin](18-3d-digital-twin.md)
- [Validation and Experiments](21-validation-and-experiments.md)
