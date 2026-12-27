"""Austro Engine AE300 (E4). Sources: the four labelled views, the gearbox and the crankshaft figure of maintenance manual E4.08.04 (fig. 01-1 to
01-7), Austro's product photograph of the bare engine, and the overall size in EASA TCDS E.200 (738 x 855 x 574 mm). Inline 4 (83 x 92 mm), lying 60
degrees to its right.

Two coordinate systems. World: X to the rear, Z up, the crankshaft on the X axis. Engine: the same X, Z along the cylinders
to the head, -Y the intake side (which faces up when installed), +Y the exhaust side. Cylinder 1 is at the belt end (rear).
ASSUMED, not visible in the sources: tooth numbers of the idler gear, the inner shape of the moving parts. What belongs to the aircraft and not to the
engine (radiator, charge air cooler, air filter, engine computer, supply pump) is not modelled.
"""
import math

import bpy
import inline4
from kit import frame as kit_frame
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

TILT = Matrix.Rotation(math.radians(-60), 4, "X")
WORLD = Matrix()
CYL = {1: 135, 2: 45, 3: -45, 4: -135}
DECK, HEAD_TOP = 215, 325
VIEWS = {"photo": (-1, -.62, .22), "front_right": (-1, 1.1, .45), "rear_left": (.9, -1.1, .75), "front": (-1, -.15, .12), "right": (.75, 1.1, .2), "top": (0, -.25, 1), "inside": (-.6, -1, .5)}
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
GLASS = ("engine_block", "cylinder_head", "valve_cover", "injector_cover", "oil_sump", "timing_cover", "gearbox", "head_gasket", "oil_filter", "alternator")          # see-through in the X-ray view
HOUSINGS = GLASS + ("boost_pipes", "exhaust_tailpipe", "wiring_harness", "intake_manifold", "starter", "oil_cooler", "coolant_hoses", "glow_control_unit", "crankcase_breather",
                    "oil_drain_line", "thermostat", "alternator_bracket", "engine_mount", "lifting_eyes")
HIDE_IN = {"inside": HOUSINGS}


FITTED = [("coolant_hoses", "water_pump"), ("coolant_hoses", "thermostat"), ("engine_mount", "gearbox"), ("timing_cover", "water_pump"), ("water_pump", "engine_block"), ("thermostat", "cylinder_head"),
          ("fuel_metering_unit", "hp_fuel_pump"), ("hp_fuel_pump", "cylinder_head"), ("wastegate", "turbocharger"), ("oil_cooler", "oil_filter"), ("engine_block", "oil_sump"), ("rail_pressure_valve", "common_rail"),
          ("starter", "gearbox"), ("prop_governor", "gearbox")]
MAIN = (Vector((282, 150, 300)), Vector((-1, 0, 0)))          # main connector: towards the firewall, above the belt side
OPEN = {"exhaust_tailpipe": "exhaust of the aircraft", "coolant_hoses": "to and from the radiator of the aircraft", "boost_pipes": "to the charge air cooler of the aircraft",
        "crankcase_breather": "return line of the oil separator, hangs free in figure 01-3 of the manual", "fuel_lines_misc": "supply from the low-pressure pumps of the aircraft",
        "intake_manifold": "charge air from the cooler of the aircraft"}


def w(p):
    """World point in engine coordinates."""
    return TILT.inverted() @ Vector(p)


def build(k):
    k.at = TILT
    block(k)
    head(k)
    sump(k)
    inline4.inside(k, inline4.Spec(83, 92, 150, CYL, DECK, HEAD_TOP, 206, 150, -88, -184))
    fuel(k)
    air(k)
    exhaust(k)
    rear(k)
    k.at = WORLD
    gearbox(k)
    upper_side(k)


def block(k):
    """Black painted crankcase with its webs, as in the photograph."""
    c, m = "engine_block", "cast_black"
    k.plate(c, m, [(-102, -62), (102, -62), (104, -30), (96, 28), (80, 74), (72, 96), (72, DECK), (-72, DECK), (-72, 96), (-80, 74), (-96, 28), (-104, -30)], 445, (-225, 0, 0), X, Y, 4)
    for s in (-1, 1):
        for x in CYL.values():
            k.cyl(c, m, 47, 118, (x, s * 30, 96), Z, n=40, bevel=6)
            k.cyl(c, m, 22, 10, (x + 45 if x < 135 else x - 45, s * 70, 150), Y * s, n=30, bevel=2)
        for x in range(-205, 215, 41):
            k.plate(c, m, [(0, 0), (36, 6), (32, 112), (0, 120)], 7, (x, s * 62, -52), X * s, Y * s, 1.5)
        for x in range(-184, 200, 82):
            k.box(c, m, (8, 14, 118), (x, s * 74, 152), Z, X, 2)
        for z, d in ((-54, 98), (34, 92), (100, 72), (206, 72)):
            k.box(c, m, (440, 18, 11), (-2, s * d, z), Z, X, 3)
        for x in range(-200, 215, 58):
            k.cyl(c, m, 11, 30, (x, s * 84, 40), Y * s, r2=9, n=20, bevel=1.5)
    k.cast(c, m, 2.4, 3, .22)
    for s in (-1, 1):
        for x in CYL.values():
            k.lathe(c, "zinc_yellow", [(0, 1.5), (15, 1.5), (16, 6), (18, 6), (18, 0)], (x + 45 if x < 135 else x - 45, s * 80, 150), Y * s, 30, 0.4)
        for x in range(-200, 215, 58):
            k.bolt(c, (x, s * 113, 40), Y * s, 8)
    k.box("head_gasket", "steel_dark", (444, 152, 2.2), (-2, 0, DECK + 1), Z, X, .3)


