# System Architecture

ANUMAAN is one Python service and one web application. The service simulates or receives an engine, compares it with a model of the healthy engine, and publishes one state message. Every screen, report and the copilot read that same message.

This page describes what runs today. Planned parts are listed at the end.

---

## From reading to advice

```mermaid
flowchart LR
    SRC["Source<br/>simulator, virtual CAN bus or recorded flight"] --> F["Frame<br/>only what sensors measure"]
    F --> S["Sensor check"]
    S --> T["Digital twin<br/>expected healthy reading"]
    T --> R["Residual<br/>measured minus expected"]
    R --> D["Alarm and slow drift"]
    D --> I["Ranked faults"]
    R --> P["Time to a limit, life use, remaining life"]
    I --> ST["Status<br/>GO, ADVISORY, CAUTION, NO-GO"]
    P --> ST
    ST --> M["State message"]
```

| Step | Question it answers | Code |
|---|---|---|
| Source | Where do readings come from? | `backend/sources`, `backend/sim` |
| Sensor check | Can this reading be trusted? | `backend/detect/sensor_fdi.py` |
| Twin | What would a healthy engine read here? | `backend/detect/reference.py`, `backend/twin/sim_ukf.py` |
| Alarm | Is the difference unusual? | `backend/detect/detector.py`, `cusum.py` |
| Diagnosis | Which fault explains it best? | `backend/diagnose/isolator.py`; second opinion `fly_memory.py` |
| Prognosis | When is a limit reached, and which part is being used up? | `backend/prognose` |
| Status | What does the operator need to know? | `backend/status` |
| Outlook | Can the mission be finished? | `backend/mission/outlook.py`, `glide.py` |

`backend/runtime/engine_runtime.py` runs these steps in this order. Its `ingest` function takes one frame, whatever the source.

## The two rules that shape the code

**The monitoring side cannot see the truth.** The simulator keeps the injected fault in a `TruthRecord`. The monitoring side receives only a `Frame`. `tests/test_no_truth_leak.py` fails if a monitoring package touches the truth.

**One owner, many readers.** One process owns the engines. Clients never simulate. Each has a queue that keeps only the newest message, so a slow client cannot slow the others.

```mermaid
flowchart TB
    HUB["RuntimeHub: five engine runtimes, 20 ticks per second"] --> B["State builder: one message per engine"]
    B --> WS["WebSocket /ws/v1, newest message only"]
    WS --> C1["Runtime console"]
    WS --> C2["3D twin"]
    WS --> C3["Tactical workspace"]
    API["REST /api/v1: commands, recordings, missions"] --> HUB
    HUB --> REC["Recorder: Parquet file with a hash manifest"]
```

- **Shared or separate engines.** All visitors can see the same engines, or each can have a private copy (`ANUMAAN_ISOLATION`).
- **Pay for what is watched.** Engines nobody watches tick less often. Slow calculations run every fifth tick or every 30 simulated seconds.
- **Time.** One tick is one simulated second, so a live display at 20 ticks per second runs 20 times faster than real time. All detection uses simulated time and gives the same result at any speed.

## The contract with the screens

The state message is defined once, in `backend/server/state_schema.py`. The TypeScript types are generated from it, and a test fails when the two differ. Missing data is `null`, never a default.

## Security

Commands need a token when `ANUMAAN_API_TOKEN` is set. Input is checked against ranges, allowed web origins come from the environment, and every command is logged. The virtual CAN link checks for unknown messages, gaps and impossible values.

## Measured

2.4 ms from state to screen (95th percentile) and 209 MB of memory at start, on a PC (`docs/verification/perf_2026-12-16.md`).

## Not built

- A hardware CAN bus, MAVLink into the live application, ARINC 429, a radio link.
- Software on board the aircraft.
- Joint learning across bases. There is code for experiments in `backend/federation`; the application does not use it.

[Connecting a real engine](https://github.com/Aayush-Deshpande/Maverick/blob/Beta/docs/REAL_ENGINE_INTEGRATION.md) describes the next steps.

## Related Systems

- [Engineering Decisions](24-engineering-decisions.md)
- [The Digital Twin Core](05-the-digital-twin.md)
- [Residual Analysis](08-residual-analysis.md)
- [Operator Ground Control Station](20-operator-gcs.md)
