"""VRDE/Jayem 2.2 l diesel for UAVs: upright inline 4, 85 x 96 mm (configs/engines/vrde_jayem_2_2l.json).

Built after photographs of the engine on the Jayem stand, Aero India 2025 (front, front right, whole intake side), with the Singapore
Airshow 2026 stand for the air filter and the exhaust, and older show pictures for the starter side. Seen there and built here: ribbed
silver cam cover, black common rail with yellow zinc fittings, cast intake manifold with its elbow and throttle, white oil filter, red
hoses, X-ribbed crankcase, light adapter plate, charcoal propeller gearbox, alternator driven from the propeller shaft, white tube frame
with round rubber mounts, black turbocharger inlet, polished exhaust pipe.
No drawing is public. ASSUMED, not seen: all sizes (scaled from the cylinder spacing), everything inside, the gear pair, the water pump and its
belt, the propeller governor, the place of the sensors without a visible cable, the lower exhaust side. Not modelled, because it is not on
the engine: radiator, charge air cooler, engine computers, fuel filter.
X to the rear (timing end), Z up, +Y the intake side, -Y the exhaust side.
"""
import math

import inline4
from mathutils import Vector

CYL = {1: 141, 2: 47, 3: -47, 4: -141}
DECK, HEAD_TOP = 226, 340
PROP = Vector((0, 0, 185))
X, Y, Z = inline4.X, inline4.Y, inline4.Z
V = Vector
VIEWS = {"photo": (-.42, 1, .16), "front_left": (-1, -1.1, .4), "rear": (.9, .9, .45), "front": (-1, .02, .06), "right": (.1, -1.2, .15), "top": (0, .25, 1), "inside": (-.6, 1, .5)}
GLASS = ("engine_block", "cylinder_head", "valve_cover", "oil_sump", "timing_cover", "gearbox", "head_gasket", "oil_filter", "alternator_1", "bell_housing")
HOUSINGS = GLASS + ("wiring_harness", "intake_manifold", "starter", "oil_cooler", "coolant_hoses", "engine_mount", "crankcase_breather", "thermostat", "exhaust_tailpipe", "alternator_wiring",
                    "lifting_eyes", "air_filter", "turbo_ducts", "throttle", "alternator_bracket")
HIDE_IN = {"inside": HOUSINGS}


FITTED = [("oil_fill_dipstick", "valve_cover"), ("starter", "bell_housing"), ("fuel_metering_unit", "hp_fuel_pump"), ("hp_fuel_pump", "timing_cover"), ("wastegate", "turbocharger"),
          ("water_pump", "timing_cover"), ("thermostat", "cylinder_head"), ("throttle", "intake_manifold"), ("oil_cooler", "engine_block"), ("lifting_eyes", "cylinder_head"),
          ("engine_block", "oil_sump"), ("fuel_return", "hp_fuel_pump")]
MAIN = (V((262, -60, HEAD_TOP + 74)), V((-1, 0, 0)))           # main connector towards the engine computer in the aircraft
OPEN = {"exhaust_tailpipe": "exhaust to the open air", "turbo_ducts": "to the charge air cooler of the aircraft", "throttle": "charge air from the cooler of the aircraft",
        "thermostat": "to and from the radiator of the aircraft", "fuel_return": "supply from and return to the tank"}


def build(k):
    block(k)
    head(k)
    sump(k)
    inline4.inside(k, inline4.Spec(85, 96, 152, CYL, DECK, HEAD_TOP, 214, 156, -104, -190, (134, 150)))
    timing_end(k)
    fuel(k)
    intake(k)
    oil_and_water(k)
    exhaust_side(k)
    gearbox(k)
    alternator(k)
    sensors(k)
    frame(k)


def rib(k, c, mat, a, b, face, w=8, h=13):
    """A cast rib from a to b (x, z) standing h out of the wall y = face."""
    a, b = V((a[0], 0, a[1])), V((b[0], 0, b[1]))
    d = b - a
    s = 1 if face > 0 else -1
    k.box(c, mat, (w, h + 8, d.length + 4), V(((a.x + b.x) / 2, face + s * (h - 8) / 2, (a.z + b.z) / 2)), d, Y, 1.5, segments=1)


def round_rect(hw, hh, r, n=5):
    out = []
    for cx, cy, t0 in ((hw - r, hh - r, 0), (-hw + r, hh - r, 1), (-hw + r, -hh + r, 2), (hw - r, -hh + r, 3)):
        out += [(cx + r * math.cos((t0 + i / n) * math.pi / 2), cy + r * math.sin((t0 + i / n) * math.pi / 2)) for i in range(n + 1)]
    return out


def tube(k, c, mat, path, sizes, bend=40, step=8):
    """Cast duct whose oval section changes along the path: sizes = [(half width, half height)] at the ends."""
    p = k.smooth_path(path, bend, step)
    total, done, secs = sum((b - a).length for a, b in zip(p, p[1:])), 0, []
    t0 = (p[1] - p[0]).normalized()
    u = t0.orthogonal().normalized()
    for i, q in enumerate(p):
        t = (p[min(i + 1, len(p) - 1)] - p[max(i - 1, 0)]).normalized()
        u = (u - t * u.dot(t)).normalized()
        w = t.cross(u)
        f = done / total
        a, b = (sizes[0][j] * (1 - f) + sizes[1][j] * f for j in (0, 1))
        secs.append([q + u * a * math.cos(m) + w * b * math.sin(m) for m in (2 * math.pi * j / 28 for j in range(28))])
        if i + 1 < len(p):
            done += (p[i + 1] - q).length
    return k.loft(c, mat, secs)


def block(k):
    c, m = "engine_block", "cast_dark"
    k.plate(c, m, [(-104, -70), (104, -70), (106, -36), (98, 34), (82, 74), (76, 100), (76, DECK), (-76, DECK), (-76, 100), (-82, 74), (-98, 34), (-106, -36)], 456, (-230, 0, 0), X, Y, 4)
    for s in (-1, 1):
        f = s * 101
        for x in CYL.values():
            k.cyl(c, m, 49, 126, (x, s * 30, 98), Z, n=40, bevel=4)
        # the X-ribbed crankcase wall of the photographs
        xs = (-222, -112, -2, 108, 218)
        for z in (-58, 48):
            rib(k, c, m, (-226, z), (222, z), f, 10, 13)
        for x in xs:
            rib(k, c, m, (x, -58), (x, 48), f, 9, 13)
        for a, b in zip(xs, xs[1:]):
            if s < 0 and a < -20:                            # the starter lies here
                continue
            rib(k, c, m, (a, -58), (b, 48), f, 7, 11)
            rib(k, c, m, (a, 48), (b, -58), f, 7, 11)
            k.cyl(c, m, 13, 15, ((a + b) / 2, f - s * 2, -5), Y * s, n=28, bevel=1.5)
        for x in xs[1:-1]:
            k.cyl(c, m, 15, 17, (x, f - s * 2, 48), Y * s, n=28, bevel=1.5)
        for x in range(-196, 220, 56):
            rib(k, c, m, (x, 60), (x, 214), s * 76, 7, 12)
        for z in (112, 212):
            rib(k, c, m, (-224, z), (220, z), s * 76, 9, 10)
        for x in (94, 0, -94):
            k.cyl(c, m, 25, 12, (x, s * 76, 160), Y * s, n=36, bevel=2)
    k.cast(c, m, 2.4, 3, .20)
    for s in (-1, 1):
        for x in (94, 0, -94):
            k.lathe(c, "zinc_yellow", [(0, 1.5), (17, 1.5), (18, 6), (20, 6), (20, 0)], (x, s * 88, 160), Y * s, 32, .4)
        for x in (-57, 53, 163, -167) if s > 0 else (53, 163):
            k.lathe(c, "steel", [(0, 3), (5, 3), (5, 6), (9, 6), (9, 0)], (x, s * 113, -5), Y * s, 24, .4)
        for x in (-112, 108) if s > 0 else (-2, 108):
            k.bolt(c, (x, s * 115, 48), Y * s, 9, "steel_dark")
    k.box("head_gasket", "steel_dark", (460, 164, 2.2), (-3, 0, DECK + 1), Z, X, .3)
    k.box(c, "steel", (62, 1.4, 26), (163, -89, 184), Z, X, .3)