def head(k):
    c, m = "cylinder_head", "cast"
    k.plate(c, m, [(-80, DECK + 2), (80, DECK + 2), (90, DECK + 40), (90, HEAD_TOP - 8), (84, HEAD_TOP), (-84, HEAD_TOP), (-90, HEAD_TOP - 8), (-88, DECK + 40)], 462, (-236, 0, 0), X, Y, 4)
    for x in CYL.values():
        k.cyl(c, m, 26, 18, (x, -82, DECK + 48), -Y, n=32, bevel=3)                       # intake ports
        k.box(c, m, (70, 20, 52), (x, 90, DECK + 46), Y, X, 5)                            # exhaust flange pads
        for y in (-88, 90):
            k.cyl(c, m, 10, 96, (x + 45, y, DECK + 6), Z, n=24, bevel=2)
    for x in range(-222, 228, 37):
        for s in (-1, 1):
            k.cyl(c, m, 10, 22, (x, s * 86, HEAD_TOP - 22), Z, n=20, bevel=1.5)
    k.lathe(c, m, [(58, 0), (62, 8), (62, 14), (0, 14)], (222, -8, HEAD_TOP - 56), X, 40, 2)
    k.cast(c, m, 2.4, 3, .22)
    c, m = "valve_cover", "cast"
    k.plate(c, m, [(-88, 0), (88, 0), (88, 8), (80, 12), (74, 30), (60, 38), (-60, 38), (-74, 30), (-80, 12), (-88, 8)], 452, (-231, 0, HEAD_TOP + .5), X, Y, 4, segments=3)
    for x in range(-222, 228, 37):
        for s in (-1, 1):
            k.cyl(c, m, 10, 18, (x, s * 86, HEAD_TOP), Z, n=20, bevel=1.5)
    k.cast(c, m, 2.4, 3, .25)
    for x in range(-222, 228, 37):
        for s in (-1, 1):
            k.bolt(c, (x, s * 86, HEAD_TOP + 17.5), Z, 6)
    k.lathe(c, "cast_warm", [(0, 0), (54, 0), (54, 7), (48, 10), (0, 10)], (236, -8, HEAD_TOP - 56), X, 44, 1.2)
    for n in range(6):
        t = 2 * math.pi * n / 6
        k.bolt(c, (241, -8 + 49 * math.cos(t), HEAD_TOP - 56 + 49 * math.sin(t)), X, 6)
    # the smooth injector cover with its slanting bars
    c, m = "injector_cover", "cast_warm"
    k.loft(c, m, [[Vector((x, 2 + a * w, HEAD_TOP + 36 + b * h)) for a, b in ((-58, 0), (52, 0), (56, 12), (50, 30), (36, 40), (0, 45), (-40, 42), (-56, 26))]
                  for x, w, h in ((-196, .84, .55), (-184, .96, .86), (-160, 1, 1), (150, 1, 1), (176, .96, .88), (192, .84, .55))], bevel=6)
    for x in (-128, -58, 12, 82, 146):
        k.pipe(c, m, [(x - 12, -44, HEAD_TOP + 78), (x - 4, -14, HEAD_TOP + 82), (x + 8, 20, HEAD_TOP + 81)], 5.5, 10, 14, squash=.8)
    k.box(c, m, (380, 128, 6), (-2, 0, HEAD_TOP + 39), Z, X, 2)
    k.cast(c, m, 2.0, 5, .28)
    for x in (-170, 0, 170):
        for y in (-58, 56):
            k.bolt(c, (x, y, HEAD_TOP + 42), Z, 6, "steel_dark", socket=True)


def sump(k):
    """Light casting with broad soft flutes."""
    c, m = "oil_sump", "cast_light"
    k.box(c, m, (446, 208, 15), (-2, 0, -70), Z, X, 3)
    half = ((-92, 0), (-93, .30), (-88, .62), (-72, .88), (-42, 1))
    rows = []
    for n in range(45):
        x = -214 + n * 424 / 44
        wave = 1 - .055 * (.5 + .5 * math.cos(2 * math.pi * (x + 214) / 53)) ** 2
        d = (78 + 50 * math.sin(math.pi * min(1, (x + 214) / 150) / 2)) if x < -64 else 46 + 82 * (1 if x < 66 else max(0, .5 + .5 * math.cos(math.pi * min(1, (x - 66) / 42))))
        e = min(1, (x + 214) / 14 + .82, (210 - x) / 14 + .82)
        side = [(a * (1 if b == 0 else wave) * e, -74 - b * d * (.96 + .04 * wave) * e) for a, b in half]
        rows.append([Vector((x, a, z)) for a, z in side + [(-a, z) for a, z in reversed(side)]])
    k.loft(c, m, rows)
    k.cyl(c, m, 27, 42, (-70, -84, -112), (0, -1, .1), n=36, bevel=3)
    k.box(c, m, (80, 12, 66), (70, -92, -122), Z, X, 4)
    for x in range(-212, 220, 36):
        for s in (-1, 1):
            k.cyl(c, m, 10, 17, (x, s * 100, -79), Z, n=20, bevel=1.5)
    k.cast(c, m, 2.2, 5, .26)
    for x in range(-212, 220, 36):
        for s in (-1, 1):
            k.bolt(c, (x, s * 100, -78.5), -Z, 7)
    k.lathe(c, "steel", [(0, 0), (15, 0), (15, 4), (11, 4), (11, 13), (0, 13)], (40, 58, -184), (0, .5, -.86), 6, .8)
    c = "oil_fill_dipstick"
    k.lathe(c, "steel_dark", [(0, 0), (30, 0), (30, 13), (26, 17), (0, 17)], (-70, -126, -108), (0, -1, .1), 36, 1.2)
    k.box(c, "steel_dark", (52, 9, 9), (-70, -146, -106), (0, -1, .1), X, 2.5)
    k.reach(c, (-70, -152, -106), (0, -1, .1), 120, "oil filler cap")
    k.box("sensor_oil_temp", "machined", (74, 60, 5), (70, -100, -122), (0, -1, 0), X, 1.5)
    k.bolts("sensor_oil_temp", [(70 + a, -103, -122 + b) for a in (-28, 28) for b in (-21, 21)], -Y, 6)
    k.sensor("sensor_oil_temp", (70, -103, -122), -Y, 10, 26)


