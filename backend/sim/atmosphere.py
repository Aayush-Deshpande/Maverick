"""ISA atmosphere with ISA deviation and humidity (card M1-02, R 21.4, P Part 4 Step 1.3a). Troposphere and the
isothermal layer above it: -1 km to 20 km (65,617 ft)."""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Optional

# Physical constants (ICAO Doc 7488 standard atmosphere)
T0_K = 288.15                 # sea-level standard temperature
P0_PA = 101325.0              # sea-level standard pressure
LAPSE_K_PER_M = 0.0065        # troposphere temperature lapse rate
PRESSURE_K = 2.25577e-5       # (lapse / T0), 1/m, in p = p0 * (1 - k h)^n
PRESSURE_N = 5.25588          # g / (R_dry * lapse)
R_DRY = 287.05                # J/(kg K), dry air
R_VAPOUR = 461.495            # J/(kg K), water vapour
FT_TO_M = 0.3048
TROPOPAUSE_M = 11000.0
T11_K = T0_K - LAPSE_K_PER_M * TROPOPAUSE_M                              # constant from 11 to 20 km
P11_PA = P0_PA * (1.0 - PRESSURE_K * TROPOPAUSE_M) ** PRESSURE_N
G0 = 9.80665                  # m/s2
FLOOR_M, CEILING_M = -1000.0, 20000.0


def saturation_pressure_pa(t_c: float) -> float:
    """Magnus form (Alduchov-Eskridge constants), over water."""
    return 610.94 * math.exp(17.625 * t_c / (t_c + 243.04))


def covers(altitude_ft: Optional[float]) -> bool:
    """Is this altitude inside the standard-atmosphere layers modelled here? (False for a missing or impossible reading.)"""
    return altitude_ft is not None and FLOOR_M <= altitude_ft * FT_TO_M <= CEILING_M


def isa_temperature_c(altitude_ft: float) -> float:
    return max(T0_K - LAPSE_K_PER_M * altitude_ft * FT_TO_M, T11_K) - 273.15


@dataclass(frozen=True)
class Atmosphere:
    altitude_m: float
    temperature_k: float
    pressure_pa: float
    density_kg_m3: float
    vapour_pressure_pa: float

    @classmethod
    def at(cls, altitude_ft: float, isa_dev_c: float = 0.0, humidity_pct: float = 0.0,
           oat_c: Optional[float] = None) -> "Atmosphere":
        h = altitude_ft * FT_TO_M
        if not covers(altitude_ft):
            raise ValueError(f"altitude {altitude_ft} ft is outside the standard-atmosphere model (-1 km to 20 km)")
        t_isa = isa_temperature_c(altitude_ft) + 273.15
        t = oat_c + 273.15 if oat_c is not None else t_isa + isa_dev_c
        if h <= TROPOPAUSE_M:
            p = P0_PA * (1.0 - PRESSURE_K * h) ** PRESSURE_N
        else:                                            # isothermal: pressure falls exponentially
            p = P11_PA * math.exp(-G0 * (h - TROPOPAUSE_M) / (R_DRY * T11_K))
        rh = min(max(humidity_pct, 0.0), 100.0) / 100.0
        p_v = min(rh * saturation_pressure_pa(t - 273.15), p)
        rho = (p - p_v) / (R_DRY * t) + p_v / (R_VAPOUR * t)
        return cls(altitude_m=h, temperature_k=t, pressure_pa=p, density_kg_m3=rho, vapour_pressure_pa=p_v)

    @property
    def dry_air_mass_fraction(self) -> float:
        """Share of the intake gas mass that is dry air (oxygen carrier); water vapour displaces it."""
        rho_dry = (self.pressure_pa - self.vapour_pressure_pa) / (R_DRY * self.temperature_k)
        return rho_dry / self.density_kg_m3 if self.density_kg_m3 > 0 else 1.0
