"""Rotax 914: the shapes of the master file under their right names (parts_914.py), with the inside added. Oil tank, turbo control unit with its
servo and wastegate, fuel pumps, rectifier-regulator, governor, engine mount, cooler, radiator and the sensors are in the parts catalogue but not in the
master model: real parts, representative shape and place."""
from pathlib import Path

import boxer4
import fittings as fit
from mathutils import Vector
from parts_914 import DROP, HEAD_FROM, finish_of, part_of as named

MASTER = Path("D:/Programming/PS054/assets/blender/engines/rotax_914/rotax_914.blend")
SCALE = .001                                       # the master is in millimetres
SPEC = {"bore": 79.5, "stroke": 61, "rod": 104, "x": {1: 0.0, 2: -31.0, 3: -115.0, 4: -146.0}, "side": {1: -1, 2: 1, 3: -1, 4: 1}}     # rod length representative
GLASS = ("crankcase", "gearbox", "ignition_housing", *(f"cylinder_{p}_{n}" for p in ("barrel", "head") for n in SPEC["x"]), *(f"rocker_cover_{n}" for n in SPEC["x"]))
VIEWS = {"close": (1, -1.1, .551), "front_right": (1, -1.1, .55), "rear_left": (-1, 1.1, .6), "inside": (.7, -1, .8)}
HIDE_IN = {"inside": (*GLASS, "airbox", "muffler", "oil_tank")}
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))


def dropped(object_name):
    return bool(DROP.search(object_name))


def part_of(object_name, centre, material):
    return named(object_name, [c * 1000 for c in centre])


def face_parts(object_name):
    """Barrel and head are one piece in the master: (axis, distance from the middle in metres, part inside, part outside)."""
    if "Cylinder_Barrel_" in object_name:
        n = object_name.split("Barrel_")[1][0]
        return 1, HEAD_FROM * SCALE, f"cylinder_barrel_{n}", f"cylinder_head_{n}"
    return None


def finish(object_name, part, material):
    return finish_of(object_name, part)


def build(k):
    boxer4.inside(k, SPEC)
    ratio, x = 51 / 21, 74                          # EASA TCDS E.122: 2.4286 : 1
    small = 90 / (1 + ratio)
    k.gear("gearbox_gears#1", "steel", small, 24, (x, 0, 0), X, 21, 17)
    k.spin("gearbox_gears#1", (0, 0, 0), X)
    k.gear("gearbox_gears#2", "steel", small * ratio, 22, (x + 1, 0, 90), X, 51, 19)
    k.cyl("gearbox_gears#2", "machined", 19, 130, (x - 40, 0, 90), X, n=36)
    k.spin("gearbox_gears#2", (0, 0, 90), X, -1 / ratio)
    k.spin("prop_flange", (0, 0, 90), X, -1 / ratio)
    sensors(k)
    installation(k)


def sensors(k):
    near = k.surface.near
    for n, p in {1: (150, -250, -60), 2: (120, 250, -60), 3: (-290, -240, -40), 4: (-310, 230, -40)}.items():
        at, a = near(f"exhaust_pipe_{n}", p)
        fit.probe(k, f"sensor_egt_{n}", at, a, [at + a * 60 + Vector((-10, 0, 14)), at + a * 50 + Vector((-34, 0, 60))])
    for n, y in ((2, 1), (3, -1)):                  # the 914 measures the head temperature on cylinders 2 and 3
        at, a = near(f"cylinder_head_{n}", (SPEC["x"][n] - 10, y * 215, -120))
        k.sensor(f"sensor_cht_{n}", at, a, 7, 16, [at + Vector((-24, 0, -44)), at + Vector((-60, y * -40, -40))])
    at, a = near("oil_pump", (90, -10, -200))
    k.sensor("sensor_oil_press", at, a, 9, 24, [at + Vector((-20, 6, -64)), at + Vector((-70, 10, -40))])
    at, a = near("oil_pump", (170, -30, -70))
    k.sensor("sensor_oil_temp", at, a, 8, 22, [at + Vector((44, -40, 14)), at + Vector((0, -70, 20))])
    at, a = near("airbox", (-460, -60, 120))
    k.sensor("sensor_airbox_press", at, a, 8, 20, [at + Vector((-54, 20, -20)), at + Vector((-40, 60, -60))])
    at, a = near("airbox", (-460, 40, 120))
    k.sensor("sensor_airbox_temp", at, a, 8, 20, [at + Vector((-54, 20, -20)), at + Vector((-40, 50, -60))])
    at, a = near("ignition_housing", (-240, 60, 160))
    k.sensor("sensor_rpm", at, a, 7, 16, [at + a * 48, at + a * 50 + Vector((0, 40, 0))])


