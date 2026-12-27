# Deployment Roadmap

From the working demonstrator to a system in a ground control station. Each stage has a clear entry condition and a result that can be checked. The stages build on each other, so value arrives early and risk stays low.

| Stage | What happens | Finished when |
|---|---|---|
| **1. Demonstrator** (today) | Five engines, live display, detection, diagnosis, remaining life, missions, replay, engine link over a CAN bus | Running in a browser and as one container image |
| **2. Replay** | Recorded flights of the operator's engine are played through the unchanged software | False alarms per flight hour measured on flights it has not seen |
| **3. Shadow mode** | Connected to the live bus, listening only. Nobody acts on its advice yet | Its alerts compared with maintenance findings over an agreed period |
| **4. Advisory use** | Operators and maintenance teams see the advice | The acceptance limits agreed with the operator are met |
| **5. Fleet use** | Several aircraft and bases, one maintenance picture | Agreed with the operator |

## Stage 1: what is ready

- **One image, two processor types.** The server is one container image for ordinary (amd64) and ARM computers. It needs about 200 MB of memory and is ready in under a minute.
- **Online with a backup.** The public service runs at [api.midnight-ciphers.in](https://api.midnight-ciphers.in/ready) on an ARM server. A second server takes over when it does not answer.
- **Offline.** No internet connection is needed. The assistant can use a language model on the same computer, or none.
- **Engines are data.** A new engine is a configuration file with a source for every value.
- **The engine link.** The software listens to an engine on a CAN bus, learns its healthy behaviour and watches it ([Telemetry](07-telemetry-and-sensors.md)).

## Stage 2: replay and calibration

**From the operator:** the engine's message list and sensor list, the limits that apply to the installation, and healthy flights covering cold and hot days, climb, cruise and descent.

**From us:** calibration to that engine, and a report with false alarms, detection times and every case that went wrong. At least 30 further healthy flight hours are needed to show our goal of 0.1 false alarms per hour.

## Stage 3: shadow mode

- The bus connection is receive-only, in hardware.
- Fault starting and levers are switched off, as they already are for any live engine.
- Every alert is stored with its evidence, so it can be compared with what the workshop finds.
- Diagnosis confidence is adjusted with the first confirmed findings.

## Stage 4: advisory use

- Roles and sign-in, access tokens on every command, an encrypted link between stations.
- Remaining life re-fitted to the operator's overhaul records.
- Training for operators, using the built-in training mode.

## Stage 5: fleet use

- A shared store for alerts, work orders and engine histories.
- Learning across bases without moving raw flight data. A research prototype exists.
- Lightweight analysis on board, with full analysis on the ground.

## Certification

ANUMAAN gives advice and controls nothing. The path would follow the operator's process (CEMILAC and DO-178C as far as they apply to ground software), starting with stage 3 evidence. The design already helps: tests for every rule, sources for every limit, recorded decisions, and results that can be repeated.

## Related Systems

- [System Architecture](04-system-architecture.md)
- [Validation and Experiments](21-validation-and-experiments.md)
- [Engineering Decisions](24-engineering-decisions.md)
