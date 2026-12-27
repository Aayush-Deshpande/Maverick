"""VRDE/Jayem 2.2 l diesel for the TAPAS UAV: upright inline 4, 85 x 96 mm (configs/engines/vrde_jayem_2_2l.json).

References: two show photographs of the engine on its stand (indiandefensenews.in, Aug 2025) and a test bench video (Manish Kumar
Jha, March 2025). They show the upright block, the black cam cover with the yellow oil cap, the turbocharger side with its heat
shield, the starter, the low alternator, the large belt pulleys, the finned charge air cooler on top, the radiator behind, the
hanging fuel filter and the blue tube frame. No drawing is public: sizes, the propeller gearbox and the two-stage turbocharging are
representative. X to the rear (belt end), Z up, +Y the exhaust side.
"""
import math

import inline4
from mathutils import Vector

CYL = {1: 141, 2: 47, 3: -47, 4: -141}
DECK, HEAD_TOP = 226, 340
X, Y, Z = inline4.X, inline4.Y, inline4.Z
VIEWS = {"front_right": (-1, 1.15, .5), "rear_left": (.9, -1.15, .55), "front": (-1, -.12, .1), "right": (.25, 1.2, .15), "left": (-.2, -1.2, .2), "top": (0, -.25, 1), "inside": (-.6, -1, .5)}
GLASS = ("engine_block", "cylinder_head", "valve_cover", "oil_sump", "timing_cover", "gearbox", "head_gasket", "oil_filter", "alternator_1", "heat_shield")          # see-through in the X-ray view
HOUSINGS = ("engine_block", "cylinder_head", "valve_cover", "oil_sump", "timing_cover", "gearbox", "head_gasket", "radiator", "intercooler", "turbo_ducts", "air_filter", "ecu_lane_a",
            "ecu_lane_b", "wiring_harness", "intake_manifold", "starter", "oil_cooler", "coolant_hoses", "engine_mount", "crankcase_breather", "thermostat", "alternator_1", "alternator_2",
            "exhaust_tailpipe", "alternator_wiring", "oil_filter", "fuel_filter")
HIDE_IN = {"inside": HOUSINGS}


def build(k):
    block(k)
    head(k)
    sump(k)
    inline4.inside(k, inline4.Spec(85, 96, 152, CYL, DECK, HEAD_TOP, 214, 156, -112, -206))
    fuel(k)
    air(k)
    hot_side(k)
    belt_end(k)
    gearbox(k)
    left_side(k)
    carrier(k)


def block(k):
    c = "engine_block"
    k.plate(c, "cast_iron", [(-112, -70), (112, -70), (114, -36), (104, 34), (82, 78), (78, 100), (78, DECK), (-78, DECK), (-78, 100), (-82, 78), (-104, 34), (-114, -36)],
            462, (-234, 0, 0), X, Y, 4, segments=3)
    for s in (-1, 1):
        for x in CYL.values():
            k.cyl(c, "cast_iron", 50, 122, (x, s * 33, 100), Z, n=36, bevel=6, segments=3)
        for x in (94, 0, -94):
            k.cyl(c, "cast_iron", 24, 8, (x, s * 76, 160), Y * s, n=32, bevel=2)
            k.lathe(c, "zinc", [(0, 1.5), (17, 1.5), (18, 6), (20, 6), (20, 0)], (x, s * 82, 160), Y * s, 32, .4)
        for x in range(-214, 228, 34):
            k.plate(c, "cast_iron", [(0, 0), (54, 8), (46, 128), (0, 136)], 7, (x, s * 66, -62), X, Y * s, 1.8)
        for z in (-62, -20, 214):
            k.box(c, "cast_iron", (456, 18 if z < 0 else 14, 15), (-3, s * (106 if z < -50 else 108 if z < 0 else 76), z), Z, X, 3)
        for x in range(-204, 226, 54):
            k.cyl(c, "cast_iron", 11, 34, (x, s * 82, 60), Y * s, r2=9, n=20, bevel=1.5)
            k.bolt(c, (x, s * 114, 60), Y * s, 9)
    k.box("head_gasket", "steel_dark", (460, 160, 2.2), (-3, 0, DECK + 1), Z, X, .3)
    k.box(c, "cast_iron", (110, 12, 42), (60, -88, 96), Z, X, 4)
    k.box(c, "label", (62, 1, 26), (60, -94.6, 96), Z, X, .3)


