# The Digital Twin Core

A 3D model that rotates on a screen is a picture. A simulator that runs on its own is a calculation. A digital twin is different: it runs beside one particular engine, receives the same operating conditions, predicts what every sensor should read, and learns how that engine differs from the average one.

ANUMAAN's twin does four things for every set of readings:

1. **Predicts** what a healthy engine would show at this lever position, altitude, air temperature and airspeed.
2. **Compares** the prediction with the measurement. The difference is the residual.
3. **Estimates** what no sensor measures: cooling health, peak cylinder pressure, oil-film thickness and more.
4. **Checks itself**, so a twin that no longer fits its engine says so.

---

## The residual: why a twin beats a limit

A cylinder head at 110 °C is normal in a climb on a hot day and a warning in a cold high-altitude loiter. A fixed limit cannot tell the two apart. The twin can, because it knows the operating point:

$$r_i(t) = y_i^{\text{measured}}(t) - y_i^{\text{predicted}}(\text{lever},\ \text{rpm},\ \text{altitude},\ \text{air temperature},\ \text{airspeed})$$

Each residual is then divided by the scatter that this engine shows when healthy, which gives one common scale for every sensor and every engine type:

$$z_i(t) = \frac{r_i(t) - \text{learned offset}_i}{\sigma_i}$$

```mermaid
flowchart LR
    OP["Lever, rpm, altitude, air temperature, airspeed"] --> Model["Nominal engine model"]
    Model --> Expected["Expected readings"]
    Sensor["Measured readings"] --> Diff((minus))
    Expected --> Diff
    Diff --> Cal["This engine's learned offset and scatter"]
    Cal --> Residual["Residual z"]
    Residual --> Detect["Detection and diagnosis"]
```

The prediction covers the air path, fuel flow, power, head and exhaust temperatures, coolant, oil temperature and pressure, and speed. Slow temperatures are integrated in time, so a head that is still warming up after a lever change is not mistaken for a fault. The certified limits stay in force beside all this: the twin adds an earlier warning and never replaces a red line. Details: [Residual Analysis](08-residual-analysis.md).

---

## Learning one particular engine

Two engines from the same production line are never identical. Before monitoring starts, the twin learns from healthy running of its own engine:

- how well this engine breathes (volumetric efficiency) and how its fuel is metered;
- the small remaining offset of every sensor, as a smooth function of the operating point;
- the normal scatter of every sensor.

In simulation, every engine gets its own build variation, drawn once: 2 % in breathing, 6 % in friction, 4.5 % in head cooling, 1.8 % in injector flow and 3.5 % in compressor efficiency (one standard deviation each, assumed values). The twin is never told these numbers. It has to learn them from the readings, as it would on a real engine. The same step runs on frames from an external engine that is connected over the CAN bus.

---

## The state observer

Behind the residuals runs an unscented Kalman filter on the engine's heat balance. For an engine with $n$ cylinders its state is

$$
\mathbf{x} = \big[\, T_{\text{head},1..n},\ T_{\text{coolant}},\ T_{\text{oil}},\ k_{\text{head},1..n},\ k_{\text{radiator}},\ k_{\text{oil cooler}} \,\big]
$$

The temperatures follow the heat balances described in [Engine Physics](06-engine-physics.md). The factors $k$ are health parameters: 1 means "cools as calibrated". The filter estimates them together with the temperatures, so a cooling problem appears as *"head 2 cools at 0.7 of normal"* with an uncertainty, and not only as a hot reading.

- **Inputs:** measured rpm, lever, altitude, air temperature, airspeed and fuel flow.
- **Measurements:** head temperatures, coolant temperature where it is fitted, and oil temperature. A sensor that has been taken out of use is skipped.
- **Pace:** the observer updates every fifth step, with the real elapsed time.

---

## Virtual sensors

Some quantities matter for engine life but have no sensor in service. The twin calculates them from the measured readings. If an input is missing, the result is "no data" and never a substitute number.

| Quantity | How it is obtained | Why it matters |
| :--- | :--- | :--- |
| Peak cylinder pressure | Compression of the measured charge plus the pressure rise from the fuel burnt | Load on pistons, bearings and head bolts |
| Turbine inlet temperature | Mean exhaust temperature minus the heat lost in the manifold (turbocharged engines) | Turbine life |
| Minimum oil-film thickness | Short journal-bearing equation (Ocvirk) with the oil viscosity at the measured temperature | Bearing wear |
| Indicated power | Fuel burnt × heating value × calibrated efficiency | Power margin |

These values are labelled **VIRTUAL** on screen. The bearing dimensions behind the oil-film value are assumed until the manufacturer's drawings are available.

---

## A twin that checks itself

A model that has drifted away from its engine still produces confident numbers. ANUMAAN therefore tests its own twin all the time with standard tools from estimation theory:

- **Innovation consistency:** are the prediction errors as large as the twin says they should be?
- **Whiteness:** do the errors still contain a pattern, which would mean missing physics?
- **Bias:** is the mean error zero?
- **Envelope:** is the engine flying where the twin was validated?

The answer separates three situations that need opposite reactions: the *model* has drifted (calibrate again), the *engine* has changed (maintain it), or a *sensor* is wrong (replace it).

---

## Keeping the test honest

If the simulated engine and the twin were the same calculation with the same numbers, the residual would only show the twin agreeing with itself. Four rules prevent that:

- The simulated engine has its own build variation, sensor noise and wear. The twin sees only its readings.
- Faults change physical parameters of the simulated engine, such as pump wear or injector flow. No reading is edited.
- The code that detects and diagnoses cannot reach the simulator's internal truth. An automatic test scans for it on every change.
- Engines used for testing are never the ones used for training.

The twin has also been run on recorded NASA flights of a Rotax 914. The results are in [Validation and Experiments](21-validation-and-experiments.md).

---

## Related Systems

- [System Architecture](04-system-architecture.md)
- [Engine Physics and Thermodynamics](06-engine-physics.md)
- [Telemetry and Sensors](07-telemetry-and-sensors.md)
- [Residual Analysis](08-residual-analysis.md)
