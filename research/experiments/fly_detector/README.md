# Fly-inspired detector: does FlyHash earn its place?

Question: FlyHash keeps only which channels stand out, not by how much. Can it be fixed, and does it then beat standard detectors?

**Locked before the final test (23 Dec 2026):** design `Fly + whiten + bias 4`, chosen for the highest share of fault samples caught at 1 % false alarms among the fly variants on the simulator development tails (seeds 1, 2). Final test: tails 1001-1005 and the last ACES flight days, run once.

Run: `python gen_sim.py` (about 7 min, cached), then `python bench_sim.py dev`, `python bench_aces.py dev`, and the same with `test "Fly + whiten + bias 4"`.

## The flaw

Winner-take-all keeps the same units when a deviation grows 10 times, so today's detector (`backend/detect/scorers.py` FlyBloomScorer) cannot tell small from large: the code was identical for 50 of 50 random deviations.

The fix: remove the correlation between channels learned from healthy data (whitening), then add 13 constant reference inputs of size 4. Small deviations lose to the reference, large ones beat it, so the code now depends on size.

## Final test

Final-test files: `results/test_sim.txt`, `results/test_aces.txt` (development: `results/dev_*.txt`). "Caught" = share of fault samples scored above the level that 1 % of healthy samples exceed. "Events" = share of fault runs with a confirmed 3-of-5 alarm at the calibrated threshold.

**Simulator (SIMULATION):** 5 engines x 5 unseen tails, every applicable registry fault at severity 0.3, 0.6 and 1.0.

| Detector | Caught | Events | AUROC |
|---|---|---|---|
| FlyHash today | 8.8 % | 15.5 % | 0.607 |
| **Improved fly** | **40.8 %** | **51.2 %** | 0.745 |
| Mahalanobis | 40.9 % | 51.6 % | 0.753 |
| kNN | 42.6 % | 54.5 % | 0.770 |
| Isolation Forest | 20.1 % | 36.9 % | 0.732 |

- Improved vs today: better on 25 of 25 engine-tails (Wilcoxon p = 6e-8).
- Improved vs Mahalanobis: a tie (-0.1 points, p = 0.77). Improved vs kNN: worse by 1.8 points (p = 8e-6).
- Adding either fly detector to Mahalanobis at the same total false-alarm budget catches nothing more (40.0 % with today's, 40.9 % with the improved one, 40.9 % without).

**NASA ACES (healthy flights REAL_FLIGHT; faults SEMI-SYNTHETIC, simulator effects added to real readings):** 7 unseen days, 17.8 h, 495 fault runs. Share caught, by input type:

| Detector | Raw readings | Minus speed/altitude model | Change within the flight |
|---|---|---|---|
| FlyHash today | 2.5 % | 2.5 % | 2.2 % |
| **Improved fly** | 9.8 % | **8.9 %** | **11.0 %** |
| Mahalanobis | 7.7 % | 7.5 % | 10.3 % |
| kNN | **9.9 %** | 6.3 % | 10.5 % |

The improved detector is level with or slightly ahead of the others here, but all are weak and the gaps were not tested for significance. Do not claim it wins.

**Real false alarms (REAL_FLIGHT), threshold set for 1 %:** on raw readings Mahalanobis gave 2.45 % (worst day 9.4 %) and the improved fly 1.57 % (worst day 6.0 %). Comparing with the same flight a few minutes earlier brought them to 0.73 % (1.8 %) and 0.70 % (1.6 %). So the 1 % promise from calibration days does not carry over to new days unless day-to-day shifts are removed.

## Limits

- About half the fault runs are missed by every detector at this alarm level; many registry faults barely move the 13 features.
- Real flights have only 9 usable channels, one engine, and no real faults.
- The five tails share one simulator, so engine-tails are not fully independent samples.
- "Change within the flight" would hide a fault that grows over many minutes.
- The September E17 figures (15 % vs 94 %) used a few strong faults and older code; use the numbers above instead.

## Related work found after the test (23 Dec 2026)

Not peer reviewed, but public and earlier than ours, so our paper must mention them and must not claim to be first at "fly-inspired detection on machine sensor data" or at spotting the size flaw.

- https://github.com/kwwaleszczynski-del/fly-novelty-scada (Oct 2026): FlyHash with real FlyWire wiring on wind-turbine sensor data. States the same size flaw. Result: mostly negative; real wiring no better than shuffled or random.
- https://github.com/trevin-lee/flyad (Oct 2026): fly detector on particle-physics data. Loses to an autoencoder; real wiring equals random wiring.
- Kleyko and Rachkovskij, arXiv 2501.14741: input preprocessing is a known FlyHash design choice (similarity search, not detection).

Both projects agree with our E19 result: the real fly wiring gives no gain over random wiring.

## In the full app (Beta, decision D83, 23 Dec 2026, SIMULATION)

The improved detector replaced today's one in the runtime. Old and new were run side by side on 142 faults x 3 seeds (426 pairs): top-3, first guess, 3D part and status were the same in every case. In a sample of 2,520 readings the old fly detector was over its threshold on 112 and the new one on 1,147, against 1,134 for the two standard detectors together. So the fly part now does its job, but it finds the same faults the standard detectors already find.