def head(k):
    c = "cylinder_head"
    k.plate(c, "cast", [(-84, DECK + 2), (84, DECK + 2), (96, DECK + 44), (96, HEAD_TOP - 10), (88, HEAD_TOP), (-88, HEAD_TOP), (-96, HEAD_TOP - 10), (-92, DECK + 44)],
            478, (-242, 0, 0), X, Y, 4, segments=3)
    for x in CYL.values():
        k.box(c, "cast", (74, 18, 56), (x, 96, DECK + 50), Y, X, 5)
        k.box(c, "cast", (66, 16, 46), (x, -98, DECK + 50), -Y, X, 5)
        for s in (-1, 1):
            k.box(c, "cast", (9, 14, 100), (x + 47 if x < 141 else x + 40, s * 94, DECK + 56), Z, X, 2.5)
            k.lathe(c, "steel", [(0, 0), (11, 0), (11, 6), (5, 6), (5, 2), (0, 2)], (x + 24, s * 93, DECK + 22), Y * s, 24, .5)
    c = "valve_cover"
    k.plate(c, "plastic", [(-92, 0), (92, 0), (90, 26), (74, 44), (-74, 44), (-90, 26)], 470, (-238, 0, HEAD_TOP + 1), X, Y, 9, segments=4)
    k.box(c, "rubber", (474, 190, 5), (-3, 0, HEAD_TOP + 2), Z, X, 1.5)
    for x in range(-216, 230, 24):
        for s in (-1, 1):
            k.box(c, "plastic", (5, 44, 14), (x, s * 54, HEAD_TOP + 41), Z, X, 1.5)
    k.box(c, "plastic", (430, 38, 16), (-3, 0, HEAD_TOP + 48), Z, X, 6, segments=3)
    for x in range(-228, 240, 57):
        for s in (-1, 1):
            k.cyl(c, "plastic", 11, 22, (x, s * 88, HEAD_TOP), Z, n=24, bevel=2)
            k.cyl(c, "steel", 6, 3, (x, s * 88, HEAD_TOP + 22), Z, n=20, bevel=0)
            k.bolt(c, (x, s * 88, HEAD_TOP + 25), Z, 6)
    c = "oil_fill_dipstick"                                              # the yellow cap of the photographs
    k.cyl(c, "plastic", 25, 30, (176, 34, HEAD_TOP + 40), Z, n=36, bevel=2)
    k.lathe(c, "yellow", [(0, 0), (32, 0), (33, 6), (33, 20), (28, 26), (0, 26)], (176, 34, HEAD_TOP + 70), Z, 44, 1.2)
    k.box(c, "yellow", (56, 9, 12), (176, 34, HEAD_TOP + 100), Z, X, 3)
    for n in range(20):
        t = 2 * math.pi * n / 20
        k.box(c, "yellow", (4, 5, 14), (176 + 33 * math.cos(t), 34 + 33 * math.sin(t), HEAD_TOP + 82), Z, (math.cos(t), math.sin(t), 0), 1)
    k.pipe(c, "steel", [(-20, -118, -80), (-20, -132, 60), (-24, -136, 190), (-26, -128, HEAD_TOP - 30), (-26, -124, HEAD_TOP + 14)], 5, 60, 14)
    k.ring(c, "yellow", 13, 7, 6, (-29, -124, HEAD_TOP + 28), X, 28, 1.5)
    k.cyl(c, "yellow", 6.5, 16, (-26, -124, HEAD_TOP + 8), Z, n=18, bevel=1.5)
    for x, s in ((-206, 1), (212, -1)):
        k.box("lifting_eyes", "zinc", (52, 7, 62), (x, s * 101, HEAD_TOP - 2), Z, X, 2)
        k.ring("lifting_eyes", "zinc", 24, 12, 7, (x, s * 104.5, HEAD_TOP + 34), -Y * s, 36, 1.5)
        k.bolts("lifting_eyes", [(x + a, s * 104.5, HEAD_TOP - 20) for a in (-15, 15)], Y * s, 8)


def sump(k):
    c = "oil_sump"
    k.box(c, "cast", (462, 226, 16), (-3, 0, -78), Z, X, 3)
    def ring(x, d, f):
        return [(x, -98 * f, -86), (x, -96 * f, -86 - d * .7), (x, -78 * f, -86 - d), (x, 78 * f, -86 - d), (x, 96 * f, -86 - d * .7), (x, 98 * f, -86)]
    k.loft(c, "cast", [ring(-222, 60, .96), ring(-206, 84, 1), ring(-70, 88, 1), ring(-20, 134, 1), ring(200, 134, 1), ring(216, 104, .96)], bevel=8)
    for x in range(-196, 210, 27):
        d = 80 if x < -60 else 126
        for s in (-1, 1):
            k.plate(c, "cast", [(0, 0), (9, -3), (9, -d * .7), (-8, -d - 4), (-14, -d)], 6, (x - 3, s * 96, -86), X, Y * s, 2)
        k.box(c, "cast", (6, 140, 9), (x, 0, -88 - d), Z, X, 2)
    for x in range(-222, 232, 38):
        for s in (-1, 1):
            k.bolt(c, (x, s * 106, -86), -Z, 8)
    k.lathe(c, "steel", [(0, 0), (16, 0), (16, 4), (12, 4), (12, 13), (0, 13)], (130, 98, -196), Y, 6, .8)
    k.sensor("sensor_oil_temp", (60, 98, -170), Y, 9, 26, [(60, 170, -166), (20, 184, -110), (-30, 160, 0), (-60, 130, 60)])


