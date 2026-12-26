"""Checks of the published data itself: python check_laws.py"""
import json
import numpy as np
import life_laws as L

t, s, y, f = L._rupture_arrays()
x = np.c_[1 / t, s / t, s * s / t, -np.ones(len(t))]
out = {"larson_miller_C": round(float(L.LM[3]), 2), "fit_typical_factor": round(float(10 ** np.std(y - x @ L.LM)), 2), "held_out_temperature_typical_factor": {}}
for h in sorted(set(f)):
    p = L.fit_larson_miller(f != h)
    out["held_out_temperature_typical_factor"][f"{(h - 32) / 1.8:.0f} C"] = round(float(10 ** np.sqrt(np.mean((y - x @ p)[f == h] ** 2))), 2)
out["creep_life_left_per_25C_at_750C"] = {f"{q} MPa": round(L.rupture_hours(775, q) / L.rupture_hours(750, q), 2) for q in (100, 200, 300)}
out["oil_rate_per_10C_from_100C"] = {"Ea 110.5": round(L.oil_rate(110, 100), 2), "Ea 96.1": round(L.oil_rate(110, 100, L.OIL_EA_LOW_J_MOL), 2)}
out["A356_transition_life_from_constants_vs_printed"] = {str(k): v for k, v in L.check_table6().items()}
print(json.dumps(out, indent=1))
json.dump(out, open("results/check_laws.json", "w"), indent=1)