def head(k):
    c, m = "cylinder_head", "cast"
    k.plate(c, m, [(-82, DECK + 3), (82, DECK + 3), (92, DECK + 40), (92, HEAD_TOP - 6), (88, HEAD_TOP), (-88, HEAD_TOP), (-92, HEAD_TOP - 6), (-90, DECK + 40)], 466, (-236, 0, 0), X, Y, 3)
    for x in CYL.values():
        for s in (-1, 1):
            k.box(c, m, (74, 20, 54), (x, s * 92, DECK + 48), Y * s, X, 5)
            k.cyl(c, m, 13, 98, (x + 47 if x < 141 else x + 42, s * 90, DECK + 6), Z, n=24, bevel=2)
    for x in (-218, -190):
        for s in (-1, 1):
            k.cyl(c, m, 14, 84, (x, s * 104, HEAD_TOP - 72), Z, n=28, bevel=3)
    k.cast(c, m, 2.4, 3, .22)
    for x in (-218, -190):
        for s in (-1, 1):
            k.bolt(c, (x, s * 104, HEAD_TOP + 12), Z, 8)
    # silver ribbed cam cover
    c, m = "valve_cover", "cast_light"
    top = HEAD_TOP + 44
    k.plate(c, m, [(-94, 0), (94, 0), (94, 9), (86, 12), (80, 38), (72, 44), (-72, 44), (-80, 38), (-86, 12), (-94, 9)], 452, (-226, 0, HEAD_TOP + 1), X, Y, 3, segments=3)
    k.box(c, m, (112, 92, 24), (132, 18, top + 8), Z, X, 7, segments=3)
    k.box(c, m, (250, 30, 14), (-60, 0, top + 3), Z, X, 5, segments=3)
    for i, x in CYL.items():
        k.cyl(c, m, 19, 26, (x, 34, top - 6), Z, n=32, bevel=2.5)
    for x in range(-216, 222, 12):
        for s in (-1, 1):
            k.box(c, m, (4.2, 15, 30), (x, s * 84, HEAD_TOP + 24), Z, X, .8, segments=1)
    for x in range(-212, 226, 70):
        for s in (-1, 1):
            k.cyl(c, m, 11, 38, (x, s * 92, HEAD_TOP + 2), Z, n=24, bevel=2)
    k.cast(c, m, 2.0, 2, .30)
    for x in range(-212, 226, 70):
        for s in (-1, 1):
            k.bolt(c, (x, s * 92, HEAD_TOP + 40), Z, 7)
    k.box(c, "cast_light", (78, 62, 20), (-178, 8, top + 9), Z, X, 3)
    k.bolts(c, [(-178 + a * 31, 8 + b * 23, top + 19) for a in (-1, 1) for b in (-1, 1)], Z, 6, "steel_dark", socket=True)
    c = "oil_fill_dipstick"
    k.lathe(c, "plastic", [(0, 0), (24, 0), (24, 4), (29, 6), (29, 18), (25, 23), (0, 23)], (96, -46, top), Z, 40, .8)
    for n in range(16):
        t = 2 * math.pi * n / 16
        k.box(c, "plastic", (4, 5, 11), (96 + 29 * math.cos(t), -46 + 29 * math.sin(t), top + 12), Z, (math.cos(t), math.sin(t), 0), 1)
    k.reach(c, (96, -46, top + 24), Z, 90, "oil filler cap")
    k.reach(c, (178, -132, DECK + 106), Z, 120, "dipstick")
    k.pipe(c, "steel", [(178, -96, -66), (178, -130, 0), (178, -134, 150), (178, -132, DECK + 84)], 4.5, 40, 14)
    k.box(c, "steel", (18, 44, 3), (178, -112, 214), Z, X, .5)
    k.cyl(c, "zinc_yellow", 6, 12, (178, -132, DECK + 78), Z, n=18, bevel=1)
    k.ring(c, "zinc_yellow", 11, 6.5, 5, (175.5, -132, DECK + 100), X, 28, 1.2)
    # lifting plates: bright blue-passivated at the front, yellow at the rear
    c = "lifting_eyes"
    for face, mat, x in ((118, "zinc_blue", -142),):
        k.plate(c, mat, [(-42, -58), (40, -58), (42, -34), (20, 26), (4, 48), (22, 78), (34, 104), (24, 126), (2, 132), (-18, 118), (-24, 92), (-28, 52), (-40, 4)], 6, (x, face + 22, HEAD_TOP + 34), Y, -X, .8)
        for a in (-20, 26):
            k.cyl(c, "steel", 11, 50, (x + a, face - 26, HEAD_TOP - 6), Y, n=24, bevel=1)
        k.plate(c, mat, [(-6, 0), (22, -14), (34, 10), (-22, 110), (-32, 112), (-26, 60)], 6, (x - 8, face + 14, HEAD_TOP + 62), (.5, 1, 0), -X, .8)
        hole = k.cyl(c, mat, 14, 40, (x - 6, face + 4, HEAD_TOP + 138), Y, n=28, bevel=0)
        k.cut(k.parts[c, mat][-3], hole)
        k.bolts(c, [(x + a, face + 28, HEAD_TOP - 6) for a in (-20, 26)], Y, 8)
    e = k.plate(c, "zinc_yellow", [(-22, -40), (22, -40), (24, 20), (14, 44), (-14, 44), (-24, 20)], 5, (214, 102, HEAD_TOP - 6), Y, -X, .8)
    k.cut(e, k.cyl(c, "zinc_yellow", 11, 30, (214, 92, HEAD_TOP + 18), Y, n=28, bevel=0))
    k.bolts(c, [(214 + a, 107, HEAD_TOP - 34) for a in (-11, 11)], Y, 8)


