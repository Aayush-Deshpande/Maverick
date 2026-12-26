# Engine Physics and Thermodynamics

Every expected value in ANUMAAN comes from a physical model of the engine: how it breathes, burns fuel, turns the propeller and gets rid of heat. The model is a **mean-value engine model** with separate cylinders. It follows averages over a crank revolution and does not resolve every degree of crank angle, which is why five engines can run at once on an ordinary computer.

The same model serves all five engines. What differs is the data file of each engine, and every value in it carries its origin.

---

## The five engines

| Engine | Type | Bore × stroke | Displacement | Compression | Take-off power |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Rotax 912 iS Sport | Petrol, naturally aspirated | 84 × 61 mm | 1,352 cm³ | 10.5 | 73.5 kW at 5,800 rpm |
| Rotax 914 | Petrol, turbocharged | 79.5 × 61 mm | 1,211 cm³ | 9.0 | 84.5 kW at 5,800 rpm |
| Rotax 915 iS | Petrol, turbocharged, intercooled | 84 × 61 mm * | 1,352 cm³ | 9.0 * | 104 kW at 5,800 rpm |
| Austro AE300 | Diesel, turbocharged, intercooled | 83 × 92 mm | 1,991 cm³ | 17.5 | 123.5 kW at 3,880 rpm |
| VRDE/Jayem 2.2 L (parametric model) | Diesel, turbocharged, intercooled | 85 × 96 mm * | 2,179 cm³ * | 17.2 * | 134.2 kW at 3,800 rpm |

Power figures come from operator's manuals, EASA type certificates and public DRDO information. Values marked * are not published. They are reasoned assumptions, labelled as such in the configuration, and can be replaced by the manufacturer's data without touching the code.

---

## One step of the engine

```mermaid
flowchart TB
    Amb["Atmosphere: pressure, temperature, humidity"] --> Turbo["Turbocharger and intercooler (where fitted)"]
    Turbo --> Ind["Air filter, throttle, intake manifold"]
    Lever["Power lever"] --> ECU["ECU: mixture, timing, limiters"]
    ECU --> Fuel["Fuel per cylinder"]
    Ind --> Comb["Combustion per cylinder"]
    Fuel --> Comb
    Comb --> Rotor["Crankshaft, gearbox, propeller"]
    Comb --> Heat["Heads, exhaust, coolant, oil, gearbox"]
    Rotor --> Vib["Vibration orders"]
    Heat --> Sens["Sensors: noise and rounding"]
    Rotor --> Sens
    Vib --> Sens
```

---

## 1. Atmosphere

The International Standard Atmosphere up to 20 km, with an adjustable temperature deviation and humidity:

$$T_0(h) = 288.15 - 0.0065\,h + \Delta T, \qquad p_0(h) = 101.325\left(1 - \frac{0.0065\,h}{288.15}\right)^{5.256}\ \text{kPa} \quad (h \le 11\ \text{km})$$

Humid air carries less oxygen, so it lowers power slightly.

---

## 2. Turbocharger

The boost controller (a wastegate, or variable turbine vanes on the AE300) holds the charge pressure the engine asks for. What it can deliver is limited by the highest shaft speed, so there is a greatest pressure ratio $\Pi_{\max}$:

$$p_{\text{charge}} = \min\left(p_{\text{target}},\ \Pi_{\max}\,p_0\right), \qquad T_{\text{out}} = T_0\left[1 + \frac{1}{\eta_c}\left(\Pi^{\frac{\gamma-1}{\gamma}} - 1\right)\right]$$

Above some altitude the target can no longer be reached and power falls. This *critical altitude* is not switched on by a rule. It emerges from $\Pi_{\max}$, which is calibrated to the documented value. The intercooler then removes part of the temperature rise.

---

## 3. Air intake

Air flows through the filter and the throttle into the manifold, and from there into the cylinders:

$$\frac{dp_m}{dt} = \frac{R\,T_m}{V_m}\left(\dot m_{\text{throttle}} - \dot m_{\text{cyl}}\right), \qquad \dot m_{\text{cyl}} = \eta_v\,\frac{p_m}{R\,T_m}\,V_d\,\frac{\text{rpm}}{120}$$

The throttle flow is that of a compressible orifice, with $r = p_m / p_{\text{up}}$:

$$
\Psi(r) = \begin{cases}
\sqrt{\gamma}\left(\dfrac{2}{\gamma+1}\right)^{\frac{\gamma+1}{2(\gamma-1)}} & r \le r^* \quad \text{(choked)} \\[10pt]
\sqrt{\dfrac{2\gamma}{\gamma-1}\left(r^{\frac{2}{\gamma}} - r^{\frac{\gamma+1}{\gamma}}\right)} & r > r^*
\end{cases}
$$

A diesel has no throttle. There, the lever sets the injected fuel quantity.

---

## 4. Combustion

For every cylinder separately:

$$W_{\text{ind}} = m_{\text{fuel, burnt}} \cdot \text{LHV} \cdot \eta_i \cdot f_\lambda \cdot f_{\text{timing}}$$

- **Rich mixture:** only as much fuel burns as there is oxygen for.
- **Lean mixture:** efficiency falls, and past the lean limit the cylinder misfires.
- **Diesel:** the smoke limit caps the fuel for the air available. The lower of the injector limit and the air limit decides the power.
- **Ignition timing:** every degree away from the best timing costs work. The ECU retards the spark when knock approaches.

The efficiency $\eta_i$ is not guessed. At start it is solved so that the model gives the published take-off power at sea level (status CALIBRATED).

---

## 5. Speed

The crankshaft speed follows from the torque balance with the propeller through the gearbox ratio $G$:

$$J\,\frac{d\omega}{dt} = Q_{\text{engine}} - \frac{Q_{\text{propeller}}}{G}, \qquad P_{\text{propeller}} = C_p\,\rho\,n^3 D^5$$

With a governed propeller the blade angle holds the speed, so a loss of power shows in other readings and not in rpm. The diagnosis knows which propeller is fitted and expects the right pattern. Friction rises with speed: $\text{FMEP} = a + b\,N + c\,N^2$.

---

## 6. Heat and oil

Each head, the coolant, the oil and the gearbox has its own heat balance. For cylinder $i$:

$$C_h\,\frac{dT_i}{dt} = \text{heat from combustion}_i - G_{\text{coolant}}\,(T_i - T_{\text{coolant}}) - G_{\text{air}}\,(T_i - T_0)$$

Cooling by air scales with $(\rho V)^{0.8}$, so a hot day, high altitude or slow flight runs hotter, as in reality. The exhaust temperature follows from the energy that is neither turned into work nor lost to the walls.

Oil pressure depends on speed, pump condition and viscosity, up to the relief valve:

$$p_{\text{oil}} = \min\left(p_{\text{relief}},\ k \cdot \text{rpm} \cdot \text{pump health} \cdot \frac{\mu(T_{\text{oil}})}{\mu_{\text{ref}}}\right)$$

Below the minimum pressure, bearing friction rises, which heats the oil, which thins it further. In the end the engine seizes. This chain is not scripted: it follows from the equations.

---

## 7. Vibration

The vibration level is calculated per *order*, a multiple of the crank speed, from the torque of each cylinder:

$$A_m = \frac{1}{n}\left|\sum_k T_k\,e^{-i m \theta_k}\right|$$

If all cylinders work equally, only the firing order remains. A weak cylinder makes the half order and the first order rise, which is how a misfire shows itself. Propeller imbalance and gearbox wear have their own orders. See [Vibration Analysis](12-vibration-analysis.md).

---

## Why faults look realistic

A fault changes a physical parameter, never a reading. The readings then follow:

| Fault | What is changed | What follows |
| :--- | :--- | :--- |
| Misfire in cylinder 2 | Combustion quality of that cylinder | Its exhaust gets colder, power falls, half-order vibration rises |
| Wastegate stuck open | No boost | Manifold pressure and power fall, more so with altitude |
| Oil cooler blocked | Heat transfer to air | Oil temperature climbs over minutes, oil thins, pressure sags |
| Radiator blocked | Radiator effectiveness | Coolant and all heads warm together |

Because several readings move together in a physical pattern, the diagnosis can tell causes apart: [Fault Diagnosis](11-fault-diagnosis.md).

---

## Checks

Automatic tests compare the model with published data: take-off and continuous power, critical altitude, fuel consumption, and temperatures on standard and hot days. The results are in [Validation and Experiments](21-validation-and-experiments.md).

---

## Related Systems

- [The Digital Twin Core](05-the-digital-twin.md)
- [Telemetry and Sensors](07-telemetry-and-sensors.md)
- [Residual Analysis](08-residual-analysis.md)
- [Vibration Analysis and Order Tracking](12-vibration-analysis.md)