def fuel(k):
    ry, rz = -112, HEAD_TOP + 4
    c = "common_rail"
    k.cyl(c, "steel", 16, 380, (-190, ry, rz), X, n=36, bevel=2.5)
    for x in (-140, 0, 140):
        k.box(c, "steel", (24, 34, 30), (x, ry + 8, rz - 14), Z, X, 3)
        k.bolt(c, (x, ry - 16, rz), -Y, 8)
    k.lathe("rail_pressure_sensor", "steel", [(0, 0), (14, 0), (14, 10), (11, 12), (11, 26), (0, 26)], (190, ry, rz), X, 6, .8)
    k.plug("sensor_fuel_rail_press", (216, ry, rz), X, (18, 18, 24), [(262, ry - 10, rz - 14), (258, ry - 30, rz - 70), (200, -140, 230)])
    k.lathe("rail_relief_valve", "brass", [(0, 0), (13, 0), (13, 10), (9, 12), (9, 34), (0, 34)], (-190, ry, rz), -X, 6, .8)
    k.pipe("fuel_return", "rubber", [(-222, ry, rz), (-262, ry, rz - 6), (-276, ry - 4, rz - 70), (-270, -146, 190), (-230, -168, 150), (-130, -170, 140)], 6, 26, 14)
    for i, x in CYL.items():
        c = f"injector_{i}"
        k.cyl(c, "steel", 8.5, 124, (x, 0, DECK + 2), Z, n=24, bevel=1)
        k.cyl(c, "machined", 14, 52, (x, 0, HEAD_TOP + 26), Z, n=30, bevel=2)
        k.box(c, "plastic", (28, 36, 20), (x, 8, HEAD_TOP + 84), Z, X, 3)
        k.plug(c, (x, 26, HEAD_TOP + 86), (0, .85, .5), (17, 13, 20), [(x + 6, 70, HEAD_TOP + 108), (x + 16, 80, HEAD_TOP + 76), (x + 46, 78, HEAD_TOP + 66)])
        k.lathe(c, "steel", [(0, 0), (9, 0), (9, 10), (6, 12), (0, 12)], (x, -13, HEAD_TOP + 62), (0, -1, .3), 6, .6)
        c = f"fuel_line_{i}"
        x2 = x + 16
        k.pipe(c, "zinc", [(x, -23, HEAD_TOP + 66), (x, -48, HEAD_TOP + 78), (x2, -88, HEAD_TOP + 82), (x2, ry, HEAD_TOP + 70), (x2, ry, rz + 13)], 3.5, 16, 14)
        k.lathe(c, "zinc", [(3.5, 0), (9, 0), (9, 13), (6, 15), (3.5, 15)], (x2, ry, rz + 13), Z, 6, .5)
        k.cyl("fuel_return", "brass", 5, 10, (x, 0, HEAD_TOP + 94), Z, n=18, bevel=.8)
    k.pipe("fuel_return", "rubber", [(150, 0, HEAD_TOP + 106), (60, -4, HEAD_TOP + 110), (-60, -4, HEAD_TOP + 110), (-150, 0, HEAD_TOP + 106), (-230, -50, HEAD_TOP + 70), (-262, ry, rz - 6)], 3.6, 40, 12)
    c = "hp_fuel_pump"                                                     # driven from the timing side, below the rail
    p = Vector((214, -126, 206))
    k.cyl(c, "cast", 42, 40, p, -X, n=40, bevel=3)
    k.box(c, "steel_dark", (62, 70, 74), p + Vector((-70, -4, 6)), Z, X, 6)
    k.cyl(c, "cast", 24, 26, p + Vector((-70, -4, 42)), Z, n=36, bevel=3)
    k.cyl(c, "cast", 24, 24, p + Vector((-70, -38, 6)), -Y, n=36, bevel=3)
    k.bolts(c, [p + Vector((-70 + 16 * a, -4 + 16 * b, 68)) for a in (-1, 1) for b in (-1, 1)], Z, 6)
    k.bolts(c, [p + Vector((-70 + 16 * a, -62, 6 + 16 * b)) for a in (-1, 1) for b in (-1, 1)], -Y, 6)
    c = "fuel_metering_unit"
    k.cyl(c, "machined", 15, 12, p + Vector((-101, -8, 14)), -X, n=30, bevel=1)
    k.cyl(c, "plastic", 13, 24, p + Vector((-113, -8, 14)), -X, n=30, bevel=2)
    k.plug(c, p + Vector((-126, -20, 14)), -Y, (16, 13, 18), [p + Vector((-128, -72, 20)), p + Vector((-150, -60, 60)), (40, -150, 280)])
    k.pipe("fuel_lines_misc", "zinc", [p + Vector((-62, -4, 68)), p + Vector((-62, -10, 104)), (120, ry - 26, rz + 26), (72, ry, rz + 30), (72, ry, rz + 13)], 4, 16, 14)
    k.lathe("fuel_lines_misc", "zinc", [(4, 0), (9, 0), (9, 13), (6, 15), (4, 15)], (72, ry, rz + 13), Z, 6, .5)
    k.sensor("sensor_fuel_flow", (-150, -168, 118), (0, -1, .2), 9, 24, [(-150, -240, 130), (-120, -246, 170), (-90, -190, 230)])


def air(k):
    c = "intake_manifold"
    y, z = -176, DECK + 66
    k.lathe(c, "cast", [(28, 0), (35, 4), (35, 392), (30, 410), (0, 414)], (-206, y, z), X, 44, 0)
    for n in range(15):
        k.ring(c, "cast", 37.5, 34, 5, (-190 + n * 27, y, z), X, 44, 1)
    for x in CYL.values():
        k.pipe(c, "cast", [(x, y + 6, z), (x, y + 34, z - 2), (x, -120, DECK + 50), (x, -104, DECK + 50)], 23, 24, 24, caps=False)
        k.box(c, "cast", (78, 58, 10), (x, -111, DECK + 50), -Y, X, 3)
        k.bolts(c, [(x + a, -116, DECK + 50 + b) for a, b in ((-31, 19), (31, -19))], -Y, 8)
    k.sensor("sensor_boost", (100, y - 20, z + 30), (0, -.5, .86), 9, 24, [(104, y - 60, z + 84), (70, y - 50, z + 70), (30, y - 30, z + 44)])
    k.sensor("sensor_map", (30, y - 20, z + 30), (0, -.5, .86), 8, 22, [(34, y - 56, z + 80), (0, y - 48, z + 66), (-40, y - 34, z + 40)])
    k.sensor("sensor_charge_air_temp", (-60, y - 20, z + 30), (0, -.5, .86), 8, 22, [(-56, y - 56, z + 80), (-90, y - 48, z + 66), (-130, y - 30, z + 30)])
    for i, x in CYL.items():
        c = f"glow_plug_{i}"
        gx = x - 32
        k.lathe(c, "steel", [(0, -74), (2.5, -74), (2.5, -32), (4.6, -30), (4.6, 0), (8, 0), (8, 9), (5, 11), (5, 25), (0, 25)], (gx, -97, DECK + 88), (0, -.86, .5), 6, .4)
        k.cyl(c, "plastic", 7, 17, (gx, -116, DECK + 99), (0, -.86, .5), n=20, bevel=2)
        k.pipe(c, "red", [(gx, -130, DECK + 107), (gx - 14, -134, DECK + 112), (gx - 46, -128, DECK + 112)], 2.8, 12, 10)
    # charge air cooler on top, as on the test bench
    c = "intercooler"
    q = Vector((-20, 6, HEAD_TOP + 196))
    for n in range(23):
        k.box(c, "machined", (330, 3, 74), q + Y * (-110 + n * 10), Z, X, .8)
        if n < 22:
            for j in range(27):
                k.box(c, "machined", (1.6, 7.4, 68), q + Vector((-156 + j * 12, -105 + n * 10, 0)), Z, X, 0)
    for s in (-1, 1):
        k.loft(c, "cast", [[q + Vector((s * 165, a * 114, b * 39)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))],
                           [q + Vector((s * 196, a * 96, b * 36)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))],
                           [q + Vector((s * 214, a * 50 + s * 20, b * 30)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]], bevel=7)
        k.box(c, "cast", (334, 7, 82), q + Y * s * 117, Z, X, 1.5)
        for x in (-130, 130):
            k.box(c, "steel_dark", (26, 6, 110), (q.x + x, s * 104, HEAD_TOP + 112), Z, X, 1.5)
            k.bolt(c, (q.x + x, s * 107.5, HEAD_TOP + 158), Y * s, 8)
    k.q = q
    cold = q + Vector((-214, -20, 0))
    d = "turbo_ducts"
    k.pipe(d, "machined", [cold + X * 4, cold + X * -56, cold + Vector((-64, -90, -30)), (-292, y, z + 60), (-286, y, z), (-206, y, z)], 28, 52, 30)
    for loc, ax in ((cold + X * -14, X), (Vector((-222, y, z)), X)):
        k.ring(d, "silicone", 35, 28, 46, loc - ax * 23, ax, 38, 2)
        k.clamp(d, loc - ax * 15, ax, 35)
        k.clamp(d, loc + ax * 15, ax, 35)