def sump(k):
    c, m = "oil_sump", "cast"
    k.box(c, m, (462, 216, 15), (-3, 0, -78), Z, X, 3)
    def ring(x, d, f):
        return [(x, a * f, -84 - (0 if i in (0, 7) else d * h)) for i, (a, h) in enumerate(((-96, 0), (-94, .55), (-86, .86), (-64, 1), (64, 1), (86, .86), (94, .55), (96, 0)))]
    k.loft(c, m, [ring(-222, 62, .95), ring(-208, 84, 1), ring(-70, 88, 1), ring(-24, 118, 1), ring(196, 122, 1), ring(214, 96, .95)])
    for x in range(-196, 210, 27):
        d = 82 if x < -50 else 116
        for s in (-1, 1):
            k.plate(c, m, [(0, 0), (8, -3), (7, -d * .5), (-6, -d * .9), (-14, -d * .9), (-14, 0)], 6, (x - 3, s * 96, -86), X * s, Y * s, 1.5)
        k.box(c, m, (6, 130, 12), (x, 0, -84 - d), Z, X, 2)
    for x in range(-222, 232, 38):
        for s in (-1, 1):
            k.cyl(c, m, 12, 13, (x, s * 104, -72), -Z, n=24, bevel=1.5)
    k.cast(c, m, 2.4, 3, .22)
    k.box(c, "rubber", (460, 212, 2.4), (-3, 0, -70), Z, X, .4)
    for x in range(-222, 232, 38):
        for s in (-1, 1):
            k.bolt(c, (x, s * 104, -85.5), -Z, 7)
    k.lathe(c, "steel", [(0, 0), (15, 0), (15, 4), (11, 4), (11, 12), (0, 12)], (130, 94, -172), Y, 6, .8)


def timing_end(k):
    c, m = "timing_cover", "cast_light"
    half = [(66, -62), (92, 0), (132, 54), (172, 104), (190, 150), (186, 206), (164, 246), (140, 292), (120, HEAD_TOP), (84, HEAD_TOP + 42)]
    edge = half + [(-a * .70, b) for a, b in reversed(half)]
    k.box(c, "rubber", (3, 150, 300), (227.5, 0, 90), Z, X, .5)
    n0 = len(k.parts[c, m])
    k.plate(c, m, edge, 34, (229, 0, 0), X, Y, 7, segments=3)
    k.plate(c, m, [(a * 1.045, b) for a, b in edge], 7, (229, 0, 0), X, Y, 1.5)
    k.lathe(c, m, [(0, 0), (62, 0), (54, 8), (46, 10), (0, 10)], (262, 0, 0), X, 44, 2)
    k.lathe(c, m, [(0, 0), (52, 0), (46, 9), (0, 9)], (260, 122, 150), X, 44, 2)
    for a, b in ((-46, 250), (0, 250), (46, 250)):
        k.box(c, m, (9, 7, 130), (265, a, b), Z, X, 1.5)
    for z in (60, 112, 196):
        k.box(c, m, (9, 200, 7), (265, 10, z), Z, X, 1.5)
    lugs = [edge[i] for i in (0, 1, 2, 3, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 16, 17, 18, 19)]
    for a, b in lugs:
        k.cyl(c, m, 12, 37, (229, a * .985, b), X, n=24, bevel=2)
    k.cast(c, m, 2.2, 3, .24, n0)
    for a, b in lugs:
        k.bolt(c, (266, a * .985, b), X, 7)
    # crankshaft pulley, and the water pump it drives (ASSUMED: hidden in every photograph)
    k.pulley("crank_pulley", "steel_dark", 70, 32, (272, 0, 0), X, 7, 0, 14)
    k.cyl("crank_pulley", "machined", 28, 44, (232, 0, 0), X, n=36)
    k.spin("crank_pulley", (0, 0, 0), X)
    c, wp = "water_pump", (-92, 132)
    k.lathe(c, "cast", [(0, 0), (48, 0), (50, 8), (42, 22), (24, 26), (0, 26)], (244, *wp), X, 40, 2)
    k.volute(c, "cast", (238, *wp), X, Y, 28, 14, 30, .9, 1)
    k.pulley(c, "steel_dark", 54, 32, (272, *wp), X, 7, 4, 10)
    k.belt("belt_drive", [(0, 0, 71, 1), (*wp, 55, 1)], 275, 26)


def fuel(k):
    ry, rz = 122, HEAD_TOP + 8
    c = "common_rail"
    k.cyl(c, "paint_black", 15.5, 262, (-128, ry, rz), X, n=40, bevel=2)
    for x in (-96, 100):
        k.box(c, "steel_dark", (22, 34, 22), (x, ry - 14, rz - 10), Z, X, 3)
        k.bolt(c, (x, ry + 15, rz), Y, 7)
    k.lathe("rail_pressure_sensor", "steel", [(0, 0), (13, 0), (13, 10), (10, 12), (10, 28), (0, 28)], (-128, ry, rz), -X, 6, .8)
    k.plug("sensor_fuel_rail_press", (-154, ry, rz), -X, (17, 17, 22))
    k.lathe("rail_relief_valve", "zinc", [(0, 0), (13, 0), (13, 12), (9, 14), (9, 26), (0, 26)], (134, ry, rz), X, 6, .8)
    k.plug("rail_relief_valve", (158, ry, rz), X, (16, 16, 18))
    out = {1: 86, 2: 26, 3: -18, 4: -80}
    for i, x in CYL.items():
        c = f"injector_{i}"
        k.cyl(c, "steel", 8.5, 124, (x, 34, DECK + 2), Z, n=24, bevel=1)
        k.lathe(c, "machined", [(0, 0), (13, 0), (13, 10), (10, 12), (10, 16), (0, 16)], (x, 34, HEAD_TOP + 62), Z, 32, .8)
        k.box(c, "plastic", (22, 26, 12), (x, 30, HEAD_TOP + 82), Z, X, 2.5)
        k.plug(c, (x, 17, HEAD_TOP + 82), -Y, (14, 10, 13))
        k.lathe(c, "steel", [(0, 0), (8, 0), (8, 9), (5, 11), (0, 11)], (x, 43, HEAD_TOP + 72), Y, 6, .5)
        c, x2 = f"fuel_line_{i}", out[i]
        k.lathe(c, "zinc_yellow", [(0, 0), (9.5, 0), (9.5, 16), (6, 19), (0, 19)], (x2, ry - 4, rz + 15), (0, -.25, 1), 6, .6)
        k.pipe(c, "zinc_yellow", [(x2, ry - 9, rz + 34), (x2, ry - 13, rz + 52), (x, 84, HEAD_TOP + 74), (x, 53, HEAD_TOP + 72)], 3.2, 17, 14)
    # pump to rail: the long yellow loop
    c = "fuel_lines_misc"
    k.lathe(c, "zinc_yellow", [(0, 0), (9.5, 0), (9.5, 17), (6, 20), (0, 20)], (54, ry, rz + 15), Z, 6, .6)
    k.pipe(c, "zinc_yellow", [(54, ry, rz + 34), (54, ry + 6, rz + 76), (94, ry + 26, rz + 74), (98, ry + 28, rz + 6), (94, ry + 10, HEAD_TOP - 26), (94, 111, HEAD_TOP - 44),
                              (94, 109, DECK + 4), (92, 104, 196), (104, 120, 172), (132, 140, 166)], 4, 18, 14)
    k.clamp(c, (94, 110, DECK + 40), Z, 4.5)
    c, p = "hp_fuel_pump", V((226, 134, 150))                     # behind the timing cover
    n0 = len(k.parts[c, "cast_light"])
    k.cyl(c, "cast_light", 47, 34, p, -X, n=44, bevel=3)
    k.cyl(c, "cast_light", 38, 74, p - X * 30, -X, n=44, bevel=5)
    k.box(c, "cast_light", (44, 60, 62), p + V((-64, 16, 8)), Z, X, 7)
    k.cyl(c, "cast_light", 19, 30, p + V((-46, 24, 18)), (0, .8, .6), n=30, bevel=3)
    k.cast(c, "cast_light", 2.0, 3, .30, n0)
    k.lathe(c, "steel_dark", [(0, 4), (9, 4), (9, 8), (15, 8), (15, 0)], p + V((-46, 24, 18)) + V((0, .8, .6)) * 28, (0, .8, .6), 30, .5)
    k.bolts(c, [p + V((-34, 40 * math.cos(t), 40 * math.sin(t))) for t in (.2, 2.3, 4.4)], -X, 7)
    c = "fuel_metering_unit"
    k.cyl(c, "machined", 14, 12, p + V((-86, 14, 14)), -X, n=30, bevel=1)
    k.cyl(c, "plastic", 13, 22, p + V((-98, 14, 14)), -X, n=30, bevel=2)
    k.plug(c, p + V((-110, 24, 14)), Y, (15, 12, 16))
    c = "fuel_return"
    k.pipe(c, "rubber", [p + V((-50, 34, -34)), p + V((-52, 62, -44)), p + V((-24, 66, -60)), (214, 178, 74)], 6, 18, 14)
    k.lathe(c, "brass", [(0, 0), (8, 0), (8, 10), (6, 12), (6, 22), (0, 22)], (214, 176, 74), (0, .2, -1), 6, .6)
    k.pipe(c, "rubber", [(CYL[1], 34, HEAD_TOP + 89), (94, 40, HEAD_TOP + 92), (0, 40, HEAD_TOP + 92), (-94, 40, HEAD_TOP + 92), (CYL[4], 34, HEAD_TOP + 89)], 3, 26, 12)
    for i, x in CYL.items():
        c, gx = f"glow_plug_{i}", x - 30
        k.lathe(c, "steel", [(0, -70), (2.5, -70), (2.5, -30), (4.6, -28), (4.6, 0), (8, 0), (8, 9), (5, 11), (5, 23), (0, 23)], (gx, 92, DECK + 92), (0, .8, .6), 6, .4)
        k.cyl(c, "plastic", 6.5, 16, (gx, 110, DECK + 105), (0, .8, .6), n=20, bevel=2)


