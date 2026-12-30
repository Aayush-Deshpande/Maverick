# End to End Demonstration

One fault, followed from the first small deviation to the limit. **Every number on this page was recorded in one run on 27 December 2026** (SIMULATION). The run can be repeated: `python scripts/verify/demo_run.py`; the recorded output is `docs/verification/demo_run_2026-12-27.txt`.

**The run.** A simulated Rotax 914 the software had not seen before, cruising at 12,000 ft and 75 % lever, 5 °C outside. After 15 minutes of healthy flight its radiator slowly clogs, over 10 minutes, to 70 % of the fault's full strength. Nobody changes the power, so that the whole development can be seen.

| Time after the fault begins | Coolant | What ANUMAAN says |
|---|---|---|
| 0 | 86.6 °C (expected 86.9) | GO. No fault suspected |
| 1 s | 87.4 °C | The slow-drift watch is already on. The fault cannot be visible yet, so this is chance. It names no fault and does not change the status |
| 3 min 21 s | 86.5 °C | Radiator blockage becomes the most likely explanation, 46 % |
| 3 min 26 s | 88.7 °C | **ADVISORY: radiator blockage, 71 %.** Lists the parts under stress: cylinder heads, radiator, head gasket |
| 4 min 25 s | 88.4 °C | Confirmed alarm. Radiator blockage 89 %. The second opinion agrees |
| 10 min | 99.3 °C | Cylinder heads are being used up about 3 times faster than normal |
| 11 min 46 s | 103.7 °C | **CAUTION: the coolant limit will be passed.** Predicted in about 4 minutes |
| 20 min | 115.0 °C | Heads about 12 times faster than normal |
| 22 min 33 s | 120.4 °C | **NO-GO: above the 120 °C limit** of the engine manual |

A fixed limit alone would have spoken at 22 minutes. The fault was named 19 minutes earlier, and the caution came 11 minutes earlier.

## What to notice

- **It names the fault while the temperature still looks normal.** 88.7 °C is far below any limit. It is 2 °C more than a healthy engine would show in this condition, in several readings at once.
- **The status rises in steps.** One uncertain diagnosis does not ground an aircraft.
- **The reason is always shown**: which readings, how certain, which limit.

## What we learned from it

- **The time to the limit was too short.** At 11 min 46 s it said about 4 minutes, with a range of 3.7 to 9.9. It took 10.8. The fault stopped growing after 10 minutes, and the trend could not know that. An early warning is the safer error, but it is an error.
- **This is our own simulator.** On real healthy flights the software still gives 0.35 false main alarms per hour, and it has not been tested on a real radiator blockage.
- **The first version of this run found two bugs.** After the limit had been passed, the outlook went back to "no limit will be reached". And there was no caution before the limit unless a mission was planned. Both are fixed and have tests.

## See it yourself

Start the application, open the runtime console, choose the Rotax 914 and add radiator blockage. The live display runs 20 times faster than real time. The 3D twin shows the parts.

![Live fault with ranked hypotheses](/assets/playwright/04_live_fault_injected.png)
*The runtime console with a fault. Screenshot from an earlier version.*

A video of an earlier version: [youtu.be/L97JAlS9Z7c](https://youtu.be/L97JAlS9Z7c).

## Related Systems

- [Validation and Experiments](21-validation-and-experiments.md)
- [Fault Diagnosis](11-fault-diagnosis.md)
- [Mission Reliability Enhancement](17-mission-reliability.md)
