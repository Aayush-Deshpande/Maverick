# Render free-tier run (17 Dec 2026)

Image `anumaan:prod` (1.01 GB), run with Render free-tier limits: `docker run --cpus=0.1 --memory=512m -e ANUMAAN_ISOLATION=shared`.

| Measure | Result |
|---|---|
| `/health` | 200 at once (Render's health check passes) |
| `/ready` (all 5 engines calibrated) | 241 s |
| Memory after ready | 172 MB of 512 MB |
| Focus engine messages on `/ws/v1` | 2.5 /s |
| Measured `time_scale` | 3.8x (20x needs about 0.5 CPU) |
| Errors in container log | none |

Tick cost on the dev PC: focus engine 6 ms, unwatched engine 5 ms (about 55 % plant integration, the rest
detection and isolation). 20 Hz focus plus 4 engines at the idle rate is about 200 ms CPU per second, twice what
0.1 CPU gives, so the simulation slows down and the state message reports the real `time_scale` (D80). Results do not
depend on speed (T-MIS-2). A 0.1 s plant step would halve the cost but loses the 915 F14 diagnosis (rejected 16 Dec).

Deploy guidance: the free tier runs correctly at about 4x playback and a 4 minute warm-up. For the 20x demo use a
plan with at least 0.5 CPU (Render Starter), `ANUMAAN_ISOLATION=shared`.