def intake(k):
    c, m = "intake_manifold", "cast"
    z, y = 283, 156
    secs = []
    for x, hw, hh in ((214, 14, 18), (206, 24, 27), (180, 30, 33), (120, 31, 34), (88, 34, 36), (40, 37, 38), (-40, 37, 38), (-84, 34, 35), (-102, 24, 26), (-108, 12, 14)):
        secs.append([V((x, y + a, z + b)) for a, b in round_rect(hw, hh, min(hw, hh) * .62)])
    k.loft(c, m, secs)
    for x in CYL.values():
        tx = max(-78, min(184, x))
        tube(k, c, m, [(x, 100, DECK + 50), (x, 118, DECK + 50), (tx, y - 14, z - 4), (tx, y, z)], [(31, 22), (28, 24)], 16)
        k.box(c, m, (76, 11, 54), (x, 106, DECK + 49), Z, X, 3)
    tube(k, c, m, [(74, y + 2, z + 4), (74, y + 46, z - 2), (74, y + 58, z - 46), (74, y + 58, z - 62)], [(33, 33), (31, 31)], 38)
    k.cyl(c, m, 41, 11, (74, y + 58, z - 62), -Z, n=44, bevel=2)
    for t in (.7, 2.4, 3.9, 5.5):
        k.cyl(c, m, 9, 11, (74 + 40 * math.cos(t), y + 58 + 40 * math.sin(t), z - 62), -Z, n=20, bevel=1)
    lugs = ((198, 176, z - 4, 34, 18), (118, 188, z + 24, 26, 26), (-40, 194, z + 8, 28, 28), (-80, 176, z + 34, 26, 26))
    for x, yy, zz, w, h in lugs:
        k.box(c, m, (w, 16, h), (x, yy, zz), Z, X, 5)
    k.plate(c, m, [(-17, -26), (17, -26), (9, 46), (4, 54), (-4, 54), (-9, 46)], 11, (10, y + 14, z + 40), Y, -X, 2)
    k.cast(c, m, 2.2, 3, .24)
    for x, yy, zz, _w, _h in lugs:
        k.lathe(c, "steel_dark", [(0, .4), (5, .4), (5, 1), (6.4, 1), (6.4, 0)], (x, yy + 8, zz), Y, 20)
    for x in CYL.values():
        k.bolts(c, [(x + a, 112, DECK + 49 + b) for a, b in ((-33, 20), (33, -20))], Y, 8)
    # lower elbow with the throttle, bolted to the flange
    c = "throttle"
    f = V((74, y + 58, z - 74))
    k.cyl(c, m, 41, 12, f, -Z, n=44, bevel=2)
    for t in (.7, 2.4, 3.9, 5.5):
        k.cyl(c, m, 9, 12, f + V((40 * math.cos(t), 40 * math.sin(t), 0)), -Z, n=20, bevel=1)
    d = V((.72, .02, -.69)).normalized()
    e = f + V((0, 0, -34))
    tube(k, c, m, [f, e, e + d * 116], [(31, 31), (34, 34)], 34)
    k.cyl(c, m, 39, 20, e + d * 92, d, n=44, bevel=2)
    k.box(c, m, (34, 26, 16), e + d * 52 + V((14, 32, 14)), (.3, 1, .3), d, 4)
    k.cast(c, m, 2.2, 3, .26)
    for t in (.7, 2.4, 3.9, 5.5):
        k.bolt(c, f + V((40 * math.cos(t), 40 * math.sin(t), -12)), -Z, 7)
    k.lathe(c, "plastic", [(30, 0), (41, 0), (42, 3), (42, 26), (40, 30), (30, 30)], e + d * 112, d, 44, .8, closed=True)
    k.lathe(c, "steel_dark", [(0, 0), (30, 0), (30, 2), (0, 2)], e + d * 122, d, 44)
    q = e + d * 78 + V((8, 34, 22))
    k.box("sensor_map", "plastic", (44, 30, 20), q, (.2, 1, .5), d, 3)
    k.plug("sensor_map", q + V((-12, 4, 16)), (-.4, .2, .8), (17, 14, 20))
    k.bolt("sensor_map", q + d * 15 + V((.2, 1, .5)).normalized() * 10, (.2, 1, .5), 6)


