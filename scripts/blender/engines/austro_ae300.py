"""Austro Engine AE300 (E4), after the four views, the gearbox and the crankshaft figure of its maintenance manual E4.08.04
(fig. 01-1 to 01-7) and the overall size in EASA TCDS E.200 (738 x 855 x 574 mm). Inline 4 (83 x 92 mm), lying 60 degrees to its right.

Two coordinate systems. World: X to the rear, Z up, the crankshaft on the X axis. Engine: the same X, Z along the cylinders
to the head, -Y the intake side (which faces up when installed), +Y the exhaust side. Cylinder 1 is at the belt end (rear).
What the airframe carries (radiator, intercooler, air filter, engine computer) stands behind the engine: real parts, representative place.
"""
import math

from mathutils import Matrix, Vector

TILT = Matrix.Rotation(math.radians(-60), 4, "X")
WORLD = Matrix()
CYL = {1: 135, 2: 45, 3: -45, 4: -135}
DECK, HEAD_TOP = 215, 325
VIEWS = {"front_right": (-1, 1.1, .45), "rear_left": (.9, -1.1, .75), "front": (-1, -.15, .12), "right": (.75, 1.1, .2), "top": (0, -.25, 1), "inside": (-.6, -1, .5)}
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
HOUSINGS = ("engine_block", "cylinder_head", "valve_cover", "injector_cover", "oil_sump", "timing_cover", "gearbox", "head_gasket", "radiator", "intercooler", "boost_pipes", "air_filter",
            "air_duct", "exhaust_tailpipe", "ecu_lane_a", "ecu_lane_b", "ecu_hardware", "wiring_harness", "intake_manifold", "starter", "oil_cooler", "coolant_hoses", "glow_control_unit",
            "crankcase_breather", "oil_drain_line", "thermostat", "alternator", "alternator_bracket", "engine_mount")
HIDE_IN = {"inside": HOUSINGS}


def w(p):
    """World point in engine coordinates."""
    return TILT.inverted() @ Vector(p)


def build(k):
    k.at = TILT
    block(k)
    head(k)
    sump(k)
    inside(k)
    fuel(k)
    air(k)
    exhaust(k)
    rear(k)
    k.at = WORLD
    gearbox(k)
    upper_side(k)
    airframe_parts(k)


def block(k):
    c = "engine_block"
    outline = [(-104, -62), (104, -62), (106, -30), (98, 28), (80, 74), (74, 96), (74, DECK), (-74, DECK), (-74, 96), (-80, 74), (-98, 28), (-106, -30)]
    k.plate(c, "cast", outline, 445, (-225, 0, 0), X, Y, 4, segments=3)
    for s in (-1, 1):
        for x in CYL.values():                                           # the bores show through the side of the casting
            k.cyl(c, "cast", 47, 118, (x, s * 32, 96), Z, n=36, bevel=6, segments=3)
            k.cyl(c, "cast", 21, 7, (x + 45 if x < 135 else x - 45, s * 72, 150), Y * s, n=30, bevel=2)
            k.lathe(c, "zinc", [(0, 1.5), (15, 1.5), (16, 6), (18, 6), (18, 0)], (x + 45 if x < 135 else x - 45, s * 77, 150), Y * s, 30, 0.4)
        for x in range(-205, 215, 41):                                   # webs down to the sump
            k.plate(c, "cast", [(0, 0), (58, 6), (50, 120), (0, 128)], 6, (x, s * 60, -55), X, Y * s, 1.5)
        k.box(c, "cast", (440, 20, 15), (-2, s * 98, -54), Z, X, 3)
        k.box(c, "cast", (440, 14, 12), (-2, s * 72, 206), Z, X, 3)
        for x in range(-200, 215, 58):
            k.cyl(c, "cast", 10, 30, (x, s * 84, 40), Y * s, r2=8, n=18, bevel=1.5)
            k.bolt(c, (x, s * 111, 40), Y * s, 8)
    k.box(c, "cast", (90, 16, 60), (-60, 88, 58), Z, X, 5)
    k.box(c, "label", (52, 1.2, 26), (-60, 96.8, 58), Z, X, .4)
    for x in range(-210, 215, 60):
        k.cyl("cylinder_head", "steel", 1.2, 0.1, (x, 0, DECK), Z, n=6, bevel=0)
    k.box("head_gasket", "steel_dark", (444, 152, 2.2), (-2, 0, DECK + 1), Z, X, .3)


def head(k):
    c = "cylinder_head"
    k.plate(c, "cast", [(-80, DECK + 2), (80, DECK + 2), (92, DECK + 40), (92, HEAD_TOP - 12), (84, HEAD_TOP), (-84, HEAD_TOP), (-92, HEAD_TOP - 12), (-88, DECK + 40)],
            462, (-236, 0, 0), X, Y, 4, segments=3)
    for x in CYL.values():
        k.cyl(c, "cast", 25, 20, (x, -84, DECK + 48), -Y, n=30, bevel=3)                       # intake ports
        k.box(c, "cast", (70, 20, 52), (x, 92, DECK + 46), Y, X, 5)                            # exhaust flange pads
        k.box(c, "cast", (8, 12, 95), (x + 45, -90, DECK + 55), Z, X, 2.5)
        k.box(c, "cast", (8, 12, 95), (x + 45, 92, DECK + 55), Z, X, 2.5)
    for x in range(-222, 228, 37):
        for s in (-1, 1):
            k.cyl(c, "cast", 9, 12, (x, s * 84, HEAD_TOP - 13), Z, n=18, bevel=1.5)
    k.lathe(c, "cast", [(58, 0), (62, 8), (62, 14), (0, 14)], (222, -8, HEAD_TOP - 56), X, 40, 2)
    # camshaft housing cover and, on it, the ribbed injector cover of figure 01-3
    c = "valve_cover"
    k.plate(c, "cast_dark", [(-86, 0), (86, 0), (82, 30), (64, 40), (-64, 40), (-82, 30)], 452, (-231, 0, HEAD_TOP + .5), X, Y, 7, segments=3)
    for x in range(-222, 228, 37):
        for s in (-1, 1):
            k.cyl(c, "cast_dark", 8.5, 16, (x, s * 84, HEAD_TOP), Z, n=18, bevel=1.5)
            k.bolt(c, (x, s * 84, HEAD_TOP + 16), Z, 6)
    k.lathe(c, "cast_warm", [(0, 0), (54, 0), (54, 7), (48, 10), (0, 10)], (236, -8, HEAD_TOP - 56), X, 44, 1.2)
    for n in range(6):
        t = 2 * math.pi * n / 6
        k.bolt(c, (241, -8 + 49 * math.cos(t), HEAD_TOP - 56 + 49 * math.sin(t)), X, 6)
    c = "injector_cover"
    k.plate(c, "plastic_grey", [(-52, 0), (40, 0), (44, 16), (34, 34), (-34, 40), (-50, 24)], 372, (-180, 2, HEAD_TOP + 38), X, Y, 7, segments=4)
    for x in range(-150, 190, 42):
        k.box(c, "plastic_grey", (17, 66, 5), (x, 0, HEAD_TOP + 76), Z, X, 2.2)
        k.box(c, "plastic_grey", (17, 5, 28), (x, -50, HEAD_TOP + 56), Z, X, 2)
    for x in (-150, -20, 110):
        k.cyl(c, "rubber", 13, 5, (x + 21, 20, HEAD_TOP + 72), Z, n=26, bevel=1.5)
        k.bolt(c, (x + 21, 20, HEAD_TOP + 76), Z, 6, "steel", socket=True)


