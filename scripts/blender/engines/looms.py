"""Wiring that goes somewhere: every connector asks for a lead (Kit.plug), and route() leads them all to the engine's main connector.

The space around the engine is divided into cells. A lead takes the shortest way through free cells, close to the surface, and prefers a way another
lead already takes, so the leads join to a loom that gets thicker towards the main connector, as in a real harness. Clamps with a foot
hold the loom to the nearest casting."""
import heapq
import math

import numpy as np
from inspect_engine import inside, pieces
from mathutils import Vector
from mathutils.bvhtree import BVHTree

CELL = 11.0                                         # mm
FREE = 8.5                                          # a loom keeps this far from any surface
WIRE = 2.3                                          # radius of one lead


def route(k, source, main, comp="wiring_harness", clamps_on=("engine_block", "crankcase", "cylinder_head", "valve_cover", "intake_manifold", "airbox", "gearbox", "oil_sump")):
    """main: (point, direction) of the main connector, in world millimetres."""
    ps = pieces(k, source)
    v, f = [], []
    for ob_v, tris in ((p[1], p[4]) for p in ps):
        n = len(v)
        v += ob_v
        f += [[n + i for i in t] for t in tris]
    tree = BVHTree.FromPolygons(v, f)
    leads = [(c, p, d) for c, p, d in k.leads]
    ends = np.array([tuple(p) for _, p, _ in leads] + [tuple(main[0])])
    a = np.array(v)
    lo, hi = np.minimum(a.min(0), ends.min(0)) - 40, np.maximum(a.max(0), ends.max(0)) + 40
    size = np.ceil((hi - lo) / CELL).astype(int) + 1
    near = np.full(size, 60.0, np.float32)
    for i in np.ndindex(*size):
        r = tree.find_nearest(Vector(lo + np.array(i) * CELL), 60)
        if r[3] is not None:
            near[i] = r[3]
    for _, pv, pt, _, _ in ps:                               # inside of closed bodies
        q0, q1 = np.min(pv, 0), np.max(pv, 0)
        if (q1 - q0).min() < 22:
            continue
        i0, i1 = np.maximum(np.ceil((q0 - lo) / CELL).astype(int), 0), np.minimum(np.floor((q1 - lo) / CELL).astype(int) + 1, size)
        for i in np.ndindex(*np.maximum(i1 - i0, 0)):
            c = tuple(i0 + i)
            if near[c] >= FREE and inside(pt, lo + np.array(c) * CELL):
                near[c] = FREE - 1
    outside, todo = np.zeros(size, bool), [(0, 0, 0)]         # reachable from outside: the inside of a casting is not free space
    outside[0, 0, 0] = True
    while todo:
        a_, b_, c_ = todo.pop()
        for d_, e_, f_ in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
            q = (a_ + d_, b_ + e_, c_ + f_)
            if all(0 <= q[i] < size[i] for i in range(3)) and not outside[q] and near[q] >= FREE:
                outside[q] = True
                todo.append(q)
    near[~outside] = np.minimum(near[~outside], FREE - 1)
    cell = lambda p: tuple(int(x) for x in np.clip(np.round((np.array(p) - lo) / CELL), 0, size - 1))      # noqa: E731
    at = lambda c: Vector(lo + np.array(c) * CELL)                                                          # noqa: E731
    steps = [(x, y, z, math.sqrt(x * x + y * y + z * z)) for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1) if (x, y, z) != (0, 0, 0)]

    def out_of(p, d):
        """First free cell in front of a connector."""
        for n in range(1, 14):
            c = cell(p + d * CELL * n * .8)
            if near[c] >= FREE:
                return c
        return cell(p + d * CELL)
    goal = out_of(main[0], main[1])
    way = {goal: None}                                       # tree: cell -> next cell towards the connector
    load = {goal: 0}
    used = []
    for comp_, p, d in sorted(leads, key=lambda t: (Vector(t[1]) - main[0]).length):
        start = out_of(p, d)
        dist, prev, heap = {start: 0.0}, {}, [(0.0, start)]
        end = None
        while heap:
            q, c = heapq.heappop(heap)
            if q > dist[c]:
                continue
            if c in way:
                end = c
                break
            for x, y, z, w in steps:
                n = (c[0] + x, c[1] + y, c[2] + z)
                if not all(0 <= n[i] < size[i] for i in range(3)):
                    continue
                s = near[n]
                if s < FREE and n != start and n not in way:
                    continue
                g = q + w * (1 + (min(s, 60) - FREE) * .05)
                if g < dist.get(n, 1e18):
                    dist[n], prev[n] = g, c
                    heapq.heappush(heap, (g, n))
        if end is None:
            raise RuntimeError(f"no way for the lead of {comp_}")
        path = [end]
        while path[-1] != start:
            path.append(prev[path[-1]])
        path.reverse()                                       # start ... joining cell
        for x, y in zip(path, path[1:]):
            way.setdefault(x, y)
            load.setdefault(x, 0)
        c = start
        while c is not None:
            load[c] += 1
            c = way[c]
        used.append((comp_, p, d, start))
    # draw: one tube from every start or junction to the next junction
    count = {}
    for c, n in way.items():
        if n is not None:
            count[n] = count.get(n, 0) + 1
    where = {c: at(c) for c in way}
    for _ in range(6):                                       # pull the staircase of cells straight; keep clear of the surface
        new = {}
        kids = {}
        for c, n in way.items():
            if n is not None:
                kids.setdefault(n, []).append(c)
        for c, n in way.items():
            around = [where[n]] if n is not None else []
            around += [where[q] for q in kids.get(c, [])]
            if n is None or not kids.get(c):
                new[c] = where[c]
                continue
            q = where[c].lerp(sum(around, Vector()) / len(around), .55)
            hit = tree.find_nearest(q)
            new[c] = q if (hit[3] is None or hit[3] > 5.5) and near[cell(q)] >= FREE else where[c]          # never through a casting
        where = new
    heads = [c for c in way if count.get(c, 0) != 1 or c in {u[3] for u in used}]
    owner = {u[3]: u for u in used}
    keep, k.at = k.at, k.at.Identity(4)
    for c in heads:
        if way[c] is None:
            continue
        run, q = [where[c]], way[c]
        while True:
            run.append(where[q])
            if way[q] is None or count.get(q, 0) != 1 or q in owner:
                break
            q = way[q]
        n = load[c]
        if c in owner and n == 1:
            name, p, d, _ = owner[c]
            k.pipe(name, "loom", [p - d * 3, p + d * 7, *run], WIRE, 8, 10, step=3)
        else:
            if c in owner:
                name, p, d, _ = owner[c]
                k.pipe(name, "loom", [p - d * 3, p + d * 7, run[0]], WIRE, 8, 10, step=3)
            r = min(9.0, WIRE * math.sqrt(n) * 1.15)
            k.pipe(comp, "loom", run, r, 12, 14, corrugated=3.2 if n > 2 else 0, step=3)
            length = sum((b - a_).length for a_, b in zip(run, run[1:]))
            for t in range(1, int(length // 150) + 1):       # clamps with a foot on the casting
                want, i = length * t / (int(length // 150) + 1), 0
                while want > (run[i + 1] - run[i]).length:
                    want -= (run[i + 1] - run[i]).length
                    i += 1
                u = (run[i + 1] - run[i]).normalized()
                q = run[i] + u * want
                best = min(((h[3], h[0]) for cc, _, tr, _, _ in ps if cc in clamps_on for h in (tr.find_nearest(q, 45),) if h[3] is not None), default=None)
                if best and best[0] > 1:
                    foot = (best[1] - q).normalized()
                    k.ring(comp, "steel", r + 1.6, r - .2, 9, q - u * 4.5, u, 24, .3)
                    k.box(comp, "steel", (9, 2, max(1.0, best[0] - r + 1)), q + foot * (best[0] + r) / 2, foot, u, .3)
                    k.bolt(comp, best[1] - foot * 1.5, -foot, 5)
    p, d = main
    held = min(((h[3], h[0]) for cc, _, tr, _, _ in ps if cc in (*clamps_on, "engine_mount", "ecu") for h in (tr.find_nearest(p - d * 12, 400),) if h[3] is not None))
    foot = (held[1] - (p - d * 12)).normalized()                 # bracket that carries the connector
    if held[0] > 16:
        k.box(comp, "steel", (26, 3, held[0] - 12), (p - d * 12 + foot * 14 + held[1]) / 2, foot, d, .5)
        k.box(comp, "steel", (30, 26, 3), held[1] - foot * 1.5, foot, d, .5)
        k.bolt(comp, held[1] - foot * 3, -foot, 6)
    k.pipe(comp, "loom", [where[goal], p + d * 26, p + d * 8], min(9.0, WIRE * math.sqrt(max(1, len(leads))) * 1.15), 10, 14, corrugated=3.2, step=3)
    k.lathe(comp, "steel_dark", [(0, -26), (15, -26), (17, -24), (17, -6), (20, -5), (20, 3), (16, 5), (12, 14), (0, 14)], p, d, 40, .6)      # circular connector
    k.at = keep
    print(f"LOOM {len(leads)} leads, {sum(1 for c in heads)} branches")
