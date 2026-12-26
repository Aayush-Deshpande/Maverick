"""Published life laws, as RATES RELATIVE TO A REFERENCE CONDITION. Every constant names its source; see README.md.

A ratio of 2 means "this part is being used up twice as fast as at the reference condition". The ratios need no
geometry, stress level or absolute life of our engines, which nobody has published.
"""
import numpy as np

R_GAS = 8.314            # J/(mol K)
KELVIN = 273.15

# Oil: apparent activation energy of an engine oil (Shell Helix HX8 5W-40) in air, TG-DSC, average of three methods and all
# conversions; the value at 10 % conversion is the low end. Fire 2024, 7, 401, doi 10.3390/fire7110401.
OIL_EA_J_MOL = 110.50e3
OIL_EA_LOW_J_MOL = 96.08e3

# Alloy 713C (cast turbine wheels): stress-rupture data, Table II of the Nickel Institute datasheet no. 337:
# (test temperature F, stress psi, life h). Rows whose life was cut off in the text layer are left out.
RUPTURE_713C = [
    (2000, 10000, 9), (2000, 7500, 17), (2000, 7500, 33), (2000, 6000, 176), (1800, 27500, 15), (1800, 25000, 25),
    (1800, 22000, 65), (1800, 20000, 132), (1800, 18000, 191), (1800, 16000, 381), (1800, 13000, 943), (1700, 35000, 33),
    (1700, 30000, 103), (1700, 30000, 109), (1700, 25000, 266), (1700, 25000, 327), (1700, 20000, 496), (1700, 20000, 867),
    (1700, 15000, 1896), (1700, 15000, 2376), (1700, 12500, 6905), (1700, 12500, 9602), (1500, 65000, 42), (1500, 65000, 66),
    (1500, 55000, 292), (1500, 45000, 795), (1500, 40000, 1738), (1500, 35000, 3765), (1500, 29000, 12182),
    (1500, 29000, 19862), (1350, 90000, 221), (1350, 80000, 656), (1350, 70000, 2380), (1350, 60000, 5832),
    (1350, 90000, 210), (1350, 80000, 562), (1350, 70000, 2594), (1350, 55000, 12033)]

# A356-T7 + 0.5 % Cu cut from cylinder heads: Coffin-Manson constants by temperature (C): E (MPa), sf', b, ef', c.
# Natesan et al., Materials 2020, 13, 1202, Table 6, doi 10.3390/ma13051202. CAUTION: the transition lives printed in the
# same table do not follow from these constants (check_table6 below).
A356 = {150: (70e3, 421, -0.096, 0.3069, -0.681, 2727), 200: (64e3, 346, -0.087, 0.0497, -0.441, 3745),
        250: (61e3, 231, -0.073, 0.2774, -0.595, 14004)}
A356_EXPANSION = 25.5e-6  # 1/K, same paper: 25 to 26e-6 between 25 and 250 C


def oil_rate(t_c, t_ref_c, ea=OIL_EA_J_MOL):
    return float(np.exp(ea / R_GAS * (1 / (t_ref_c + KELVIN) - 1 / (t_c + KELVIN))))


def _rupture_arrays():
    a = np.array(RUPTURE_713C, float)
    return (a[:, 0] - 32) / 1.8 + KELVIN, np.log10(a[:, 1] * 0.00689476), np.log10(a[:, 2]), a[:, 0]


def fit_larson_miller(mask=None):
    """log10 t = (a0 + a1 s + a2 s^2) / T - C, s = log10(stress MPa): least squares, C fitted, not assumed."""
    t, s, y, _ = _rupture_arrays()
    x = np.c_[1 / t, s / t, s * s / t, -np.ones(len(t))]
    m = np.ones(len(t), bool) if mask is None else mask
    return np.linalg.lstsq(x[m], y[m], rcond=None)[0]


LM = fit_larson_miller()


def rupture_hours(t_c, stress_mpa, p=LM):
    s = np.log10(stress_mpa)
    return float(10 ** ((p[0] + p[1] * s + p[2] * s * s) / (t_c + KELVIN) - p[3]))


def creep_rate(t_c, t_ref_c, stress_mpa=200.0):
    return rupture_hours(t_ref_c, stress_mpa) / rupture_hours(t_c, stress_mpa)


def head_cycles(strain_amplitude, t_c=150):
    e, sf, b, ef, c, _ = A356[t_c]
    lo, hi = 0.0, 20.0
    for _ in range(80):
        mid = (lo + hi) / 2
        if sf / e * 10 ** (mid * b) + ef * 10 ** (mid * c) > strain_amplitude:
            lo = mid
        else:
            hi = mid
    return 10 ** lo / 2


def head_rate(swing_c, swing_ref_c, constraint=1.0):
    """One start-stop cycle: strain amplitude = constraint x expansion x swing / 2 (Azadi and Shirazabad 2013, eq. 1)."""
    amp = lambda d: constraint * A356_EXPANSION * d / 2   # noqa: E731
    return head_cycles(amp(swing_ref_c)) / head_cycles(amp(swing_c))


def check_table6():
    """Transition life implied by the printed constants against the printed transition life."""
    return {t: (round(0.5 * (ef * e / sf) ** (1 / (b - c))), nt) for t, (e, sf, b, ef, c, nt) in A356.items()}