def sump(k):
    c = "oil_sump"
    top = [(-104, 0), (104, 0), (104, -16), (-104, -16)]
    k.plate(c, "cast_warm", top, 440, (-222, 0, -62), X, Y, 3)
    def ring(x, d, wide):
        return [(x, -92 * wide, -74), (x, -88 * wide, -74 - d * .55), (x, -66 * wide, -74 - d * .92), (x, -30, -74 - d), (x, 30, -74 - d), (x, 66 * wide, -74 - d * .92),
                (x, 88 * wide, -74 - d * .55), (x, 92 * wide, -74)]
    k.loft(c, "cast_warm", [ring(-214, 78, .94), ring(-196, 112, 1), ring(-60, 128, 1), ring(70, 132, 1), ring(190, 104, 1), ring(210, 70, .94)], bevel=9)
    for x in range(-178, 190, 40):                                                             # cooling ribs, deep on the visible sides
        for s in (-1, 1):
            k.plate(c, "cast_warm", [(0, 0), (14, -4), (12, -78), (-14, -108), (-26, -104)], 8, (x - 4, s * 88, -74), X, Y * s, 2.4)
        k.box(c, "cast_warm", (8, 120, 14), (x, 0, -200 + abs(x) * .06), Z, X, 3)
    for x in range(-212, 220, 36):
        for s in (-1, 1):
            k.cyl(c, "cast_warm", 9, 16, (x, s * 101, -78), Z, n=18, bevel=1.5)
            k.bolt(c, (x, s * 101, -78), -Z, 7)
    k.lathe(c, "steel", [(0, 0), (15, 0), (15, 4), (11, 4), (11, 13), (0, 13)], (120, 62, -188), (0, .5, -.86), 6, .8)
    # filler with level cap, on the side that faces up
    c = "oil_fill_dipstick"
    k.cyl(c, "cast_warm", 25, 40, (-70, -86, -112), (0, -1, .1), n=32, bevel=2)
    k.lathe(c, "steel_dark", [(0, 0), (30, 0), (30, 13), (26, 17), (0, 17)], (-70, -126, -108), (0, -1, .1), 36, 1.2)
    k.box(c, "steel_dark", (52, 9, 9), (-70, -146, -106), (0, -1, .1), X, 2.5)
    # oil level and temperature sensor plate
    k.box("sensor_oil_temp", "machined", (74, 60, 5), (70, -94, -122), (0, -1, 0), X, 1.5)
    k.bolts("sensor_oil_temp", [(70 + a, -97, -122 + b) for a in (-28, 28) for b in (-21, 21)], -Y, 6)
    k.sensor("sensor_oil_temp", (70, -97, -122), -Y, 10, 26, [(66, -168, -112), (40, -176, -70), (10, -160, 0)])


def inside(k):
    """Crankshaft with five main bearings, rods, pistons with rings, liners, camshafts, valves, oil pump and timing chain."""
    c = "crankshaft"
    for x in (180, 90, 0, -90, -180):
        k.cyl(c, "machined", 30, 24, (x - 12, 0, 0), X, n=40)
        k.ring("main_bearings", "brass", 33, 30.2, 20, (x - 10, 0, 0), X, 40, .4)
    for i, x in CYL.items():
        up = 1 if i in (1, 4) else -1
        k.cyl(c, "machined", 24, 30, (x - 15, 0, 46 * up), X, n=36)
        for s in (-1, 1):
            k.plate(c, "steel", [(34, 74 * up), (-34, 74 * up), (-44, 20 * up), (-66, -40 * up), (-52, -74 * up), (0, -84 * up), (52, -74 * up), (66, -40 * up), (44, 20 * up)],
                    17, (x + s * 24.5 - 8.5, 0, 0), X, Y, 3)
        z = 46 * up + math.sqrt(150 ** 2 - 0)                                        # gudgeon pin above the crank pin
        rod = f"connecting_rod_{i}"
        k.ring(rod, "steel", 35, 24.5, 27, (x - 13.5, 0, 46 * up), X, 40, 1.5)
        k.ring(rod, "steel", 20, 14, 27, (x - 13.5, 0, z), X, 32, 1.5)
        k.plate(rod, "steel", [(-17, 46 * up + 30), (17, 46 * up + 30), (12, z - 16), (-12, z - 16)], 9, (x - 4.5, 0, 0), X, Y, 1)
        for s in (-1, 1):
            k.plate(rod, "steel", [(s * 11, 46 * up + 30), (s * 17, 46 * up + 30), (s * 12, z - 16), (s * 7, z - 16)], 21, (x - 10.5, 0, 0), X, Y, 1)
            k.bolt(rod, (x, s * 28, 46 * up - 22), -Z, 7, "steel_dark", washer=False)
        p = f"piston_{i}"
        k.cyl(p, "steel", 14, 66, (x - 33, 0, z), X, n=28)
        k.lathe(p, "machined", [(38, -30), (41, -28), (41, 10), (39.2, 10.5), (39.2, 13), (41, 13.5), (41, 19), (39.2, 19.5), (39.2, 22), (41, 22.5), (41, 28), (39.2, 28.5), (39.2, 31),
                                (41, 31.5), (41, 40), (30, 40), (27, 33), (14, 30), (0, 34)], (x, 0, z), Z, 56, 0)
        for h in (10.5, 19.5, 28.5):
            k.ring(p, "steel_dark", 41.4, 39.3, 2.4, (x, 0, z + h), Z, 56, 0)
        k.ring(f"cylinder_liner_{i}", "steel", 45, 41.6, 142, (x, 0, DECK - 142), Z, 56, 1)
    c = "camshafts"
    for y in (-36, 36):
        k.cyl(c, "machined", 13, 440, (-222, y, HEAD_TOP - 30), X, n=28)
        k.gear(c, "steel", 48, 14, (206, y, HEAD_TOP - 30), X, 40, 13)
        for i, x in CYL.items():
            t0 = {1: 0, 3: 1, 4: 2, 2: 3}[i] * math.pi / 2 + (0 if y < 0 else .9)
            for dx in (-20, 20):
                k.plate(c, "steel", [((17 + 9 * max(0, math.cos(t - t0)) ** 3) * math.cos(t), (17 + 9 * max(0, math.cos(t - t0)) ** 3) * math.sin(t))
                                     for t in (2 * math.pi * n / 36 for n in range(36))], 13, (x + dx - 6.5, y, HEAD_TOP - 30), X, Y, .4)
    for i, x in CYL.items():
        v = f"valves_{i}"
        for dx in (-17, 17):
            for y in (-17, 17):
                k.lathe(v, "steel", [(0, 0), (14, 0), (14, 2), (5, 9), (3, 16), (3, 78), (0, 78)], (x + dx, y, DECK + 3), (0, y * .004, 1), 28)
                k.pipe(v, "steel_dark", [(x + dx + 9 * math.cos(n * .9), y + 9 * math.sin(n * .9), DECK + 36 + n * .75) for n in range(48)], 1.6, 0, 6, step=1)
    k.gear("timing_chain", "steel_dark", 26, 14, (206, 0, 0), X, 22, 14)
    k.belt("timing_chain", [(0, 0, 27, 1), (36, HEAD_TOP - 30, 49, 1), (-36, HEAD_TOP - 30, 49, 1)], 208, 10, thick=5, mat="steel_dark")
    c = "oil_pump"
    k.cyl(c, "cast", 34, 34, (150, 0, -104), X, n=36, bevel=2)
    k.gear(c, "steel", 24, 9, (188, 0, -104), X, 24, 8)
    k.pipe(c, "steel", [(160, 0, -130), (160, 0, -164), (60, 0, -168), (10, 0, -172)], 10, 20)
    k.cyl(c, "steel_dark", 32, 12, (0, 0, -186), Z, n=36, bevel=2)


