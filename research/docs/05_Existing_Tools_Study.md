# Existing tools and products

Descriptions below are general and taken from public product pages and repositories. Check the vendor page again before quoting a specific feature in a document.

| Tool / product | Category | What it does | Why ANUMAAN still matters |
|---|---|---|---|
| Engine data monitors for piston aircraft (e.g. J.P. Instruments EDM series, Garmin engine indication systems) | cockpit instrument | display and record EGT, CHT, oil, fuel per cylinder; alarm on fixed limits | thresholds only; no expectation model, no diagnosis, no RUL |
| Post-flight analysis services for piston engines (e.g. Savvy Aviation's SavvyAnalysis) | cloud analytics | upload monitor logs; experts and software look for patterns after the flight | offline and human-driven; not live in a GCS |
| Rotax diagnostic software for iS engines (BUDS) | OEM maintenance tool | reads ECU fault codes and logged data from Rotax iS engines | one manufacturer; fault codes only after the ECU detects them |
| Large-engine health monitoring (turbofan OEM programmes, e.g. GE, Rolls-Royce, Pratt & Whitney digital services) | OEM fleet service | model-based monitoring and prognostics for airline turbofans | not available for small piston engines or for Indian UAV programmes; closed |
| General digital-twin platforms (e.g. Azure Digital Twins, AWS IoT TwinMaker, Siemens) | cloud platform | modelling and data plumbing for twins | provide infrastructure, not engine-specific detection or diagnosis |
| Open-source autopilot logs (ArduPilot / PX4 with EFI status messages) | UAV software | log engine data from electronic fuel injection units | logging, no health analytics |
| Public hackathon prototypes for PS-26054 (GitHub, 2025-2026) | student prototypes | dashboards, synthetic data, rule or tree classifiers | no measured evaluation, no real-data check, single engine |

## Why the project still matters

1. Indian MALE programmes (TAPAS with the VRDE diesel) need an indigenous, open monitoring layer that is not tied to one engine maker.
2. Small piston engines lack the model-based monitoring that turbofans have had for decades.
3. ANUMAAN shows the full chain (detect, diagnose, predict, advise) with measured numbers and stated uncertainty, which none of the tools above offers for this engine class.
