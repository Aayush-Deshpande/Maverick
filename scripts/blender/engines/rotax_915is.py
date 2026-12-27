"""Rotax 915 iS: the CAD model of the master file, taken apart into the parts of the official catalogue (parts_915is.py), with the inside added.
Colours after Rotax's product photographs. Fuel pumps, propeller governor and the sensors the master model does not show have an ASSUMED shape and place;
radiator and oil cooler belong to the aircraft and are not modelled; the sensors sit on the parts the catalogue names (coolant p. 62, oil p. 107, crankshaft position p. 24)."""
from pathlib import Path

import boxer4
import fittings as fit
import numpy as np
from mathutils import Matrix, Vector
from parts_915is import BY_MATERIAL, FINISHES, GEARBOX_OBJECT, GLASS, HIDE_IN, OVERRIDE, PROP_FLANGE_X, SEEDS, SPEC, VIEWS, WHOLE
from split import TOLERANCE

X = Vector((1, 0, 0))
MASTER = Path("D:/Programming/PS054/assets/blender/engines/rotax_915is/rotax_915is.blend")
__all__ = ["FINISHES", "GLASS", "HIDE_IN", "OVERRIDE", "VIEWS"]
VALVE = Vector((-424, -300, 99))                    # middle of the overboost valve, in line with the hose of the throttle body
MOVE = {"intercooler": Matrix.Translation((-130, 0, 0)), "magneto_valve_block": Matrix.Translation((-130, 0, 0)), "ambient_sensor": Matrix.Translation((0, -12, 0)),
        "overboost_valve": Matrix.Translation(VALVE) @ Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1))) @ Matrix.Translation((208, 419, -47))}
FITTED = [("prop_governor", "crankcase"), ("prop_governor", "gearbox"), ("wastegate", "turbocharger"), ("boost_pipes", "overboost_valve"), ("boost_pipes", "throttle_body"), ("boost_pipes", "intercooler")]
MAIN = (Vector((-292, -391, -92)), Vector((0, 0, -1)))   # the connectors on the underside of the engine computer
OPEN = {"fuel_pumps": "supply from the tank of the aircraft"}
LOOSE = {"ecu": "screwed to the firewall", "fusebox": "screwed to the firewall", "oil_tank": "screwed to the firewall", "fuel_pumps": "screwed to the firewall", "ambient_sensor": "beside the engine computer"}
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
    for n in EGT:
        at, normal = near(f"exhaust_pipe_{n}", EGT[n])
        fit.probe(k, f"sensor_egt_{n}", at, normal)
    at, a = near("oil_pump", (99, 0, -300))
    k.sensor("sensor_oil_press", at, a, 9, 24)
    at, a = near("oil_pump", (99, -300, -80))
    k.sensor("sensor_oil_temp", at, a, 8, 22)
    at, a = near("expansion_tank", (-40, 400, 125))
    k.sensor("sensor_coolant_temp", at, a, 8, 22)
    at, a = near("ignition_housing", (-280, 40, 400))
    k.sensor("sensor_crank", at, a, 8, 18)
    at, a = near("fuel_pressure_regulator", (-171, 400, 92))
    k.sensor("sensor_fuel_press", at, a, 7, 18)


EGT = {1: (60, -290, -70), 2: (60, 290, -70), 3: (-215, -290, -70), 4: (-240, 290, -70)}              # outside each pipe, just below its flange


def installation(k):
    fit.generator(k, "generator", (-250, 0, 0), (1, 0, 0), 62)
    pump = k.surface.near("oil_pump", (99, 16, -300))[0]
    fit.hose(k, "oil_lines", [pump, (pump.x, pump.y, pump.z - 36), (40, 20, -250), (-60, 20, -330), (-330, -20, -345), (-470, -110, -300), (-480, -135, -230), (-480, -135, -144)], 8)
    fit.cone_filter(k, "air_filter", k.surface.hit("turbocharger", (-240, -600, -233), (0, 1, 0))[0] - Vector((0, -2, 0)), (0, -1, 0))
    fit.fuel_pumps(k, "fuel_pumps", (-470, 170, -90), (1, 0, 0), [(-300, 210, -60), (-262, 256, 60), (-216, 232, 92)])
    fit.crankcase_governor(k, dark=True)
    charge_air(k)


def charge_air(k):
    """Compressor, charge air cooler, overboost valve and throttle joined by hoses, as on the show engine (photograph, AirVenture 2015)."""
    c = "boost_pipes"
    out = k.surface.near("turbocharger", (-420, -205, -238))[0]
    low = k.surface.near("intercooler", (-430, -292, -308))[0]
    top = k.surface.near("intercooler", (-800, -292, 5))[0]
    o, a = Vector((out.x + 6, -204, -236)), Vector((low.x - 6, -292, -308))
    k.pipe(c, "rubber", [o, o - X * 36, a + X * 34, a], 29, 40, 32, step=10, caps=False)
    b, valve = Vector((top.x + 8, -292, 5)), VALVE
    k.pipe(c, "rubber", [b, b - X * 58, b + Vector((-58, -2, valve.z - 5)), Vector((valve.x - 44, valve.y, valve.z)) - X * 20, Vector((valve.x - 40, valve.y, valve.z))], 29, 52, 32, step=12, caps=False)
    k.pipe(c, "rubber", [Vector((valve.x + 38, valve.y, valve.z)), k.surface.near(c, (-400, -300, 100))[0].lerp(Vector((-338, valve.y, valve.z)), .9)], 30, 0, 32, caps=False)
    for p in (o - X * 9, a + X * 9, b - X * 9, Vector((valve.x - 50, valve.y, valve.z)), Vector((valve.x + 50, valve.y, valve.z))):
        k.clamp(c, p, X, 29.5)