def fuel(k):
    """High-pressure pump at the front of the head, rail along the intake edge, one line to each injector."""
    rail_y, rail_z = -74, HEAD_TOP + 34
    c = "common_rail"
    k.cyl(c, "machined", 15, 352, (-172, rail_y, rail_z), X, n=36, bevel=2.5)
    for x in (-120, 10, 140):
        k.box(c, "machined", (22, 26, 34), (x, rail_y + 4, rail_z - 16), Z, X, 3)
        k.bolt(c, (x, rail_y - 14, rail_z), -Y, 8)
    k.lathe("sensor_fuel_rail_press", "steel", [(0, 0), (13, 0), (13, 9), (10, 11), (10, 24), (0, 24)], (180, rail_y, rail_z), X, 6, .8)
    k.plug("sensor_fuel_rail_press", (204, rail_y, rail_z), X, (18, 18, 22), [(240, rail_y - 12, rail_z - 10), (240, rail_y - 30, rail_z - 60), (205, -100, 235)])
    c = "rail_pressure_valve"
    k.cyl(c, "steel", 19, 20, (-192, rail_y, rail_z), X, n=36, bevel=1.5)
    k.cyl(c, "plastic", 21, 24, (-216, rail_y, rail_z), X, n=36, bevel=3)
    k.plug(c, (-206, rail_y - 18, rail_z), -Y, (18, 13, 20), [(-206, -128, rail_z - 8), (-170, -138, 300), (-120, -120, 262)])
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
    y0, z0 = 0, HEAD_TOP - 42
    k.plate(c, "cast_dark", [(-86, -70), (70, -78), (92, -30), (88, 40), (40, 66), (-60, 66), (-92, 30)], 12, (-248, y0, z0), X, Y, 3)
    k.cyl(c, "cast", 46, 34, (-282, y0, z0), X, n=44, bevel=3)
    for n in range(3):
        t = math.radians(90 + 120 * n)
        d = Vector((0, math.cos(t), math.sin(t)))
        p = Vector((-272, y0, z0)) + d * 30
        k.cyl(c, "cast", 25, 44, p, d, n=36, bevel=2.5)
        k.cyl(c, "machined", 21, 9, p + d * 44, d, n=36, bevel=2)
        for q in (-1, 1):
            k.bolt(c, p + d * 44 + d.cross(X) * 17 * q, d, 6, "steel", washer=False)
    k.plate(c, "cast", [(36 * (1 + .30 * abs(math.cos(1.5 * t))) * math.cos(t + 1.57), 36 * (1 + .30 * abs(math.cos(1.5 * t))) * math.sin(t + 1.57))
                        for t in (2 * math.pi * n / 48 for n in range(48))], 20, (-302, y0, z0), X, Y, 2.5)
    k.bolts(c, [(-302, y0 + 37 * math.cos(t), z0 + 37 * math.sin(t)) for t in (.6, 2.55, 4.7)], -X, 7)
    k.bolts(c, [(-248, y0 + a, z0 + b) for a, b in ((-78, -58), (62, -66), (80, -26), (76, 34), (-52, 54), (-80, 24))], -X, 8)
    c = "fuel_metering_unit"
    k.cyl(c, "machined", 17, 14, (-286, -34, z0 + 38), (0, -.55, .83), n=32, bevel=1)
    k.cyl(c, "plastic", 15, 26, (-286, -42, z0 + 50), (0, -.55, .83), n=32, bevel=2)
    k.plug(c, (-286, -56, z0 + 71), (0, -.55, .83), (16, 14, 18), [(-270, -86, z0 + 104), (-216, -110, z0 + 70), (-160, -120, 262)])
    k.sensor("sensor_fuel_low_press", (-292, 38, z0 + 30), (-.5, .5, .7), 8, 24, [(-316, 80, z0 + 60), (-300, 104, z0 + 10), (-240, 110, 236)])
    k.sensor("sensor_fuel_temp", (-292, -44, z0 - 10), (-.6, -.75, .1), 7, 22, [(-326, -90, z0 - 6), (-280, -118, 262), (-200, -122, 250)])
    k.pipe("fuel_lines_misc", "zinc", [(-280, -8, z0 + 82), (-280, -30, z0 + 110), (-250, -60, rail_z + 28), (-150, rail_y, rail_z + 28), (-150, rail_y, rail_z + 12)], 3.8, 16, 14)
    k.lathe("fuel_lines_misc", "zinc", [(3.8, 0), (9, 0), (9, 12), (6, 14), (3.8, 14)], (-150, rail_y, rail_z + 12), Z, 6, .5)
    k.pipe("fuel_lines_misc", "loom", [(-290, 20, z0 - 40), (-330, 34, z0 - 58), (-372, 60, z0 - 60), (-410, 70, z0 - 60)], 7, 22, 14)
    k.clamp("fuel_lines_misc", (-318, 30, z0 - 53), (1, -.3, .3), 7)
    # electric supply pump with its filter
    c = "aux_fuel_pump"
    k.cyl(c, "machined", 21, 104, (-150, 116, 20), X, n=36, bevel=3)
    k.cyl(c, "plastic", 19, 13, (-46, 116, 20), X, n=32, bevel=2)
    k.box(c, "steel", (14, 34, 48), (-100, 108, 20), Z, X, 2)
    k.cyl(c, "steel", 6, 20, (-170, 116, 20), X, n=18)
    k.pipe(c, "loom", [(-170, 116, 20), (-214, 122, 40), (-250, 112, 130), (-272, 60, 210)], 6.5, 40, 14)


