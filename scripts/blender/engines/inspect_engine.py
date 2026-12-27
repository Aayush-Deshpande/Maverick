"""Does the engine make mechanical sense? Run by build_engine.py on every full build, before the pieces are joined.

  ends      every pipe, hose and cable ends on another part, or its component is listed in the module's OPEN with where it leads
  floating  every component touches the rest of the engine, or is listed in LOOSE (delivered with the engine, mounted in the aircraft)
  carried   a component is fastened to something that can carry it: a casting, bracket, pipe flange; not only to a hose, a wire, a cap or a sensor
  access    what a mechanic turns or pulls (Kit.reach) has free space in front of it
  pushed    no part stands deep inside another one it does not belong to (module FITTED names the pairs that are meant to)
  clash     nothing that stands still is inside the space a turning part sweeps
  belts     the pulleys of a belt lie in one plane, where the belt runs
  gears     gears that mesh stand at the distance of their pitch circles, and the propeller shaft has the ratio of the engine configuration
"""
import json
import math
from collections import defaultdict
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[3]
TOUCH = 2.0                                         # mm: closer than this counts as fastened
WEAK = ("sensor_", "wiring_harness", "coolant_hoses", "oil_fill_dipstick", "fuel_return", "fuel_line", "oil_lines", "turbo_oil", "oil_drain_line", "crankcase_breather", "ignition_cables",
        "alternator_wiring", "belt_drive", "timing_chain", "oil_filter_element", "glow_plug", "spark_plugs")
INNER = ("crankshaft", "camshaft", "piston", "connecting_rod", "valves", "cylinder_liner", "main_bearings", "gearbox_gears", "flywheel", "timing_chain", "oil_pump", "turbo_rotor", "starter_pinion",
         "oil_filter_element", "generator", "injector", "glow_plug", "spark_plugs", "prop_flange", "head_gasket", "crank_pulley", "sensor_", "pushrod")
SEALS = ("main_bearings", "crankshaft", "gearbox_gears", "timing_chain", "belt_drive", "camshafts", "starter_pinion", "flywheel", "prop_flange", "crank_pulley", "generator")


def pieces(k, source):
    """[(component, vertices in mm, tree, object name, triangles)] of everything, one entry per piece."""
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    out = []
    for (comp, _), obs in k.parts.items():
        for ob in obs:
            ev = ob.evaluated_get(dg)
            me = ev.to_mesh()
            v = [ob.matrix_world @ x.co for x in me.vertices]
            f = [list(p.vertices) for p in me.polygons]
            out.append((comp, v, BVHTree.FromPolygons(v, f), ob.name, f))
            ev.to_mesh_clear()
    for ob in source:
        v = [ob.matrix_world @ x.co * 1000 for x in ob.data.vertices]
        f = [list(p.vertices) for p in ob.data.polygons]
        out.append((ob["component_id"], v, BVHTree.FromPolygons(v, f), ob.name, f))
    return out


def inside(tree, p):
    """Odd number of walls in all of three directions: one ray alone can slip through an edge."""
    for d in (Vector((.31, .17, .93)), Vector((-.82, .41, .40)), Vector((.22, -.91, -.35))):
        n, q = 0, Vector(p)
        for _ in range(40):
            hit = tree.ray_cast(q, d)
            if hit[0] is None:
                break
            n, q = n + 1, hit[0] + d * .01
        if n % 2 == 0:
            return False
    return True


