"""Parts that more than one engine carries (D122): coolers, pumps, governor, air filter, generator, and sensors standing on the surface
of another part. Real kinds of part, representative size and place."""
from __future__ import annotations

import math

import bmesh
import bpy
from kit import MM, frame
from mathutils import Vector
from mathutils.bvhtree import BVHTree

X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))


class Surface:
    """Finds the point where a line from outside meets a part of the taken-apart model (millimetres)."""

    def __init__(self, objects):
        self.objects, self.trees = objects, {}

    def _tree(self, part):
        if part not in self.trees:
            v, f = [], []
            for o in self.objects:
                if o["component_id"] == part:
                    n = len(v)
                    v += [x.co / MM for x in o.data.vertices]
                    f += [[n + i for i in p.vertices] for p in o.data.polygons]
            self.trees[part] = BVHTree.FromPolygons(v, f)
        return self.trees[part]

    def near(self, part, point):
        """Closest point of the part, and the direction from there to the given point."""
        at = self._tree(part).find_nearest(Vector(point))[0]
        return at, (Vector(point) - at).normalized()

    def hit(self, part, origin, direction):
        d = Vector(direction).normalized()
        at, normal, _, _ = self._tree(part).ray_cast(Vector(origin), d)
        if at is None:
            raise ValueError(f"nothing of {part} on the line from {tuple(origin)} along {tuple(d)}")
        return at, normal if normal.dot(d) < 0 else -normal


def lettering(k, comp, text, part, origin, direction, right, size, mat):
    """Raised cast letters on a part: seen along direction, reading towards right, laid on the surface."""
    cu = bpy.data.curves.new("letters", "FONT")
    cu.body, cu.size, cu.align_x, cu.align_y, cu.extrude, cu.offset = text, size, "CENTER", "CENTER", .7, .25
    ob = bpy.data.objects.new("letters", cu)
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(ob)
    d, r = Vector(direction).normalized(), Vector(right).normalized()
    u = r.cross(d)
    bm = bmesh.new()
    bm.from_mesh(me)
    bpy.data.meshes.remove(me)
    for v in bm.verts:
        p = Vector(origin) + r * v.co.x + u * v.co.y
        try:
            at = k.surface.hit(part, p, d)[0]
        except ValueError:
            at = k.surface.near(part, p + d * 200)[0]
        v.co = at - d * (.9 if v.co.z > 0 else -.6)
    k.add(bm, comp, mat)


def probe(k, comp, at, axis):
    """Exhaust temperature probe: weld boss, union nut and steel sleeve; its lead is laid by looms.route()."""
    a = Vector(axis).normalized()
    k.cyl(comp, "steel", 7.5, 8, at - a * 2, a, n=20, bevel=.6)
    k.cyl(comp, "brass", 7.5, 9, at + a * 6, a, n=6, bevel=.6, segments=1)
    k.cyl(comp, "steel", 3, 30, at + a * 14, a, n=14)
    k.cyl(comp, "rubber", 4, 9, at + a * 42, a, n=16, bevel=1)
    k.leads.append((comp, at + a * 50, a))


def cooler(k, comp, centre, size, ports, fins=46, tubes=14):
    """Water or oil cooler, core facing X: fins and tubes between two tanks. ports: (corner y, corner z, direction, radius)."""
    c, (d, w, h) = Vector(centre), size
    for n in range(tubes):
        k.box(comp, "machined", (d * .8, w - 30, 2.4), c + Z * ((n + .5) / tubes - .5) * (h - 8), Z, X, 0)
    for n in range(fins):
        k.box(comp, "machined", (d * .86, .9, h - 8), c + Y * ((n + .5) / fins - .5) * (w - 32), Z, X, 0)
    for s in (-1, 1):
        k.box(comp, "cast", (d + 6, 20, h), c + Y * s * (w / 2 - 10), Z, X, 5, segments=3)
        k.box(comp, "cast", (d + 2, w - 30, 5), c + Z * s * (h / 2 - 2.5), Z, X, 1)
        for e in (-1, 1):
            k.box(comp, "steel", (3, 26, 18), c + Vector((0, s * (w / 2 + 8), e * h * .3)), Z, X, 1)
            k.bolt(comp, c + Vector((2, s * (w / 2 + 14), e * h * .3)), X, 6)
    ends = []
    for y, z, direction, r in ports:
        p, a = c + Vector((0, y, z)), Vector(direction).normalized()
        k.cyl(comp, "cast", r, 34, p, a, n=30, bevel=1)
        k.ring(comp, "cast", r + 2, r - 1, 4, p + a * 26, a, 30, .8)
        ends.append((p + a * 16, a))
    return ends


def hose(k, comp, points, r, bend=45):
    p = [Vector(q) for q in points]
    k.pipe(comp, "rubber", p, r, bend, 22, step=10)
    for a, b in ((p[0], p[1]), (p[-1], p[-2])):
        d = (b - a).normalized()
        k.clamp(comp, a + d * 9, d, r)


def fuel_pumps(k, comp, centre, axis, out):
    """Two electric fuel pumps side by side on a bracket, with a common outlet."""
    c, a = Vector(centre), Vector(axis).normalized()
    side = a.cross(Z).normalized()
    k.box(comp, "steel", (128, 4, 58), c - Z * 27, a.cross(side), a, 1.5)
    for s in (-1, 1):
        p = c + side * s * 26 - a * 52
        k.cyl(comp, "machined", 20, 104, p, a, n=36, bevel=3)
        k.cyl(comp, "plastic", 18, 12, p + a * 104, a, n=32, bevel=2)
        k.cyl(comp, "steel", 6, 18, p - a * 18, a, n=18)
        k.cyl(comp, "steel", 6, 20, p + a * 114, a, n=18)
        for t in (24, 80):
            k.ring(comp, "rubber", 22.4, 19.8, 14, p + a * t, a, 36, .6)
            k.ring(comp, "steel", 24, 22.2, 10, p + a * (t + 2), a, 36, .4)
        k.plug(comp, p + a * 100 + Z * 10, Z, (16, 12, 16))
    q = c + a * 86
    k.cyl(comp, "machined", 9, 66, q - side * 33, side, n=24, bevel=1.5)
    k.pipe(comp, "rubber", [q, q + a * 26, *out], 6.5, 34, 16)