def fuel(k):
    """High-pressure pump at the front of the head, rail along the intake edge, one line to each injector."""
    rail_y, rail_z = -76, HEAD_TOP + 56
    c = "common_rail"
    k.cyl(c, "gunmetal", 17, 352, (-172, rail_y, rail_z), X, n=44, bevel=2.5)
    k.box(c, "label", (58, 13, .8), (40, rail_y - 12, rail_z + 12), (0, -.7, .7), X, .2)
    for x in (-120, 10, 140):
        k.box(c, "machined", (22, 26, 34), (x, rail_y + 4, rail_z - 16), Z, X, 3)
        k.bolt(c, (x, rail_y - 14, rail_z), -Y, 8)
    k.lathe("sensor_fuel_rail_press", "steel", [(0, 0), (13, 0), (13, 9), (10, 11), (10, 24), (0, 24)], (180, rail_y, rail_z), X, 6, .8)
    k.plug("sensor_fuel_rail_press", (204, rail_y, rail_z), X, (18, 18, 22))
    c = "rail_pressure_valve"
    k.cyl(c, "steel", 19, 20, (-192, rail_y, rail_z), X, n=36, bevel=1.5)
    k.cyl(c, "plastic", 21, 24, (-216, rail_y, rail_z), X, n=36, bevel=3)
    k.plug(c, (-206, rail_y - 18, rail_z), -Y, (18, 13, 20))
    for i, x in CYL.items():
        c = f"injector_{i}"
        top = (x, 0, HEAD_TOP + 62)
        k.cyl(c, "steel", 8.5, 120, (x, 0, DECK + 2), Z, n=24, bevel=1)
        k.cyl(c, "machined", 13, 40, (x, 0, HEAD_TOP + 14), Z, n=30, bevel=2)
        k.box(c, "plastic", (24, 34, 17), (x, 6, HEAD_TOP + 60), Z, X, 3)
        k.box(c, "steel", (16, 44, 8), (x - 17, 8, HEAD_TOP + 42), Z, X, 2)
        k.bolt(c, (x - 17, 24, HEAD_TOP + 46), Z, 7)
        k.lathe(c, "steel", [(0, 0), (8, 0), (8, 9), (6, 11), (0, 11)], (x, -13, HEAD_TOP + 34), (0, -1, .35), 6, .6)
        c = f"fuel_line_{i}"
        x2 = x + 13
        k.pipe(c, "zinc", [(x, -22, HEAD_TOP + 38), (x, -40, HEAD_TOP + 49), (x2, -52, HEAD_TOP + 62), (x2, rail_y, rail_z + 26), (x2, rail_y, rail_z + 12)], 3.4, 12, 14)
        k.lathe(c, "zinc", [(3.4, 0), (8.5, 0), (8.5, 12), (6, 14), (3.4, 14)], (x2, rail_y, rail_z + 12), Z, 6, .5)
        k.pipe("fuel_return", "rubber", [(x, 4, HEAD_TOP + 72), (x + 22, 8, HEAD_TOP + 79), (x + 66, 8, HEAD_TOP + 79), (x + 90, 4, HEAD_TOP + 72)] if i > 1 else
               [(x, 4, HEAD_TOP + 72), (x + 40, 6, HEAD_TOP + 76), (208, 0, HEAD_TOP + 40)], 3.2, 10, 10)
        assert top
    # the pump: a mounting plate, a three-lobed body and its cover
    c = "hp_fuel_pump"
    y0, z0 = 36, HEAD_TOP - 30                               # on the end of the exhaust camshaft, which drives it
    k.cyl("camshafts#2", "machined", 13, 40, (-262, y0, z0), X, n=28)
    k.plate(c, "cast_dark", [(-112, -52), (40, -58), (52, -20), (50, 22), (20, 30), (-100, 30), (-120, 0)], 12, (-248, y0, z0), X, Y, 3)
    k.cyl(c, "cast", 46, 34, (-282, y0, z0), X, n=44, bevel=3)
    for n in range(3):
        t = math.radians(90 + 120 * n)
        d = Vector((0, math.cos(t), math.sin(t)))
        p = Vector((-272, y0, z0)) + d * 18
        k.cyl(c, "cast", 25, 44, p, d, n=36, bevel=2.5)
        k.cyl(c, "machined", 21, 9, p + d * 44, d, n=36, bevel=2)
        for q in (-1, 1):
            k.bolt(c, p + d * 44 + d.cross(X) * 17 * q, d, 6, "steel", washer=False)
    k.plate(c, "paint_black", [(45 * (1 + .30 * abs(math.cos(1.5 * t))) * math.cos(t + 1.57), 45 * (1 + .30 * abs(math.cos(1.5 * t))) * math.sin(t + 1.57))
                        for t in (2 * math.pi * n / 48 for n in range(48))], 24, (-306, y0, z0), X, Y, 2.5)
    k.box(c, "label", (1, 30, 16), (-306.4, y0 - 18, z0 - 8), Z, X, .2)
    k.bolts(c, [(-306, y0 + 43 * math.cos(t), z0 + 43 * math.sin(t)) for t in (.52, 2.62, 4.71)], -X, 7)
    k.bolts(c, [(-248, y0 + a, z0 + b) for a, b in ((-100, -42), (30, -48), (42, -14), (40, 16), (-96, 20))], -X, 8)
    c = "fuel_metering_unit"
    k.cyl(c, "machined", 17, 14, (-286, y0 - 26, z0 + 34), (0, -.55, .83), n=32, bevel=1)
    k.cyl(c, "plastic", 15, 26, (-286, y0 - 34, z0 + 46), (0, -.55, .83), n=32, bevel=2)
    k.plug(c, (-286, y0 - 48, z0 + 67), (0, -.55, .83), (16, 14, 18))
    k.sensor("sensor_fuel_low_press", (-292, y0 + 34, z0 + 26), (-.5, .5, .7), 8, 24)
    k.sensor("sensor_fuel_temp", (-292, y0 - 42, z0 - 8), (-.6, -.75, .1), 7, 22)
    k.pipe("fuel_lines_misc", "zinc", [(-280, y0, z0 + 62), (-280, y0 - 6, z0 + 108), (-256, -30, rail_z + 34), (-226, -60, rail_z + 30), (-150, rail_y, rail_z + 28), (-150, rail_y, rail_z + 12)], 3.8, 16, 14)
    k.lathe("fuel_lines_misc", "zinc", [(3.8, 0), (9, 0), (9, 12), (6, 14), (3.8, 14)], (-150, rail_y, rail_z + 12), Z, 6, .5)
    k.pipe("fuel_lines_misc", "loom", [(-280, y0 + 10, z0 - 42), (-296, y0 + 22, z0 - 66), (-318, y0 + 36, z0 - 74)], 7, 22, 14)
    k.clamp("fuel_lines_misc", (-300, y0 + 25, z0 - 68), (1, -.6, .3), 7)