def installation(k):
    fit.generator(k, "generator", (-262, 0, 5), X, 62)
    (hot, _), (cold, _) = fit.cooler(k, "radiator", (170, -80, -300), (42, 300, 190), [(-118, 60, -X, 14), (118, -66, -X, 14)])
    at, a = k.surface.near("water_pump", (-400, -10, -120))
    fit.hose(k, "coolant_hoses", [hot, hot - X * 60, (40, -190, -330), (-40, -120, -350), (-300, -20, -350), (-360, -10, -300), (-360, -10, at.z), (at.x - 4, at.y, at.z)], 13)
    top = k.surface.near("expansion_tank", (-160, 90, 130))[0]
    fit.hose(k, "coolant_hoses", [cold, cold - X * 40, (110, 90, -290), (128, 190, -200), (150, 180, -40), (130, 160, 110), (0, 130, 170), (-90, 60, 150), top], 13)
    (a1, _), (b1, _) = fit.cooler(k, "oil_cooler", (170, 155, -300), (42, 140, 190), [(-40, 74, -X, 9), (40, 74, -X, 9)], 24, 14)
    pump = k.surface.near("oil_pump", (70, 20, -200))[0]
    fit.hose(k, "oil_lines", [a1, a1 - X * 40, (90, 60, -210), (pump.x, pump.y, pump.z - 40), pump], 8, 26)
    tank = Vector((-470, -40, -190))
    fit.hose(k, "oil_lines", [b1, b1 - X * 60, (40, 190, -340), (-200, 60, -360), (-440, 60, -340), (tank.x, tank.y + 40, tank.z - 60), (tank.x, tank.y + 40, tank.z + 4)], 8)
    oil_tank(k, tank)
    at, _ = k.surface.near("turbocharger", (-230, -500, -245))
    fit.cone_filter(k, "air_filter", at + Y * 2, -Y)
    at, a = k.surface.near("carburettor_1", (-240, -300, 80))
    fit.fuel_pumps(k, "fuel_pumps", (-440, -210, 20), X, [(-330, -270, 40), (-280, -270, 70), at])
    base = Vector((46, -52, 176))
    fit.governor(k, "prop_governor", base, -X, Z, [base + Vector((-34, 0, 60)), base + Vector((20, 10, 64)), base + Vector((50, 20, 40)), k.surface.near("gearbox", (100, -28, 230))[0]])
    turbo_control(k)
    engine_mount(k)
    c, p = "voltage_regulator", Vector((-420, 150, 0))
    k.box(c, "machined", (100, 86, 12), p, Z, X, 2)
    k.finned(c, "machined", (100, 84, 24), p + Z * 17, Z, X, 13, 2.2, 1)
    for n in range(6):
        k.box(c, "copper", (10, 6.3, .8), p + Vector((-56, -25 + n * 10, -2)), Z, X, 0)
        k.pipe(c, "loom", [p + Vector((-60, -25 + n * 10, -2)), p + Vector((-84, -20 + n * 8, -8)), p + Vector((-90, 0, -60))], 2, 14, 8)


def engine_mount(k):
    """Tube frame behind the engine, held to the crankcase at four corners through rubber bushes."""
    c, x = "engine_mount", -335
    ring = [(x, -165, 20), (x, -165, -150), (x, 165, -150), (x, 165, 45), (x, 60, 45), (x, -165, 45), (x, -165, 20)]
    k.pipe(c, "paint_white", ring, 9.5, 34, 20, caps=False)
    for y, z, y1, z1 in ((-165, 30, -96, 40), (-150, -140, -84, -118), (150, -140, 84, -118), (165, 30, 96, 40)):
        at, _ = k.surface.near("crankcase", (-215, y1, z1))
        k.pipe(c, "paint_white", [(x, y, z), at - X * 24], 8, 0, 18)
        k.cyl(c, "rubber", 15, 16, at - X * 24, X, n=30, bevel=2)
        k.cyl(c, "steel", 17, 4, at - X * 28, X, n=30, bevel=.8)
        k.cyl(c, "steel", 17, 5, at - X * 8, X, n=30, bevel=.8)


