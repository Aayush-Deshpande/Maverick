# C-MAPSS RUL benchmark (2026-12-16)

Evidence class: **PUBLIC_PROXY** (public turbofan simulation; shows the method, not field accuracy on our engines). Script: `scripts/verify/bench_cmapss.py` (protocol in its docstring). Seeds [0, 1, 2, 3, 4]; mean +- std over seeds. Lower RMSE / NASA score is better.

| Subset | Test units | Model RMSE | Baseline RMSE | Model NASA score | Baseline NASA score | 95 % interval coverage | Mean interval width |
|---|---|---|---|---|---|---|---|
| FD001 | 100 | 21.9 +- 0.6 | 43.0 +- 0.1 | 1532 +- 630 | 33083 +- 852 | 91.0 % +- 4.7 | 95.7 +- 15.8 |
| FD002 | 259 | 27.5 +- 0.1 | 54.1 +- 0.0 | 9655 +- 266 | 154394 +- 1653 | 93.2 % +- 1.6 | 74.4 +- 6.7 |
| FD003 | 100 | 19.7 +- 1.3 | 45.0 +- 0.3 | 992 +- 302 | 57562 +- 4464 | 95.4 % +- 2.7 | 86.6 +- 24.1 |
| FD004 | 248 | 28.7 +- 0.2 | 54.9 +- 0.0 | 6255 +- 253 | 187930 +- 3754 | 94.1 % +- 2.2 | 87.3 +- 11.3 |

Baseline (null control): constant prediction = training mean of the capped RUL.
RMSE and NASA score against the true RUL; coverage against the capped truth (cap 125 cycles), the quantity the model predicts.