def oil_and_water(k):
    # black filter housing with the cooler plates, and the white canister
    c, o = "oil_cooler", V((18, 122, 82))
    k.box(c, "cast_black", (96, 40, 92), o, Z, X, 8)
    k.cyl(c, "cast_black", 46, 26, o + V((0, 14, -4)), Y, n=48, bevel=3)
    for x in (-10, 24):
        k.cyl(c, "cast_black", 16, 30, o + V((x - 14, 4, 36)), Z, n=28, bevel=2)
    k.cast(c, "cast_black", 2.2, 3, .28)
    k.box(c, "steel", (112, 3, 108), o + V((0, 38, -4)), Z, X, .8)
    k.bolts(c, [o + V((a * 48, 40, b * 46 - 4)) for a in (-1, 1) for b in (-1, 1)], Y, 7)
    f = o + V((0, 41, -4))
    k.lathe("oil_filter", "paint_white", [(0, 0), (50, 0), (52, 3), (52, 8), (50, 12), (50, 88), (48, 97), (40, 103), (0, 104)], f, Y, 64)
    k.reach("oil_filter", f + Y * 104, Y, 90, "oil filter")
    k.cyl("oil_filter_element", "steel", 6, 112, f - Y * 6, Y, n=20)
    k.cyl("oil_filter_element", "paper", 40, 80, f + Y * 10, Y, n=44, bevel=1)
    c = "coolant_hoses"
    for x, tx in ((-10, -52), (24, -22)):
        a = o + V((x - 14, 4, 66))
        k.pipe(c, "hose_red", [a, a + Z * 40, V((tx - 4, 124, 206)), V((tx - 60, 100, 212))], 15, 36, 24, step=10)
        k.clamp(c, a + Z * 9, Z, 15)
    c, m = "thermostat", "cast"
    t = V((-176, 128, 268))
    k.box(c, m, (62, 34, 70), t + V((0, -14, 0)), Y, X, 8)
    k.cyl(c, m, 37, 48, t + V((0, -4, 4)), Y, n=36, bevel=5)
    k.cyl(c, m, 19, 40, t + V((-16, 18, 20)), (-1, .1, .35), n=28, bevel=3)
    d = V((.45, .24, -.86)).normalized()
    s = t + V((6, 26, -10))
    k.cyl(c, m, 25, 122, s, d, r2=27, n=40, bevel=1.5)
    k.box(c, m, (10, 14, 84), s + d * 44 + V((-20, 0, -4)), d, X, 3)
    k.cast(c, m, 2.0, 3, .30)
    k.ring(c, m, 31, 23, 6, s + d * 116, d, 44, 1.5)
    k.lathe(c, "steel_dark", [(0, 0), (23, 0), (23, 1), (0, 1)], s + d * 121.6, d, 36)
    k.bolts(c, [t + V((a * 24, 4, b * 28)) for a in (-1, 1) for b in (-1, 1)], Y, 7)
    k.pipe(c, "machined", [t + V((-46, 22, 32)), t + V((-84, 26, 44)), t + V((-150, 20, 60)), t + V((-196, 6, 44)), t + V((-206, -30, 10))], 14, 40, 24)      # the bare pipe above the alternator
    k.ring(c, "rubber", 17, 14, 10, t + V((-150, 20, 60)), (-1, -.1, 0), 32, 1)
    k.lathe("sensor_coolant_temp", "steel", [(0, 0), (9, 0), (9, 30), (7, 33), (0, 33)], t + V((8, 12, 30)), (0, .1, 1), 6, .6)
    k.plug("sensor_coolant_temp", t + V((8, 15, 62)), (0, .1, 1), (13, 12, 14))
    c = "crankcase_breather"
    k.lathe(c, "plastic", [(0, 0), (22, 0), (23, 4), (23, 20), (17, 26), (0, 27)], (-60, -44, HEAD_TOP + 46), Z, 40, 1)


def turbo(k, m, z):
    """Turbocharger on axis X: turbine to the rear, compressor to the front."""
    c = "turbocharger"
    k.volute(c, "cast_iron", m + X * 36 * z, X, -Z, 36 * z, 24 * z, 30 * z, 1.0, 1)
    k.lathe(c, "cast_iron", [(0, 0), (31 * z, 0), (34 * z, 22 * z), (42 * z, 22 * z), (42 * z, 31 * z), (33 * z, 31 * z), (30 * z, 48 * z), (0, 48 * z)], m + X * 46 * z, X, 44, 1.2)
    k.lathe(c, "cast_iron", [(30 * z, 0), (38 * z, 0), (38 * z, 7), (25 * z, 12 * z), (22 * z, 30 * z), (25 * z, 46 * z), (40 * z, 50 * z), (40 * z, 58 * z), (30 * z, 58 * z)], m + X * 28 * z, -X, 40, 1.2)
    end, d = k.volute(c, "cast", m - X * 46 * z, -X, Z, 38 * z, 25 * z, 40 * z, 1.0, -1)
    k.lathe(c, "cast", [(24 * z, 14), (30 * z, 14), (33 * z, 44 * z), (37 * z, 46 * z), (37 * z, 54 * z), (30 * z, 54 * z), (30 * z, 20)], m - X * 46 * z, -X, 44, 1, closed=True)
    for s in (-1, 1):
        k.ring(c, "steel", 45 * z, 41 * z, 9, m + X * s * 26 * z - X * 4, X, 44, .8)
    r = "turbo_rotor"
    k.cyl(r, "steel", 5, 118 * z, m - X * 60 * z, X, n=20)
    for s, mat, n in ((1, "exhaust_hot", 11), (-1, "machined", 12)):
        o = m + X * s * 40 * z
        k.lathe(r, mat, [(0, 0), (27 * z, 0), (25 * z, 3), (9 * z, 14 * z), (7 * z, 24 * z), (0, 25 * z)], o, X * s, 40)
        for b in range(n):
            t = 2 * math.pi * b / n
            u, v = V((0, math.cos(t), math.sin(t))), V((0, math.cos(t + .45), math.sin(t + .45)))
            k.loft(r, mat, [[o + u * 26 * z + X * s * 2, o + u * 26.6 * z + X * s * 2.8, o + u * 26 * z + X * s * 9, o + u * 25.4 * z + X * s * 9],
                            [o + v * 7 * z + X * s * 10, o + v * 7.8 * z + X * s * 10.8, o + v * 21 * z + X * s * 24 * z, o + v * 20 * z + X * s * 24 * z]])
    k.spin(r, m, X, 9)
    return end, d, m + X * 94 * z, m - X * 100 * z


