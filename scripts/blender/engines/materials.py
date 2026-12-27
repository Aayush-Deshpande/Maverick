"""One set of materials for all engine models (D122): physically based, with small tileable textures made here in code, so nothing is
downloaded and nothing has a licence. Colour, metalness and roughness per finish; a normal map gives castings, rubber and plastic their
surface; ambient occlusion is stored per vertex (bake_occlusion), which every viewer multiplies in."""
from __future__ import annotations


import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

SIZE = 512
TILE_MM = 60.0                                    # one texture tile on the part


def _noise(seed, beta, size=SIZE):
    """Tileable noise with spectrum 1/f^beta, normalised."""
    rng = np.random.default_rng(seed)
    f = np.hypot(*np.meshgrid(np.fft.fftfreq(size), np.fft.fftfreq(size)))
    f[0, 0] = 1
    n = np.fft.ifft2(np.fft.fft2(rng.normal(size=(size, size))) / f ** beta).real
    return (n - n.mean()) / n.std()


def _band(seed, lo, hi, size=SIZE):
    """Tileable noise with details between lo and hi waves per tile only."""
    rng = np.random.default_rng(seed)
    f = np.hypot(*np.meshgrid(np.fft.fftfreq(size), np.fft.fftfreq(size))) * size
    keep = np.exp(-(np.clip(lo - f, 0, None) / (.25 * lo)) ** 2) * np.exp(-(np.clip(f - hi, 0, None) / (.25 * hi)) ** 2)
    n = np.fft.ifft2(np.fft.fft2(rng.normal(size=(size, size))) * keep).real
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
    grain = _band(1, 26, 90) * .8 + _band(2, 90, 200) * .5               # sand casting: grains of 0.3 to 2 mm, nothing larger
    fine = _noise(3, .2)
    line = np.repeat(_noise(4, .1)[:, :1], SIZE, 1) * .8 + _noise(5, .9) * .2         # turned / brushed
    leather = np.abs(_noise(6, .9))
    smudge = _noise(7, 1.1)

    def rough(base, var, metal):
        r = np.clip(base + var * smudge * .22 + var * .35 * fine, .05, 1)
        return np.dstack((np.ones_like(r), r, np.full_like(r, metal)))
    return {"cast": (_image("n_cast", _normal(grain, .11)), _image("r_cast", rough(.52, .10, 1.0))),
            "machined": (_image("n_machined", _normal(line, .06)), _image("r_machined", rough(.30, .045, 1.0))),
            "polished": (_image("n_polished", _normal(_noise(9, 1.8), .02)), _image("r_polished", rough(.16, .05, 1.0))),
            "painted": (_image("n_painted", _normal(_noise(8, 1.0), .05)), _image("r_painted", rough(.42, .10, 0.0))),
            "rubber": (_image("n_rubber", _normal(leather, .12)), _image("r_rubber", rough(.72, .10, 0.0))),
            "plastic": (_image("n_plastic", _normal(fine * .5 + leather * .5, .10)), _image("r_plastic", rough(.48, .10, 0.0)))}


# castings set after the brightness of the real ones in the reference photographs (27 Dec 2026)
FINISH = {                                        # colour (linear), texture set, metalness
    "cast": ((0.36, 0.361, 0.364), "cast", 1), "cast_dark": ((0.185, 0.189, 0.198), "cast", 1), "cast_warm": ((0.38, 0.37, 0.35), "cast", 1),
    "cast_iron": ((0.135, 0.127, 0.12), "cast", 1), "machined": ((0.58, 0.583, 0.587), "machined", 1), "steel": ((0.48, 0.483, 0.487), "machined", 1),
    "steel_dark": ((0.15, 0.155, 0.165), "machined", 1), "zinc": ((0.52, 0.5, 0.42), "machined", 1), "brass": ((.72, .50, .20), "machined", 1),
    "copper": ((.76, .37, .21), "machined", 1), "exhaust": ((0.36, 0.325, 0.29), "polished", 1), "exhaust_hot": ((.27, .215, .185), "cast", 1),
    "paint_black": ((.018, .018, .020), "painted", 0), "paint_grey": ((.21, .22, .23), "painted", 0), "paint_blue": ((.012, .085, .30), "painted", 0), "paint_sky": ((.012, .17, .56), "painted", 0), "paint_white": ((0.52, 0.52, 0.5), "painted", 0), "paint_red": ((.56, .012, .010), "painted", 0),
    "plastic": ((.016, .016, .018), "plastic", 0), "plastic_grey": ((.10, .105, .11), "plastic", 0), "plastic_green": ((.03, .16, .06), "plastic", 0),
    "rubber": ((.012, .012, .013), "rubber", 0), "loom": ((.010, .010, .011), "rubber", 0), "silicone": ((.018, .07, .22), "rubber", 0),
    "yellow": ((.75, .47, .02), "plastic", 0), "red": ((.42, .018, .012), "plastic", 0), "label": ((0.55, 0.55, 0.52), "painted", 0),
    "cast_light": ((0.45, 0.453, 0.457), "cast", 1), "cast_black": ((0.062, 0.063, 0.067), "cast", 1), "zinc_blue": ((0.36, 0.43, 0.49), "machined", 1),
    "zinc_yellow": ((0.46, 0.4, 0.2), "machined", 1), "polished": ((0.5, 0.485, 0.46), "polished", 1), "red_cloth": ((.16, .018, .020), "rubber", 0), "gunmetal": ((.24, .235, .23), "machined", 1), "wrap_blue": ((.23, .31, .60), "plastic", 0), "hose_red": ((.19, .030, .018), "rubber", 0),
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
        if name in ("paint_red", "paint_blue", "paint_sky", "paint_black"):                       # lacquer over the colour (KHR_materials_clearcoat)
            b.inputs["Coat Weight"].default_value, b.inputs["Coat Roughness"].default_value = .45, .22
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


HEAT = {"exhaust": 1.0, "exhaust_hot": .55, "polished": .5}        # how strongly hot steel shows its annealing colours
TINT = np.array([(1, 1, 1), (1, .90, .72), (.93, .74, .52), (.78, .62, .66), (.62, .70, .90), (.90, .92, .96)])


def heat_tint(p, strength):
    """Straw, bronze, violet, blue: bands that wander along the pipe, as heat leaves them on stainless steel."""
    t = .5 + .30 * np.sin(p @ (31, 23, 17) + 1.3) + .16 * np.sin(p @ (-47, 38, 61)) + .07 * np.sin(p @ (140, -120, 90))
    t = np.clip(t, 0, 1) * (len(TINT) - 1)
    i = np.minimum(t.astype(int), len(TINT) - 2)
    c = TINT[i] + (TINT[i + 1] - TINT[i]) * (t - i)[:, None]
    return 1 - strength * (1 - c)


def bake_occlusion(objects, rays=40, reach=0.08, floor=.20, seed=3, lift=6e-4):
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
        val = np.round(np.clip(val, floor, 1) * 40) / 40      # finer steps showed no difference, coarser ones showed as blotches on smooth castings
        col = me.color_attributes.new("Col", "BYTE_COLOR", "POINT")
        rgba = np.repeat(val[:, None], 4, 1)
        if ob.name.split("__")[-1].split(".")[0] in HEAT:
            rgba[:, :3] *= heat_tint(np.array([mw @ v.co for v in me.vertices]), HEAT[ob.name.split("__")[-1].split(".")[0]])
        rgba[:, 3] = 1
        col.data.foreach_set("color", rgba.astype(np.float32).ravel())
        me.color_attributes.render_color_index = 0