def turbo(k, comp, m, size, out_up, rotor):
    """One turbocharger on axis X, turbine to the front. Returns outlet of the compressor, its direction and the turbine exit."""
    z = size
    k.volute(comp, "exhaust_hot", m - X * 34 * z, -X, -Z, 36 * z, 25 * z, 26 * z, 1.0, 1)
    k.lathe(comp, "exhaust_hot", [(0, 0), (31 * z, 0), (34 * z, 22 * z), (42 * z, 22 * z), (42 * z, 31 * z), (33 * z, 31 * z), (30 * z, 52 * z), (0, 52 * z)], m - X * 46 * z, -X, 44, 1.2)
    k.lathe(comp, "cast_iron", [(30 * z, 0), (38 * z, 0), (38 * z, 7), (25 * z, 12 * z), (22 * z, 30 * z), (25 * z, 46 * z), (40 * z, 50 * z), (40 * z, 58 * z), (30 * z, 58 * z)], m - X * 28 * z, X, 40, 1.2)
    end, d = k.volute(comp, "cast", m + X * 46 * z, X, Z if out_up else Y, 37 * z, 24 * z, 46 * z, 1.0, -1)
    k.lathe(comp, "cast", [(24 * z, 14), (30 * z, 14), (32 * z, 44 * z), (36 * z, 46 * z), (36 * z, 54 * z), (30 * z, 54 * z), (30 * z, 20)], m + X * 46 * z, X, 44, 1, closed=True)
    for s in (-1, 1):
        k.ring(comp, "steel", 45 * z, 41 * z, 9, m + X * s * 26 * z, X, 44, .8)
    k.cyl(rotor, "steel", 5, 118 * z, m - X * 56 * z, X, n=20)
    for s, mat, n in ((-1, "exhaust_hot", 11), (1, "machined", 12)):
        o = m + X * s * 40 * z
        k.lathe(rotor, mat, [(0, 0), (27 * z, 0), (25 * z, 3), (9 * z, 14 * z), (7 * z, 24 * z), (0, 25 * z)], o, X * s, 40)
        for b in range(n):
            t = 2 * math.pi * b / n
            u, v = Vector((0, math.cos(t), math.sin(t))), Vector((0, math.cos(t + .45), math.sin(t + .45)))
            k.loft(rotor, mat, [[o + u * 26 * z + X * s * 2, o + u * 26.6 * z + X * s * 2.8, o + u * 26 * z + X * s * 9, o + u * 25.4 * z + X * s * 9],
                                [o + v * 7 * z + X * s * 10, o + v * 7.8 * z + X * s * 10.8, o + v * 21 * z + X * s * 24 * z, o + v * 20 * z + X * s * 24 * z]])
    k.spin(rotor, m, X, 9)
    return end, d, m - X * 98 * z, m + X * 100 * z