def exhaust_side(k):
    c, t = "exhaust", V((10, -186, 312))
    collect = t + V((40, 0, -78))
    n0 = len(k.parts[c, "cast_iron"])
    for x in CYL.values():
        k.box(c, "cast_iron", (72, 13, 50), (x, -109, DECK + 48), Z, X, 3)
        tube(k, c, "cast_iron", [(x, -104, DECK + 48), (x, -142, DECK + 44), (x + (collect.x - x) * .3, -160, DECK + 10), collect], [(24, 20), (26, 26)], 34)
    k.cyl(c, "cast_iron", 28, 40, collect - Z * 6, Z, n=36, bevel=3)
    k.cyl(c, "cast_iron", 44, 11, collect + Z * 32, Z, n=40, bevel=2)
    k.cast(c, "cast_iron", 2.2, 3, .26, n0)
    for x in CYL.values():
        for a, b in ((-30, 17), (30, -17)):
            k.cyl(c, "steel", 4, 16, (x + a, -115, DECK + 48 + b), -Y, n=14, bevel=.4)
            k.cyl(c, "copper", 7.5, 7, (x + a, -115, DECK + 48 + b), -Y, n=6, bevel=.6)
    end, d, gas, inlet = turbo(k, t, 1.12)
    # polished pipe with its weld beads and band clamps, down past the engine
    c = "exhaust_tailpipe"
    path = [gas, gas + X * 34, gas + V((58, -40, -26)), gas + V((44, -112, -110)), gas + V((34, -134, -230)), gas + V((30, -110, -390))]
    k.pipe(c, "polished", path, 31, 52, 40, step=14, caps=False)
    k.ring(c, "polished", 32, 28, 3, path[-1], (0, -.15, 1), 40, .6)
    for p, ax in ((path[0], X), (gas + V((36, -128, -190)), (.05, .1, 1))):
        k.clamp(c, V(p) + V(ax).normalized() * 8, ax, 32)
    sm = k.smooth_path(path, 52, 14)
    for i in (8, 24, 40):
        if i < len(sm) - 1:
            k.ring(c, "steel", 32.0, 30.6, 2.4, sm[i], sm[i + 1] - sm[i], 40, 1.2)
    # compressor outlet
    c = "turbo_ducts"
    k.pipe(c, "machined", [end, end + d * 30, end + d * 52 + V((14, 10, 12)), end + d * 58 + V((52, 18, 16))], 24, 30, 32, step=10, caps=False)
    dd = V(d).normalized()
    k.ring(c, "rubber", 30, 24, 42, end + dd * 2, dd, 40, 2)
    for a in (9, 34):
        k.clamp(c, end + dd * a, dd, 30)
    # black inlet elbow with the valve on top, and the cone filter of the Singapore engine
    c = "air_duct"
    k.pipe(c, "plastic", [inlet + X * 8, inlet - X * 40, inlet + V((-56, 6, 44)), inlet + V((-20, 14, 96))], 40, 44, 40, step=10)
    k.ring(c, "plastic", 45, 39, 9, inlet - X * 6, X, 44, 1.2)
    k.clamp(c, inlet, X, 41)
    v = inlet + V((-14, 14, 92))
    k.box(c, "plastic", (52, 34, 30), v + V((-40, 8, -6)), Z, X, 5)
    k.plug(c, v + V((-66, 8, -6)), -X, (18, 14, 18))
    c, a = "air_filter", V((.97, .06, .22)).normalized()
    p = v + V((14, 2, 24))
    k.lathe(c, "rubber", [(0, 0), (45, 0), (49, 5), (49, 18), (45, 22), (0, 22)], p, a, 56, 1.5)
    rows = []
    for f, r in ((0, 45), (1, 38)):
        rows.append([p + a * (20 + 96 * f) + (V((0, 1, 0)) * math.cos(q) + a.cross(Y).normalized() * math.sin(q)) * (r + (3.2 if j % 2 else -1.5)) for j, q in enumerate(2 * math.pi * j / 128 for j in range(128))])
    k.loft(c, "red_cloth", rows)
    k.lathe(c, "steel_dark", [(0, 0), (40, 0), (43, 3), (43, 12), (38, 17), (0, 18)], p + a * 114, a, 56, 1)
    k.clamp(c, p + a * 11, a, 49)
    k.pipe(c, "plastic", [v, v + Z * 10 + a * 4, p + a * 4], 38, 10, 36)
    foot, out = k.on("air_duct", (-150, -130, HEAD_TOP + 30))               # crankcase gases go back into the intake
    k.pipe("crankcase_breather", "rubber", [(-60, -62, HEAD_TOP + 60), (-60, -92, HEAD_TOP + 62), foot + out * 30, foot], 9, 22, 18)
    k.clamp("crankcase_breather", foot + out * 9, out, 9)
    # wastegate can and rod, oil lines
    c = "wastegate"
    w = t + V((-54, -64, -44))
    k.box(c, "steel", (6, 56, 34), t + V((-34, -46, -24)), X, Y, 1.5)
    k.lathe(c, "zinc_yellow", [(0, 0), (17, 0), (27, 6), (29, 17), (29, 21), (27, 32), (15, 38), (0, 38)], w, -X, 44, 1)
    k.ring(c, "zinc_yellow", 31, 27, 5, w - X * 16, -X, 44, .8)
    k.cyl(c, "steel", 3.6, 108, w, (1, .16, .12), n=16)
    k.box(c, "steel", (30, 8, 11), t + V((52, -46, -30)), Y, X, 2.5)
    k.pipe(c, "rubber", [w - X * 38, w + V((-54, 0, 8)), w + V((-56, 20, 50)), t + V((-60, -34, 34))], 4, 18, 12)
    k.pipe("turbo_oil_feed", "steel", [t + Z * 28, t + Z * 60, t + V((-8, 40, 74)), (0, -112, HEAD_TOP - 10), (-6, -96, DECK - 10), (-6, -84, DECK - 14)], 4.5, 22, 14)
    k.banjo("turbo_oil_feed", t + Z * 27, Z, 8)
    k.pipe("turbo_oil_drain", "steel", [t - Z * 28, t + V((0, 4, -80)), (-6, -150, 120), (-6, -128, 74), (-6, -100, 66)], 9.5, 30, 18)
    k.box("turbo_oil_drain", "steel", (40, 26, 7), t - Z * 29, Z, X, 2)
    c, p = "starter", V((-228, -142.3, 14))
    n0 = len(k.parts[c, "cast"])
    k.cyl(c, "cast", 44, 40, p, X, n=40, bevel=3)
    k.box(c, "cast", (14, 118, 60), p + X * 8, Z, X, 5)
    k.cast(c, "cast", 2.2, 3, .3, n0)
    k.cyl(c, "paint_black", 40, 136, p + X * 38, X, n=48, bevel=3)
    k.cyl(c, "steel_dark", 38, 13, p + X * 174, X, n=44, bevel=3)
    for q in (.6, 3.7):
        k.bolt(c, p + V((187, 28 * math.cos(q), 28 * math.sin(q))), X, 6)
    q = p + V((36, -14, 62))
    k.cyl(c, "steel", 23, 86, q, X, n=40, bevel=2)
    k.cyl(c, "plastic", 22, 12, q + X * 86, X, n=36, bevel=2)
    for e in (-10, 10):
        k.cyl(c, "copper", 4.5, 18, q + V((98, e, 0)), X, n=14)
        k.bolt(c, q + V((106, e, 0)), X, 6, "copper", washer=False)
    k.gear("starter_pinion", "steel", 19, 24, p - X * 26, X, 11, 8, web=False)


def hull(circles, n=96):
    """Outline around circles [(y, z, r)], like a belt."""
    h = [max(a * math.cos(2 * math.pi * j / n) + b * math.sin(2 * math.pi * j / n) + r for a, b, r in circles) for j in range(n)]
    dt, out = 2 * math.pi / n, []
    for j in range(n):
        t, dh = j * dt, (h[(j + 1) % n] - h[j - 1]) / (2 * dt)
        out.append((h[j] * math.cos(t) - dh * math.sin(t), h[j] * math.sin(t) + dh * math.cos(t)))
    return out


