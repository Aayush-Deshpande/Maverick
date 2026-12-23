# Fly-inspired detector: does FlyHash earn its place?

Question: FlyHash keeps only which channels stand out, not by how much. Can it be fixed, and does it then beat standard detectors?

**Locked before the final test (23 Dec 2026):** design `Fly + whiten + bias 4`, chosen for the highest share of fault samples caught at 1 % false alarms among the fly variants on the simulator development tails (seeds 1, 2). Final test: tails 1001-1005 and the last ACES flight days, run once.

Run: `python gen_sim.py` (about 7 min, cached), then `python bench_sim.py dev`, `python bench_aces.py dev`, and the same with `test "Fly + whiten + bias 4"`.