def hot_side(k):
    hp = Vector((60, 196, HEAD_TOP - 6))
    c = "exhaust"
    collect = hp + Vector((-38, 0, -96))
    for i, x in CYL.items():
        k.box(c, "exhaust", (74, 54, 11), (x, 112, DECK + 50), Y, X, 3)
        k.bolts(c, [(x + a, 117.5, DECK + 50 + b) for a, b in ((-30, 18), (30, -18))], Y, 8, "steel_dark")
        k.pipe(c, "exhaust", [(x, 112, DECK + 50), (x, 152, DECK + 40), (x + (collect.x - x) * .35, 184, DECK + 6), collect + Vector(((x - collect.x) * .1, 0, 4)), collect + Z * 34], 21, 34, 24, caps=False, step=8)
    k.lathe(c, "exhaust", [(24, 0), (40, 0), (40, 12), (24, 12)], collect + Z * 26, Z, 36, 1.5, closed=True)
    for i, x in CYL.items():
        k.sensor(f"sensor_egt_{i}", (x - 8, 150, DECK + 58), (-.4, .7, .6), 4.5, 12, [(x - 30, 184, DECK + 92), (x - 56, 150, DECK + 96), (x - 70, 110, DECK + 100)], "steel", (11, 10, 13))
    end, d, gas, inlet = turbo(k, "turbo_hp", hp, .92, True, "turbo_hp_rotor")
    lp = Vector((-70, 236, 96))
    end2, d2, gas2, inlet2 = turbo(k, "turbo_lp", lp, 1.22, False, "turbo_lp_rotor")
    k.pipe(c, "exhaust", [gas, gas + X * -34, gas + Vector((-60, 20, -40)), Vector((-150, 226, 236)), lp + Vector((-42, 0, 78)), lp + Vector((-42, 0, 40))], 25, 40, 26)
    k.pipe("exhaust_tailpipe", "exhaust", [gas2, gas2 + X * -40, gas2 + Vector((-76, 14, -34)), gas2 + Vector((-82, 24, -200))], 34, 44, 30)
    # heat shield over the high-pressure stage, seen in the photographs
    k.loft("heat_shield", "foil", [[(x, 128 + 44 * math.sin(t) + 60, HEAD_TOP - 18 + 78 * math.cos(t)) for t in (a * .22 - 1.0 for a in range(12))] +
                                   [(x, 128 + 42.5 * math.sin(t) + 60, HEAD_TOP - 18 + 76.5 * math.cos(t)) for t in (1.42 - a * .22 for a in range(12))] for x in range(-20, 70, 11)])
    k.bolts("heat_shield", [(-10, 150, HEAD_TOP + 34), (56, 150, HEAD_TOP + 34)], (0, -.5, .86), 6)
    # wastegate with its pressure can on the high-pressure turbine
    c = "wastegate"
    a = hp + Vector((52, 72, 44))
    k.box(c, "steel", (7, 66, 40), hp + Vector((34, 48, 26)), X, Y, 2)
    k.lathe(c, "zinc", [(0, 0), (18, 0), (28, 6), (30, 18), (30, 22), (28, 34), (16, 40), (0, 40)], a, X, 40, 1)
    k.ring(c, "zinc", 32, 28, 5, a + X * 17, X, 40, .8)
    k.cyl(c, "steel", 4, 92, a, (-1, -.16, -.12), n=16)
    k.box(c, "steel", (34, 9, 12), hp + Vector((-34, 56, 32)), Y, X, 2.5)
    k.pipe(c, "rubber", [a + X * 40, a + Vector((62, 0, -8)), a + Vector((66, -40, 10)), hp + Vector((62, -20, 70))], 4, 18, 12)
    # ducts: filter -> LP compressor -> HP compressor -> cooler
    dd = "turbo_ducts"
    k.pipe(dd, "machined", [end2, end2 + d2 * 34, Vector((40, 330, 150)), Vector((196, 300, 200)), Vector((214, 206, HEAD_TOP - 6)), inlet], 27, 60, 30)
    hot = k.q + Vector((214, 20, 0))
    k.pipe(dd, "machined", [end, end + d * 40, Vector((150, 236, HEAD_TOP + 130)), hot + Vector((60, 60, 0)), hot + Vector((50, 0, 0)), hot], 25, 46, 30)
    for loc, ax in ((end2 + d2 * 12, d2), (inlet + X * 20, X), (end + d * 14, d), (hot + X * 16, X)):
        ax = Vector(ax).normalized()
        k.ring(dd, "silicone", 34, 26, 44, loc - ax * 22, ax, 38, 2)
        k.clamp(dd, loc - ax * 14, ax, 34)
        k.clamp(dd, loc + ax * 14, ax, 34)
    for m, s, foot in ((hp, .92, Vector((90, 98, 150))), (lp, 1.22, Vector((-70, 112, 20)))):
        k.pipe("turbo_oil_feed", "steel", [m + Z * 24 * s, m + Z * 56 * s, m + Vector((16, -40, 60 * s)), foot + Vector((14, 40, 70)), foot + Vector((14, 16, 0)), foot + Vector((14, 0, 0))], 4.5, 22, 14)
        k.banjo("turbo_oil_feed", m + Z * 24 * s, Z, 8)
        k.pipe("turbo_oil_drain", "steel", [m - Z * 24 * s, m + Vector((0, -6, -60 * s)), foot + Vector((-16, 44, -80)), foot + Vector((-16, 20, -110)), (foot.x - 16, 100, min(foot.z - 120, -104))], 9.5, 30, 18)
        k.box("turbo_oil_drain", "steel", (40, 26, 7), m - Z * 26 * s, Z, X, 2)
    # air filter feeding the low-pressure stage
    c = "air_filter"
    f = Vector((330, 300, 40))
    k.lathe(c, "plastic", [(0, 0), (74, 0), (78, 8), (78, 150), (70, 164), (0, 164)], f, X, 52, 1.5)
    for n in range(7):
        k.ring(c, "plastic", 80, 77, 6, f + X * (16 + n * 20), X, 52, 1)
    for t in (.7, 2.8, 4.9):
        k.box(c, "steel", (30, 14, 6), f + Vector((146, 80 * math.cos(t), 80 * math.sin(t))), (0, math.cos(t), math.sin(t)), X, 1.5)
    k.pipe("air_duct", "rubber", [f, f - X * 40, Vector((200, 296, 60)), inlet2 + X * 60, inlet2], 38, 46, 32, corrugated=6)
    k.clamp("air_duct", inlet2 + X * 8, X, 40)