def oil_tank(k, p):
    """Dry-sump oil tank with its bayonet cap, strap and breather."""
    c = "oil_tank"
    k.lathe(c, "machined", [(0, 0), (56, 0), (64, 6), (64, 118), (66, 120), (66, 126), (64, 128), (64, 176), (54, 190), (0, 192)], p, Z, 56, 1)
    k.lathe(c, "paint_black", [(0, 190), (26, 190), (26, 204), (33, 206), (33, 220), (28, 224), (0, 224)], p, Z, 40, 1.5)
    k.box(c, "paint_black", (72, 10, 10), p + Z * 222, Z, X, 3)
    k.ring(c, "steel", 65.6, 63.8, 16, p + Z * 60, Z, 56, .4)
    k.box(c, "steel", (14, 22, 16), p + Vector((-70, 0, 68)), Z, X, 1.5)
    k.bolt(c, p + Vector((-70, 11, 68)), Y, 6)
    for y in (-30, 40):
        k.cyl(c, "steel", 10, 22, p + Vector((0, y, -20)), Z, n=24)
        k.cyl(c, "steel", 13, 9, p + Vector((0, y, -8)), Z, n=6, bevel=.8, segments=1)
    k.pipe(c, "rubber", [p + Vector((30, 30, 188)), p + Vector((30, 30, 210)), p + Vector((60, 60, 214)), p + Vector((70, 70, 120))], 6, 18, 14)


def turbo_control(k):
    """Wastegate lever at the turbine, the servo that pulls it by cable, and the control unit (TCU)."""
    at, a = k.surface.near("turbocharger", (-120, -90, -160))
    c = "wastegate"
    k.cyl(c, "cast_iron", 13, 16, at - a * 3, a, n=30, bevel=1.5)
    k.cyl(c, "steel", 5, 34, at + a * 4, a, n=18)
    u = a.cross(Y).normalized()
    k.plate(c, "steel", [(-9, -9), (9, -9), (5, 48), (-5, 48)], 4, at + a * 28, a, Y.cross(a) if a.cross(Y).length > .1 else X, .6)
    k.cyl(c, "zinc", 5, 12, at + a * 26 + u * 2, a, n=6, bevel=.5, segments=1)
    s = Vector((-330, 96, -30))
    c = "wastegate_servo"
    k.box(c, "plastic", (66, 40, 58), s, Z, X, 5, segments=3)
    k.cyl(c, "machined", 18, 40, s + X * 30, X, n=36, bevel=2)
    k.lathe(c, "machined", [(0, 0), (24, 0), (24, 3), (20, 5), (20, 9), (24, 11), (24, 14), (0, 14)], s - Y * 20, -Y, 40, .4)
    k.plug(c, s - X * 32 + Z * 8, -X, (22, 14, 20), [s + Vector((-80, 20, 20)), Vector((-440, 110, 100))])
    k.pipe(c, "loom", [s + Vector((0, -28, -22)), s + Vector((40, -34, -30)), Vector((-250, 90, -190)), Vector((-150, 60, -150)), at + a * 30 + Vector((0, 30, 20)), at + a * 30], 3, 50, 12)
    c, p = "turbo_control_unit", Vector((-470, 60, 110))
    k.box(c, "machined", (112, 150, 34), p, Z, X, 4, segments=3)
    k.finned(c, "machined", (100, 132, 6), p + Z * 19, Z, X, 14, 3, 1)
    for y in (-60, 60):
        k.bolts(c, [p + Vector((x, y * 1.13, 17)) for x in (-46, 46)], Z, 5)
    k.plug(c, p + Vector((56, -30, 0)), X, (52, 18, 26), [p + Vector((108, -20, -8)), p + Vector((130, 30, -50))])
    k.plug(c, p + Vector((56, 34, 0)), X, (30, 18, 26), [p + Vector((108, 34, -8)), p + Vector((120, 60, -60))])
