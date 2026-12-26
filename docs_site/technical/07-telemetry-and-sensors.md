# Telemetry, Engine Link and Sensors

Everything ANUMAAN says starts with a reading from the engine. This page explains which readings it uses, how they arrive, and how a broken sensor is told apart from a broken engine.

## One format for every source

Each second of engine data becomes one **frame**: the readings, their units, and the engine's own clock. The rest of the software sees only frames. It cannot tell where they came from.

```mermaid
flowchart LR
    SIM["Simulator"] --> F["Frame"]
    CAN["Engine on a CAN bus"] --> F
    REC["Recorded flight"] --> F
    F --> CHK["Sensor check"] --> TWIN["Twin, detection, diagnosis"] --> UI["Screens"]
```

A reading the engine does not have stays empty and is shown as NO DATA. It is never filled in.

## What is measured

| Group | Readings |
|---|---|
| Speed and load | Engine speed, propeller speed, throttle, manifold pressure |
| Temperatures | Every cylinder head and exhaust, coolant, oil, gearbox |
| Pressures | Oil, fuel, common rail on the diesels |
| Fuel and timing | Fuel flow, ignition timing (spark engines), injection timing (diesels) |
| Electrical | Bus voltage, alternator current, battery current |
| Vibration | Strength at engine speed, half speed, firing, propeller, gear and turbo frequencies |
| Flight condition | Pressure altitude, outside air temperature, airspeed |

## The live engine link

The application can listen to an engine that is a separate program or a separate computer.

1. **The engine sends** its readings as standard CAN messages. A message list (a DBC file) says which bits mean what.
2. **ANUMAAN only listens.** It never puts a message on the engine's bus, and in this mode the screens cannot start faults or move levers.
3. **It learns this engine first.** The first 15 minutes of healthy running, over cold and hot conditions, teach it what is normal for this one engine. The manual's limits are watched from the first second.
4. **It uses the engine's clock.** A late message does not change the analysis.
5. **Silence is reported.** If nothing complete arrives for two seconds, the readings are withdrawn and the screen says that the link is lost. One missing message leaves a gap in its own readings only.

**Demonstrated** with a simulated engine running as its own program: 1,500 message sets sent, none lost. The application learned the engine over the bus, and then named an oil-pressure fault that only the engine program knew about.

For another engine, two files change: the message list and the map from messages to readings. The program stays the same.

## Checking the bus

Every message is checked before it is used:

- **Unknown sender:** an identifier that is not in the message list.
- **Missing or repeated messages:** each message carries a counter from 0 to 15.
- **Impossible values:** a number outside the range in the message list.
- **Flooding:** far too many messages at once.

The CAN inspector in the application lets you try the first three and see the alert. Recorded flights carry a chain of SHA-256 fingerprints, so a later change to the file is noticed.

## A broken sensor or a broken engine?

| Check | Finds |
|---|---|
| Range and rate of change | A broken wire, a value that jumps faster than metal can heat |
| Standing still | A frozen sensor. "Too still" is learned from the same engine's healthy record |
| Noise | A loose contact |
| Two lanes compared | A dual sensor whose halves disagree |
| Comparison with the twin | A sensor that has slowly drifted |

The last check uses a useful fact: the twin predicts some readings from others. A wrong oil-temperature sensor also makes the expected oil pressure wrong. Oil that is really hot does not.

A sensor that fails a check is set aside, and the twin's estimate is shown in its place, marked VIRTUAL.

## Next steps

Connection to the engine's own bus, processing on board the aircraft and an encrypted data link are part of the [Deployment Roadmap](25-deployment-roadmap.md).

## Related Systems

- [System Architecture](04-system-architecture.md)
- [Residual Analysis](08-residual-analysis.md)
- [Fault Diagnosis](11-fault-diagnosis.md)
- [Vibration Analysis](12-vibration-analysis.md)