def gearbox(k):
    c, m = "bell_housing", "cast"                                 # light plate between block and gearbox
    k.plate(c, m, hull([(0, 0, 152), (0, 170, 136)]), 24, (-234, 0, 0), -X, -Y, 3)
    k.plate(c, m, hull([(0, 0, 140), (0, 170, 126)]), 34, (-232, 0, 0), -X, -Y, 3)
    ring = [(math.cos(2 * math.pi * n / 14) * 152, math.sin(2 * math.pi * n / 14) * 152) for n in range(14) if math.sin(2 * math.pi * n / 14) < .75]
    for a, b in ring:
        k.cyl(c, m, 13, 30, (-230, a, b), -X, n=24, bevel=2)
    k.cast(c, m, 2.4, 3, .24)
    for a, b in ring:
        k.bolt(c, (-230, a, b), X, 9, "steel_dark")
    c, m = "gearbox", "cast_black"
    p = PROP
    k.plate(c, m, hull([(0, 0, 146), (0, p.z, 142)]), 22, (-266, 0, 0), -X, -Y, 3)
    k.plate(c, m, hull([(0, 0, 132), (0, p.z, 136)]), 150, (-266, 0, 0), -X, -Y, 14, taper=.95, segments=4)
    k.plate(c, m, [(a, b) for a, b in hull([(0, 0, 143)])], 16, (-372, 0, 0), -X, -Y, 3)
    k.lathe(c, m, [(0, 0), (116, 0), (116, 12), (110, 17), (0, 18)], (-408, 0, 0), -X, 72, 1.5)
    k.lathe(c, m, [(112, 0), (102, 18), (70, 30), (58, 34), (0, 34)], (-410, 0, p.z), -X, 60, 2)
    k.lathe(c, m, [(0, 0), (34, 0), (34, 26), (28, 32), (0, 33)], (-330, 112, 86), Y, 40, 2)            # the round boss on its side
    for s in (-1, 1):
        k.box(c, m, (110, 22, 26), (-330, s * 124, 46), Z, X, 6)
        k.box(c, m, (110, 22, 26), (-330, s * 124, -40), Z, X, 6)
    outer = [(142 * math.cos(q), 142 * math.sin(q)) for q in (2 * math.pi * n / 18 for n in range(18))]
    for a, b in outer:
        if b < 96:
            k.cyl(c, m, 12, 26, (-364, a, b), -X, n=22, bevel=2)
    k.cast(c, m, 2.4, 3, .22)
    for a, b in outer:
        if b < 96:
            k.bolt(c, (-390, a, b), -X, 8, "steel_dark")
    for n in range(10):
        q = 2 * math.pi * (n + .5) / 10
        k.bolt(c, (-425, 99 * math.cos(q), 99 * math.sin(q)), -X, 8, "steel_dark", socket=True)
    k.lathe(c, "steel", [(0, 0), (13, 0), (13, 9), (0, 9)], (-330, 24, -136), -Z, 6, .8)
    c = "prop_flange"
    k.cyl(c, "machined", 36, 76, (-440, 0, p.z), -X, n=56, bevel=1.5)
    f = k.ring(c, "machined", 66, 22, 14, (-512, 0, p.z), -X, 72, 1.2)
    for n in range(6):
        q = 2 * math.pi * n / 6
        k.cut(f, k.cyl(c, "machined", 7, 30, (-504, 50 * math.cos(q), p.z + 50 * math.sin(q)), -X, n=20, bevel=0))
        k.cyl(c, "steel", 6.8, 30, (-508, 50 * math.cos(q), p.z + 50 * math.sin(q)), -X, n=20)
    k.pulley(c, "steel_dark", 92, 30, (-496, 0, p.z), X, 7, 5, 16)
    g = "gearbox_gears"
    r1 = p.z / (1 + 43 / 26)
    k.gear(g + "#1", "steel", r1, 40, (-360, 0, 0), X, 26, 20, .25)
    k.gear(g + "#2", "steel", p.z - r1, 40, (-360, 0, p.z), X, 43, 28, -.15)
    k.cyl(g + "#1", "machined", 20, 130, (-394, 0, 0), X, n=36)
    k.cyl(g + "#2", "machined", 28, 150, (-442, 0, p.z), X, n=36)
    k.spin(g + "#1", (0, 0, 0), X)
    k.spin(g + "#2", p, X, -26 / 43)
    k.spin("prop_flange", p, X, -26 / 43)
    for z in (0, p.z):
        for x in (-384, -312):
            k.ring(g, "steel_dark", 48, 28, 15, (x, 0, z), X, 40, 1)
    k.lathe("flywheel", "steel", [(0, 0), (118, 0), (118, 13), (106, 15), (100, 26), (30, 28), (0, 28)], (-264, 0, 0), X, 72, 1)
    k.gear("flywheel", "steel", 124, 11, (-258, 0, 0), X, 120, 110, web=False)
    k.spin("flywheel", (0, 0, 0), X)
    c, q = "prop_governor", V((-318, -52, 302))                   # ASSUMED place, hidden behind the spinner in every photograph
    k.cyl(c, "cast", 34, 20, q, Z, n=36, bevel=2)
    k.cyl(c, "cast", 27, 48, q + Z * 18, Z, n=36, bevel=3)
    k.cyl(c, "cast", 14, 34, q + V((0, 0, 44)), (0, -1, .2), n=28, bevel=2)
    k.cast(c, "cast", 2.0, 3, .3)
    k.lathe(c, "steel", [(0, 0), (16, 0), (16, 10), (9, 14), (9, 24), (0, 25)], q + Z * 64, Z, 32, .8)
    k.bolts(c, [q + V((28 * math.cos(t), 28 * math.sin(t), 19)) for t in (.8, 2.4, 3.9, 5.5)], Z, 6)


def alternator(k):
    c, p = "alternator_1", V((-300, 232, 185))
    m = "cast_warm"
    n0 = len(k.parts[c, m])
    k.lathe(c, m, [(0, 0), (58, 0), (70, 7), (73, 14), (73, 58), (0, 58)], p, -X, 64, 2)
    k.lathe(c, m, [(0, 0), (73, 0), (73, 34), (66, 44), (30, 50), (0, 50)], p - X * 90, -X, 64, 2)
    for q in (.5, 2.1, 3.7, 5.2):
        for x, w in ((14, 44), (92, 34)):
            k.cyl(c, m, 9, w, p + V((-x, 75 * math.cos(q), 75 * math.sin(q))), -X, n=20, bevel=1.5)
    k.box(c, m, (40, 24, 46), p + V((-36, 0, -84)), Z, X, 6)
    k.box(c, m, (30, 24, 46), p + V((-108, 0, -84)), Z, X, 6)
    k.cast(c, m, 2.0, 2, .30, n0)
    k.ring(c, "steel_dark", 74, 50, 32, p - X * 58, -X, 64, .5)
    k.ring(c, "copper", 48, 34, 60, p - X * 44, -X, 48, 1)
    for q in (.5, 2.1, 3.7, 5.2):
        k.cyl(c, "brass", 3.4, 40, p + V((-54, 76 * math.cos(q), 76 * math.sin(q))), -X, n=14, bevel=0)
    k.box(c, "brass", (28, 1, 52), p + V((-34, 73.4 * math.cos(.12), 73.4 * math.sin(.12))), Z, X, .3)
    k.lathe(c, "steel", [(20, 0), (74, 0), (79, 6), (79, 10), (72, 10), (20, 6)], p - X * 146, -X, 64, .6, closed=True)
    for n in range(14):
        q = 2 * math.pi * n / 14
        k.box(c, "steel", (13, 40, 2), p + V((-137, 50 * math.cos(q), 50 * math.sin(q))), X.cross(V((0, math.cos(q), math.sin(q)))), X, .4)
    k.pulley(c, "steel_dark", 30, 30, (-496, p.y, p.z), X, 7, 0, 9)
    k.cyl(c, "steel", 12, 54, p - X * 140, -X, n=28)
    k.belt("belt_drive", [(0, PROP.z, 93, 1), (p.y, p.z, 31, 1)], -493, 24)
    k.cyl(c, "plastic", 30, 10, p, X, n=40, bevel=3)
    c = "alternator_wiring"
    for a, b in ((-14, 10), (12, 12)):
        k.cyl(c, "copper", 4.5, 18, p + V((8, a, b)), X, n=16)
        k.bolt(c, p + V((18, a, b)), X, 6, "brass", washer=False)
    k.leads.append((c, p + V((30, -14, 10)), X))
    # blue-passivated carrier plate below, strap above
    c = "alternator_bracket"
    pl = k.plate(c, "zinc_blue", round_rect(88, 52, 8), 6, (-356, 186, 96), Z, X, .8)
    for a, r in ((-40, 15), (20, 17)):
        k.cut(pl, k.cyl(c, "zinc_blue", r, 30, (-356 + a, 196, 86), Z, n=28, bevel=0))
    k.plate(c, "zinc_blue", round_rect(88, 16, 3), 6, (-356, 238, 84), Y, X, .8)
    k.cyl(c, "zinc_blue", 13, 58, (-392, 232, 108), X, n=28, bevel=1)
    k.cyl(c, "steel", 7, 128, (-430, 232, 108), X, n=20)
    k.bolts(c, [(-356 + a, b, 102) for a in (-74, -26, 60) for b in (146,)], Z, 8)
    k.plate(c, "zinc_blue", round_rect(12, 74, 6), 5, (-446, 150, 282), X, Z, .8)
    k.bolts(c, [(-441, 214, 282), (-441, 92, 282)], X, 8)