def belt_end(k):
    c = "timing_cover"
    k.plate(c, "cast", [(-104, -66), (104, -66), (100, 30), (82, 90), (78, HEAD_TOP - 8), (-80, HEAD_TOP - 8), (-84, 90), (-104, 30)], 26, (228, 0, 0), X, Y, 5, segments=3)
    for a, b in ((-96, -56), (96, -56), (92, 26), (74, 100), (70, 180), (70, 260), (68, 322), (-70, 322), (-72, 260), (-74, 180), (-76, 100), (-96, 26)):
        k.cyl(c, "cast", 11, 7, (252, a, b), X, n=22, bevel=1)
        k.bolt(c, (259, a, b), X, 8)
    for n in range(4):
        k.box(c, "cast", (6, 118, 7), (256, 0, 196 + n * 28), X, Y, 1.5)
    k.pulley("crank_pulley", "steel_dark", 82, 30, (262, 0, 0), X, 7, 0, 14)
    k.lathe("crank_pulley", "yellow", [(0, 0), (34, 0), (34, 4), (0, 4)], (288, 0, 0), X, 40, .6)
    k.spin("crank_pulley", (0, 0, 0), X)
    k.cyl("crank_pulley", "machined", 28, 36, (232, 0, 0), X, n=36)
    wp = (58, 176)
    c = "water_pump"
    k.lathe(c, "cast", [(0, 0), (50, 0), (52, 10), (44, 28), (26, 32), (0, 32)], (232, *wp), X, 40, 2)
    k.volute(c, "cast", (226, *wp), X, Y, 30, 16, 34, .9, 1)
    k.pulley(c, "steel_dark", 62, 30, (264, *wp), X, 7, 4, 10)
    k.gear(c, "brass", 26, 9, (222, *wp), X, 7, 7, web=False)
    a1, a2 = (-122, 40), (-60, 262)
    for comp, p in (("alternator_1", a1), ("alternator_2", a2)):
        k.lathe(comp, "cast", [(0, 0), (52, 0), (64, 10), (64, 46), (60, 48), (60, 78), (64, 80), (64, 118), (54, 130), (0, 130)], (132, *p), X, 48, 1.5) if comp == "alternator_1" else \
            k.lathe(comp, "cast", [(0, 0), (40, 0), (50, 9), (50, 70), (42, 80), (0, 80)], (262, *p), X, 44, 1.5)
        if comp == "alternator_1":
            k.ring(comp, "copper", 58, 45, 28, (182, *p), X, 48, 1)
            k.ring(comp, "steel_dark", 61.5, 42, 27, (182, *p), X, 48, .5)
        r, x0, x1 = (57, 141, 252) if comp == "alternator_1" else (45, 270, 334)
        for n in range(22):
            t = 2 * math.pi * n / 22
            for x in (x0, x1):
                k.box(comp, "cast", (20, 5, 12), (x, p[0] + r * math.cos(t), p[1] + r * math.sin(t)), X, (0, math.cos(t), math.sin(t)), 1)
        k.pulley(comp, "steel_dark", 28, 30, (264 if comp == "alternator_1" else 232, *p), X, 7, 0, 8)
        back = Vector((132 if comp == "alternator_1" else 342, *p))
        s = -1 if comp == "alternator_1" else 1
        k.cyl(comp, "plastic", 27, 14, back, X * s, n=36, bevel=3)
        k.cyl("alternator_wiring", "copper", 5, 18, back + Vector((s * 12, -16, 8)), X * s, n=16)
        k.cyl("alternator_wiring", "red", 9, 18, back + Vector((s * 20, -16, 8)), X * s, n=20, bevel=3)
        k.pipe("alternator_wiring", "red", [back + Vector((s * 36, -16, 8)), back + Vector((s * 56, -30, 0)), (60, -200, 90), (-60, -212, 40), (-150, -190, 30)] if s < 0 else
               [back + Vector((36, -16, 8)), back + Vector((52, -50, -20)), (330, -190, 200), (200, -214, 140), (60, -204, 92)], 5.5, 36, 14)
    k.box("alternator_wiring", "cast", (22, 60, 120), (212, -86, -6), Z, X, 5)
    c = "belt_drive"
    ten, idl = (-72, 142, 28), (74, 80, 24)
    for a, b, r in (ten, idl):
        k.pulley(c, "plastic", r, 28, (264, a, b), X, 7, 0, 8)
        k.cyl(c, "cast", 16, 14, (252, a, b), X, n=28)
    k.lathe(c, "cast", [(0, 0), (32, 0), (32, 26), (26, 32), (0, 32)], (252, -34, 96), X, 36, 2)
    k.box(c, "cast", (60, 26, 16), (276, -54, 120), X, (0, -.64, .77), 6)
    k.belt(c, [(0, 0, 83, 1), (idl[0], idl[1], 25, -1), (*wp, 63, 1), (*a2, 29, 1), (ten[0], ten[1], 29, -1), (*a1, 29, 1)], 266, 25)
    k.cyl("thermostat", "cast", 34, 38, (214, -96, HEAD_TOP - 22), (0, -1, .15), n=40, bevel=4)
    k.pipe("thermostat", "cast", [(214, -128, HEAD_TOP - 16), (214, -156, HEAD_TOP - 12), (236, -172, HEAD_TOP - 10), (266, -174, HEAD_TOP - 10)], 21, 20, 26)
    k.bolts("thermostat", [(214 + 28 * math.cos(t), -100, HEAD_TOP - 22 + 28 * math.sin(t)) for t in (.8, 2.4, 3.9, 5.5)], -Y, 7)
    k.sensor("sensor_coolant_temp", (190, -98, HEAD_TOP - 60), (0, -1, .1), 9, 24, [(188, -170, HEAD_TOP - 54), (160, -166, HEAD_TOP - 74), (110, -140, 250)])
    k.sensor("sensor_rpm", (244, 104, -30), (0, 1, 0), 8, 22, [(244, 164, -26), (200, 176, 20), (110, 140, 80)])
    k.sensor("sensor_crank_1", (-222, 116, 6), Y, 8, 26, [(-222, 184, 10), (-180, 190, 60), (-120, 134, 120)], "plastic")
    k.sensor("sensor_crank_2", (-222, -116, 6), -Y, 8, 26, [(-222, -184, 10), (-180, -196, 60), (-110, -190, 120)], "plastic")
    k.sensor("sensor_cam", (244, 20, HEAD_TOP + 30), (.3, .1, 1), 8, 22, [(262, 26, HEAD_TOP + 90), (240, -30, HEAD_TOP + 84), (190, -80, HEAD_TOP + 50)], "plastic")


