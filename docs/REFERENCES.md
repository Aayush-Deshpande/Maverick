# References: what each source gave ANUMAAN

For the team, the guide, reviewers and anyone asking "where does this number come from?". Checked 26 December 2026.

Every number in `configs/` carries its own `ref`. This list explains the main sources. The wider reading list for the papers is on branch `research` (`research/papers/`).

## 1. Engine documents

| Source | Used for |
|---|---|
| BRP-Rotax 914 Series Operators Manual, Edition 2 Rev. 0 | 914 limits, boost schedule, warm-up rule for cold oil (p. 3-9), what to do when a limit is passed (ch. 4) |
| BRP-Rotax 912 i Series Operators Manual, Edition 2 Rev. 1 (2019) | 912 iS limits, power ratings, lane check |
| EASA Type-Certificate Data Sheet E.121, issue 17 | 912 iSc and 915 iSc ratings and limits |
| EASA Type-Certificate Data Sheet E.200, issue 12 | AE300 ratings, limits, minimum oil temperature for applying power |

The VRDE engine has no public manual. Its values are marked as public brochure data or assumptions in its configuration file.

## 2. Physics

| Source | Used for |
|---|---|
| Heywood, *Internal Combustion Engine Fundamentals* | Burn behaviour, wall heat, friction, compression exponent, fuel properties |
| Hendricks and Sorenson, SAE 900616 (1990) | Mean-value engine model: filling of the intake |
| ICAO Doc 7488, standard atmosphere | Air pressure, temperature and density up to 20 km |

## 3. Life of parts

| Source | Used for |
|---|---|
| Zhao et al., *Fire* 7 (2024) 401, doi 10.3390/fire7110401 | How fast engine oil ages with temperature |
| Nickel Institute publication 337, alloy 713C | Creep life of cast turbine wheels |
| Natesan et al., *Materials* 13 (2020) 1202, doi 10.3390/ma13051202 | Fatigue of cylinder-head aluminium. Provisional: one printed value contradicts its own table |
| ATSB report AR-2013-107 (2016) | Rotax in-flight engine failures: 87 events, 1.56 per 10,000 flight hours |
| **Rejected:** NASA/CR-2001-210647 (2001) | Its engine curve treats 864 part repairs of 33 aircraft as 864 separate engine lives |

## 4. Detection, diagnosis and uncertainty

| Source | Used for |
|---|---|
| Ledoit and Wolf (2004), covariance shrinkage; implementation in scikit-learn | Distance score of the detector |
| Montgomery, *Introduction to Statistical Quality Control*, ch. 9 | Slow-drift detector (CUSUM) |
| Dasgupta, Stevens and Navlakha, *Science* (2017), doi 10.1126/science.aam9868 | The fruit-fly hashing idea behind the novelty score and the second opinion |
| Angelopoulos and Bates, arXiv 2107.07511 | Conformal prediction: thresholds and intervals |
| Lee, Barber and Willett, arXiv 2306.06342 | Conformal intervals when many samples come from one engine |
| **Tested and rejected:** Gibbs and Candès (NeurIPS 2021), arXiv 2106.00170 | Adaptive thresholds: they missed every fault with our alarm rule, because nobody labels alarms in flight |
| MIL-STD-1629A | Structure of the failure-mode table |

## 5. Data

| Source | Evidence | Used for |
|---|---|---|
| NASA ACES, 2002, doi 10.5067/ACES/MULTIPLE/DATA101 | Real flights, healthy | 36.0 airborne hours of a modified Rotax 914 on the Altus II |
| Marine Engine Fault Dataset 1.0, doi 10.5281/zenodo.19857425 | Real faults, another engine | Tests of detection and confidence (branch `research`) |
| NASA C-MAPSS | Simulated turbofans | Check of the remaining-life method |
| Copernicus GLO-30 | Terrain | Glide and route checks |

## 6. Software practice

| Source | Used for |
|---|---|
| Docker documentation: building best practices, cache optimisation, Dockerfile reference (read 26 December 2026) | Order and independence of the image layers |
| Astral documentation: uv in Docker (read 26 December 2026) | Installing the packages |

## How to cite honestly

- Say what a source was used for, not only that it exists.
- "Tested on real flights" means NASA ACES: healthy, one modified aircraft. It does not mean the diagnosis was tested in flight.
- A rejected source is worth mentioning. It shows the numbers were checked.