def air(k):
    """Intake plenum of figure 01-3: a long tube with a flat pad, four runners into the head."""
    c = "intake_manifold"
    y, z = -148, DECK + 6
    k.lathe(c, "cast", [(24, -4), (31, 0), (31, 340), (27, 362), (14, 372), (0, 374)], (-196, y, z), X, 44, 0)
    for x in CYL.values():
        k.pipe(c, "cast", [(x, y + 8, z + 14), (x, y + 14, z + 40), (x, -104, DECK + 48), (x, -92, DECK + 48)], 21, 26, 24, caps=False)
        k.box(c, "cast", (74, 54, 9), (x, -99, DECK + 48), -Y, X, 3)
        k.bolts(c, [(x + a, -103.5, DECK + 48 + b) for a, b in ((-29, 17), (29, -17))], -Y, 7)
    k.box(c, "machined", (178, 40, 7), (55, y - 30, z), -Y, X, 1.5)
    k.bolts(c, [(55 + a, y - 33, z + b) for a in (-78, 0, 78) for b in (-14, 14)], -Y, 5)
    k.ring(c, "rubber", 37, 29, 48, (-240, y, z), X, 44, 2)
    k.clamp(c, (-232, y, z), X, 37)
    k.clamp(c, (-202, y, z), X, 37)
    k.sensor("sensor_boost", (90, y - 14, z + 26), (0, -.45, .9), 8, 22, [(94, y - 52, z + 82), (40, y - 34, z + 74), (-30, -140, 292)])
    k.sensor("sensor_boost", (140, y - 14, z + 26), (0, -.45, .9), 8, 22, [(136, y - 52, z + 80), (80, y - 40, z + 72), (30, -142, 290)])
    k.sensor("sensor_charge_air_temp", (8, y - 14, z + 26), (0, -.45, .9), 7, 20, [(4, y - 50, z + 74), (-40, y - 30, z + 70), (-70, -140, 292)])
    # glow plugs between the runners, each with its lead
    for i, x in CYL.items():
        c = f"glow_plug_{i}"
        gx = x - 28
        k.lathe(c, "steel", [(0, -70), (2.4, -70), (2.4, -30), (4.5, -28), (4.5, 0), (8, 0), (8, 9), (5, 11), (5, 24), (0, 24)], (gx, -91, DECK + 82), (0, -.9, .45), 6, .4)
        k.cyl(c, "plastic", 6.5, 16, (gx, -106, DECK + 92), (0, -.9, .45), n=20, bevel=2)
        k.pipe(c, "red", [(gx, -121, DECK + 99), (gx - 10, -128, DECK + 104), (gx - 40, -124, DECK + 104)], 2.6, 12, 10)
    k.pipe("wiring_harness", "loom", [(150, -122, DECK + 104), (60, -126, DECK + 106), (-40, -126, DECK + 106), (-150, -122, DECK + 104), (-214, -128, DECK + 60), (-226, -170, 150)], 6.5, 40, 14, corrugated=3)
    # thermostat housing over the plenum
    c = "thermostat"
    k.cyl(c, "cast", 27, 66, (-190, -112, DECK + 86), X, n=40, bevel=4, segments=3)
    k.cyl(c, "cast", 32, 10, (-126, -112, DECK + 86), X, n=40, bevel=2)
    k.cyl(c, "cast", 25, 44, (-116, -112, DECK + 86), X, n=40, bevel=5, segments=3)
    k.bolts(c, [(-126, -112 + 28 * math.cos(t), DECK + 86 + 28 * math.sin(t)) for t in (.5, 2.1, 3.7, 5.3)], -X, 6)
    k.box(c, "cast", (30, 34, 26), (-150, -96, DECK + 66), Z, X, 5)
    k.cyl(c, "cast", 15, 34, (-90, -122, DECK + 104), (.4, -.5, .77), n=28, bevel=1)
    k.sensor("sensor_coolant_temp", (-160, -126, DECK + 108), (0, -.5, .86), 8, 20, [(-160, -166, DECK + 150), (-120, -152, DECK + 120), (-80, -130, DECK + 108)])
    k.pipe("coolant_hoses", "rubber", [(-190, -112, DECK + 86), (-222, -112, DECK + 86), (-262, -140, DECK + 60), (-300, -170, DECK + 40), (-350, -176, DECK + 36)], 19, 40, 24)
    k.clamp("coolant_hoses", (-202, -112, DECK + 86), X, 19)
    k.pipe("coolant_hoses", "rubber", [(-72, -112, DECK + 86), (-30, -116, DECK + 92), (90, -132, DECK + 84), (196, -146, DECK + 60), (232, -140, DECK), (226, -122, 160)], 16, 45, 22)
    k.clamp("coolant_hoses", (-62, -113, DECK + 87), X, 16)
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
    k.sensor("sensor_turbine_inlet_temp", flange + Vector((-34, 10, -12)), (-1, .4, .2), 6, 16, [flange + Vector((-110, 60, 10)), (-40, 170, HEAD_TOP - 60), (-120, 128, 180)], "steel")
    for i, x in CYL.items():
        k.sensor(f"sensor_egt_{i}", (x - 6, 164, DECK + 47), (-.5, .8, .3), 4.5, 12, [(x - 34, 196, DECK + 62), (x - 60, 150, DECK - 10), (x - 70, 116, DECK - 40)], "steel", (11, 10, 13))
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
    c = "wastegate"
    a = m + Vector((58, -84, 18))
    k.box(c, "steel", (8, 74, 44), m + Vector((40, -52, 6)), X, Y, 2)
    k.lathe(c, "yellow", [(0, 0), (20, 0), (31, 6), (33, 20), (33, 24), (31, 38), (18, 44), (0, 44)], a, X, 40, 1)
    k.ring(c, "yellow", 35, 31, 5, a + X * 19, X, 40, .8)
    k.cyl(c, "steel", 4, 92, a, (-1, .22, -.05), n=16)
    k.box(c, "steel", (36, 9, 13), m + Vector((-32, -62, 12)), Y, X, 2.5)
    k.cyl(c, "brass", 4, 12, a + Vector((44, 8, 0)), X, n=14)
    k.pipe(c, "rubber", [a + Vector((54, 8, 0)), a + Vector((76, 4, -20)), a + Vector((70, -6, -70)), (214, 52, HEAD_TOP + 34)], 4, 18, 12)
    c = "boost_pressure_actuator"
    k.box(c, "plastic", (46, 30, 34), (212, 40, HEAD_TOP + 22), X, Y, 4)
    k.cyl(c, "yellow", 14, 26, (206, 14, HEAD_TOP + 48), (.3, -.4, .87), n=30, bevel=3)
    k.plug(c, (230, 54, HEAD_TOP + 22), X, (18, 14, 20), [(262, 40, HEAD_TOP - 6), (250, -40, HEAD_TOP - 50), (222, -104, 226)])
    k.pipe("turbo_oil_lines", "steel", [m + Z * 24, m + Z * 48, m + Vector((26, 52, 44)), (196, 214, HEAD_TOP - 30), (176, 118, DECK - 10), (176, 78, DECK - 24)], 4.5, 22, 14)
    k.banjo("turbo_oil_lines", m + Z * 24, Z, 8)
    k.banjo("turbo_oil_lines", (176, 74, DECK - 24), Y, 8)
    k.pipe("turbo_oil_lines", "steel", [m - Z * 22, m + Vector((6, 6, -70)), (164, 196, HEAD_TOP - 60), (150, 134, 120), (128, 118, -20), (128, 104, -100)], 9, 36, 18)
    k.clamp("turbo_oil_lines", (139, 126, 50), (.2, .1, 1), 9)
    # compressor outlet to the intercooler, cold pipe back to the plenum: airframe_parts()
    k.turbo = {"outlet": end, "dir": d, "inlet": m + X * 100, "exhaust": m - X * 106}