def air(k):
    """Intake plenum of figure 01-3: a long tube with a flat pad, four runners into the head."""
    c = "intake_manifold"
    y, z = -148, DECK + 6
    k.lathe(c, "cast", [(30, -10), (36, -6), (36, 340), (32, 364), (18, 376), (0, 378)], (-196, y, z), X, 44, 0)
    for x in CYL.values():
        k.pipe(c, "cast", [(x, y + 8, z + 14), (x, y + 14, z + 40), (x, -104, DECK + 48), (x, -92, DECK + 48)], 21, 26, 24, caps=False)
        k.box(c, "cast", (74, 54, 9), (x, -99, DECK + 48), -Y, X, 3)
    k.box(c, "cast", (178, 46, 9), (55, y - 33, z), -Y, X, 3)
    for w in (-1, 1):
        k.box(c, "cast", (370, 3.4, 5), (-14, y - 26 * w, z + 26), (0, -w, 1), X, 1)        # parting ridge of the mould
    k.ring(c, "rubber", 42, 35, 48, (-240, y, z), X, 44, 2)
    k.clamp(c, (-232, y, z), X, 42)
    k.clamp(c, (-202, y, z), X, 42)
    k.cast(c, "cast", 2.2, 3, .28)
    for x in CYL.values():
        k.bolts(c, [(x + a, -104.5, DECK + 48 + b) for a, b in ((-29, 17), (29, -17))], -Y, 7)
    k.sensor("sensor_boost", (90, y - 14, z + 26), (0, -.45, .9), 8, 22)
    k.sensor("sensor_boost", (140, y - 14, z + 26), (0, -.45, .9), 8, 22)
    k.sensor("sensor_charge_air_temp", (8, y - 14, z + 26), (0, -.45, .9), 7, 20)
    # glow plugs between the runners, each with its lead
    for i, x in CYL.items():
        c = f"glow_plug_{i}"
        gx = x - 28
        k.lathe(c, "steel", [(0, -70), (2.4, -70), (2.4, -30), (4.5, -28), (4.5, 0), (8, 0), (8, 9), (5, 11), (5, 24), (0, 24)], (gx, -91, DECK + 82), (0, -.9, .45), 6, .4)
        k.cyl(c, "plastic", 6.5, 16, (gx, -106, DECK + 92), (0, -.9, .45), n=20, bevel=2)
        k.pipe(c, "red", [(gx, -121, DECK + 99), (gx - 10, -128, DECK + 104), (gx - 40, -124, DECK + 104)], 2.6, 12, 10)
    # thermostat housing over the plenum
    c = "thermostat"
    k.cyl(c, "cast", 27, 66, (-190, -124, DECK + 104), X, n=40, bevel=4, segments=3)
    k.cyl(c, "cast", 32, 10, (-126, -124, DECK + 104), X, n=40, bevel=2)
    k.box(c, "cast", (30, 34, 26), (-162, -98, DECK + 96), Z, X, 5)
    k.cyl(c, "cast", 15, 34, (-90, -134, DECK + 122), (.4, -.5, .77), n=28, bevel=1)
    k.cyl(c, "cast", 25, 44, (-116, -124, DECK + 104), X, n=40, bevel=5, segments=3)
    k.cast(c, "cast", 2.0, 3, .32)
    k.bolts(c, [(-126, -124 + 28 * math.cos(t), DECK + 104 + 28 * math.sin(t)) for t in (.5, 2.1, 3.7, 5.3)], -X, 6)
    k.sensor("sensor_coolant_temp", (-160, -138, DECK + 126), (0, -.5, .86), 8, 20)
    k.pipe("coolant_hoses", "rubber", [(-190, -124, DECK + 104), (-222, -124, DECK + 104), (-256, -132, DECK + 98), (-286, -142, DECK + 90)], 19, 40, 24)
    k.clamp("coolant_hoses", (-202, -124, DECK + 104), X, 19)
    k.pipe("coolant_hoses", "rubber", [(-72, -124, DECK + 104), (-30, -130, DECK + 100), (90, -140, DECK + 84), (196, -146, DECK + 60), (232, -140, DECK), (226, -122, 160)], 16, 45, 22)
    k.clamp("coolant_hoses", (-62, -125, DECK + 103), X, 16)
    k.clamp("coolant_hoses", (227, -124, 168), Z, 16)


def exhaust(k):
    """Four runners that sweep up to the turbocharger, which sits high at the rear so that its oil drains by itself."""
    c = "exhaust"
    flange = Vector((112, 170, HEAD_TOP + 30))
    for i, x in CYL.items():
        k.box(c, "exhaust", (68, 48, 9), (x, 107, DECK + 46), Y, X, 3)
        k.bolts(c, [(x + a, 111.5, DECK + 46 + b) for a, b in ((-27, 15), (27, -15))], Y, 8, "steel_dark")
        k.pipe(c, "exhaust", [(x, 108, DECK + 46), (x, 150, DECK + 38), (x + (112 - x) * .25, 176, DECK + 60), (x + (112 - x) * .75, 184, HEAD_TOP - 26),
                              flange + Vector(((x - 112) * .08, 0, -22)), flange], 17, 40, 24, caps=False, step=8)
    k.lathe(c, "exhaust", [(26, 0), (38, 0), (38, 12), (26, 12)], flange - Z * 2, Z, 36, 1.5, closed=True)
    k.ring(c, "steel", 42, 37, 14, flange + Z * 2, Z, 40, 1)
    k.sensor("sensor_turbine_inlet_temp", flange + Vector((-34, 10, -12)), (-1, .4, .2), 6, 16, "steel")
    for i, x in CYL.items():
        k.sensor(f"sensor_egt_{i}", (x - 6, 164, DECK + 47), (-.5, .8, .3), 4.5, 12, "steel", (11, 10, 13), host="exhaust")
    # turbocharger: axis along the engine, turbine towards the front, compressor at the rear
    c = "turbocharger"
    m = Vector((150, 168, HEAD_TOP + 98))
    k.volute(c, "exhaust_hot", m - X * 34, -X, -Z, 36, 25, 26, 1.0, 1)
    k.lathe(c, "exhaust_hot", [(0, 0), (31, 0), (34, 22), (42, 22), (42, 31), (33, 31), (30, 60), (0, 60)], m - X * 46, -X, 44, 1.2)
    k.lathe(c, "cast_iron", [(30, 0), (38, 0), (38, 7), (25, 12), (22, 30), (25, 46), (40, 50), (40, 58), (30, 58)], m - X * 28, X, 40, 1.2)
    end, d = k.volute(c, "cast", m + X * 46, X, Z, 37, 24, 50, 1.0, -1)
    k.lathe(c, "cast", [(24, 14), (30, 14), (32, 44), (36, 46), (36, 54), (30, 54), (30, 20)], m + X * 46, X, 44, 1, closed=True)
    k.ring(c, "steel", 45, 41, 9, m + X * 26, X, 44, .8)
    k.ring(c, "steel", 45, 41, 9, m - X * 26, X, 44, .8)
    for n in range(8):
        t = 2 * math.pi * n / 8
        k.bolt(c, m + X * 60 + Vector((0, 42 * math.cos(t), 42 * math.sin(t))), X, 5, "steel", washer=False)
    r = "turbo_rotor"
    k.cyl(r, "steel", 5, 118, m - X * 56, X, n=20)
    for s, mat, n in ((-1, "exhaust_hot", 11), (1, "machined", 12)):
        k.lathe(r, mat, [(0, 0), (27, 0), (25, 3), (9, 14), (7, 24), (0, 25)], m + X * (s * 40), X * s, 40)
        for b in range(n):
            t = 2 * math.pi * b / n
            u, v = Vector((0, math.cos(t), math.sin(t))), Vector((0, math.cos(t + .45), math.sin(t + .45)))
            o = m + X * s * 40
            k.loft(r, mat, [[o + u * 26 + X * s * 2, o + u * 26.6 + X * s * 2.8, o + u * 26 + X * s * 9, o + u * 25.4 + X * s * 9],
                            [o + v * 7 + X * s * 10, o + v * 7.8 + X * s * 10.8, o + v * 21 + X * s * 24, o + v * 20 + X * s * 24]])
    k.spin(r, m, X, 9)
    c = "wastegate"
    a = m + Vector((58, -84, 18))
    k.box(c, "steel", (8, 74, 44), m + Vector((40, -52, 6)), X, Y, 2)
    k.lathe(c, "zinc_yellow", [(0, 0), (20, 0), (31, 6), (33, 20), (33, 24), (31, 38), (18, 44), (0, 44)], a, X, 40, 1)
    k.ring(c, "zinc_yellow", 35, 31, 5, a + X * 19, X, 40, .8)
    k.cyl(c, "steel", 4, 92, a, (-1, .22, -.05), n=16)
    k.box(c, "steel", (36, 9, 13), m + Vector((-32, -62, 12)), Y, X, 2.5)
    k.cyl(c, "brass", 4, 12, a + Vector((44, 8, 0)), X, n=14)
    k.pipe(c, "rubber", [a + Vector((54, 8, 0)), a + Vector((76, 4, -20)), a + Vector((70, -6, -70)), (250, 66, HEAD_TOP + 36), (246, 50, HEAD_TOP + 28)], 4, 14, 12)
    c = "boost_pressure_actuator"
    k.box(c, "plastic", (46, 30, 34), (246, 44, HEAD_TOP + 22), X, Y, 4)
    k.box(c, "steel", (56, 40, 4), (228, 44, HEAD_TOP + 20), X, Y, 1)
    k.bolts(c, [(230, 44 + a, HEAD_TOP + 6) for a in (-23, 23)], X, 6)
    k.cyl(c, "plastic", 14, 26, (246, 36, HEAD_TOP + 34), (.1, -.3, .95), n=30, bevel=3)
    k.plug(c, (262, 50, HEAD_TOP + 22), X, (18, 14, 20))
    k.pipe("turbo_oil_lines", "steel", [m + Z * 24, m + Z * 48, m + Vector((26, 52, 44)), (196, 214, HEAD_TOP - 30), (176, 118, DECK - 10), (176, 78, DECK - 24)], 4.5, 22, 14)
    k.banjo("turbo_oil_lines", m + Z * 24, Z, 8)
    k.banjo("turbo_oil_lines", (176, 74, DECK - 24), Y, 8)
    foot, out = k.on("oil_sump", (128, 110, -86))
    k.pipe("turbo_oil_lines", "steel", [m - Z * 22, m + Vector((6, 6, -70)), (164, 196, HEAD_TOP - 60), (150, 134, 120), (128, 124, 0), foot + out * 26, foot + out * 2], 9, 30, 18)
    k.clamp("turbo_oil_lines", (139, 126, 50), (.2, .1, 1), 9)
    # compressor outlet to the intercooler, cold pipe back to the plenum: airframe_parts()
    k.ring("boost_pipes", "machined", 27, 23, 34, end - d * 4, d, 44, 1)
    k.ring("boost_pipes", "machined", 29, 26, 4, end + d * 22, d, 44, 1)
    gas = m - X * 106
    k.pipe("exhaust_tailpipe", "exhaust", [gas, gas - X * 26, gas + Vector((-46, 12, 26)), gas + Vector((-50, 16, 44))], 27, 34, 34, caps=False, step=10)
    k.ring("exhaust_tailpipe", "steel", 33, 26, 11, gas + X * 3, -X, 40, 1)


