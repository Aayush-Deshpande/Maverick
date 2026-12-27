"""Tools for modelling engines in Blender from numbers (D122): castings, bolts, gears, turbo housings, pipes, cables, connectors.

Everything is in millimetres. Each piece belongs to a component of the app (configs/components/<engine>.json) and has one
material; finish() joins the pieces to one object per component and material, named "<component>__<material>", so that a fault
can light exactly that component. "gearbox_gears#2" is a separately moving piece of gearbox_gears. Run inside Blender 5.2: see build_engine.py.
"""
from __future__ import annotations

import math
import random
from collections import defaultdict

import bmesh
import bpy
from mathutils import Matrix, Vector

MM = 0.001
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))


def frame(axis, up=None):
    """Rotation that turns +Z into axis (and +X towards up, when given)."""
    a = Vector(axis).normalized()
    if up is None:
        return a.to_track_quat("Z", "Y").to_matrix()
    u = (Vector(up) - a * Vector(up).dot(a)).normalized()
    return Matrix((u, a.cross(u), a)).transposed()


class Kit:
    def __init__(self):
        self.parts = defaultdict(list)
        self.ends, self.gears, self.belts, self.pulleys, self.leads, self.reaches = [], [], [], [], [], []                       # for inspect_engine.py: where pipes stop, how gears stand
        self.motion = {}                                     # component -> how the viewer moves it
        self.at = Matrix()                                   # where new pieces go: change it to work in another coordinate system

    # ---- bookkeeping ----
    def add(self, bm, comp, mat, bevel=0.0, segments=2, angle=35):
        me = bpy.data.meshes.new("piece")
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        if all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True) < 0:      # inside out: cut() would add instead of remove
            bmesh.ops.reverse_faces(bm, faces=bm.faces)
        bm.to_mesh(me)
        bm.free()
        ob = bpy.data.objects.new("piece", me)
        bpy.context.scene.collection.objects.link(ob)
        ob.matrix_world = self.at.copy()
        if bevel:
            m = ob.modifiers.new("b", "BEVEL")
            m.width, m.segments, m.limit_method, m.angle_limit = bevel, segments, "ANGLE", math.radians(angle)
            m.use_clamp_overlap = True
        self.parts[comp, mat].append(ob)
        return ob

    # ---- movement, for the viewer (frontend/src/components/viewer3d/motion.ts), in metres and with Y up as in glTF ----
    def _point(self, p):
        q = self.at @ Vector(p) * MM
        return [round(q.x, 5), round(q.z, 5), round(-q.y, 5)]

    def _dir(self, d):
        q = (self.at.to_3x3() @ Vector(d)).normalized()
        return [round(q.x, 5), round(q.z, 5), round(-q.y, 5)]

    def spin(self, comp, point, axis, ratio=1.0):
        """Turns with the crankshaft, ratio times as fast."""
        self.motion[comp] = {"kind": "spin", "point": self._point(point), "axis": self._dir(axis), "ratio": ratio}

    def slide(self, comp, kind, axis, up, throw, rod, pin):
        """kind piston or rod: pin is +1 or -1, the side the crank pin stands on in the model."""
        self.motion[comp] = {"kind": kind, "point": self._point((0, 0, 0)), "axis": self._dir(axis), "up": self._dir(up), "throw": throw * MM, "rod": rod * MM, "pin": pin}

    def reach(self, comp, p, d, free, what):
        """A hand or a tool has to get here from direction d (inspect_engine.py checks that nothing stands in the way)."""
        self.reaches.append((comp, self.at @ Vector(p), (self.at.to_3x3() @ Vector(d)).normalized(), free, what))

    def on(self, comp, p, lift=0.0):
        """Nearest point on what is built of comp so far, and the direction away from it: where a line or a fitting is fastened."""
        bpy.context.view_layer.update()
        dg, back, best = bpy.context.evaluated_depsgraph_get(), self.at.inverted(), None
        q = self.at @ Vector(p)
        for (c, _), obs in self.parts.items():
            if c != comp:
                continue
            for ob in obs:
                ok, at, n, _ = ob.evaluated_get(dg).closest_point_on_mesh(ob.matrix_world.inverted() @ q)
                if ok:
                    at = ob.matrix_world @ at
                    if best is None or (at - q).length < best[0]:
                        best = ((at - q).length, at, (ob.matrix_world.to_3x3() @ n).normalized())
        if best is None:
            raise ValueError(f"nothing of {comp} is built yet")
        n = back.to_3x3() @ best[2]
        return back @ best[1] + n * lift, n

    def cut(self, ob, cutter):
        """Subtract cutter (removed afterwards) from ob."""
        before = len(ob.data.vertices)
        for solver in ("MANIFOLD", "FLOAT"):                 # EXACT leaves plain round holes uncut in Blender 5.2; MANIFOLD needs closed bodies
            m = ob.modifiers.new("cut", "BOOLEAN")
            m.object, m.operation, m.solver = cutter, "DIFFERENCE", solver
            if len(ob.modifiers) > 1:                        # before the bevel, so that the new edges are rounded as well
                ob.modifiers.move(len(ob.modifiers) - 1, 0)
            bpy.context.view_layer.objects.active = ob
            bpy.ops.object.modifier_apply(modifier="cut")
            if len(ob.data.vertices) not in (0, before):
                break
        else:
            raise RuntimeError("cut() changed nothing: does the cutter reach the part?")
        for pieces in self.parts.values():
            if cutter in pieces:
                pieces.remove(cutter)
        bpy.data.objects.remove(cutter)
        return ob

    def cast(self, comp, mat, voxel=2.4, smooth=4, keep=.22, since=0):
        """Melt the pieces of a component made so far (from number `since` on) into one casting: shapes run into each other with soft fillets, as sand
        casting leaves them, instead of boxes standing in boxes."""
        pieces = self.parts[comp, mat][since:]
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        bm = bmesh.new()
        for ob in pieces:
            me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
            me.transform(ob.matrix_world)
            bm.from_mesh(me)
            bpy.data.meshes.remove(me)
            bpy.data.objects.remove(ob)
        del self.parts[comp, mat][since:]
        me = bpy.data.meshes.new("casting")
        bm.to_mesh(me)
        bm.free()
        ob = bpy.data.objects.new("casting", me)
        bpy.context.scene.collection.objects.link(ob)
        r = ob.modifiers.new("melt", "REMESH")
        r.mode, r.voxel_size, r.use_smooth_shade = "VOXEL", voxel, True
        f = ob.modifiers.new("fillet", "SMOOTH")
        f.factor, f.iterations = .5, smooth
        d = ob.modifiers.new("lighten", "DECIMATE")
        d.ratio = keep
        self.parts[comp, mat].append(ob)
        return ob

    # ---- solids ----
    def box(self, comp, mat, size, loc, axis=Z, up=X, bevel=2.0, taper=1.0, segments=2):
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        for v in bm.verts:
            k = taper if v.co.z > 0 else 1.0
            v.co = Vector((v.co.x * size[0] * k, v.co.y * size[1] * k, v.co.z * size[2]))
        bm.transform(Matrix.Translation(loc) @ frame(axis, up).to_4x4())
        return self.add(bm, comp, mat, bevel, segments)

    def cyl(self, comp, mat, r, h, loc, axis=Z, r2=None, n=32, bevel=0.8, segments=2):
        """From loc along axis, h long."""
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=n, radius1=r, radius2=r if r2 is None else r2, depth=h)
        bm.transform(Matrix.Translation(Vector(loc) + Vector(axis).normalized() * h / 2) @ frame(axis).to_4x4())
        return self.add(bm, comp, mat, bevel, segments)

    def ring(self, comp, mat, r_out, r_in, h, loc, axis=Z, n=40, bevel=0.8):
        return self.lathe(comp, mat, [(r_in, 0), (r_out, 0), (r_out, h), (r_in, h)], loc, axis, n, bevel, closed=True)

    def lathe(self, comp, mat, profile, loc, axis=Z, n=40, bevel=0.0, closed=False):
        """Turned part: profile is [(radius, height)...] around axis; closed joins its ends (a ring)."""
        bm = bmesh.new()
        rows = []
        for r, h in profile:
            if r < 1e-6:
                rows.append([bm.verts.new((0, 0, h))] * n)
            else:
                rows.append([bm.verts.new((r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n), h)) for k in range(n)])
        for a, b in list(zip(rows, rows[1:])) + ([(rows[-1], rows[0])] if closed else []):
            for k in range(n):
                q = [a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]]
                q = list(dict.fromkeys(q))
                if len(q) > 2:
                    bm.faces.new(q)
        if not closed:
            for row in (rows[0], rows[-1]):
                if len(set(row)) > 2:
                    bm.faces.new(row)
        bm.transform(Matrix.Translation(loc) @ frame(axis).to_4x4())
        return self.add(bm, comp, mat, bevel)

    def plate(self, comp, mat, outline, h, loc, axis=Z, up=X, bevel=1.5, taper=1.0, segments=2):
        """A flat outline [(u, v)...] made h thick along axis; u runs along up."""
        bm = bmesh.new()
        c = Vector((sum(p[0] for p in outline) / len(outline), sum(p[1] for p in outline) / len(outline)))
        lo = [bm.verts.new((u, v, 0)) for u, v in outline]
        hi = [bm.verts.new((c.x + (u - c.x) * taper, c.y + (v - c.y) * taper, h)) for u, v in outline]
        bm.faces.new(lo)
        bm.faces.new(hi)
        for k in range(len(lo)):
            bm.faces.new((lo[k], lo[(k + 1) % len(lo)], hi[(k + 1) % len(lo)], hi[k]))
        bm.transform(Matrix.Translation(loc) @ frame(axis, up).to_4x4())
        return self.add(bm, comp, mat, bevel, segments)

    def loft(self, comp, mat, sections, bevel=0.0, caps=True):
        """Skin over sections, each a list of 3D points of the same length."""
        bm = bmesh.new()
        rows = [[bm.verts.new(p) for p in s] for s in sections]
        n = len(rows[0])
        for a, b in zip(rows, rows[1:]):
            for k in range(n):
                bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))
        if caps:
            bm.faces.new(rows[0])
            bm.faces.new(rows[-1])
        return self.add(bm, comp, mat, bevel)

    # ---- pipes and cables ----
    @staticmethod
    def smooth_path(points, radius=25.0, step=6):
        """Straight runs with rounded corners, as a bent pipe has."""
        p = [Vector(q) for q in points]
        out = [p[0]]
        for a, b, c in zip(p, p[1:], p[2:]):
            u, v = (a - b), (c - b)
            r = min(radius, u.length * 0.49, v.length * 0.49)
            s, e = b + u.normalized() * r, b + v.normalized() * r
            for k in range(step + 1):
                t = k / step
                out.append(s * (1 - t) ** 2 + b * 2 * t * (1 - t) + e * t * t)
        out.append(p[-1])
        return [q for i, q in enumerate(out) if i == 0 or (q - out[i - 1]).length > 1e-3]

    def pipe(self, comp, mat, points, r, bend=25.0, n=16, r_end=None, corrugated=0.0, step=6, caps=True, squash=1.0):
        path = self.smooth_path(points, bend, step)
        first, last = path[0], path[-1]
        if corrugated:                                       # fine rings along a hose or a loom sleeve
            dense = [path[0]]
            for a, b in zip(path, path[1:]):
                m = max(1, int((b - a).length / corrugated))
                dense += [a.lerp(b, k / m) for k in range(1, m + 1)]
            path = dense
        secs, t0 = [], (path[1] - path[0]).normalized()
        u = t0.orthogonal().normalized()
        total = sum((b - a).length for a, b in zip(path, path[1:]))
        done = 0.0
        for i, q in enumerate(path):
            t = ((path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)])).normalized()
            u = (u - t * u.dot(t)).normalized()
            w = t.cross(u)
            rr = r if r_end is None else r + (r_end - r) * done / total
            if corrugated:
                rr *= 1.0 if i % 2 else 0.9
            secs.append([q + (u * math.cos(2 * math.pi * k / n) + w * math.sin(2 * math.pi * k / n) * squash) * rr for k in range(n)])
            if i + 1 < len(path):
                done += (path[i + 1] - q).length
        ob = self.loft(comp, mat, secs, caps=caps)
        if (last - first).length > 25:
            self.ends += [(comp, self.at @ first, r, ob.name), (comp, self.at @ last, r_end or r, ob.name)]
        return ob

    def clamp(self, comp, loc, axis, r, mat="steel"):
        self.ring(comp, mat, r + 1.2, r - 0.3, 9, Vector(loc) - Vector(axis).normalized() * 4.5, axis, 28, 0.3)
        side = frame(axis) @ X
        self.box(comp, mat, (7, 12, 8), Vector(loc) + side * (r + 4), axis, side, 0.8)

    # ---- hardware ----
    def bolt(self, comp, loc, axis, m=8, mat="zinc", washer=True, socket=False):
        """Bolt head of size M<m> standing on a surface at loc."""
        a = Vector(axis).normalized()
        p = Vector(loc)
        if washer:
            self.cyl(comp, mat, m * 1.0, m * 0.18, p, a, n=18, bevel=0)
            p = p + a * m * 0.18
        if socket:
            self.lathe(comp, mat, [(m * .75, 0), (m * .75, m * .92), (m * .68, m), (m * .42, m), (m * .36, m * .5), (0, m * .5)], p, a, 16)
        else:
            self.cyl(comp, mat, m * 0.87, m * 0.65, p, a, n=6, bevel=m * 0.07, segments=1)

    def bolts(self, comp, points, axis, m=8, mat="zinc", **kw):
        for p in points:
            self.bolt(comp, p, axis, m, mat, **kw)

    def banjo(self, comp, loc, axis, r=7, mat="steel"):
        self.cyl(comp, mat, r, r * 1.1, loc, axis, n=20, bevel=0.6)
        self.cyl(comp, "brass", r * 1.02, 1.2, Vector(loc) + Vector(axis).normalized() * r * 1.1, axis, n=20, bevel=0)
        self.bolt(comp, Vector(loc) + Vector(axis).normalized() * (r * 1.1 + 1.2), axis, r * 0.95, mat, washer=False)

    def plug(self, comp, loc, axis, size=(20, 14, 24), lead=True, mat="plastic"):
        """Electrical connector: housing with latch and seal. Its lead is laid by looms.route()."""
        a = Vector(axis).normalized()
        self.box(comp, mat, size, Vector(loc) + a * size[2] / 2, a, a.orthogonal(), 1.6)
        side = frame(a, a.orthogonal()) @ Y
        self.box(comp, mat, (size[0] * .45, 3.5, size[2] * .7), Vector(loc) + a * size[2] * .55 + side * (size[1] / 2 + 1), a, a.orthogonal(), 0.7)
        self.cyl(comp, "rubber", min(size[0], size[1]) * .38, 6, Vector(loc) + a * size[2], a, n=16, bevel=1)
        if lead:
            self.leads.append((comp, self.at @ (Vector(loc) + a * (size[2] + 5)), (self.at.to_3x3() @ a).normalized()))

    def sensor(self, comp, loc, axis, r=9, length=26, mat="brass", plug=(17, 14, 20), host=None):
        """Threaded sensor: hex body on a boss, connector."""
        a = Vector(axis).normalized()
        if host:                                             # screwed into this part, wherever its surface is
            loc = self.on(host, loc)[0] - a * 2
        self.cyl(comp, mat, r * 0.62, 7, loc, a, n=18, bevel=0.3)
        self.cyl(comp, mat, r * 1.12, 8, Vector(loc) + a * 6, a, n=6, bevel=0.7, segments=1)
        self.cyl(comp, "steel", r * 0.8, length * .45, Vector(loc) + a * 14, a, n=20, bevel=0.8)
        self.plug(comp, Vector(loc) + a * (13 + length * .45), a, plug)

    def gear(self, comp, mat, r, h, loc, axis, teeth, bore=10, helix=0.0, web=True):
        """Spur or helical gear with real tooth flanks and a thinner web."""
        m = 2 * r / teeth
        p0, p1 = self.at @ Vector(loc), self.at @ (Vector(loc) + Vector(axis).normalized() * h)
        self.gears.append({"comp": comp, "at": tuple(p0), "r": r, "x": sorted((p0.x, p1.x))})
        bm = bmesh.new()
        prof = [(-.5, r - 1.2 * m), (-.30, r - 1.1 * m), (-.17, r + .1 * m), (-.10, r + m), (.10, r + m), (.17, r + .1 * m), (.30, r - 1.1 * m)]
        steps = 5 if helix else 2
        rows = []
        for s in range(steps):
            z, tw = h * s / (steps - 1), helix * s / (steps - 1)
            rows.append([bm.verts.new((q * math.cos((k + f) * 2 * math.pi / teeth + tw), q * math.sin((k + f) * 2 * math.pi / teeth + tw), z))
                         for k in range(teeth) for f, q in prof])
        n = len(rows[0])
        inner = [[bm.verts.new((bore * math.cos(2 * math.pi * k / n), bore * math.sin(2 * math.pi * k / n), z)) for k in range(n)] for z in (0, h)]
        for a, b in zip(rows, rows[1:]):
            for k in range(n):
                bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))
        for a, b in ((rows[0], inner[0]), (rows[-1], inner[1]), (inner[0], inner[1])):
            for k in range(n):
                bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))
        bm.transform(Matrix.Translation(loc) @ frame(axis).to_4x4())
        ob = self.add(bm, comp, mat, 0.25, 1, 50)
        if web and r > 35:
            a = Vector(axis).normalized()
            self.ring(comp, mat, bore * 1.7, bore, h * 1.25, Vector(loc) - a * h * .125, a, 36, 0.8)
        return ob

    def pulley(self, comp, mat, r, w, loc, axis, grooves=6, spokes=0, bore=9):
        """Poly-V pulley; with spokes it is open like a cast crank pulley."""
        a0 = self.at @ (Vector(loc) + Vector(axis).normalized() * w / 2)
        self.pulleys.append((comp, a0, r, w))
        prof = [(r - 6, 0), (r + 1.5, 0), (r + 1.5, 1.5)]
        g = (w - 3) / grooves
        for k in range(grooves):
            prof += [(r - 1.8, 1.5 + g * (k + .5)), (r, 1.5 + g * (k + 1))]
        prof += [(r + 1.5, w - 1.5), (r + 1.5, w), (r - 6, w)]
        self.lathe(comp, mat, prof, loc, axis, 48, 0, closed=True)
        a = Vector(axis).normalized()
        c = Vector(loc) + a * w * .3
        if spokes:
            self.cyl(comp, mat, bore * 2.6, w * .8, Vector(loc), a, n=32)
            f = frame(a)
            for k in range(spokes):
                d = f @ Vector((math.cos(2 * math.pi * k / spokes), math.sin(2 * math.pi * k / spokes), 0))
                self.box(comp, mat, (r - 4, r * .34, w * .38), c + d * (r * .5) + a * w * .2, a, d, 2.5)
        else:
            self.lathe(comp, mat, [(0, w * .25), (r - 5, w * .25), (r - 5, w * .5), (bore * 2, w * .5), (bore * 1.8, w * .8), (0, w * .8)], loc, a, 40, 0.6)
        self.bolt(comp, Vector(loc) + a * w * .8, a, bore, "steel")

    def belt(self, comp, circles, x, w, axis=X, thick=4.5, mat="rubber"):
        """Belt around circles [(u, v, r, side)] in order; u and v are Y and Z, side +1 inside the loop, -1 back side running."""
        pts, n = [], len(circles)
        self.belts.append((comp, [self.at @ Vector((x + w / 2, u, v)) for u, v, _, _ in circles], [c[2] for c in circles], w))
        tang = []
        for i in range(n):
            (u1, v1, r1, s1), (u2, v2, r2, s2) = circles[i], circles[(i + 1) % n]
            d = Vector((u2 - u1, v2 - v1))
            dist = d.length
            ang = math.atan2(d.y, d.x) - math.asin(max(-1, min(1, (s1 * r1 - s2 * r2) / dist)))
            nrm = Vector((math.sin(ang), -math.cos(ang)))
            tang.append((Vector((u1, v1)) + nrm * r1 * s1, Vector((u2, v2)) + nrm * r2 * s2))
        for i in range(n):
            u, v, r, s = circles[i]
            a = tang[i - 1][1] - Vector((u, v))
            b = tang[i][0] - Vector((u, v))
            a1, a2 = math.atan2(a.y, a.x), math.atan2(b.y, b.x)
            sweep = (a2 - a1) % (2 * math.pi) if s > 0 else -((a1 - a2) % (2 * math.pi))
            if abs(sweep) > 6.0:
                sweep = 0.0
            for k in range(13):
                t = a1 + sweep * k / 12
                pts.append((Vector((u, v)) + Vector((math.cos(t), math.sin(t))) * r, Vector((math.cos(t), math.sin(t))) * s))
        bm = bmesh.new()
        rows = []
        for p, o in pts:
            q = p + o * thick
            rows.append([bm.verts.new((x, p.x, p.y)), bm.verts.new((x + w, p.x, p.y)), bm.verts.new((x + w, q.x, q.y)), bm.verts.new((x, q.x, q.y))])
        for a, b in zip(rows, rows[1:] + rows[:1]):
            for k in range(4):
                bm.faces.new((a[k], a[(k + 1) % 4], b[(k + 1) % 4], b[k]))
        return self.add(bm, comp, mat)

    def stand(self, comp, p, host, spread, mat="steel", width=16):
        """Two sheet metal legs that carry a box at p, screwed to the nearest surface of host."""
        for e in (-1, 1):
            a = Vector(p) + Vector(spread) * e
            at, n = self.on(host, a)
            d = a - at
            self.box(comp, mat, (width, 3, d.length), (a + at) / 2, d, spread, .6)
            self.box(comp, mat, (width + 4, width + 4, 3), at + n * 1.5, n, spread, .6)
            self.bolt(comp, at + n * 3, n, 6)

    # ---- assemblies ----
    def volute(self, comp, mat, loc, axis, up, r0, r_tube, outlet, wide=1.0, turn=1, n=16):
        """Snail housing of a turbocharger: a tube that grows along one turn and leaves tangentially, plus the inner disc."""
        f = frame(axis, up)
        secs, steps = [], 40
        for k in range(steps + 1):
            t = 2 * math.pi * k / steps
            rt = r_tube * (0.32 + 0.68 * k / steps)
            c = Vector((math.cos(t * turn), math.sin(t * turn), 0))
            mid = c * (r0 + rt * 0.72)
            secs.append([mid + c * rt * math.cos(a) + Z * rt * wide * math.sin(a) for a in (2 * math.pi * j / n for j in range(n))])
        t = Vector((0, turn, 0))
        for k in range(1, 5):
            c = X
            mid = c * (r0 + r_tube * 0.72) + t * outlet * k / 4
            secs.append([mid + c * r_tube * math.cos(a) + Z * r_tube * wide * math.sin(a) for a in (2 * math.pi * j / n for j in range(n))])
        self.loft(comp, mat, [[Vector(loc) + f @ p for p in s] for s in secs])
        end = Vector(loc) + f @ (X * (r0 + r_tube * .72) + t * outlet)
        self.lathe(comp, mat, [(0, -r_tube * .55), (r0 + 4, -r_tube * .55), (r0 + 4, r_tube * .55), (0, r_tube * .55)], loc, axis, 48, 2.0)
        return end, f @ t

    def finned(self, comp, mat, size, loc, axis, up, fins, thick=1.2, gap_axis=0):
        """A heat exchanger core: thin fins between two plates."""
        f = frame(axis, up)
        for k in range(fins):
            o = Vector((0, 0, 0))
            o[gap_axis] = (k + .5 - fins / 2) * size[gap_axis] / fins
            s = list(size)
            s[gap_axis] = thick
            self.box(comp, mat, s, Vector(loc) + f @ o, axis, up, 0)

    # ---- the end: one object per component and material ----
    def finish(self, materials, engine_id, smooth=38):
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        made = []
        for (comp, mat), pieces in sorted(self.parts.items()):
            bm = bmesh.new()
            for ob in pieces:
                me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
                me.transform(ob.matrix_world)
                bm.from_mesh(me)
                bpy.data.meshes.remove(me)
            bmesh.ops.scale(bm, vec=(MM, MM, MM), verts=bm.verts)
            bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-7)
            me = bpy.data.meshes.new(f"{comp}__{mat}")
            bm.to_mesh(me)
            bm.free()
            me.materials.append(materials[mat])
            ob = bpy.data.objects.new(f"{comp}__{mat}", me)
            ob["component_id"] = comp.split("#")[0]
            bpy.context.scene.collection.objects.link(ob)
            for p in me.polygons:
                p.use_smooth = True
            me.set_sharp_from_angle(angle=math.radians(smooth))
            made.append(ob)
        for pieces in self.parts.values():
            for ob in pieces:
                bpy.data.objects.remove(ob)
        return made


def scatter(seed):
    return random.Random(seed)