def rear(k):
    """Belt end: timing cover, crank pulley, water pump, idlers and the alternator below."""
    c = "timing_cover"
    k.plate(c, "cast_dark", [(-96, -58), (96, -58), (92, 20), (70, 78), (64, 210), (-74, 210), (-80, 80), (-98, 20)], 24, (220, 0, 0), X, Y, 5, segments=3)
    for a, b in ((-88, -48), (88, -48), (84, 20), (64, 90), (58, 150), (56, 200), (-66, 200), (-70, 146), (-74, 90), (-90, 20)):
        k.cyl(c, "cast_dark", 10, 6, (242, a, b), X, n=20, bevel=1)
        k.bolt(c, (248, a, b), X, 7)
    for a in range(5):
        k.box(c, "cast_dark", (5, 104, 6), (245, -4, 96 + a * 22), X, Y, 1.5)
    k.pulley("crank_pulley", "steel_dark", 74, 26, (250, 0, 0), X, 6, 5, 13)
    k.cyl("crank_pulley", "machined", 26, 34, (222, 0, 0), X, n=36)
    wp = (-86, 150)
    c = "water_pump"
    k.lathe(c, "cast", [(0, 0), (46, 0), (48, 10), (40, 26), (24, 30), (0, 30)], (222, *wp), X, 40, 2)
    k.volute(c, "cast", (212, *wp), X, -Y, 28, 15, 30, .9, 1)
    k.pulley(c, "steel_dark", 45, 24, (252, *wp), X, 6, 0, 9)
    k.gear("water_pump", "brass", 24, 8, (214, *wp), X, 7, 7, web=False)
    alt = (-62, -196)
    c = "alternator"
    k.lathe(c, "cast", [(0, 0), (50, 0), (62, 10), (62, 44), (58, 46), (58, 74), (62, 76), (62, 112), (52, 124), (0, 124)], (124, *alt), X, 48, 1.5)
    k.ring(c, "copper", 57, 44, 26, (170, *alt), X, 48, 1)
    k.ring(c, "steel_dark", 59.5, 40, 25, (170.5, *alt), X, 48, .5)
    for n in range(24):
        t = 2 * math.pi * n / 24
        for x in (133, 238):
            k.box(c, "cast", (22, 5, 12), (x, alt[0] + 55 * math.cos(t), alt[1] + 55 * math.sin(t)), X, (0, math.cos(t), math.sin(t)), 1)
    k.lathe(c, "steel_dark", [(10, 0), (46, 0), (46, 2), (10, 2)], (246, *alt), X, 40, 0, closed=True)
    k.pulley(c, "steel_dark", 28, 24, (252, *alt), X, 6, 0, 8)
    k.cyl(c, "plastic", 26, 14, (110, *alt), X, n=36, bevel=3)
    k.cyl(c, "copper", 5, 20, (92, alt[0] - 26, alt[1]), X, n=16)
    k.cyl(c, "red", 9, 16, (90, alt[0] - 26, alt[1]), X, n=20, bevel=3)
    k.pipe("wiring_harness", "red", [(90, alt[0] - 26, alt[1]), (56, alt[0] - 34, alt[1] - 4), (20, -128, -150), (-60, -138, -60), (-150, -130, 10)], 5, 40, 14)
    c = "alternator_bracket"
    k.plate(c, "cast_dark", [(20, -70), (-100, -70), (-128, -150), (-124, -262), (-90, -270), (-66, -262), (0, -240), (20, -150)], 14, (196, 0, 0), X, Y, 4)
    k.bolts(c, [(210, a, b) for a, b in ((6, -84), (-86, -86), (-108, -160), (-104, -248), (4, -226))], X, 9)
    c = "belt_drive"
    idl = ((-112, 62, 27), (-108, -62, 30), (18, -132, 27))
    for a, b, r in idl:
        k.pulley(c, "plastic", r, 24, (252, a, b), X, 6, 0, 8)
        k.cyl(c, "cast", 15, 30, (222, a, b), X, n=28)
    k.box(c, "cast", (30, 100, 17), (238, -104, -96), X, (0, .25, -1), 6)
    k.belt(c, [(0, 0, 75, 1), (*wp, 46, 1), (idl[0][0], idl[0][1], 28, -1), (idl[1][0], idl[1][1], 31, 1), (alt[0], alt[1], 29, 1), (idl[2][0], idl[2][1], 28, -1)], 254, 21)
    k.sensor("sensor_cam", (214, 58, HEAD_TOP + 12), (.25, .5, .85), 8, 20, [(236, 96, HEAD_TOP + 58), (246, 80, HEAD_TOP - 10), (240, -60, 250), (220, -110, 220)])
    k.sensor("sensor_cam", (-150, -84, HEAD_TOP + 14), (0, -1, .3), 7, 18, [(-150, -136, HEAD_TOP + 22), (-110, -140, HEAD_TOP - 10)])


