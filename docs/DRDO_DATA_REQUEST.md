# Data request: what ANUMAAN needs from real engines

For: the DRDO engineers who hold engine test, flight and maintenance records. From: the ANUMAAN team, PS-26054. Status: 26 December 2026.

ANUMAAN watches a UAV piston engine, names faults and says which parts are being used up. It is built on a simulator and has been tested on 17.1 hours of healthy flight of a real Rotax 914 (NASA). The records below decide what it can be trusted to do on your engines.

## In order of value

| # | Records | Smallest useful amount | What it makes possible |
|---|---|---|---|
| 1 | Healthy flights, raw sensor readings | 10 flights of one engine | Calibration to that engine, and a measured false-alarm rate |
| 2 | Recordings with a confirmed fault | 3 recordings of each fault, at different power settings | A tested diagnosis with a confidence that can be believed |
| 3 | Maintenance and overhaul records with engine hours | All engines of one type | Failure rates and real part lives |
| 4 | Sensor list and calibration | One document per installation | Correct units, ranges and noise |
| 5 | Message definitions of the engine bus | One file | Connecting to a live engine |

If only one can be shared, please choose number 1. If two, add number 2.

## 1. Healthy flights

- **Readings:** engine speed, throttle or lever position, manifold pressure, every cylinder-head and exhaust temperature, coolant, oil temperature and pressure, fuel flow, fuel pressure, bus voltage, outside air temperature, pressure altitude, airspeed. Vibration, if there is an accelerometer.
- **Rate:** once per second or faster, with the original time stamps. Please do not smooth, fill gaps or remove odd values.
- **Coverage:** climb, cruise, descent, hot and cold days, the highest altitude flown.
- **Everything that was not normal:** an engine that stopped or was shut down, even if it was restarted. In the NASA flights we found four such events that no document mentioned.
- **With each flight:** engine serial number (a code is enough), engine hours, and whether anything was found afterwards.

**Why this much.** Our target is 0.1 false alarms per flight hour. To show it with 95 % confidence takes at least 30 healthy flight hours without a single false alarm, on flights the system has not learned from. On the NASA flights we measured 0.53 per hour (95 % range 0.24 to 1.00).

## 2. Confirmed faults

- The same readings, from before the fault appeared until the end.
- What was found on inspection, on which part and cylinder, and roughly when it began.
- Test-bench faults are welcome. Please mark them as induced.
- Useful first: misfire, injector faults, coolant loss, radiator or oil-cooler blockage, low oil pressure, turbo or wastegate faults, and failed sensors.

**Why healthy flights are not enough.** On a real marine diesel, our diagnosis claimed 93 % confidence and was right 57 % of the time. With noise levels learned from recorded faults it claimed 85 % and was right 82 %. Healthy data alone did not give this improvement.

## 3. Maintenance and overhaul records

| Field | Why |
|---|---|
| Engine and part (codes are enough) | To follow one part over time |
| Engine hours and part hours at each event | The life itself |
| Event: failed in flight, found at inspection, replaced on schedule | These are three different things and must not be mixed |
| Engines that did **not** fail, with their hours | Without them every failure rate comes out too high |
| Measured wear at overhaul | Checks the wear laws |

This replaces two things we do not have today: a published failure rate for these engines, for which the application shows *no data*, and real wear speeds, for which the remaining-life hours are a simulation estimate.

## 4. Sensors

Type, position, unit, range, accuracy, rounding step of the recorder, date of last calibration, and known problems. Rounding matters: steady readings from a coarse recorder first looked like broken sensors to our software.

## 5. Engine bus

Message identifiers, byte layout, scaling, units and rates (a DBC file if there is one). We only need to receive.

## Format and handling

- CSV, Parquet, MAT or the recorder's own format with its description.
- Names, places and mission details are not needed. Please remove them.
- The work can be done on your premises and on your computers. The application runs without an internet connection.

## What we give back

For each engine: the measured false alarms per flight hour, which faults were found, missed or named wrongly, and how long each took, on recordings the system had not seen. Results against us are reported like results for us.