def rear(k):
    """Belt end: timing cover, crank pulley, water pump, idlers and the alternator below."""
    c = "timing_cover"
    k.plate(c, "cast_dark", [(-96, -58), (96, -58), (92, 20), (70, 78), (64, 210), (-74, 210), (-80, 80), (-98, 20)], 24, (220, 0, 0), X, Y, 5, segments=3)
    for a, b in ((-88, -48), (88, -48), (84, 20), (64, 90), (58, 150), (56, 200), (-66, 200), (-70, 146), (-74, 90), (-90, 20)):
        k.cyl(c, "cast_dark", 11, 27, (221, a, b), X, n=22, bevel=1.5)
    for a in range(5):
        k.box(c, "cast_dark", (7, 104, 6), (245, -4, 96 + a * 22), X, Y, 1.5)
    k.cast(c, "cast_dark", 2.2, 3, .25)
    for a, b in ((-88, -48), (88, -48), (84, 20), (64, 90), (58, 150), (56, 200), (-66, 200), (-70, 146), (-74, 90), (-90, 20)):
        k.bolt(c, (247.5, a, b), X, 7)
    k.pulley("crank_pulley", "steel_dark", 74, 26, (250, 0, 0), X, 6, 5, 13)
    k.spin("crank_pulley", (0, 0, 0), X)
    k.cyl("crank_pulley", "machined", 26, 34, (222, 0, 0), X, n=36)
    wp = (-86, 150)
    c = "water_pump"
    k.lathe(c, "cast", [(0, 0), (46, 0), (48, 10), (40, 26), (24, 30), (0, 30)], (222, *wp), X, 40, 2)
    k.volute(c, "cast", (212, *wp), X, -Y, 28, 15, 30, .9, 1)
    k.pulley(c, "steel_dark", 45, 24, (252, *wp), X, 6, 0, 9)
    k.gear("water_pump", "brass", 24, 8, (214, *wp), X, 7, 7, web=False)
    alt = (-62, -196)
    c = "alternator"
    k.lathe(c, "cast_black", [(0, 0), (50, 0), (62, 10), (62, 44), (58, 46), (58, 74), (62, 76), (62, 112), (52, 124), (0, 124)], (124, *alt), X, 48, 1.5)
    k.ring(c, "copper", 57, 44, 26, (170, *alt), X, 48, 1)
    k.ring(c, "steel_dark", 59.5, 40, 25, (170.5, *alt), X, 48, .5)
    for n in range(24):
        t = 2 * math.pi * n / 24
        for x in (133, 238):
            k.box(c, "cast_black", (20, 5, 7), (x, alt[0] + 57 * math.cos(t), alt[1] + 57 * math.sin(t)), X, (0, math.cos(t), math.sin(t)), 1)
    k.lathe(c, "steel_dark", [(10, 0), (46, 0), (46, 2), (10, 2)], (246, *alt), X, 40, 0, closed=True)
    k.pulley(c, "steel_dark", 28, 24, (252, *alt), X, 6, 0, 8)
    k.cyl(c, "plastic", 26, 14, (110, *alt), X, n=36, bevel=3)
    k.cyl(c, "copper", 5, 20, (92, alt[0] - 26, alt[1]), X, n=16)
    k.cyl(c, "red", 9, 16, (90, alt[0] - 26, alt[1]), X, n=20, bevel=3)
    k.leads.append((c, k.at @ Vector((82, alt[0] - 26, alt[1])), k.at.to_3x3() @ -X))
    c, m = "alternator_bracket", "cast_light"
    k.plate(c, m, [(16, -74), (-60, -66), (-128, 26), (-150, 30), (-160, 6), (-140, -60), (-136, -150), (-130, -258), (-108, -282), (-80, -276), (-64, -262), (-8, -250), (18, -160)], 13, (200, 0, 0), X, Y, 3)
    for a, b in (((-150, 20), (-60, -66)), ((-150, 20), (-134, -150)), ((-134, -150), (-118, -274)), ((-60, -66), (-134, -150)), ((-134, -150), (10, -170)), ((10, -80), (10, -240)), ((-118, -274), (10, -244))):
        a, b = Vector((0, *a)), Vector((0, *b))
        k.box(c, m, (11, 34, (b - a).length), (a + b) / 2 + X * 190, b - a, X.cross(b - a), 2)
    k.box(c, m, (120, 92, 12), (150, -128, 6), (0, -.7, .71), X, 4)              # the broad top web towards the filter tower
    for a, b in ((-150, 18), (-134, -150), (-118, -274), (8, -82), (6, -244), (-62, -70)):
        k.cyl(c, m, 17, 44, (170, a, b), X, n=28, bevel=3)
    k.cast(c, m, 2.3, 3, .28)
    for a, b in ((-150, 18), (-134, -150), (-118, -274), (8, -82), (6, -244), (-62, -70)):
        k.bolt(c, (213.5, a, b), X, 9)
    c = "belt_drive"
    idl = ((-112, 62, 27), (-108, -62, 30), (18, -132, 27))
    for a, b, r in idl:
        k.pulley(c, "plastic", r, 24, (252, a, b), X, 6, 0, 8)
        k.cyl(c, "cast", 15, 30, (222, a, b), X, n=28)
    k.box(c, "cast", (30, 100, 17), (238, -104, -96), X, (0, .25, -1), 6)
    k.belt(c, [(0, 0, 75, 1), (*wp, 46, 1), (idl[0][0], idl[0][1], 28, -1), (idl[1][0], idl[1][1], 31, 1), (alt[0], alt[1], 29, 1), (idl[2][0], idl[2][1], 28, -1)], 254, 21)
    k.sensor("sensor_cam", (214, 58, HEAD_TOP + 12), (.25, .5, .85), 8, 20)
    k.sensor("sensor_cam", (-150, -84, HEAD_TOP + 14), (0, -1, .3), 7, 18)