def gearbox(k):
    """Three helical gears (1 : 1.69) in an egg-shaped housing; the propeller shaft lies above the crankshaft."""
    prop = Vector((0, 96, 150))
    lay = Vector((0, 30, 88))
    def egg(grow, n=72):
        pts = []
        for j in range(n):
            t = 2 * math.pi * j / n
            d = Vector((math.cos(t), math.sin(t)))
            best = max(((Vector((cy, cz)).dot(d)) + r, 0) for cy, cz, r in ((66, 128, 132 + grow), (0, -14, 142 + grow), (40, 60, 146 + grow)))[0]
            pts.append((d, best))
        out = []                                                 # support function -> outline
        for j, (d, h) in enumerate(pts):
            h2 = pts[(j + 1) % n][1]
            dt = 2 * math.pi / n
            dh = (h2 - pts[j - 1][1]) / (2 * dt)
            out.append((d.x * h - d.y * dh, d.y * h + d.x * dh))
        return out
    c = "gearbox"
    k.plate(c, "cast", egg(0), 34, (-259, 0, 0), X, Y, 4, segments=3)
    k.plate(c, "cast", egg(14), 13, (-272, 0, 0), X, Y, 3)
    mid = Vector((-272, 46, 74))
    secs = []
    for x, s in ((0, 1.0), (30, .985), (62, .93), (92, .83), (116, .68), (134, .48), (142, .26)):
        secs.append([Vector((-272 - x, mid.y + (a - mid.y) * s + (prop.y - mid.y) * (1 - s) * .55, mid.z + (b - mid.z) * s + (prop.z - mid.z) * (1 - s) * .55)) for a, b in egg(-3)])
    k.loft(c, "cast", secs, bevel=0)
    for n in range(13):                                          # ribs over the dome, from the propeller shaft outwards
        t = 2 * math.pi * n / 13 + .2
        rim = egg(-3)
        a, b = rim[int((t % (2 * math.pi)) / (2 * math.pi) * 72) % 72]
        pts = []
        for x, s in ((4, 1.0), (34, .985), (66, .93), (96, .83), (120, .68), (137, .48)):
            pts.append(Vector((-272 - x, mid.y + (a - mid.y) * s + (prop.y - mid.y) * (1 - s) * .55, mid.z + (b - mid.z) * s + (prop.z - mid.z) * (1 - s) * .55)))
        k.pipe(c, "cast", pts, 4.2, 6, 10, squash=.9)
    rim = egg(6)
    for n in range(16):
        a, b = rim[int(72 * n / 16)]
        k.cyl(c, "cast", 12, 40, (-259, a, b), -X, n=22, bevel=2)
        k.bolt(c, (-299, a, b), -X, 9)
    k.lathe(c, "cast", [(74, 0), (70, 16), (58, 26), (46, 30), (0, 30)], (-404, prop.y, prop.z), -X, 48, 2)
    k.ring(c, "rubber", 45, 37, 3, (-434, prop.y, prop.z), -X, 44, .5)
    c = "prop_flange"
    k.cyl(c, "machined", 36, 40, (-430, prop.y, prop.z), -X, n=48, bevel=1.5)
    f = k.ring(c, "machined", 60, 27, 12, (-466, prop.y, prop.z), -X, 64, 1.2)
    for n in range(8):
        t = 2 * math.pi * n / 8
        h = k.cyl(c, "machined", 6.5, 30, (-458, prop.y + 47 * math.cos(t), prop.z + 47 * math.sin(t)), -X, n=20, bevel=0)
        k.cut(f, h)
    k.ring(c, "steel", 27, 15, 26, (-444, prop.y, prop.z), -X, 44, 1)
    g = "gearbox_gears"
    k.gear(g, "steel", 62, 26, (-314, 0, 0), X, 32, 20, .22)
    k.gear(g, "steel", 58, 26, (-314, lay.y - 62, lay.z + 18), X, 30, 16, -.22)
    k.gear(g, "steel", 96, 26, (-314, prop.y - 8, prop.z + 6), X, 54, 26, .13)
    k.cyl(g, "machined", 20, 130, (-362, 0, 0), X, n=36)
    k.cyl(g, "machined", 26, 170, (-430, prop.y, prop.z), X, n=36)
    for p in (Vector((0, 0, 0)), Vector((0, prop.y, prop.z))):
        for x in (-346, -282):
            k.ring(g, "steel_dark", 44, 26, 15, (x, p.y, p.z), X, 40, 1)
    k.lathe("flywheel", "steel", [(0, 0), (118, 0), (118, 12), (104, 14), (100, 24), (30, 26), (0, 26)], (-252, 0, 0), X, 72, 1)
    k.gear("flywheel", "steel", 124, 11, (-246, 0, 0), X, 118, 110, web=False)
    for s, a, b in ((1, 140, -40), (-1, -150, 20)):             # forward engine bearings
        m = "engine_mount"
        k.box(m, "cast", (44, 74, 66), (-250, a, b), Y * s, Z, 6)
        k.lathe(m, "rubber", [(12, 0), (38, 0), (44, 9), (44, 23), (38, 32), (12, 32)], (-250, a + s * 34, b), Y * s, 40, 1.5, closed=True)
        k.lathe(m, "steel", [(0, 0), (40, 0), (40, 5), (18, 7), (18, 18), (0, 18)], (-250, a + s * 66, b), Y * s, 40, 1)
        k.bolt(m, (-250, a + s * 84, b), Y * s, 12)
    # propeller governor on top of the gearbox, with its oil line and the electric drive
    c = "prop_governor"
    p = Vector((-246, 92, 262))
    k.cyl(c, "cast", 34, 26, p, Z, n=36, bevel=2)
    k.cyl(c, "cast", 26, 58, p + Z * 24, Z, n=36, bevel=3)
    k.box(c, "cast", (52, 40, 30), p + Vector((18, 0, 50)), Z, X, 5)
    k.cyl(c, "plastic", 22, 34, p + Z * 82, Z, n=36, bevel=4)
    k.plug(c, p + Vector((0, -20, 98)), -Y, (20, 15, 20), [(-236, 24, 356), (-200, -30, 350), (-150, -80, 330)])
    k.bolts(c, [p + Vector((29 * math.cos(t), 29 * math.sin(t), 26)) for t in (.8, 2.4, 3.9, 5.5)], Z, 7)
    k.pipe(c, "steel", [p + Vector((-26, 0, 40)), p + Vector((-52, 6, 36)), (-330, 104, 262), (-352, 100, 228)], 5, 18, 14)
    k.banjo(c, p + Vector((-24, 0, 40)), -X, 8)
    k.sensor("sensor_gearbox_temp", (-268, -118, 92), (.1, -1, .3), 9, 26, [(-262, -176, 116), (-230, -186, 150), (-190, -170, 190)])
    k.sensor("sensor_gearbox_press", (-268, -96, 160), (.1, -1, .6), 8, 24, [(-262, -140, 200), (-226, -156, 214), (-180, -160, 214)])
    k.lathe("gearbox", "steel", [(0, 0), (13, 0), (13, 9), (0, 9)], (-282, 20, 262), Z, 6, .8)
    k.lathe("gearbox", "brass", [(0, 0), (11, 0), (11, 8), (0, 8)], (-282, 6, -168), -Z, 6, .8)
    for (a, b), cable in (((150, 40), [(-236, 204, 60), (-190, 210, 90)]), ((-146, -70), [(-236, -206, -40), (-200, -196, 20), (-170, -180, 90)])):
        d = Vector((0, a, b)).normalized()
        k.sensor("sensor_crank", Vector((-240, 0, 0)) + d * 138, d, 9, 28, cable)