def sensors(k):
    s = k.sensor
    s("sensor_oil_press", (-86, 120, 78), Y, 8, 20, "brass", (15, 12, 16), host="engine_block")                   # the brass sensor beside the filter in the photograph
    s("sensor_oil_temp", (60, 94, -150), Y, 9, 22, host="oil_sump")
    s("sensor_boost", (-60, 160, 320), (0, .2, 1), 8, 18, "steel", (15, 12, 16), host="intake_manifold")
    s("sensor_charge_air_temp", (150, 160, 316), (0, .2, 1), 8, 18, "steel", (15, 12, 16), host="intake_manifold")
    s("sensor_rpm", (244, -96, 20), (0, -1, 0), 7, 18, host="timing_cover")
    s("sensor_crank_1", (-208, 106, 70), (0, 1, .3), 7, 20, "plastic", host="engine_block")
    s("sensor_crank_2", (-208, -106, 70), (0, -1, .3), 7, 20, "plastic", host="engine_block")
    s("sensor_cam", (-236, -30, HEAD_TOP - 24), (-1, 0, .1), 7, 18, "plastic", host="cylinder_head")               # black connector at the front of the head
    s("sensor_gearbox_vibration", (-330, 128, 14), Y, 9, 14, "steel", host="gearbox")
    for i, x in CYL.items():
        s(f"sensor_egt_{i}", (x - 6, -138, DECK + 64), (-.3, -.5, .8), 4.5, 12, "steel", (11, 10, 13), host="exhaust")


def frame(k):
    c, m = "engine_mount", "paint_white"
    def run(a, b, r=11.5):
        k.cyl(c, m, r, (V(b) - V(a)).length, a, V(b) - V(a), n=28, bevel=0)
    for s in (-1, 1):
        g = lambda x, y, z: V((x, s * y, z))                      # noqa: E731
        top, low, front, frontlow = g(352, 206, 62), g(206, 196, -212), g(-262, 190, -76), g(-262, 190, -172)
        k.cyl(c, m, 21, 62, top + V((26, s * 6, 10)), V((-.9, -s * .2, -.3)), n=36, bevel=1)
        run(top, front)
        run(top, low, 10)
        run(top + V((14, -s * 14, 0)), low + V((30, -s * 30, 6)), 10)
        run(low, frontlow)
        disc = g(108, 178, -112)
        run(top - V((6, 0, 6)), disc + V((54, 0, 10)))
        run(disc + V((44, 0, -4)), low + V((4, 0, 8)))
        run(disc - V((46, 0, -4)), front - V((0, 0, 30)))
        run(disc - V((40, 0, 12)), frontlow + V((0, 0, 28)))
        # rear mount: round plate with rubber, grey cast arm to the block
        k.lathe(c, m, [(17, 0), (58, 0), (58, 9), (17, 9)], disc - Z * 5, Z, 56, 1, closed=True)
        k.ring(c, m, 60, 56, 24, disc - Z * 14, Z, 56, 1)
        k.lathe(c, "rubber", [(0, 0), (44, 0), (48, 7), (42, 24), (30, 30), (0, 30)], disc + Z * 5, Z, 52, 1.5)
        for a in (-26, 26):
            k.cyl(c, "steel_dark", 5, 30, disc + V((a, s * 20, -10)), -Z, n=18, bevel=.5)
            k.cyl(c, "steel_dark", 9.5, 8, disc + V((a, s * 20, -14)), -Z, n=6, bevel=.6)
        n0 = len(k.parts[c, "cast"])
        k.box(c, "cast", (98, 60, 14), disc + V((0, -s * 14, 40)), Z, X, 5)
        k.box(c, "cast", (92, 14, 96), g(108, 124, -26), Z, X, 5)
        for a in (-36, 36):
            k.plate(c, "cast", [(0, 0), (66, 0), (56, 14), (12, 82), (0, 86)], 10, g(108 + a - 5, 122, -66), X * s, Y * s, 2)
        k.cast(c, "cast", 2.2, 3, .3, n0)
        k.bolts(c, [g(108 + a, 131, b) for a in (-24, 24) for b in (2, -40)], Y * s, 10, "steel_dark")
        # front mount: four-bolt plate on the gearbox, round rubber in a square housing
        k.plate(c, m, round_rect(42, 60, 13), 10, g(-330, 135, 4), Y * s, X, 1.5)
        for a in (-28, 28):
            for b in (-46, 46):
                k.lathe(c, m, [(6, 0), (15, 0), (15, 7), (6, 7)], g(-330 + a, 144, 4 + b), Y * s, 28, .8, closed=True)
                k.lathe(c, "steel_dark", [(0, 0), (9, 0), (9, 5), (5, 5), (5, 1), (0, 1)], g(-330 + a, 144, 4 + b), Y * s, 24, .4)
        k.box(c, m, (52, 40, 12), g(-330, 158, -60), Z, X, 2)
        h = g(-318, 162, -124)
        arch = [(-58, -60), (58, -60), (58, 0)] + [(58 * math.cos(q), 58 * math.sin(q)) for q in (math.pi * n / 20 for n in range(1, 20))] + [(-58, 0)]
        for y0, w in ((-27, 5), (22, 5)):                    # two cheeks, a floor and a rolled rim
            side = k.plate(c, m, arch, w, h + Y * y0, Y, -X, 1)
            k.cut(side, k.cyl(c, m, 45, 60, h + Y * (y0 - 30), Y, n=56, bevel=0))
        k.box(c, m, (118, 58, 6), h - Z * 60, Z, X, 1)
        k.loft(c, m, [[h + V((58 * a, y, 58 * b)) for y in (-27, 27)] + [h + V((54 * a, y, 54 * b)) for y in (27, -27)] for a, b in ((math.cos(q), math.sin(q)) for q in (math.pi * n / 24 for n in range(25)))])
        k.lathe(c, "rubber", [(0, -31), (17, -31), (24, -27), (40, -22), (44, -14), (44, 14), (40, 22), (24, 27), (17, 31), (0, 31)], h, Y, 56)
        k.cyl(c, "steel_dark", 12, 74, h - Y * 37, Y, n=6, bevel=1)
        for x in (-16, 40):
            k.box(c, m, (22, 5, 34), g(x, 188, -180), Z, X, 1)
    for x, z in ((-318, -188), (196, -212)):
        run((x, -182, z), (x, 182, z), 12)
    run((352, -206, 62), (352, 206, 62), 12)
