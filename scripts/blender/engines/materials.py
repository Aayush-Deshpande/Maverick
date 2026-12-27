"""One set of materials for all engine models (D122): physically based, with small tileable textures made here in code, so nothing is
downloaded and nothing has a licence. Colour, metalness and roughness per finish; a normal map gives castings, rubber and plastic their
surface; ambient occlusion is stored per vertex (bake_occlusion), which every viewer multiplies in."""
from __future__ import annotations


import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

SIZE = 512
TILE_MM = 90.0                                    # one texture tile on the part


def _noise(seed, beta, size=SIZE):
    """Tileable noise with spectrum 1/f^beta, normalised."""
    rng = np.random.default_rng(seed)
    f = np.hypot(*np.meshgrid(np.fft.fftfreq(size), np.fft.fftfreq(size)))
    f[0, 0] = 1
    n = np.fft.ifft2(np.fft.fft2(rng.normal(size=(size, size))) / f ** beta).real
    return (n - n.mean()) / n.std()


def _normal(height, strength):
    dx = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) * strength
    dy = (np.roll(height, -1, 0) - np.roll(height, 1, 0)) * strength
    n = np.dstack((-dx, -dy, np.ones_like(dx)))
    return n / np.linalg.norm(n, axis=2, keepdims=True) * .5 + .5


def _image(name, rgb, data=True):
    im = bpy.data.images.new(name, rgb.shape[1], rgb.shape[0], alpha=False, is_data=data)
    px = np.ones((rgb.shape[0], rgb.shape[1], 4), np.float32)
    px[..., :3] = np.clip(rgb, 0, 1)
    im.pixels.foreach_set(px.ravel())
    im.pack()
    return im


def textures():
    """normal maps and roughness maps (glTF: roughness in green, metalness in blue)"""
    grain = _noise(1, .55) * .55 + _noise(2, 1.3) * .7                   # sand casting
    fine = _noise(3, .2)
    line = np.repeat(_noise(4, .1)[:, :1], SIZE, 1) * .8 + _noise(5, .9) * .2         # turned / brushed
    leather = np.abs(_noise(6, .9))
    smudge = _noise(7, 1.7)

    def rough(base, var, metal):
        r = np.clip(base + var * smudge * .5 + var * .25 * fine, .05, 1)
        return np.dstack((np.ones_like(r), r, np.full_like(r, metal)))
    return {"cast": (_image("n_cast", _normal(grain, .20)), _image("r_cast", rough(.52, .09, 1.0))),
            "machined": (_image("n_machined", _normal(line, .06)), _image("r_machined", rough(.30, .045, 1.0))),
            "painted": (_image("n_painted", _normal(_noise(8, 1.0), .05)), _image("r_painted", rough(.42, .10, 0.0))),
            "rubber": (_image("n_rubber", _normal(leather, .12)), _image("r_rubber", rough(.72, .10, 0.0))),
            "plastic": (_image("n_plastic", _normal(fine * .5 + leather * .5, .10)), _image("r_plastic", rough(.48, .10, 0.0)))}


FINISH = {                                        # colour (linear), texture set, metalness
    "cast": ((.43, .435, .44), "cast", 1), "cast_dark": ((.20, .205, .215), "cast", 1), "cast_warm": ((.46, .44, .40), "cast", 1),
    "cast_iron": ((.115, .108, .102), "cast", 1), "machined": ((.66, .665, .67), "machined", 1), "steel": ((.52, .525, .53), "machined", 1),
    "steel_dark": ((.13, .135, .145), "machined", 1), "zinc": ((.60, .575, .47), "machined", 1), "brass": ((.72, .50, .20), "machined", 1),
    "copper": ((.76, .37, .21), "machined", 1), "exhaust": ((.42, .33, .255), "cast", 1), "exhaust_hot": ((.30, .205, .165), "cast", 1),
    "paint_black": ((.018, .018, .020), "painted", 0), "paint_grey": ((.21, .22, .23), "painted", 0), "paint_blue": ((.012, .085, .30), "painted", 0), "paint_white": ((.60, .60, .58), "painted", 0), "paint_red": ((.36, .014, .010), "painted", 0),
    "plastic": ((.016, .016, .018), "plastic", 0), "plastic_grey": ((.10, .105, .11), "plastic", 0), "plastic_green": ((.03, .16, .06), "plastic", 0),
    "rubber": ((.012, .012, .013), "rubber", 0), "loom": ((.010, .010, .011), "rubber", 0), "silicone": ((.018, .07, .22), "rubber", 0),
    "yellow": ((.75, .47, .02), "plastic", 0), "red": ((.42, .018, .012), "plastic", 0), "label": ((.72, .72, .69), "painted", 0),
    "foil": ((.62, .60, .56), "cast", 1), "paper": ((.62, .50, .30), "rubber", 0),
}