def upper_side(k):
    """What stands on the side that faces up: starter, oil filter tower with heat exchanger, glow plug control unit, pre-heating relay box."""
    c = "starter"
    p = Vector((-214, -106, 104))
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
    k.pipe("wiring_harness", "loom", [q + Vector((108, -9, 0)), q + Vector((136, -12, 6)), (10, -196, 110), (60, -206, 60)], 6.5, 26, 14)
    k.gear("starter_pinion", "steel", 18, 22, p - X * 18, X, 11, 8, web=False)
    c = "oil_filter"
    p = Vector((86, -36, 176))
    k.lathe(c, "cast", [(0, 0), (38, 0), (38, 92), (41, 96), (41, 112), (0, 112)], p, Z, 48, 2)
    k.lathe(c, "plastic", [(0, 0), (40, 0), (40, 30), (34, 46), (18, 52), (0, 52)], p + Z * 112, Z, 48, 1.5)
    k.cyl(c, "plastic", 16, 13, p + Z * 162, Z, n=6, bevel=1.5)
    for n in range(24):
        t = 2 * math.pi * n / 24
        k.box(c, "plastic", (5, 4, 26), p + Vector((40 * math.cos(t), 40 * math.sin(t), 127)), Z, (math.cos(t), math.sin(t), 0), 1)
    k.cyl("oil_filter_element", "paper", 29, 84, p + Z * 14, Z, n=48, bevel=1)
    c = "oil_cooler"
    k.box(c, "cast", (92, 84, 34), p + Vector((0, -6, -18)), Z, X, 6)
    q = p + Vector((8, -76, -14))
    k.box(c, "machined", (90, 60, 7), q, Z, X, 3)
    for n in range(8):
        k.box(c, "machined", (88, 58, 4), q + Z * (9 + n * 6.4), Z, X, 2)
        k.box(c, "steel_dark", (80, 50, 2.6), q + Z * (12.2 + n * 6.4), Z, X, .5)
    k.bolts(c, [q + Vector((a, b, 58)) for a in (-36, 36) for b in (-21, 21)], Z, 7)
    k.sensor("sensor_oil_press", p + Vector((-37, 10, 34)), -X, 9, 24, [(20, -30, 224), (-10, -60, 236), (-60, -90, 240)])
    k.pipe("oil_drain_line", "plastic_green", [p + Vector((-30, -26, -14)), p + Vector((-60, -58, -20)), (-36, -150, 96), (-70, -188, 34), (-78, -196, 6)], 7.5, 30, 16)
    k.clamp("oil_drain_line", (-73, -191, 24), (.2, .2, 1), 7.5)
    c = "glow_control_unit"
    p = Vector((-190, -196, 178))
    k.box(c, "paint_grey", (74, 92, 38), p, (-.15, -.35, .92), X, 4)
    k.box(c, "label", (44, 30, .8), p + Vector((-3, -6.8, 18)), (-.15, -.35, .92), X, .2)
    k.box(c, "steel", (90, 26, 3), p + Vector((3, 10, -20)), (-.15, -.35, .92), X, 1)
    k.plug(c, p + Vector((-2, 40, 12)), (0, .9, .35), (34, 15, 20), [(-196, -110, 220), (-190, -80, 250)])
    c = "crankcase_breather"
    p = Vector((150, 60, 262))
    k.lathe(c, "plastic", [(0, 0), (34, 0), (36, 8), (36, 66), (28, 78), (0, 80)], p, Z, 44, 1.5)
    k.pipe(c, "rubber", [p + Vector((34, 0, 40)), p + Vector((66, -6, 40)), (232, 10, 250), (252, -40, 120), (262, -70, -20)], 9, 34, 18)
    k.pipe(c, "rubber", [p + Vector((-34, 0, 50)), p + Vector((-62, 6, 50)), p + Vector((-80, 30, 20))], 10, 20, 18)
    k.clamp(c, p + Vector((44, -2, 40)), X, 9)
    for x, a, b in ((-190, 60, 268), (205, 120, 220)):
        k.ring("lifting_eyes", "zinc", 21, 11, 8, (x, a, b + 18), X, 32, 2)
        k.box("lifting_eyes", "zinc", (8, 26, 40), (x + 4, a, b - 8), Z, X, 2)


