"""Rotax 915 iS: the CAD model of the master file, taken apart into the parts of the official catalogue (parts_915is.py), with the inside added.
Cooler, radiator, air filter, fuel pumps, propeller governor and the sensors the master model does not show stand in representative places;
the sensors sit on the parts the catalogue names (coolant p. 62, oil p. 107, crankshaft position p. 24)."""
from pathlib import Path

import boxer4
import fittings as fit
import numpy as np
from mathutils import Vector
from parts_915is import BY_MATERIAL, FINISHES, GEARBOX_OBJECT, GLASS, HIDE_IN, OVERRIDE, PROP_FLANGE_X, SEEDS, SPEC, VIEWS, WHOLE
from split import TOLERANCE

MASTER = Path("D:/Programming/PS054/assets/blender/engines/rotax_915is/rotax_915is.blend")
__all__ = ["FINISHES", "GLASS", "HIDE_IN", "OVERRIDE", "VIEWS"]
KEEP = .38                                          # share of the triangles of the CAD export
_POINTS = np.array([p for ps in SEEDS.values() for p in ps])
_NAMES = [n for n, ps in SEEDS.items() for _ in ps]


def part_of(object_name, centre, material):
    if object_name in WHOLE:
        return WHOLE[object_name]
    if object_name == GEARBOX_OBJECT:
        return "prop_flange" if centre[0] > PROP_FLANGE_X else "gearbox"
    off = np.abs(_POINTS - centre).max(1)
    if off.min() < TOLERANCE:
        return _NAMES[int(off.argmin())]
    return next((p for m, p in BY_MATERIAL.items() if m in material), None)


def build(k):
    boxer4.inside(k, SPEC)
    gear_pair(k)
    sensors(k)
    installation(k)


def gear_pair(k):
    """Reduction gear 2.5454 : 1 (EASA TCDS E.121) between the crankshaft and the propeller shaft 90 mm above it."""
    ratio, x = 28 / 11, 74
    small = 90 / (1 + ratio)
    k.gear("gearbox_gears#1", "steel", small, 24, (x, 0, 0), (1, 0, 0), 22, 17)
    k.spin("gearbox_gears#1", (0, 0, 0), (1, 0, 0))
    k.gear("gearbox_gears#2", "steel", small * ratio, 22, (x + 1, 0, 90), (1, 0, 0), 56, 19)
    k.cyl("gearbox_gears#2", "machined", 19, 190, (x - 60, 0, 90), (1, 0, 0), n=36)
    k.spin("gearbox_gears#2", (0, 0, 90), (1, 0, 0), -1 / ratio)
    k.spin("prop_flange", (0, 0, 90), (1, 0, 0), -1 / ratio)


def sensors(k):
    near = k.surface.near
    for n, (x, y) in {1: (0, -1), 2: (-29, 1), 3: (-118, -1), 4: (-147, 1)}.items():
        at, normal = near(f"exhaust_pipe_{n}", EGT[n])
        fit.probe(k, f"sensor_egt_{n}", at, normal, [at + normal * 62 + Vector((-14, 0, 10)), Vector((x - 60, y * 262, -52)), Vector((x - 70, y * 232, 20))])
    at, a = near("oil_pump", (99, 0, -300))
    k.sensor("sensor_oil_press", at, a, 9, 24, [at + Vector((-20, 6, -64)), at + Vector((-70, 10, -40))])
    at, a = near("oil_pump", (99, -300, -80))
    k.sensor("sensor_oil_temp", at, a, 8, 22, [at + Vector((-24, -62, 10)), at + Vector((-60, -50, 46))])
    at, a = near("expansion_tank", (-40, 400, 125))
    k.sensor("sensor_coolant_temp", at, a, 8, 22, [at + Vector((-30, 50, 10)), at + Vector((-70, 30, 10))])
    at, a = near("ignition_housing", (-280, 40, 400))
    k.sensor("sensor_crank", at, a, 8, 18, [at + Vector((0, 24, 60)), at + Vector((-20, 70, 40))])
    at, a = near("fuel_pressure_regulator", (-171, 400, 92))
    k.sensor("sensor_fuel_press", at, a, 7, 18, [at + Vector((-30, 46, 10)), at + Vector((-70, 20, 14))])


EGT = {1: (60, -290, -70), 2: (60, 290, -70), 3: (-215, -290, -70), 4: (-240, 290, -70)}              # outside each pipe, just below its flange


def installation(k):
    fit.generator(k, "generator", (-250, 0, 0), (1, 0, 0), 62)
    (hot, _), (cold, _) = fit.cooler(k, "radiator", (150, -75, -330), (42, 300, 190), [(-118, 60, (-1, 0, 0), 14), (118, -66, (-1, 0, 0), 14)])
    fit.hose(k, "coolant_hoses", [hot, hot + Vector((-60, 0, 0)), (20, -193, -340), (-60, -150, -392), (-330, -150, -395), (-395, -90, -380), (-398, -12, -240), (-385, -12, -118), (-322, -12, -118)], 13)
    fit.hose(k, "coolant_hoses", [cold, cold + Vector((-46, 0, 0)), (60, 90, -330), (96, 190, -220), (150, 176, -40), (130, 150, 90), (60, 120, 120), (22, 104, 124)], 13)
    (a, _), (b, _) = fit.cooler(k, "oil_cooler", (150, 160, -330), (42, 140, 190), [(-40, 74, (-1, 0, 0), 9), (40, 74, (-1, 0, 0), 9)], 24, 14)
    fit.hose(k, "oil_lines", [a, a + Vector((-40, 0, 0)), (64, 60, -220), (90, 30, -180), (99, 16, -140)], 8, 26)
    fit.hose(k, "oil_lines", [b, b + Vector((-60, 0, 0)), (20, 150, -392), (-200, 0, -392), (-440, -70, -385), (-480, -135, -270), (-480, -135, -144)], 8)
    fit.cone_filter(k, "air_filter", k.surface.hit("turbocharger", (-240, -600, -233), (0, 1, 0))[0] - Vector((0, -2, 0)), (0, -1, 0))
    fit.fuel_pumps(k, "fuel_pumps", (-470, 170, -90), (1, 0, 0), [(-300, 210, -60), (-262, 256, 60), (-216, 232, 92)])
    at = Vector((46, -52, 176))
    top = k.surface.near("gearbox", (112, -28, 230))[0]
    fit.governor(k, "prop_governor", at, (-1, 0, 0), (0, 0, 1), [at + Vector((-34, 0, 60)), at + Vector((20, 10, 64)), at + Vector((60, 20, 44)), top])