def materials(names):
    tex, out = textures(), {}
    for name in names:
        colour, kind, metal = FINISH[name]
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        nt = m.node_tree
        b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
        b.inputs["Base Color"].default_value = (*colour, 1)
        b.inputs["Metallic"].default_value = metal
        normal, rough = tex[kind]
        tn, tr = nt.nodes.new("ShaderNodeTexImage"), nt.nodes.new("ShaderNodeTexImage")
        tn.image, tr.image = normal, rough
        nm, sep = nt.nodes.new("ShaderNodeNormalMap"), nt.nodes.new("ShaderNodeSeparateColor")
        nm.inputs["Strength"].default_value = 1.0
        nt.links.new(tn.outputs["Color"], nm.inputs["Color"])
        nt.links.new(nm.outputs["Normal"], b.inputs["Normal"])
        nt.links.new(tr.outputs["Color"], sep.inputs["Color"])
        nt.links.new(sep.outputs["Green"], b.inputs["Roughness"])
        if metal:
            nt.links.new(sep.outputs["Blue"], b.inputs["Metallic"])
        out[name] = m
    return out


def box_uv(ob, tile=TILE_MM * .001):
    """Texture coordinates from the direction a face looks in: every part shows the grain in the same size."""
    me = ob.data
    uv = (me.uv_layers.get("UVMap") or me.uv_layers.new(name="UVMap")).data
    n = np.empty(len(me.polygons) * 3, np.float32)
    me.polygons.foreach_get("normal", n)
    axis = np.abs(n.reshape(-1, 3)).argmax(1)
    co = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3) / tile
    lv = np.empty(len(me.loops), np.int32)
    me.loops.foreach_get("vertex_index", lv)
    total = np.empty(len(me.polygons), np.int32)
    me.polygons.foreach_get("loop_total", total)
    ax = np.repeat(axis, total)
    pick = np.array([[1, 2], [0, 2], [0, 1]])[ax]
    out = np.take_along_axis(co[lv], pick, 1).astype(np.float32)
    uv.foreach_set("uv", out.ravel())


def bake_occlusion(objects, rays=20, reach=0.09, floor=.22, seed=3, lift=6e-4):
    """How much of its surroundings a vertex sees, as vertex colour. Cheap in the file, and it is what makes parts sit on each other."""
    rng = np.random.default_rng(seed)
    d = rng.normal(size=(rays, 3))
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    dirs = [Vector(x) for x in d]
    verts, polys = [], []
    for ob in objects:
        k = len(verts)
        verts += [ob.matrix_world @ v.co for v in ob.data.vertices]
        polys += [[k + i for i in p.vertices] for p in ob.data.polygons]
    tree = BVHTree.FromPolygons(verts, polys)
    for ob in objects:
        me, mw = ob.data, ob.matrix_world
        rot = mw.to_3x3()
        val = np.ones(len(me.vertices), np.float32)
        for i, v in enumerate(me.vertices):
            n = (rot @ v.normal).normalized()
            p = mw @ v.co + n * lift
            hit = 0.0
            for q in dirs:
                w = q if q.dot(n) > 0 else -q
                r = tree.ray_cast(p, w, reach)
                if r[0] is not None:
                    hit += 1 - (r[3] / reach) ** .5 * .6
            val[i] = max(floor, 1 - hit / rays) ** .9
        e = np.empty(len(me.edges) * 2, np.int32)
        me.edges.foreach_get("vertices", e)
        a, b = e.reshape(-1, 2).T
        near = np.maximum(np.bincount(a, minlength=len(val)) + np.bincount(b, minlength=len(val)), 1)
        for _ in range(3):                          # few rays give grainy shadows: even them out between neighbours
            val = .4 * val + .6 * (np.bincount(a, val[b], len(val)) + np.bincount(b, val[a], len(val))) / near
        val = np.round(np.clip(val, floor, 1) * 14) / 14      # few levels: a third of the file size, and no difference to the eye
        col = me.color_attributes.new("Col", "BYTE_COLOR", "POINT")
        rgba = np.repeat(val[:, None], 4, 1)
        rgba[:, 3] = 1
        col.data.foreach_set("color", rgba.astype(np.float32).ravel())
        me.color_attributes.render_color_index = 0