def gear_centre(prop, r1, r2, r3):
    """Centre of the middle gear: it touches the crankshaft gear and the propeller shaft gear."""
    d = math.hypot(prop.y, prop.z)
    a, b = r1 + r2, r2 + r3
    along = (a * a - b * b + d * d) / (2 * d)
    side = math.sqrt(max(0.0, a * a - along * along))
    u = Vector((0, prop.y / d, prop.z / d))
    return u * along + Vector((0, u.z, -u.y)) * -side


def gearbox(k):
    """Three helical gears (1 : 1.69) under a smooth cast dome: bolts in deep pockets, the maker's shield, a second flange towards the block."""
    prop = Vector((0, 92, 148))
    circles = ((90, 145, 121), (0, -12, 133))
    def egg(grow, n=96):
        dt, h, out = 2 * math.pi / n, [], []
        for j in range(n):
            h.append(max(y * math.cos(j * dt) + z * math.sin(j * dt) + r + grow for y, z, r in circles))
        for j in range(n):                                       # support function -> outline
            dh = (h[(j + 1) % n] - h[j - 1]) / (2 * dt)
            out.append((h[j] * math.cos(j * dt) - dh * math.sin(j * dt), h[j] * math.sin(j * dt) + dh * math.cos(j * dt)))
        return out
    c, m = "gearbox", "cast"
    # flange towards the block: round about the crankshaft, with its own bolts
    n0 = len(k.parts[c, m])
    k.lathe(c, m, [(133, 0), (164, 0), (166, 3), (166, 15), (163, 18), (133, 18)], (-228, 0, 0), -X, 96, 0, closed=True)
    k.lathe(c, m, [(133, 0), (156, 0), (148, 44), (133, 44)], (-228, 0, 0), -X, 96, 0, closed=True)
    k.lathe(c, m, [(26, 0), (150, 0), (150, 7), (26, 7)], (-263, 0, 0), -X, 96, 0, closed=True)
    low = [(156 * math.cos(t), 156 * math.sin(t)) for t in (math.radians(a) for a in (158, 184, 210, 236, 262, 288, 314, 340, 8))]
    for a, b in low:
        k.cyl(c, m, 13, 42, (-228, a, b), -X, n=24, bevel=2)
    k.box(c, m, (92, 84, 78), (-262, -146, -66), (-.42, -.9, -.1), Z, 8)          # left engine bearing flange
    k.cast(c, m, 2.4, 3, .24, n0)
    for a, b in low:
        k.bolt(c, (-272, a, b), -X, 9)
    n0 = len(k.parts[c, m])
    k.plate(c, m, egg(0), 30, (-292, 0, 0), X, Y, 0)
    k.plate(c, m, egg(5), 7, (-275, 0, 0), X, Y, 2)                              # parting line, a fine raised edge
    mid = Vector((0, 46, 68))
    rows = []
    for x, s in ((0, 1.0), (22, .995), (44, .975), (64, .94), (82, .885), (98, .80), (110, .69), (119, .54), (124, .36)):
        t = (1 - s) * .32
        rows.append([Vector((-290 - x, mid.y + (a - mid.y) * s + (prop.y - mid.y) * t, mid.z + (b - mid.z) * s + (prop.z - mid.z) * t)) for a, b in egg(0)])
    dome = k.loft(c, m, rows)
    # bolt pockets: open to the front and to the outside
    n = 13
    rim, wall, ring = egg(-11), [], []
    steps = [math.dist(a, b) for a, b in zip(rim, rim[1:] + rim[:1])]
    for j in range(n):                                       # evenly along the edge
        go, i = sum(steps) * (j + .4) / n, 0
        while go > steps[i]:
            go, i = go - steps[i], i + 1
        a, b = rim[i], rim[(i + 1) % 96]
        ring.append((a[0] + (b[0] - a[0]) * go / steps[i], a[1] + (b[1] - a[1]) * go / steps[i]))
    for a, b in ring:
        d = (Vector((0, a, b)) - mid)
        d.x = 0
        d.normalize()
        q = Vector((-300, a, b))
        wall.append(q)
        cutter = k.loft(c, m, [[q + (d * math.cos(t) + d.cross(X) * math.sin(t)) * 12.5 for t in (2 * math.pi * i / 20 for i in range(20))],
                               [q - X * 112 - d * 3 + (d * math.cos(t) * 1.7 + d.cross(X) * math.sin(t)) * 12.5 for t in (2 * math.pi * i / 20 for i in range(20))]])
        k.cut(dome, cutter)
    k.lathe(c, m, [(58, -34), (56, 4), (50, 10), (0, 10)], (-414, prop.y, prop.z), -X, 56, 0)
    ob = k.cast(c, m, 1.3, 9, .20, n0)
    for q in wall:
        k.bolt(c, q + X * 1, -X, 9, "steel_dark")
        k.cyl(c, "brass", 3.2, 7, q - X * 7, -X, n=14, bevel=.4)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    skin = BVHTree.FromObject(ob, dg)
    def on(y, z, lift=0.0):
        hit = skin.ray_cast(Vector((-700, y, z)), X, 600)
        return hit[0] - X * lift if hit[0] is not None else Vector((-400, y, z))
    def line(pts, w=1.5):
        dense = []
        for a, b in zip(pts, pts[1:]):
            dense += [on(a[0] + (b[0] - a[0]) * i / 8, a[1] + (b[1] - a[1]) * i / 8, .2) for i in range(8)]
        k.pipe(c, m, dense + [on(*pts[-1], .2)], w, 0, 8, step=1)
    o = Vector((14, 14))                                          # shield of the photograph: an open crest with a slanting band
    line([(o.x + a, o.y + b) for a, b in ((-34, 26), (-18, 32), (0, 34), (18, 32), (34, 26), (31, 0), (18, -26), (0, -42), (-18, -26), (-31, 0), (-34, 26))])
    line([(o.x + a, o.y + b) for a, b in ((-22, 18), (0, 23), (22, 18), (18, -8), (0, -26), (-18, -8), (-22, 18))], 1.2)
    line([(o.x + a, o.y + b) for a, b in ((52, 30), (20, 6), (-14, -12), (-58, -22))], 1.3)
    k.ring(c, "rubber", 45, 35, 3, (-423, prop.y, prop.z), -X, 44, .5)
    # machined face of the left bearing flange
    f, u = Vector((-.42, -.9, -.1)).normalized(), Z
    face = Vector((-262, -146, -66)) + f * 39
    pl = k.box("engine_mount", "machined", (96, 88, 6), face, f, u, 1.2)
    k.cut(pl, k.box("engine_mount", "machined", (58, 56, 30), face, f, u, 0))
    fr = kit_frame(f, u)
    for a in (-37, 37):
        for b in (-33, 33):
            k.lathe("engine_mount", "steel_dark", [(0, 0), (6.5, 0), (6.5, .6), (0, .6)], face + fr @ Vector((a, b, 3)), f, 24)
    g2 = Vector((.30, .94, -.12)).normalized()
    face = Vector((-256, 150, -58))
    k.box(c, m, (74, 62, 40), face - g2 * 18, g2, Z, 6)
    k.box("engine_mount", "machined", (80, 68, 6), face + g2 * 4, g2, Z, 1.2)
    k.bolts("engine_mount", [face + g2 * 7 + kit_frame(g2, Z) @ Vector((a, b, 0)) for a in (-29, 29) for b in (-24, 24)], g2, 9)
    c = "prop_flange"
    k.cyl(c, "machined", 34, 44, (-420, prop.y, prop.z), -X, n=56, bevel=1.5)
    f = k.ring(c, "machined", 60, 27, 14, (-464, prop.y, prop.z), -X, 72, 1.2)
    for n in range(8):
        t = 2 * math.pi * (n + .5) / 8
        k.cut(f, k.cyl(c, "machined", 6.5 if n % 2 else 7.5, 34, (-456, prop.y + 46 * math.cos(t), prop.z + 46 * math.sin(t)), -X, n=24, bevel=0))
    k.lathe(c, "cast_light", [(20, 0), (29, 0), (29, 24), (26, 27), (22, 27), (20, 24)], (-452, prop.y, prop.z), -X, 48, 0, closed=True)
    k.cyl(c, "steel_dark", 20.5, 4, (-455, prop.y, prop.z), -X, n=40, bevel=0)
    g = "gearbox_gears"
    r1, r2, r3 = 45.0, 29.0, 76.0                                 # 32 / 20 / 54 teeth: 1 : 1.69, turning like the crankshaft
    lay = gear_centre(prop, r1, r2, r3)
    for name, point, r, teeth, helix, ratio in (("#1", Vector(), r1, 32, .22, 1), ("#2", lay, r2, 20, -.30, -32 / 20), ("#3", prop, r3, 54, .13, 32 / 54)):
        k.gear(g + name, "steel", r, 34, (-334, point.y, point.z), X, teeth, 14, helix)
        k.spin(g + name, (0, point.y, point.z), X, ratio)
    k.cyl(g + "#1", "machined", 20, 130, (-366, 0, 0), X, n=36)
    k.cyl(g + "#2", "machined", 13, 74, (-354, lay.y, lay.z), X, n=36)
    k.cyl(g + "#3", "machined", 24, 150, (-424, prop.y, prop.z), X, n=36)
    k.spin("prop_flange", (0, prop.y, prop.z), X, 32 / 54)
    k.spin("flywheel", (0, 0, 0), X)
    for p in (Vector((0, 0, 0)), Vector((0, prop.y, prop.z))):
        for x in (-362, -292):
            k.ring(g, "steel_dark", 40, 24, 15, (x, p.y, p.z), X, 40, 1)
    k.lathe("flywheel", "steel", [(0, 0), (118, 0), (118, 12), (104, 14), (100, 22), (30, 24), (0, 24)], (-259, 0, 0), X, 72, 1)
    k.gear("flywheel", "steel", 124, 11, (-257, 0, 0), X, 118, 110, web=False)
    # propeller governor: a milled block with a round end, on the upper left of the housing
    c, p = "prop_governor", Vector((-262, -26, 214))
    k.box(c, "cast", (58, 60, 58), p, (0, -.55, .83), X, 3)
    k.box(c, "cast", (36, 34, 30), p + Vector((-4, -14, 42)), (0, -.55, .83), X, 3)
    k.cyl(c, "cast", 22, 46, p + Vector((22, -26, 6)), (.55, -.75, .1), n=40, bevel=3)
    k.cast(c, "cast", 2.0, 1, .35)
    k.bolts(c, [p + Vector((a, -18 + b * .83, 24 + b * .55)) for a in (-22, 22) for b in (-22, 22)], (0, -.55, .83), 5, "zinc_yellow", socket=True)
    k.cyl(c, "steel", 11, 26, p + Vector((-8, -32, 66)), (.2, -.75, .63), n=32, bevel=1)
    k.ring(c, "plastic_green", 12.5, 10.5, 5, p + Vector((-6, -40, 73)), (.2, -.75, .63), 32, .6)
    k.lathe(c, "steel", [(0, 0), (13, 0), (13, 16), (16, 18), (16, 26), (12, 30), (0, 30)], p + Vector((-22, -52, -26)), (-.35, -.93, 0), 32, .8)
    k.sensor("sensor_gearbox_press", (-272, 30, 268), (0, -.35, .93), 9, 16, "steel", host="gearbox")
    k.lathe("gearbox", "zinc", [(0, 0), (12, 0), (12, 9), (0, 9)], (-276, -2, 258), (0, -.35, .93), 6, .8)
    k.sensor("sensor_gearbox_temp", (-262, -126, 96), (.1, -1, .3), 9, 22, "steel_dark", host="gearbox")
    k.lathe("gearbox", "brass", [(0, 0), (11, 0), (11, 8), (0, 8)], (-282, 6, -146), -Z, 6, .8)
    for a, b in ((150, -10), (-112, -112)):
        d = Vector((0, a, b)).normalized()
        k.sensor("sensor_crank", Vector((-232, 0, 0)) + d * 142, d, 9, 24, "plastic")