def gearbox(k):
    """Propeller reduction gear, 1 : 1.65, in front of the bell housing."""
    prop = Vector((0, 0, 128))
    c = "gearbox"
    def hull(g, n=72):
        out = []
        cs = ((0, 128, 112 + g), (0, 0, 126 + g))
        h = [max(Vector((a, b)).dot(Vector((math.cos(2 * math.pi * j / n), math.sin(2 * math.pi * j / n)))) + r for a, b, r in cs) for j in range(n)]
        dt = 2 * math.pi / n
        for j in range(n):
            t, dh = j * dt, (h[(j + 1) % n] - h[j - 1]) / (2 * dt)
            out.append((h[j] * math.cos(t) - dh * math.sin(t), h[j] * math.sin(t) + dh * math.cos(t)))
        return out
    k.plate(c, "cast", hull(6), 64, (-298, 0, 0), X, Y, 5, segments=3)
    k.plate(c, "cast", hull(17), 14, (-312, 0, 0), X, Y, 3)
    k.plate(c, "cast", hull(3), 62, (-312, 0, 0), -X, -Y, 14, taper=.9, segments=4)
    k.lathe(c, "cast", [(80, 0), (74, 22), (60, 40), (48, 46), (0, 46)], (-370, prop.y, prop.z), -X, 52, 2.5)
    k.lathe(c, "cast", [(64, 0), (58, 14), (30, 20), (0, 20)], (-370, 0, 0), -X, 48, 2.5)
    for n in range(12):
        t = 2 * math.pi * n / 12
        d = Vector((0, math.cos(t), math.sin(t)))
        k.box(c, "cast", (30, 7, 34), Vector((-380, prop.y, prop.z)) + d * 84, X, d, 2.5)
        if n % 2:
            k.box(c, "cast", (36, 7, 26), Vector((-376, 0, 0)) + d * 74, X, d, 2.5)
    rim = hull(8)
    for n in range(18):
        a, b = rim[int(72 * n / 18)]
        k.cyl(c, "cast", 12, 30, (-312, a, b), -X, n=22, bevel=2)
        k.bolt(c, (-342, a, b), -X, 9)
    k.ring(c, "rubber", 47, 39, 3, (-416, prop.y, prop.z), -X, 44, .5)
    k.lathe(c, "steel", [(0, 0), (13, 0), (13, 9), (0, 9)], (-340, 30, -122), -Z, 6, .8)
    c = "prop_flange"
    k.cyl(c, "machined", 38, 46, (-410, prop.y, prop.z), -X, n=48, bevel=1.5)
    f = k.ring(c, "machined", 64, 24, 13, (-452, prop.y, prop.z), -X, 64, 1.2)
    for n in range(6):
        t = 2 * math.pi * n / 6
        k.cut(f, k.cyl(c, "machined", 7, 30, (-444, prop.y + 48 * math.cos(t), prop.z + 48 * math.sin(t)), -X, n=20, bevel=0))
        k.cyl(c, "steel", 6.8, 30, (-448, prop.y + 48 * math.cos(t), prop.z + 48 * math.sin(t)), -X, n=20)
    g = "gearbox_gears"
    k.gear(g + "#1", "steel", 48, 34, (-352, 0, 0), X, 26, 18, .25)
    k.gear(g + "#2", "steel", 80, 34, (-352, prop.y, prop.z), X, 43, 26, -.15)
    k.cyl(g + "#1", "machined", 18, 130, (-364, 0, 0), X, n=36)
    k.cyl(g + "#2", "machined", 26, 110, (-414, prop.y, prop.z), X, n=36)
    k.spin(g + "#1", (0, 0, 0), X)
    k.spin(g + "#2", prop, X, -26 / 43)
    k.spin("prop_flange", prop, X, -26 / 43)
    k.spin("flywheel", (0, 0, 0), X)
    for z in (0, prop.z):
        for x in (-368, -312):
            k.ring(g, "steel_dark", 44, 26, 14, (x, 0, z), X, 40, 1)
    k.lathe("flywheel", "steel", [(0, 0), (120, 0), (120, 13), (106, 15), (100, 26), (30, 28), (0, 28)], (-272, 0, 0), X, 72, 1)
    k.gear("flywheel", "steel", 126, 11, (-266, 0, 0), X, 120, 112, web=False)
    k.sensor("sensor_gearbox_vibration", (-330, -124, 70), -Y, 10, 26, [(-326, -196, 74), (-286, -206, 100), (-200, -196, 130)])
    c = "prop_governor"
    p = Vector((-272, 0, 252))
    k.cyl(c, "cast", 36, 24, p, Z, n=36, bevel=2)
    k.cyl(c, "cast", 28, 54, p + Z * 22, Z, n=36, bevel=3)
    k.box(c, "cast", (38, 54, 28), p + Vector((0, 20, 46)), Z, X, 5)
    k.cyl(c, "plastic", 23, 32, p + Z * 74, Z, n=36, bevel=4)
    k.plug(c, p + Vector((0, -20, 90)), -Y, (20, 15, 20), [(-264, -80, 352), (-230, -130, 330), (-200, -170, 260)])
    k.bolts(c, [p + Vector((30 * math.cos(t), 30 * math.sin(t), 24)) for t in (.8, 2.4, 3.9, 5.5)], Z, 7)
    k.pipe(c, "steel", [p + Vector((-28, 0, 38)), p + Vector((-70, 0, 34)), (-372, 10, 262), (-384, 20, 214)], 5, 20, 14)


def left_side(k):
    c = "starter"
    p = Vector((-236, -148, 8))
    k.cyl(c, "cast", 44, 38, p, X, n=40, bevel=3)
    k.cyl(c, "paint_black", 41, 138, p + X * 38, X, n=44, bevel=3)
    k.cyl(c, "steel_dark", 39, 13, p + X * 176, X, n=40, bevel=3)
    q = p + Vector((36, -20, 62))
    k.cyl(c, "paint_black", 24, 88, q, X, n=36, bevel=3)
    k.cyl(c, "plastic", 22, 12, q + X * 88, X, n=36, bevel=2)
    for d in (-10, 10):
        k.cyl(c, "copper", 4.5, 18, q + Vector((100, d, 0)), X, n=14)
        k.bolt(c, q + Vector((108, d, 0)), X, 6, "copper", washer=False)
    k.gear("starter_pinion", "steel", 19, 24, p - X * 26, X, 11, 8, web=False)
    c = "oil_cooler"
    o = Vector((96, -124, 10))
    k.box(c, "cast", (96, 44, 92), o, Z, X, 7)
    for n in range(8):
        k.box(c, "machined", (84, 80, 4), o + Vector((0, -25 - n * 6.2, 2)), -Y, X, 2)
        k.box(c, "steel_dark", (76, 72, 2.4), o + Vector((0, -28 - n * 6.2, 2)), -Y, X, .5)
    c = "oil_filter"
    f = Vector((96, -196, -46))
    k.box(c, "cast", (84, 92, 26), f + Vector((0, 34, 20)), Z, X, 6)
    k.lathe(c, "paint_black", [(0, 0), (30, 0), (39, 9), (39, 96), (42, 100), (42, 108), (0, 108)], f + Z * 6, -Z, 48, 1.2)
    k.lathe(c, "label", [(39.4, 34), (39.4, 74)], f + Z * 6, -Z, 48, 0)
    k.cyl("oil_filter_element", "paper", 30, 82, f - Z * 8, -Z, n=44, bevel=1)
    k.sensor("sensor_oil_press", f + Vector((44, 26, 22)), X, 9, 26, [(214, -170, -20), (226, -200, 40), (170, -196, 130)])
    # hanging fuel filter with clear bowl, as on the test bench
    c = "fuel_filter"
    q = Vector((-160, -216, 210))
    k.box(c, "cast", (82, 66, 26), q, Z, X, 5)
    k.lathe(c, "label", [(0, 0), (36, 0), (38, 4), (38, 84), (34, 92), (0, 92)], q - Z * 13, -Z, 48, 1)
    k.lathe(c, "plastic_grey", [(0, 0), (34, 0), (36, 5), (34, 36), (16, 42), (0, 42)], q - Z * 105, -Z, 44, 1.5)
    k.cyl(c, "brass", 6, 14, q - Z * 147, -Z, n=6)
    k.box(c, "steel_dark", (60, 70, 6), q + Vector((0, 46, 8)), Z, X, 1.5)
    k.pipe(c, "rubber", [q + Vector((40, -8, 4)), q + Vector((70, -10, 6)), (-40, -240, 240), (70, -206, 222), (118, -170, 212)], 6.5, 34, 14)
    k.pipe(c, "rubber", [q + Vector((-40, -8, 4)), q + Vector((-80, -10, 0)), (-262, -230, 100), (-270, -210, -40)], 6.5, 34, 14)
    c = "crankcase_breather"
    b = Vector((-176, 60, HEAD_TOP + 46))
    k.lathe(c, "plastic", [(0, 0), (32, 0), (34, 8), (34, 46), (24, 56), (0, 58)], b, Z, 44, 1.5)
    k.pipe(c, "rubber", [b + Vector((0, 34, 30)), b + Vector((-6, 80, 30)), (-196, 170, 300), (-170, 210, 200), (-40, 296, 70)], 10, 44, 18)
    k.clamp(c, b + Vector((-1, 44, 30)), Y, 10)
    # the wiring loom along the intake side
    k.pipe("wiring_harness", "loom", [(206, -140, 250), (110, -146, DECK + 28), (0, -150, DECK + 26), (-120, -154, DECK + 24), (-210, -170, 200), (-250, -190, 100), (-262, -196, -30)], 9, 60, 16, corrugated=4)
    for x in (120, 20, -80):
        k.pipe("wiring_harness", "loom", [(x, -148, DECK + 27), (x + 6, -170, DECK + 6), (x + 30, -160, 190), (x + 40, -130, 150)], 4, 22, 10)
        k.clamp("wiring_harness", (x + 40, -148, DECK + 27), X, 9)
    for s, c in ((-1, "ecu_lane_a"), (1, "ecu_lane_b")):
        o = Vector((430, s * 74 - 40, 338))
        k.box(c, "cast_dark", (170, 128, 36), o, Z, X, 4, segments=3)
        for n in range(14):
            k.box(c, "cast_dark", (164, 3, 12), o + Vector((0, -52 + n * 8, 22)), Z, X, .8)
        k.box(c, "label", (60, 30, 1), o + Vector((30, 0, 29)), Z, X, .2)
        k.plug(c, o + Vector((-85, -26, 0)), -X, (26, 44, 36), None)
        k.plug(c, o + Vector((-85, 26, 0)), -X, (26, 44, 36), None)
        k.pipe("wiring_harness", "loom", [o + Vector((-124, -26, 0)), o + Vector((-160, -30, -20)), (270, -200, 300), (230, -176, 268), (206, -140, 250)], 9, 50, 16, corrugated=4)