def run(k, module, source, engine):
    found = []
    ps = pieces(k, source)
    opened, loose = getattr(module, "OPEN", {}), getattr(module, "LOOSE", {})
    # ends of pipes
    names = {q[3] for q in ps}
    for comp, p, r, name in k.ends:
        base = comp.split("#")[0]
        if base in opened or base.startswith("valves") or name not in names:              # melted into a casting, or a valve spring
            continue
        near, who = 1e9, "-"
        for c, _, t, other, _ in ps:
            h = t.find_nearest(p) if other != name else (None, None, None, None)
            if h[3] is not None and h[3] < near:
                near, who = h[3], c
        if near > r + TOUCH + 3 and not any(inside(t, p) for _, _, t, other, _ in ps if other != name):
            found.append(f"ends: {comp} stops in the air at {tuple(round(x) for x in p)}, {near:.0f} mm from {who}")
    # what hangs together
    boxes = defaultdict(list)
    for c, v, t, _, _ in ps:
        boxes[c.split("#")[0]].append((np.array(v), t))
    names = sorted(boxes)
    lim = {n: (np.min([a.min(0) for a, _ in boxes[n]], 0) - TOUCH, np.max([a.max(0) for a, _ in boxes[n]], 0) + TOUCH) for n in names}
    def touch(a, b):
        if (lim[a][0] > lim[b][1]).any() or (lim[b][0] > lim[a][1]).any():
            return False
        for x, y in ((a, b), (b, a)):
            for va, ta in boxes[x]:
                sel = va[((va >= lim[y][0]) & (va <= lim[y][1])).all(1)]
                for vb, tb in boxes[y]:
                    if ta.overlap(tb):
                        return True
                    for p in sel[:: max(1, len(sel) // 250)]:
                        d = tb.find_nearest(Vector(p), TOUCH)
                        if d[0] is not None:
                            return True
        return False
    todo, seen = ["engine_block" if "engine_block" in boxes else "crankcase"], set()
    while todo:
        a = todo.pop()
        if a in seen:
            continue
        seen.add(a)
        todo += [b for b in names if b not in seen and touch(a, b)]
    found += [f"floating: {n} touches nothing that is fastened to the engine" for n in names if n not in seen and n not in loose]
    found += [f"carried: {n} is held only by {', '.join(sorted(b for b in names if b != n and touch(n, b))) or 'nothing'}" for n in names
              if n in seen and not n.startswith(WEAK) and n not in loose and not any(b != n and not b.startswith(WEAK) and touch(n, b) for b in names)]
    # room for hands and tools
    for comp, p, d, free, what in k.reaches:
        best = None
        for c, _, t, _, _ in ps:
            for side in (Vector(), d.orthogonal().normalized() * 12, -d.orthogonal().normalized() * 12):
                h = t.ray_cast(p + d * 4 + side, d, free)
                if h[0] is not None and c != comp and (best is None or h[3] < best[0]):
                    best = (h[3], c)
        if best:
            found.append(f"access: {what} ({comp}) has {best[1]} in the way after {best[0]:.0f} mm, it needs {free:.0f} mm")
    # parts pushed into each other
    fitted = {frozenset(q) for q in getattr(module, "FITTED", ())}
    made_by_maker = {o.name for o in source}                 # the maker's own CAD: its flanges and studs are where they belong
    depth = defaultdict(lambda: [0, 0, None])
    for ca, va, _, na, _ in ps:
        a = ca.split("#")[0]
        if a.startswith(INNER) or len(va) < 12:
            continue
        pick = va[:: max(1, len(va) // 60)]
        lo_, hi_ = np.min(va, 0), np.max(va, 0)
        for cb, vb, tb, nb, _ in ps:
            b = cb.split("#")[0]
            if na in made_by_maker and nb in made_by_maker:
                continue
            if a == b or b.startswith(INNER) or frozenset((a, b)) in fitted or (lo_ > np.max(vb, 0)).any() or (np.min(vb, 0) > hi_).any():
                continue
            deep = [q for q in pick if (tb.find_nearest(q)[3] or 0) > 4 and inside(tb, q)]
            if len(deep) > .25 * len(pick):
                e = depth[a, b]
                e[0] += len(deep)
                e[1] += len(pick)
                e[2] = f"{tuple(int(x) for x in deep[0])}, size {tuple(int(x) for x in hi_ - lo_)}"
    found += [f"pushed: a piece of {a} stands inside {b} at {at}" for (a, b), (_, _, at) in sorted(depth.items())]
    # swept space
    for comp, m in k.motion.items():
        if m["kind"] != "spin":
            continue
        o = Vector((m["point"][0], -m["point"][2], m["point"][1])) * 1000
        if abs(m["axis"][0]) < .99:
            continue
        mine = np.concatenate([np.array(v) for c, v, _, _, _ in ps if c == comp])
        x0, w = mine[:, 0].min(), 4.0
        bins = ((mine[:, 0] - x0) / w).astype(int)
        rad = np.hypot(mine[:, 1] - o.y, mine[:, 2] - o.z)
        reach = np.zeros(bins.max() + 1)
        np.maximum.at(reach, bins, rad)
        full = np.minimum(reach, np.minimum(np.r_[reach[1:], reach[-1]], np.r_[reach[0], reach[:-1]]))      # leave the edges of each step out
        for c in names:
            if c == comp.split("#")[0] or c in SEALS or c.startswith(("connecting_rod", "piston", "valves")):
                continue
            for v, _ in boxes[c]:
                b = ((v[:, 0] - x0) / w).astype(int)
                ok = (b >= 0) & (b < len(full)) & (v[:, 0] >= x0)
                r = np.hypot(v[ok, 1] - o.y, v[ok, 2] - o.z)
                depth = full[b[ok]] - r
                hit = (depth > 1.5) & (r > .45 * full[b[ok]])                 # near the shaft are its own bearings and seals
                if hit.sum() > 3:
                    i = int(np.argmax(np.where(hit, depth, -1)))
                    q = v[ok][i]
                    found.append(f"clash: {c} reaches {depth[i]:.0f} mm into the space of {comp} at {tuple(int(x) for x in q)}")
                    break
    # belts: every pulley in the plane of its belt and in its place
    for comp, centres, radii, w in k.belts:
        if comp == "timing_chain":
            continue
        for q, r in zip(centres, radii):
            c, p, pr, pw = min(k.pulleys, key=lambda t: (t[1] - q).length)
            if math.hypot(p.y - q.y, p.z - q.z) > 2 or abs(p.x - q.x) + w / 2 > pw / 2 + 1.5 or abs(r - pr) > 3:
                found.append(f"belts: {comp} and the pulley of {c} do not line up: {(p - q).x:.0f} mm along the shaft, {math.hypot(p.y - q.y, p.z - q.z):.0f} mm beside it, radius {r:.0f} and {pr:.0f}")
    # gears
    g = k.gears
    for i, a in enumerate(g):
        for b in g[i + 1:]:
            if a["comp"].split("#")[0] != b["comp"].split("#")[0] or a["comp"] == b["comp"] or a["x"][0] > b["x"][1] or b["x"][0] > a["x"][1]:
                continue
            d, want = math.dist(a["at"][1:], b["at"][1:]), a["r"] + b["r"]
            if abs(d - want) < .12 * want and abs(d - want) > .02 * want:
                found.append(f"gears: {a['comp']} and {b['comp']} stand {d:.1f} mm apart, their pitch circles need {want:.1f} mm")
    cfg = json.loads((ROOT / "configs" / "engines" / f"{engine}.json").read_text(encoding="utf-8"))
    if "prop_flange" in k.motion:
        have = 1 / abs(k.motion["prop_flange"]["ratio"])
        if abs(have / cfg["gearbox_ratio"] - 1) > .01:
            found.append(f"gears: propeller shaft 1 : {have:.3f}, the configuration says {cfg['gearbox_ratio']}")
    print(f"INSPECT {engine}: {len(k.ends)} pipe ends, {len(names)} components, {len(g)} gears, {len(found)} findings")
    for f in found:
        print("  FINDING", f)
    for c, why in {**opened, **loose}.items():
        print(f"  open on purpose: {c}: {why}")
    return found