def airframe_parts(k):
    """Parts of the installation that faults of this engine touch: charge air cooler, radiator, air filter and the two-lane engine computer."""
    out = TILT @ k.turbo["outlet"]
    inlet = TILT @ k.turbo["inlet"]
    gas = TILT @ k.turbo["exhaust"]
    k.pipe("exhaust_tailpipe", "exhaust", [gas, gas + Vector((-30, 0, 0)), gas + Vector((-62, 30, -30)), gas + Vector((-70, 60, -120)), gas + Vector((-74, 76, -230))], 27, 40, 30)
    k.ring("exhaust_tailpipe", "steel", 33, 26, 11, gas + X * 3, -X, 40, 1)
    base = 420
    c = "intercooler"
    p = Vector((base, 150, 60))
    k.finned(c, "machined", (56, 250, 3), p, Z, X, 1)
    for n in range(17):
        k.box(c, "machined", (54, 246, 2.6), p + Z * (-88 + n * 11), Z, X, .6)
        if n < 16:
            for j in range(41):
                k.box(c, "cast_dark", (50, .7, 8.2), p + Vector((0, -120 + j * 6, -82.5 + n * 11)), Z, (1, .0, 0), 0)
    for s in (-1, 1):
        k.loft(c, "cast", [[(base + a * 30, p.y + s * 124, p.z + b * 94) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))],
                           [(base + a * 25, p.y + s * 158, p.z + 26 * s + b * 44) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]], bevel=5)
        k.cyl(c, "cast", 27, 34, (base, p.y + s * 150, p.z + 26 * s), (-1, s * .55, 0), n=36, bevel=1.5)
    h = Vector((base - 32, p.y + 168, p.z + 26))
    q = Vector((base - 32, p.y - 168, p.z - 26))
    b = "boost_pipes"
    k.pipe(b, "machined", [out, out + (TILT.to_3x3() @ k.turbo["dir"]) * 40, Vector((330, 420, 300)), Vector((330, 372, 140)), h + Vector((-60, 34, 0)), h], 25, 55, 30)
    k.pipe(b, "machined", [q, q + Vector((-40, -26, 0)), Vector((330, -80, 10)), Vector((330, -118, 210)), Vector((300, -80, 330)), Vector((60, -60, 372)), Vector((-150, 40, 372)),
                           TILT @ Vector((-300, -148, 250)), TILT @ Vector((-276, -148, 221)), TILT @ Vector((-236, -148, 221))], 24, 60, 30)
    for loc, ax in ((h + Vector((-16, 9, 0)), (-1, .55, 0)), (q + Vector((-12, -8, 0)), (-1, -.55, 0)), (out + (TILT.to_3x3() @ k.turbo["dir"]) * 14, TILT.to_3x3() @ k.turbo["dir"])):
        a = Vector(ax).normalized()
        k.ring(b, "silicone", 30, 24, 44, loc - a * 22, a, 36, 2)
        k.clamp(b, loc - a * 15, a, 30)
        k.clamp(b, loc + a * 15, a, 30)
    c = "radiator"
    p = Vector((base + 80, 40, 60))
    for n in range(30):
        k.box(c, "cast_dark", (36, 420, 2.2), p + Z * (-145 + n * 10), Z, X, .5)
        if n < 29:
            for j in range(53):
                k.box(c, "steel_dark", (32, .6, 7.4), p + Vector((0, -208 + j * 8, -140 + n * 10)), Z, X, 0)
    for s in (-1, 1):
        k.box(c, "plastic", (48, 34, 318), p + Vector((0, s * 226, 0)), Z, X, 7, segments=3)
        for n in range(9):
            k.box(c, "plastic", (52, 5, 5), p + Vector((0, s * 226, -140 + n * 35)), Z, X, 1.5)
    k.cyl(c, "plastic", 19, 46, p + Vector((-20, -226, 110)), -X, n=30, bevel=2)
    k.cyl(c, "plastic", 19, 46, p + Vector((-20, 226, -110)), -X, n=30, bevel=2)
    k.cyl(c, "plastic", 23, 18, p + Vector((0, -226, 158)), Z, n=30, bevel=3)
    wp = TILT @ Vector((234, -120, 110))
    k.pipe("coolant_hoses", "rubber", [p + Vector((-60, -226, 110)), p + Vector((-130, -226, 110)), (340, -170, 190), (300, -120, 200), wp + Vector((40, -10, 20)), wp], 18, 50, 24)
    k.clamp("coolant_hoses", p + Vector((-58, -226, 110)), X, 18)
    c = "air_filter"
    f = Vector((base - 40, 330, 330))
    k.lathe(c, "red", [(34, 0), (62, 0), (62, 4), (34, 4)], f, X, 48, .5, closed=True)
    for n in range(56):                                          # pleated element
        t = 2 * math.pi * n / 56
        d = Vector((0, math.cos(t), math.sin(t)))
        k.box(c, "red", (100, 2.2, 15), f + X * 54 + d * (58 - 7), d, X, .5)
    k.cyl(c, "steel_dark", 44, 98, f + X * 5, X, n=40, bevel=0)
    k.lathe(c, "rubber", [(0, 0), (64, 0), (64, 8), (50, 12), (0, 12)], f + X * 103, X, 48, 1.5)
    k.lathe(c, "rubber", [(30, 0), (64, 0), (66, 8), (40, 26), (32, 40), (30, 40)], f + X * 4, -X, 48, 1.5, closed=True)
    k.pipe("air_duct", "rubber", [f - X * 34, f - X * 60, inlet + Vector((50, 0, 0)), inlet], 32, 40, 30, corrugated=5)
    k.clamp("air_duct", inlet + X * 8, X, 33)
    # the EECU: one box with two lanes side by side, each with its own connector
    p = Vector((base + 6, -190, -110))
    for s, c in ((-1, "ecu_lane_a"), (1, "ecu_lane_b")):
        o = p + Vector((0, s * 49, 0))
        k.box(c, "cast_dark", (182, 94, 34), o, Z, X, 4, segments=3)
        for n in range(11):
            k.box(c, "cast_dark", (176, 3, 11), o + Vector((0, -38 + n * 7.6, 20)), Z, X, .8)
        k.box(c, "plastic", (26, 74, 26), o + Vector((-100, 0, 0)), Z, X, 3)
        k.box(c, "label", (1, 40, 16), o + Vector((91.6, 0, 0)), Z, X, .2)
        k.plug(c, o + Vector((-112, 0, 0)), -X, (22, 64, 34), None)
        k.pipe("wiring_harness", "loom", [o + Vector((-150, 0, 0)), o + Vector((-190, s * -10, 20)), (190, -230, 20), (90, -236, 80), (0, -206, 130), (-90, -170, 214), (-150, -120, 250)], 9, 60, 16, corrugated=4)
    for a in (-84, 84):
        for b in (-88, 88):
            k.cyl("ecu_hardware", "rubber", 10, 16, p + Vector((a, b, -34)), Z, n=24, bevel=2)
