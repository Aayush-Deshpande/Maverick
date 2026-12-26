# Do faults shorten the life of the right part?

**Evidence: SIMULATION.** Run 26 Dec 2026. Constants are published values; engine behaviour is our simulator.

## Question
Remaining life must fall when a fault appears, and the right part must be named. Can published material laws do that, using only measured readings?

## Method
Each law gives a **rate relative to the same engine, healthy, in the same cruise**. 2 means the part is used up twice as fast. Ratios avoid what nobody publishes for our engines: stress, geometry and absolute life.

| Part | Law | Input | Source |
|---|---|---|---|
| Oil | Arrhenius, 110.5 kJ/mol | oil temperature | L4 |
| Turbine wheel | Larson-Miller, fitted to alloy 713C rupture data | turbine inlet temperature (estimated from exhaust readings) | L3 |
| Cylinder head | Coffin-Manson, one start-stop cycle | head temperature minus outside air | L1, L2 |
| Main bearing | Oil film thickness (Ocvirk), as a margin only | speed, load, oil temperature | L6: no failure life possible |

Source numbers: [../../papers/Life_Physics_Sources/README.md](../../papers/Life_Physics_Sources/README.md). Test: 5 engines, 11 faults at half severity, 5 unseen tails (3001-3005), 45 simulated minutes at 75 % lever, 5,000 ft, 20 °C.

## Checks of the published data
- **Creep:** the fit gives C = 19.4 without assuming the textbook 20. Leaving out a whole test temperature, it predicts those rupture times within a typical factor of 1.3 to 1.7 between 732 and 982 °C, and 3.4 at 1,093 °C. 25 °C hotter at 750 °C leaves 23 to 27 % of the life at 100 to 300 MPa, so the unknown stress hardly matters for a ratio.
- **Oil:** 10 °C hotter from 100 °C is 2.2 to 2.5 times faster.
- **Head:** the source table contradicts itself (L1), so head results are provisional until the authors or a second table settle it.

## Result: median rate against the healthy engine

| Fault | Part that should suffer | 912 | 914 | 915 | AE300 | VRDE |
|---|---|---|---|---|---|---|
| F20 coolant loss | head | 3.7 | 16.7 | 17.3 | 6.6 | 9.1 |
| F21 radiator blockage | head | 1.6 | 5.1 | 5.5 | 1.8 | 2.8 |
| F25 oil cooler blockage | oil | 6.1 | 14.3 | 12.9 | 5.9 | 8.8 |
| F23 oil pressure loss | oil | 1.7 | 3.7 | 3.3 | 1.6 | 2.3 |
| F26 bearing wear | oil | 1.3 | 2.9 | 2.6 | 1.3 | 1.9 |

Parts a fault does not heat stay at 1.0. F14 boost leak changes nothing at this cruise.

## What went wrong, and the rule that follows
1. **Misfire (F01) seems to save the turbo** (rate near 0): the dead cylinder cools the average exhaust. Rule: a rate below 1 under a diagnosed fault is never credited as gained life.
2. **The film estimate ignores oil pressure.** In F23 it falls only 5 to 13 % although pressure falls 37 to 49 %. Rule: bearing margin must also use oil pressure; the pressure limit stays the alarm.
3. **Diesel turbines run near 460 to 500 °C**, far below the lowest creep test (732 °C). Rule: outside the tested range the answer is "no data", so the F07 diesel turbine rates in the results file are not used.
4. **Head temperatures (94 to 101 °C) are below the lowest fatigue test (150 °C)**, and the metal at the valve bridge is hotter than the sensor. Only the direction of the head rate is supported today.

## What this does not show
- Hours. A ratio becomes hours only with a reference life. The published overhaul interval is a service limit, not a measured life.
- That damage of different kinds adds up linearly (Miner's rule is a known simplification).
- Anything about a real engine.

## In the application
Since 26 Dec 2026 on Beta (D97): `backend/prognose/life_use.py`, with rules 1, 3 and the per-cylinder heads. Rule 2 (bearing margin with oil pressure) is not built.

## Reproduce
`python check_laws.py` (seconds) and `python fault_response.py` (about 4 minutes, 10 processes). Results: `results/`.
