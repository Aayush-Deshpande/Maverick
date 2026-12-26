# Dataset Strategy

We found no public dataset of a faulty engine of our five types, or of any faulty piston engine on a UAV. That fact shapes how ANUMAAN is tested: faults come from our own physics simulator, public data checks the parts it can, and every result carries a label saying which kind of evidence it is.

---

## Evidence classes

| Label | Meaning | What it can support |
|---|---|---|
| **SIMULATION** | Produced by ANUMAAN's own engine simulator | That a method works on the modelled physics. Never field accuracy |
| **PUBLIC_PROXY** | Measured on public data from another kind of machine | That the method itself is sound |
| **REAL_FLIGHT** | Measured on recorded flights of a target engine | Behaviour on real sensors, for the conditions flown |

## What is actually used

| Source | Class | What it is | What we did with it |
|---|---|---|---|
| **ANUMAAN simulator** | SIMULATION | Mean-value models of five engines with registry faults F01 to F37 and sensor faults S01 to S07 | All fault detection, diagnosis, remaining-life and mission results |
| **NASA C-MAPSS** (FD001 to FD004) | PUBLIC_PROXY | Simulated turbofan run-to-failure data, the standard benchmark for remaining life | Checked the remaining-life method against a baseline |
| **NASA ACES** (2002) | REAL_FLIGHT | 36.0 airborne hours of the Altus II UAV, powered by a Rotax 914. Healthy flights only | Checked the engine limits against real flight; measured detector false alarms; used as a real background for simulated fault effects |

## What was measured

**C-MAPSS (PUBLIC_PROXY, five seeds).** On FD001 the error was 21.9 cycles RMSE against 43.0 for a constant-mean baseline, and the 95 % interval contained the true value 91.0 % of the time. Published deep-learning models reach lower errors. This checks the method, not a piston engine. Report: `docs/verification/bench_cmapss_2026-12-16.md`.

**ACES engine limits (REAL_FLIGHT).** No core temperature or speed limit was crossed in 36.0 hours. The data did expose a mistake: oil runs cooler in cruise than the manual's normal band, and the status logic had treated that as a caution. It is now an advisory. Report: `docs/verification/bench_aces_2026-12-26.md`.

**ACES false alarms (REAL_FLIGHT, research study).** Detectors were fitted on some flight days and tested on seven others. With the threshold set for 1 % false alarms, Mahalanobis distance on raw readings gave 2.5 %, and 9.4 % on the worst day. Comparing each reading with the same flight a few minutes earlier brought that to 0.7 % and 1.8 %. This comparison is not part of the application yet, and it would hide a fault that grows over many minutes.

## What was tried and dropped

- **CWRU and IMS** bearing recordings: raw bearing vibration tests nothing the twin processes in service.
- **ALFA** UAV flights: an electric aircraft, so there is no piston engine to monitor.

## Surveyed, not used

N-CMAPSS, Paderborn, XJTU-SY, FEMTO, SKAB, MIMII and several diesel and journal-bearing sets were reviewed while planning. No ANUMAAN result comes from them.

**Planned next.** Two public datasets fit this project better and are not used yet: the NGAFID maintenance dataset (real Cessna 172 piston-engine flights before and after repairs) and the Marine Engine Fault Dataset (a turbocharged diesel on a test bench with induced faults).

```mermaid
flowchart LR
    SIM["ANUMAAN simulator<br/>SIMULATION"] --> D["Detection, diagnosis,<br/>remaining life, mission"]
    CM["NASA C-MAPSS<br/>PUBLIC_PROXY"] --> R["Remaining-life method check"]
    AC["NASA ACES<br/>REAL_FLIGHT, healthy only"] --> L["Limits and false alarms"]
```

## What is missing

The largest gap is real data from a piston engine with a known fault. Until it exists, diagnosis accuracy is a simulation result, and the VRDE 2.2 L engine model in particular rests mostly on assumed values, marked as such in its configuration.

---

## Related Systems

- [Residual Analysis](08-residual-analysis.md)
- [Remaining Useful Life](14-remaining-useful-life.md)
- [Mission Reliability](17-mission-reliability.md)
