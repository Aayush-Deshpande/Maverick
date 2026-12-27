"""Take a merged engine model apart into its real parts (D122). Loose pieces are only sorted into named parts; the shape stays."""
from __future__ import annotations

import re

import bpy
import numpy as np
from mathutils.kdtree import KDTree

TOLERANCE = .0022                                 # metres: how exactly a piece has to sit where the parts list says


def pieces(me):
    """Piece number of every vertex: vertices joined by edges belong together."""
    n = len(me.vertices)
    e = np.empty(len(me.edges) * 2, np.int64)
    me.edges.foreach_get("vertices", e)
    a, b = e.reshape(-1, 2).T
    label = np.arange(n)
    while True:
        low = np.minimum(label[a], label[b])
        new = label.copy()
        for where in (a, b, label[a], label[b]):
            np.minimum.at(new, where, low)
        new = new[new]
        if (new == label).all():
            return np.unique(label, return_inverse=True)[1]
        label = new


def _corners(me):
    total, vertex = np.empty(len(me.polygons), np.int64), np.empty(len(me.loops), np.int64)
    me.polygons.foreach_get("loop_total", total)
    me.loops.foreach_get("vertex_index", vertex)
    return total, vertex


def lighten(ob, keep):
    """The master is a CAD export with far more triangles than a screen shows: collapse the shortest edges, then mark the real edges as sharp."""
    if keep < 1:
        d = ob.modifiers.new("fewer", "DECIMATE")
        d.ratio, d.use_collapse_triangulate = keep, True
        dg = bpy.context.evaluated_depsgraph_get()
        dg.update()
        new = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
        ob.modifiers.clear()
        ob.data = new
    ob.data.polygons.foreach_set("use_smooth", np.ones(len(ob.data.polygons), bool))
    ob.data.set_sharp_from_angle(angle=np.radians(32))


def take_apart(m):
    """Objects "<part>__<finish>" for everything in the open master file, by the rules of a parts_* module."""
    todo = []                                       # (part or None, finish, centre, co, total, corner vertex, object)
    scale = getattr(m, "SCALE", 1.0)
    for ob in [o for o in bpy.data.objects if o.type == "MESH" and not getattr(m, "dropped", lambda n: False)(o.name)]:
        me, mw = ob.data, np.array(ob.matrix_world)
        co = np.empty(len(me.vertices) * 3)
        me.vertices.foreach_get("co", co)
        co = (co.reshape(-1, 3) @ mw[:3, :3].T + mw[:3, 3]) * scale
        total, vertex = _corners(me)
        start = np.r_[0, np.cumsum(total)[:-1]]
        slot = np.empty(len(me.polygons), np.int64)
        me.polygons.foreach_get("material_index", slot)
        label = pieces(me)
        poly_piece = label[vertex[start]]
        cut = getattr(m, "face_parts", lambda n: None)(ob.name)
        if cut:                                     # one piece that is two parts: sorted face by face
            middle = np.add.reduceat(co[vertex, cut[0]], start) / total
            poly_piece = (np.abs(middle) > cut[1]).astype(np.int64)
        names = [x.name if x else "" for x in me.materials] or [""]
        order = np.argsort(poly_piece * 1000 + slot, kind="stable")
        key = (poly_piece * 1000 + slot)[order]
        for group in np.split(order, np.flatnonzero(np.diff(key)) + 1):
            loops = np.concatenate([np.arange(start[g], start[g] + total[g]) for g in group])
            used, corner = np.unique(vertex[loops], return_inverse=True)
            whole = co[used] if cut else co[label == poly_piece[group[0]]]
            todo.append([cut[2 + poly_piece[group[0]]] if cut else m.part_of(ob.name, (whole.min(0) + whole.max(0)) / 2, names[slot[group[0]] % len(names)]), names[slot[group[0]] % len(names)],
                         co[used], total[group], corner, ob.name])
    tree_points = [(p, t[2][:: max(1, len(t[2]) // 160)]) for p, t in ((t[0], t) for t in todo) if p]
    tree = KDTree(sum(len(c) for _, c in tree_points))
    owner = []
    for p, c in tree_points:
        for q in c:
            tree.insert(q, len(owner))
            owner.append(p)
    tree.balance()
    parts = {}
    for t in todo:
        if t[0] is None:                            # a screw, washer or clamp: it goes to the part it touches
            near = [tree.find(q) for q in t[2][:: max(1, len(t[2]) // 12)]]
            t[0] = owner[min(near, key=lambda r: r[2])[1]]
        if hasattr(m, "finish"):
            finish = m.finish(t[5], t[0], t[1])
        else:
            finish = next(f for rx, f in m.FINISHES if re.search(rx, t[1]))
            finish = m.OVERRIDE.get((t[0], finish), finish)
        parts.setdefault((t[0], finish), []).append(t)
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob)
    out = []
    for (part, finish), group in sorted(parts.items()):
        shift = np.r_[0, np.cumsum([len(t[2]) for t in group])[:-1]]
        me = bpy.data.meshes.new(f"{part}__{finish}")
        co = np.vstack([t[2] for t in group])
        corner = np.concatenate([t[4] + s for t, s in zip(group, shift)])
        total = np.concatenate([t[3] for t in group])
        me.vertices.add(len(co))
        me.vertices.foreach_set("co", co.astype(np.float32).ravel())
        me.loops.add(len(corner))
        me.loops.foreach_set("vertex_index", corner.astype(np.int32))
        me.polygons.add(len(total))
        me.polygons.foreach_set("loop_start", np.r_[0, np.cumsum(total)[:-1]].astype(np.int32))
        me.polygons.foreach_set("use_smooth", np.ones(len(total), bool))
        me.update(calc_edges=True)
        ob = bpy.data.objects.new(f"{part}__{finish}", me)
        ob["component_id"], ob["finish"] = part, finish
        bpy.context.scene.collection.objects.link(ob)
        lighten(ob, getattr(m, "KEEP", 1.0))
        out.append(ob)
    print("parts", len({k[0] for k in parts}), "objects", len(out))
    return out
