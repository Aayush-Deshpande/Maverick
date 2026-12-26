# Degradation Modeling: How Fast Parts Are Used Up

A diagnosis says what is wrong now. This page is about the next question: **which part is paying for it, and how fast?**

ANUMAAN answers with a *rate of use*: 1 is the normal rate of the healthy engine in the same flight condition, 2 means the part is used up twice as fast. The comparison is with what the digital twin expects at this altitude, air temperature and power, so a hot climb is not counted as damage. A cooling fault is.

## What runs in the application

| Part | Law | Reading | Constant and source |
|---|---|---|---|
| Oil | Arrhenius ageing | Oil temperature | 110.5 kJ/mol, engine oil in air: Zhao et al., Fire 7 (2024) 401 |
| Turbine wheel | Larson-Miller creep | Turbine inlet temperature, from the exhaust readings | Fitted to the rupture table of cast alloy 713C, Nickel Institute publication 337 |
| Each cylinder head | Coffin-Manson fatigue, one start-stop cycle | That cylinder's own head temperature above outside air | A356 cut from cylinder heads: Natesan et al., Materials 13 (2020) 1202. **Provisional:** a printed value in the same table does not follow from its constants |

Code: `backend/prognose/life_use.py`; constants with sources: `configs/life_laws.json`.

**Rules that keep it honest**

- Outside the temperatures a law was tested at, the answer is *no data*. Diesel turbines run colder than any creep test, so they have none.
- A quarantined or missing sensor gives no life use for its part.
- While a fault is suspected, a rate below 1 is not credited. A dead cylinder cools the exhaust, but it does not save the turbine.
- A reading within two noise widths of the expected one counts as normal.
- A stopped engine is not being used.

**The laws**

$$r_{oil} = \exp\left(\frac{E_a}{R}\left[\frac{1}{T_{expected}} - \frac{1}{T_{oil}}\right]\right) \qquad r_{turbine} = \frac{t_{rupture}(T_{expected})}{t_{rupture}(T)} \qquad r_{head,k} = \frac{N(\Delta T_{expected})}{N(\Delta T_k)}$$

with $\log_{10} t_{rupture} = \frac{a_0 + a_1 s + a_2 s^2}{T} - C$, $s = \log_{10}\sigma$, and $N$ from $\frac{\Delta\varepsilon}{2} = \frac{\sigma_f'}{E}(2N)^b + \varepsilon_f'(2N)^c$.

**Checked (SIMULATION).** Coolant loss raises the rate of every head, a blocked oil cooler raises the oil's first, and a loss of cooling air on cylinder 3 raises cylinder 3 only (`tests/prognose/test_life_use.py`).

## What it does not say

- **Hours.** A rate becomes hours only with a reference life, and none is published for these parts. An overhaul interval is a service limit, not a measured life.
- **Bearings, rings, gears, crankshaft.** Archard wear, ISO 281 and Paris crack growth need loads, clearances, hardness or crack sizes that are not published for these engines. They are not implemented.

## Wear in the simulator

The simulated engines wear slowly so that the remaining-life model has something to learn from (`backend/sim/wear.py`). **Those wear speeds are assumptions**, so the hours in [Remaining Useful Life](14-remaining-useful-life.md) are a simulation estimate, not a measured engine life.

## Related Systems

- [The Digital Twin Core](05-the-digital-twin.md)
- [Remaining Useful Life Estimation](14-remaining-useful-life.md)
- [Mission Reliability Enhancement](17-mission-reliability.md)
