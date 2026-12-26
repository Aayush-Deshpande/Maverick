# Introducing ANUMAAN

*Anumaan* means inference: concluding what cannot be seen from what can. ANUMAAN is a digital twin for the piston engines of Medium Altitude Long Endurance (MALE) unmanned aircraft, built by team **Midnight Ciphers** for **DRDO problem statement 26054** of the Smart India Hackathon.

A conventional warning system reacts when a reading crosses its limit. By then the fault is often advanced. ANUMAAN compares the engine with a physical model of itself, notices when the two part ways, names the likely cause, shows the part in 3D, and says what it means for the flight.

---

## Three ideas behind the design

1. **The twin lives beside one engine.** It gets the same operating conditions, predicts every reading, and learns how this particular engine differs from the average. It also estimates what no sensor measures, such as peak cylinder pressure and oil-film thickness.
2. **Physics first, learning second.** Altitude, heat and lever changes move every reading. The physical model removes all of that, so the learning methods only see what is left. They need less data, and one detector serves all engines.
3. **An answer, not more data.** The operator sees a status, the cause, the evidence for it, the action, and which airfields are within reach.

---

## Five engines, one code

| Engine | Type | Take-off power | Evidence for its data |
| :--- | :--- | :--- | :--- |
| Rotax 912 iS Sport | 1,352 cm³ petrol, naturally aspirated | 73.5 kW (100 hp) at 5,800 rpm | Operator's manual |
| Rotax 914 | 1,211 cm³ petrol, turbocharged | 84.5 kW (115 hp) at 5,800 rpm | Operator's manual |
| Rotax 915 iS | 1,352 cm³ petrol, turbocharged, intercooled | 104 kW (141 hp) at 5,800 rpm | EASA type certificate, some assumed values |
| Austro AE300 | 1,991 cm³ diesel, turbocharged, intercooled | 123.5 kW (168 hp) at 3,880 rpm | EASA type certificate |
| VRDE/Jayem 2.2 L (parametric model) | 2.2 L diesel, turbocharged, intercooled | 134.2 kW (180 hp) at 3,800 rpm | Public DRDO information, several assumed values |

An engine is a data file. Adding one, or replacing an assumed value with the manufacturer's, needs no change to the code.

---

## From reading to decision

```mermaid
flowchart LR
    A["1. Readings<br/>simulator, recording or CAN bus"] --> B["2. Sensor check"]
    B --> C["3. Twin<br/>expected values, residuals"]
    C --> D["4. Detection and diagnosis"]
    D --> E["5. Remaining life"]
    E --> F["6. Mission: status, glide, divert, work order"]
```

1. **Readings** arrive from the built-in simulator, a recorded flight, or a separate engine on the CAN bus. The rest of the chain does not change.
2. **Sensor check.** A stuck, noisy or missing sensor is set aside, so it is not mistaken for an engine fault.
3. **Twin.** The expected value of every reading is calculated and subtracted.
4. **Detection and diagnosis.** Several detectors watch the residuals. A Bayesian method then compares the pattern with each known fault and gives probabilities, the cylinder and the alternatives.
5. **Remaining life** is a range with a stated confidence of 95 %, never a single figure.
6. **Mission.** The result becomes a status (GO, ADVISORY, CAUTION, NO-GO), a recommended action, the airfields in glide range over real terrain, and a maintenance work order.

Results and how they were measured: [Validation and Experiments](21-validation-and-experiments.md).

---

## Related Systems

- [Understanding the Engineering Problem](02-the-engineering-problem.md)
- [System Architecture](04-system-architecture.md)
- [The Digital Twin Core](05-the-digital-twin.md)
- [Engine Physics and Thermodynamics](06-engine-physics.md)
- [Residual Analysis](08-residual-analysis.md)
- [Fault Diagnosis](11-fault-diagnosis.md)
