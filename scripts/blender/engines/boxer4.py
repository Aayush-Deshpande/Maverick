"""Inside a Rotax boxer engine (D122): crankshaft, rods, pistons and the camshaft below it. In a boxer the two opposite pistons move
outwards together. Bore and stroke are the engine's own; rod length and web shapes are representative."""
from __future__ import annotations

import math

from mathutils import Vector

X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))


def inside(k, spec):
    r, rod, b = spec["stroke"] / 2, spec["rod"], spec["bore"] / 2 - .5
    xs = spec["x"]
    c = "crankshaft"
    ends = (min(xs.values()) - 46, max(xs.values()) + 46)
    middle = (xs[2] + xs[3]) / 2
    for x, w in ((ends[0], 24), (middle, 26), (ends[1], 24)):
        k.cyl(c, "machined", 25, w, (x - w / 2, 0, 0), X, n=36)
        k.ring("main_bearings", "brass", 28, 25.2, w - 4, (x - w / 2 + 2, 0, 0), X, 36, .4)
    k.cyl(c, "machined", 19, 70, (ends[1] + 10, 0, 0), X, n=32)
    k.cyl(c, "machined", 17, 60, (ends[0] - 70, 0, 0), X, n=32)
    k.spin(c, (0, 0, 0), X)
    for i, x in xs.items():
        up = Y * spec["side"][i]
        pin = 1 if i in (1, 2) else -1                    # cylinders 1 and 2 stand outside, 3 and 4 inside
        at = up * r * pin
        k.cyl(c, "machined", 21, 24, Vector((x - 12, 0, 0)) + at, X, n=32)
        for s in (-1, 1):
            d = at.normalized()
            e = X.cross(d)
            pts = [d * (r + 22) + e * 16, d * (r + 22) - e * 16, d * 4 - e * 26, d * -14 - e * 30, d * -28 - e * 19, d * -34, d * -28 + e * 19, d * -14 + e * 30, d * 4 + e * 26]
            k.plate(c, "steel", [(p.y, p.z) for p in pts], 5.5, (x + s * 14.5 - 2.75, 0, 0), X, Y, 1.5)
        rn, pn = f"connecting_rod_{i}", f"piston_{i}"
        big, small = Vector((x, 0, 0)) + at, Vector((x, 0, 0)) + at + up * rod
        k.ring(rn, "steel", 31, 21.5, 20, big - X * 10, X, 36, 1.2)
        k.ring(rn, "steel", 16.5, 11, 20, small - X * 10, X, 30, 1.2)
        k.box(rn, "steel", (15, 8, rod - 42), big + up * (rod / 2 + 6), up, Z, 1.5)
        k.cyl(pn, "steel", 11, 60, small - X * 30, X, n=26)
        k.lathe(pn, "machined", [(b - 3, -26), (b, -24), (b, 8), (b - 1.6, 8.4), (b - 1.6, 10.4), (b, 10.8), (b, 15), (b - 1.6, 15.4), (b - 1.6, 17.4), (b, 17.8), (b, 22), (b - 1.6, 22.4),
                                 (b - 1.6, 24.4), (b, 24.8), (b, 31), (b - 10, 31), (b - 14, 28), (0, 28)], small, up, 52, 0)
        for h in (8.4, 15.4, 22.4):
            k.ring(pn, "steel_dark", b + .35, b - 1.5, 2, small + up * h, up, 52, 0)
        k.slide(pn, "piston", X, up, r, rod, pin)
        k.slide(rn, "rod", X, up, r, rod, pin)
        deck = r + rod + 34
        for dx in (-19, 19):
            v = f"valves_{i}"
            seat = Vector((x + dx, 0, 0)) + up * deck
            k.lathe(v, "steel", [(0, 0), (16, 0), (16, 2), (5, 9), (3.2, 16), (3.2, 82), (0, 82)], seat, up, 30)
            k.pipe(v, "steel_dark", [seat + up * (40 + n * .72) + X * 10 * math.cos(n * .9) + Z * 10 * math.sin(n * .9) for n in range(48)], 1.7, 0, 6, step=1)
            k.cyl(v, "steel", 12, 3.5, seat + up * 75, up, n=26)
            k.box(v, "steel", (11, 58, 9), seat + up * 86 - Z * 16, up, X, 2.5)
            k.cyl(v, "steel", 9, 20, seat + up * 82 + X * -10 - Z * 20, X, n=24)
    c = "camshaft"
    z = -84                                           # clear of the connecting rods at the lower end of their way
    k.cyl(c, "machined", 11, ends[1] - ends[0] + 30, (ends[0] - 10, 0, z), X, n=28)
    for n, x in enumerate(sorted(xs.values())):
        for dx in (-13, 13):
            t0 = n * math.pi / 2 + (0 if dx < 0 else 1.9)
            lobe = [((13 + 7 * max(0, math.cos(t - t0)) ** 3) * math.cos(t), (13 + 7 * max(0, math.cos(t - t0)) ** 3) * math.sin(t)) for t in (2 * math.pi * j / 30 for j in range(30))]
            k.plate(c, "steel", lobe, 10, (x + dx - 5, 0, z), X, Y, .3)
    k.gear(c, "steel", 56, 11, (ends[0] - 8, 0, z), X, 46, 11)
    k.gear("crankshaft", "steel", 28, 11, (ends[0] - 8, 0, 0), X, 23, 16, web=False)
    k.spin(c, (0, 0, z), X, -.5)
