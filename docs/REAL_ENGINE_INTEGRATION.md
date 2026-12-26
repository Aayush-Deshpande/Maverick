# Connecting ANUMAAN to a real engine

Audience: the engineers who would connect ANUMAAN to a real UAV engine or a test bench. Status: December 2026, checked
against the code on branch Beta. The live connection has been run with a simulated engine as a separate program, not on a real engine.

## The idea

The simulator is only a source of readings. Everything after it (detection, diagnosis, status, remaining life, screens)
sees one object, the `Frame` (`backend/core/frame.py`). A frame has no field for a fault, a health value or a remaining
life, so nothing downstream can depend on knowing what the simulator did. A real engine is connected by writing an
adapter that fills the same frame.

    engine ECU -> CAN bus -> decoder (DBC + channel map) -> Frame -> twin, detection, diagnosis, life -> screens

## What exists and what is missing

| Step | Today | Needed for a real engine |
|---|---|---|
| Data contract | `Frame`, version `frame/1`. A reading the engine does not have stays empty; it is never filled in. | Nothing |
| CAN decoding | `backend/sources/can_link.py` decodes frames with a DBC file and a channel map, and checks for lost, unknown and out-of-range messages. It runs on a virtual bus. | The engine's real DBC (or message list), a new channel map, and a receive-only source |
| MAVLink | A parser for EFI_STATUS (#225) in `backend/telemetry/mavlink_efi.py`, tested on its own | Connecting it to the live application |
| Live source | `backend/sources/live_link.py` and `backend/runtime/live_runtime.py` (D104): listen only, engine clock, gaps and silence reported, calibration learned over the bus. Run with a simulated engine as a separate program | The engine's DBC and channel map, `socketcan` instead of `udp_multicast` in `configs/runtime.json`, and a receive-only interface |
| Healthy baseline | `EngineRuntime.calibrate_from` learns a tail from recorded healthy flights: expected readings, alarm levels, normal stand-still and noise of each sensor. Used on NASA flights | Flights of the real tail, and someone who signs that they were healthy |
| Engine data | `configs/engines/<engine>.json`, every value with its source | Values from the manufacturer in place of those marked ASSUMED |
| Remaining life | Trained on simulated engines | Retraining, or at least re-calibration, on the operator's overhaul and wear records |
| Controls | Refused for a live engine (HTTP 409) and disabled on the screens | Nothing |

## Try it on one computer

    set ANUMAAN_LIVE_ENGINE=rotax_912is
    python -m uvicorn backend.server.main:app --port 8000
    python scripts/live/engine_side.py rotax_912is          (in a second window; type "fault F23 1.0")

The application learns the engine from its run-up (900 engine seconds, about 45 s at 20 frames per second) and then watches it.

Known limits of the link: the throttle is sent in steps of 0.5 %, and the second lane of dual sensors is not sent, so a disagreement
between lanes (S07) cannot be seen. A learned calibration is not stored: after a restart the engine has to be learned again.

## What we would ask the operator for

1. The CAN message definitions: identifiers, byte layout, scaling, units and rates.
2. The list of sensors, with ranges and accuracy.
3. Recordings of healthy flights, ten or more per tail if possible, covering climb, cruise, descent, hot and cold days.
4. Maintenance records with dates and engine hours: what was found, what was replaced.
5. The engine limits that apply to the installation.

Fault recordings help to measure accuracy but are not needed to start. Detection compares the engine with a model of the
healthy engine.

## Preparing the data

1. Decode and convert to the units in `Frame` (bar, degrees C, kg/h, ft).
2. Bring all signals to one time base; mark gaps and stale values, do not interpolate over them silently.
3. Remove start-up, shutdown and ground handling from calibration data.
4. Fit the healthy baseline on some flights, and measure false alarms on **other** flights.

## Order of work

1. **Replay first.** Play recorded flights through the unchanged pipeline.
2. **Calibrate** on healthy flights that cover cold and hot days, low and high altitude, and the whole power range. Outside what it has seen, the application is guessing: in the simulator, calibrating on warm days only put a healthy AE300 in alarm for 67 % of cold-day time (D103). Then measure false alarms per flight hour on flights the system has not seen.
3. **Shadow mode.** Connect the live bus read-only. Compare ANUMAAN's alerts with the maintenance findings.
4. **Advisory use** only after step 3 meets the acceptance limits agreed with the operator.

The bus connection should be receive-only in hardware, so ANUMAAN cannot send anything to the engine.

## What the public data can tell us before that

**Done, repeated 27 December 2026:** steps 1 and 2 on NASA ACES. 0.53 false alarms per hour on 17.1 healthy hours of flight the application had not learned from (`docs/verification/bench_aces_app_2026-12-27.md`). See `docs/DRDO_DATA_REQUEST.md` for the records we need.

NASA ACES has flights of the Altus II, a real UAV with a Rotax 914 (one of our five engines). It is the rehearsal for steps 1
and 2. It has no recorded faults, but four descents show the engine turning without combustion for 3 to 13 minutes; the cause is not documented.
The NGAFID maintenance dataset and the Marine Engine Fault Dataset cover real maintenance events and engine faults, but
on other engines. We found no public fault recordings for our five engine types.

Related: decisions D16 and D17 (labels for data and results), D72 (CAN link), D88 (datasets), and
`docs_site/technical/07-telemetry-and-sensors.md`.