def upper_side(k):
    """What stands on the side that faces up: starter, oil filter tower with heat exchanger, glow plug control unit, pre-heating relay box."""
    c = "starter"
    p = Vector((-214, -101.5, 99.5))
    k.cyl(c, "cast", 40, 36, p, X, n=40, bevel=3)
    k.cyl(c, "paint_black", 38, 128, p + X * 36, X, n=44, bevel=3)
    k.cyl(c, "steel_dark", 36, 12, p + X * 164, X, n=40, bevel=3)
    k.bolts(c, [p + Vector((176, 24 * math.cos(t), 24 * math.sin(t))) for t in (1, 4.1)], X, 6)
    q = p + Vector((34, -46, 36))
    k.cyl(c, "paint_black", 22, 84, q, X, n=36, bevel=3)
    k.cyl(c, "plastic", 20, 12, q + X * 84, X, n=36, bevel=2)
    for d in (-9, 9):
        k.cyl(c, "copper", 4, 17, q + Vector((96, d, 0)), X, n=14)
        k.bolt(c, q + Vector((103, d, 0)), X, 6, "copper", washer=False)
    k.leads.append((c, q + Vector((112, -9, 0)), X))
    k.gear("starter_pinion", "steel", 18, 22, p - X * 18, X, 11, 8, web=False)
    c = "oil_filter"
    p = Vector((86, -36, 176))
    n0 = len(k.parts[c, "cast"])
    k.lathe(c, "cast", [(0, -26), (34, -26), (36, 0), (39, 96), (42, 100), (42, 122), (0, 122)], p, Z, 64, 0)
    k.loft(c, "cast", [[p + Vector((a * w, b * w, z)) for a, b in ((-40, -34), (40, -34), (40, 34), (-40, 34))] for z, w in ((-46, 1.15), (-10, 1), (24, .8))], bevel=8)
    k.box(c, "cast", (8, 60, 90), p + Vector((-20, -20, 8)), Z, X, 2)
    k.cyl(c, "cast", 21, 34, p + Vector((-34, 8, 30)), -X, n=32, bevel=2)
    k.cast(c, "cast", 2.0, 3, .30, n0)
    k.lathe(c, "plastic", [(0, 0), (43, 0), (43, 12), (41, 15), (41, 34), (37, 50), (28, 62), (18, 66), (0, 66)], p + Z * 122, Z, 64, 0)
    k.cyl(c, "plastic", 16, 17, p + Z * 187, Z, n=6, bevel=2)
    k.reach(c, p + Z * 206, Z, 110, "oil filter cap")
    k.cyl("oil_filter_element", "steel", 5, 176, p - Z * 30, Z, n=20)
    k.cyl("oil_filter_element", "paper", 30, 92, p + Z * 14, Z, n=48, bevel=1)
    c = "oil_cooler"
    k.box(c, "cast", (92, 84, 34), p + Vector((0, -6, -18)), Z, X, 6)
    q = p + Vector((8, -76, -14))
    k.box(c, "cast", (88, 58, 44), q + Z * 16, Z, X, 12, segments=4)
    k.box(c, "cast", (96, 68, 8), q - Z * 6, Z, X, 4)
    k.cyl(c, "cast", 13, 34, q + Vector((-30, 0, 20)), (-.8, -.5, .3), n=28, bevel=2)
    k.cast(c, "cast", 2.0, 3, .32)
    k.bolts(c, [q + Vector((a, b, 38)) for a in (-32, 32) for b in (-18, 18)], Z, 7)
    k.sensor("sensor_oil_press", p + Vector((-37, 10, 34)), -X, 9, 24)
    foot, out = k.on("oil_sump", (-20, -200, 20))
    k.pipe("oil_drain_line", "plastic_green", [p + Vector((-26, -26, -14)), p + Vector((-60, -58, -20)), (10, -168, 90), foot + out * 34, foot + out * 4], 7.5, 26, 16)
    k.lathe("oil_drain_line", "steel", [(0, -3), (12, -3), (12, 8), (9, 10), (9, 16), (0, 16)], foot, out, 6, .6)
    c = "glow_control_unit"
    p = Vector((-168, -226, 78))                                   # beside the starter, on two legs from the sump flange
    k.box(c, "paint_grey", (74, 92, 38), p, (-.15, -.35, .92), X, 4)
    k.stand(c, p + Vector((3, 6, -20)), "oil_sump", (30, 0, 0))
    k.box(c, "label", (44, 30, .8), p + Vector((-3, -6.8, 18)), (-.15, -.35, .92), X, .2)
    k.box(c, "steel", (90, 26, 3), p + Vector((3, 10, -20)), (-.15, -.35, .92), X, 1)
    k.plug(c, p + Vector((-2, 40, 12)), (0, .9, .35), (34, 15, 20))
    c = "crankcase_breather"
    # return line of the oil separator, down past the belt side (figure 01-3 and 01-5)
    k.pipe(c, "paint_grey", [(192, 268, 206), (206, 262, 232), (244, 200, 250), (274, 60, 252), (280, -40, 214), (284, -110, 90), (284, -170, -20), (276, -204, -58), (262, -214, -66)], 8, 46, 20, step=10)
    k.clamp(c, (284, -140, 35), (0, -.45, -.9), 8)
    for x, a, b in ((-190, 60, 268), (205, 120, 220)):
        k.ring("lifting_eyes", "zinc", 21, 11, 8, (x, a, b + 18), X, 32, 2)
        k.box("lifting_eyes", "zinc", (8, 26, 40), (x + 4, a, b - 8), Z, X, 2)