def carrier(k):
    """Radiator behind the engine and the blue tube frame that carries everything."""
    c = "radiator"
    p = Vector((420, -30, 90))
    for n in range(34):
        k.box(c, "cast_dark", (38, 400, 2.2), p + Z * (-165 + n * 10), Z, X, .5)
        if n < 33:
            for j in range(50):
                k.box(c, "steel_dark", (34, .6, 7.4), p + Vector((0, -196 + j * 8, -160 + n * 10)), Z, X, 0)
    for s in (-1, 1):
        k.box(c, "cast", (50, 408, 36), p + Vector((0, 0, s * 186)), Z, X, 8, segments=3)
    k.cyl(c, "cast", 22, 44, p + Vector((-22, -160, 186)), -X, n=30, bevel=2)
    k.cyl(c, "cast", 22, 44, p + Vector((-22, 160, -186)), -X, n=30, bevel=2)
    k.lathe(c, "steel", [(0, 0), (26, 0), (26, 10), (20, 14), (0, 14)], p + Vector((0, -90, 204)), Z, 36, 1)
    k.pipe("coolant_hoses", "rubber", [(262, -174, HEAD_TOP - 10), (310, -176, HEAD_TOP - 14), p + Vector((-90, -160, 186)), p + Vector((-52, -160, 186))], 25, 40, 28)
    k.pipe("coolant_hoses", "rubber", [p + Vector((-52, 160, -186)), p + Vector((-90, 160, -186)), (322, 130, 20), (318, 128, 170), (250, 124, 190), (226, 104, 186)], 24, 44, 28)
    k.clamp("coolant_hoses", (276, -175, HEAD_TOP - 11), X, 25)
    k.clamp("coolant_hoses", p + Vector((-62, -160, 186)), X, 25)
    k.clamp("coolant_hoses", p + Vector((-62, 160, -186)), X, 25)
    c = "engine_mount"
    tube = lambda pts, r=14: k.pipe(c, "paint_blue", pts, r, 40, 22)          # noqa: E731
    for s in (-1, 1):
        tube([(-330, s * 214, -150), (470, s * 214, -150)])
        tube([(-300, s * 214, -150), (-196, s * 214, -40), (-120, s * 214, -150)], 11)
        tube([(60, s * 214, -150), (160, s * 214, -40), (260, s * 214, -150)], 11)
        for x in (-196, 160):
            k.box(c, "cast", (62, 60, 14), (x, s * 142, -28), Z, X, 4)
            k.box(c, "cast", (54, 14, 60), (x, s * 118, -4), Z, X, 4)
            k.lathe(c, "rubber", [(12, 0), (34, 0), (40, 8), (40, 22), (34, 30), (12, 30)], (x, s * 186, -48), Z, 40, 1.5, closed=True)
            k.lathe(c, "steel", [(0, 0), (38, 0), (38, 5), (0, 5)], (x, s * 186, -18), Z, 40, 1)
            k.bolt(c, (x, s * 186, -13), Z, 12)
            k.box(c, "cast", (62, 40, 12), (x, s * 176, -24), Z, X, 3)
            k.bolts(c, [(x + a, s * 126, 14) for a in (-17, 17)], Y * s, 9)
        tube([(440, s * 214, -150), (440, s * 214, 60), (440, s * 180, 300)], 11)
    for x in (-320, 40, 440):
        tube([(x, -214, -150), (x, 214, -150)])
    tube([(440, -180, 312), (440, 110, 312)], 11)