def governor(k, comp, base, axis, up, line):
    """Hydraulic propeller governor: flange, pump body, flyweight head with its lever, and the oil line."""
    p, a = Vector(base), Vector(axis).normalized()
    u = frame(a, up) @ X
    k.cyl(comp, "cast", 32, 12, p, a, n=36, bevel=1.5)
    k.cyl(comp, "cast", 25, 44, p + a * 10, a, n=36, bevel=3)
    k.box(comp, "cast", (44, 34, 26), p + a * 34 + u * 12, a, u, 4)
    k.cyl(comp, "machined", 20, 26, p + a * 54, a, n=36, bevel=3)
    k.cyl(comp, "steel", 5, 16, p + a * 80, a, n=16)
    k.plate(comp, "steel", [(-9, -8), (9, -8), (6, 46), (-6, 46)], 3.5, p + a * 88, a, frame(a, u) @ Y, .6)
    for t in (.8, 2.4, 3.9, 5.5):
        k.bolt(comp, p + a * 12 + (frame(a, u) @ Vector((28 * math.cos(t), 28 * math.sin(t), 0))), a, 6)
    if line:
        k.banjo(comp, p + a * 34 + u * 34, u, 7)
        k.pipe(comp, "steel", [p + a * 34 + u * 38, *line], 4, 18, 12)


def crankcase_governor(k, comp="prop_governor", dark=False):
    """Governor on the crankcase flange: Rotax IM-914 fig. 4.5 gives 206.3 mm behind the propeller flange and 51.5 mm above the propeller shaft; 0.54 times engine speed."""
    hits = []
    for part in ("crankcase", "gearbox"):
        for y in (-14, 0, 14):
            try:
                hits.append(k.surface.hit(part, (-126, y, 141.5), X)[0].x)
            except ValueError:
                pass
    at = Vector((max(-2, min(min(hits), 12)) if hits else 4, 0, 141.5))
    seat = Vector((61, 0, 0))                            # the drive housing behind the gearbox, with the flange at its end
    n0 = len(k.parts[comp, "cast_dark" if dark else "cast"])
    mat = "cast_dark" if dark else "cast"
    k.cyl(comp, mat, 34, seat.x - at.x + 2, Vector((seat.x, 0, 141.5)), -X, n=44, bevel=2)
    k.plate(comp, mat, [(46 * math.cos(t), 112 + (66 if math.sin(t) > 0 else 60) * math.sin(t)) for t in (2 * math.pi * n / 40 for n in range(40))], 12, seat - X * 11, X, Y, 2)
    for y, z in ((-27, 27), (27, 27), (27, -27), (-27, -27)):
        k.cyl(comp, mat, 9, 14, at + Vector((13, y, z)), -X, n=20, bevel=1)
    k.cast(comp, mat, 2.0, 3, .3, n0)
    top = k.surface.near("gearbox", (150, -10, 230))[0]
    governor(k, comp, at - X * 3, -X, Z, [at + Vector((-37, 0, 60)), at + Vector((20, 2, 66)), top + Vector((-30, 4, 26)), top + Z * 14, top])
    k.banjo(comp, top, Z, 6)


def cone_filter(k, comp, at, axis, r=48, length=105):
    """Open air filter with a pleated cotton cone."""
    a = Vector(axis).normalized()
    f = frame(a)
    k.cyl(comp, "rubber", r * .82, 20, at, a, n=40, bevel=2)
    k.clamp(comp, Vector(at) + a * 8, a, r * .82)
    rows = []
    for h, q in ((18, r), (length - 12, r * .74)):
        rows.append([Vector(at) + a * h + f @ Vector((math.cos(t), math.sin(t), 0)) * (q if n % 2 else q * .9) for n in range(112) for t in (2 * math.pi * n / 112,)])
    k.loft(comp, "red_cloth", rows)
    k.lathe(comp, "rubber", [(0, 0), (r * .99, 0), (r * 1.05, 5), (r * 1.05, 13), (r * .8, 16)], Vector(at) + a * 12, a, 48, 1)
    k.lathe(comp, "machined", [(0, 16), (r * .6, 16), (r * .8, 10), (r * .8, 0), (0, 0)], Vector(at) + a * (length - 14), a, 48, 1)


def generator(k, comp, at, axis, r=58):
    """Alternator on the crankshaft end: stator with wound poles, and the flywheel ring with the magnets around it."""
    a = Vector(axis).normalized()
    f = frame(a)
    p = Vector(at)
    k.ring(comp, "steel_dark", r * .42, r * .3, 18, p, a, 40, .6)
    for n in range(18):
        t = 2 * math.pi * n / 18
        d = f @ Vector((math.cos(t), math.sin(t), 0))
        k.box(comp, "steel_dark", (r * .42, 5, 18), p + a * 9 + d * r * .6, a, d, .4)
        k.box(comp, "copper", (r * .32, 9.5, 24), p + a * 9 + d * r * .6, a, d, 3)
        k.box(comp, "steel_dark", (3, 13, 18), p + a * 9 + d * r * .82, a, d, .4)
