# Which datasets are worth using

Decision note, 25 Dec 2026. The test for each dataset: does it help show that ANUMAAN works when the simulator is unplugged and a real engine is connected? Sources read: the dataset papers and records named below. None of the "use" results exist yet unless stated.

## Correction

We wrote in several places that no public data of a faulty aero piston engine exists. **That was wrong.** NGAFID (below) has real piston-aircraft flights before and after real engine repairs. What is still true, as far as we found: no public data of a faulty engine of *our* five types, and none from a UAV.

## Decision

| Dataset | What it is | Match with us | Decision |
|---|---|---|---|
| **NASA ACES** (on disk) | Altus II UAV with a Rotax 914, 39.2 airborne hours at 1 Hz, healthy | Same engine type as ours, on a UAV | **Use much more.** We read 10 channels; the files also hold throttle command, manifold pressure, engine-controller speed and fuel data, low- and high-pressure turbo speed, fuel pressure, gearbox temperature, bus voltage, true airspeed |
| **NGAFID maintenance dataset** (Yang and Desell 2022, 10.5281/zenodo.6624956) | 28,935 real Cessna 172 flights, 31,177 h, 23 sensors at 1 Hz, linked to 36 types of unplanned maintenance | Real four-cylinder piston engine: 4 CHT, 4 EGT, oil temperature and pressure, fuel flow, rpm, volts, amps, outside air, altitude, airspeed | **Use.** 1.1 GB benchmark part (4.3 GB full) |
| **Marine Engine Fault Dataset** (BahooToroody et al. 2026, 10.5281/zenodo.19857425) | Turbocharged, intercooled 3-cylinder diesel on a test bench with real induced faults, each after about 1 h healthy | Fault types close to our diesels: air filter clogging, injector nozzle clogging, cooling pump, air cooler, turbine back-pressure | **Use.** 26.5 MB, CC BY 4.0 |
| N-CMAPSS | Higher-fidelity simulated turbofan | Remaining-life method only; still simulated, not a piston engine | Optional. C-MAPSS already covers the method |
| CWRU, IMS, Paderborn, XJTU-SY, FEMTO | Bearing vibration at 12 to 64 kHz | Our input is one frame a second with vibration orders, not raw waveforms | **Do not use.** They would test code the app does not run |
| ALFA | Electric fixed-wing UAV faults | No piston engine | **Do not use** |
| SKAB, MIMII | Water pump rig; factory sounds | None | **Do not use** |
| DEFault (3500 diesel scenarios) | Simulated features at one fixed speed | Simulation again | **Do not use** |

## Limits to state every time

- **NGAFID:** a different engine from our five, with no throttle position or manifold pressure. Labels say a repair happened within days, not what the engine was doing. Published accuracy for "before or after repair" is about 76 %. An independent student analysis (github.com/AlexCode825/csc461-ngafid-maintenance, not peer reviewed) found the signal is mostly oil pressure and not specific to the repaired part. Expect weak results and report them as they are.
- **Marine:** 257 kW at 420 rpm, far larger and slower than ours; one engine; some "faults" imitate a symptom (tape on the filter, a valve in the exhaust).
- **ACES:** healthy only, 2002, and that engine had an extra high-pressure turbo stage, so its induction differs from a standard 914.

## Can we unplug the simulator today?

**Not yet, but the design is close.** Read from the code on Beta:

| Part | State |
|---|---|
| One data format for every source (`backend/core/frame.py`), missing readings stay empty | Ready |
| Detection, diagnosis and status read only that frame (`EngineRuntime.ingest`), enforced by a test | Ready |
| Live feed from outside | **Missing.** The runtime always creates the simulator; CAN mode only sends simulated frames through a CAN encoder and back |
| Calibration | **Missing.** It drives the engine through 14 throttle and altitude settings. A real engine must be calibrated from recorded healthy flight |
| Engines with fewer sensors | **Partly.** Scoring accepts gaps, calibration demands every channel plus throttle |
| Fault signatures | Come from the simulator. They would need checking against real faults |

## Plan

1. **ACES as a live engine.** Build an external source that feeds recorded ACES flights frame by frame into the same runtime, and calibration from recorded healthy days. Success: the console runs on a real Rotax 914 with the simulator off, and we report false alarms on days it was not calibrated on. This is the rehearsal for connecting a real engine.
2. **Marine faults.** Test whether the detectors (including the improved fly detector) flag real induced faults after healthy calibration on the same engine.
3. **NGAFID.** Test whether residual-based detection separates flights before and after engine-related repairs, against simple baselines.

Steps 2 and 3 are for the papers. Step 1 is for the product and the papers. Evidence class: REAL_FLIGHT for ACES. For NGAFID and marine, PUBLIC_PROXY, because they are not our engines.
