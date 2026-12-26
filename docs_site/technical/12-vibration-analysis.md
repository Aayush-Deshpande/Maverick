# Vibration Analysis

Every combustion stroke, gear tooth and turn of the propeller leaves a trace in the engine's vibration. This page explains how that trace is read, and what ANUMAAN does with it today.

## Why orders and not hertz

A gear mesh or a firing pulse happens a fixed number of times per crankshaft turn. When the speed changes, its frequency in hertz changes too. Counting *per turn* keeps it in one place. That count is called an **order**: 1X is once per crankshaft turn, 0.5X once every two turns.

| Order | Source | What a rise can mean |
|---|---|---|
| 0.5X | One four-stroke cycle | One cylinder works differently: misfire, injector fault |
| 1X | Crankshaft | Worn main bearings |
| Firing order | Combustion of all cylinders | Changes with load |
| Propeller 1X | Propeller | Imbalance |
| Gear mesh | Reduction gearbox | Tooth damage |

## What runs today

- **In the simulator**, a vibration model gives the size of each order in mm/s from cylinder torque, load, propeller speed and faults (`backend/sim/vibration.py`). A simulated accelerometer adds noise.
- **In the monitoring**, each order is one more reading: it is compared with the healthy engine and takes part in alarms and diagnosis.
- **For recorded waveforms**, `backend/dsp/order_tracker.py` extracts orders with a windowed Fourier transform. It assumes a constant speed within the window.
- **Without an accelerometer there are no vibration values.** Until December 2026 the application filled the gap with a waveform generated from the engine speed. That was removed ([Engineering Decisions](24-engineering-decisions.md), decision 8).

## Not built

Resampling by crank angle for changing speed, envelope analysis for early bearing damage, and processing on board the aircraft. They need a waveform recorded together with a crank signal. NASA's flights have no vibration channel, so nothing on this page has been tested on a real engine.

## Related Systems

- [Residual Analysis](08-residual-analysis.md)
- [Fault Diagnosis](11-fault-diagnosis.md)
- [Telemetry and Sensor Intelligence](07-telemetry-and-sensors.md)
