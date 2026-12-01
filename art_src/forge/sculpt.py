"""Clay: sculpted bodies for forged creatures.

Instead of gluing primitives together, a body is modelled from many overlapping soft volumes (metaball
ellipsoids, like clay lumps) that melt into one surface. The surface is voxel-remeshed so it is one clean
skin, relaxed, optionally given a fine surface texture, decimated to a game budget and painted with vertex
colours: a colour per clay group blended softly where groups meet, darker underneath and in creases
(baked ambient occlusion), lighter on top.

    clay = Clay(C, "Body")
    clay.add((0, 0, 1), (0.3, 0.4, 0.3), group="hide")
    clay.add((0, -0.2, 1.2), (0.1, 0.1, 0.1), rot=(20, 0, 0), group="belly", neg=True)   # carve
    body = clay.build(colors={"hide": "8a1a14", "belly": "ffb03a"})
The body is weighted to the skeleton by Blender's heat weighting when the creature is finished.
"""
import math
import bpy
import bmesh
from mathutils import Vector as V, Euler, Matrix
from .core import srgb

_HEX = {}        # palette of the creature being built: colours may be given by palette name

FIELD_K = 1.76   # metaball size per unit of visible radius (measured: threshold 0.6, stiffness 2)


class Clay:
    _n = 0

    def __init__(self, C, name="Body", res=0.035):
        self.C = C
        _HEX.clear()
        _HEX.update(getattr(C, "hexes", {}))
        self.name = name
        self.res = res
        self.els = []    # (center, radii, rot Euler, group, negative, stiffness)

    def add(self, c, r, rot=(0, 0, 0), group="base", neg=False, stiff=2.0):
        self.els.append((V(c), V(r), Euler(tuple(math.radians(a) for a in rot), 'XYZ'), group, neg, stiff))
        return self

    def mirror(self, c, r, rot=(0, 0, 0), group="base", neg=False, stiff=2.0):
        """Adds a left/right pair from a right-side (+x) element."""
        for sx in (-1, 1):
            self.add((c[0] * sx, c[1], c[2]), r, (rot[0], rot[1] * sx, rot[2] * sx), group, neg, stiff)
        return self

    def chain(self, pts, radii, group="base", rot=None, steps=3, stiff=2.0):
        """A run of lumps along points (necks, tails, limbs): radii given per point, interpolated between."""
        for i in range(len(pts) - 1):
            a, b = V(pts[i]), V(pts[i + 1])
            ra, rb = radii[i], radii[i + 1]
            ra = ra if isinstance(ra, (tuple, list)) else (ra, ra, ra)
            rb = rb if isinstance(rb, (tuple, list)) else (rb, rb, rb)
            d = b - a
            q = V((0, 0, 1)).rotation_difference(d.normalized()) if d.length > 1e-6 else None
            for s in range(steps + (1 if i == len(pts) - 2 else 0)):
                t = s / steps
                p = a.lerp(b, t)
                r = [ra[k] + (rb[k] - ra[k]) * t for k in range(3)]
                # stretch each lump a little along the run so they overlap smoothly
                seg = d.length / steps
                e = q.to_euler() if q else Euler()
                self.els.append((p, V((r[0], r[1], max(r[2], seg * 0.8))), e, group, False, stiff))
        return self

    # ------------------------------------------------------------------ build
    def build(self, colors, voxel=0.018, relax=6, budget=9000, texture=None, ao=0.55, top_light=0.18,
              under_dark=0.22, bone=None, allowed=None):
        C = self.C
        Clay._n += 1
        fam = f"Clay{Clay._n}"
        mb = bpy.data.metaballs.new(fam)
        mb.resolution = self.res
        mb.render_resolution = self.res
        mb.threshold = 0.6
        for (c, r, rot, g, neg, stiff) in self.els:
            el = mb.elements.new(type='ELLIPSOID')
            el.co = c
            el.radius = 1.0
            el.size_x, el.size_y, el.size_z = (r.x * FIELD_K, r.y * FIELD_K, r.z * FIELD_K)
            el.rotation = rot.to_quaternion()
            el.stiffness = stiff
            el.use_negative = neg
        ob = bpy.data.objects.new(fam, mb)
        C.scene.collection.objects.link(ob)
        dg = bpy.context.evaluated_depsgraph_get()
        me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
        bpy.data.objects.remove(ob, do_unlink=True)
        bpy.data.metaballs.remove(mb)
        tmp = bpy.data.objects.new(self.name + "_tmp", me)
        C.scene.collection.objects.link(tmp)
        rm = tmp.modifiers.new("Remesh", 'REMESH')
        rm.mode = 'VOXEL'
        rm.voxel_size = voxel
        rm.use_smooth_shade = True
        if relax:
            sm = tmp.modifiers.new("Relax", 'LAPLACIANSMOOTH')
            sm.lambda_factor = 0.6
            sm.iterations = relax
            sm.use_volume_preserve = True
        if texture:
            tex = bpy.data.textures.new(self.name + "_tex", texture.get("type", 'VORONOI'))
            if hasattr(tex, "noise_scale"):
                tex.noise_scale = texture.get("scale", 0.05)
            dp = tmp.modifiers.new("Detail", 'DISPLACE')
            dp.texture = tex
            dp.strength = texture.get("strength", 0.01)
            dp.mid_level = 0.5
        budget = int(budget * getattr(C, "budget_scale", 1.0))
        dc = tmp.modifiers.new("Budget", 'DECIMATE')
        dg = bpy.context.evaluated_depsgraph_get()
        n = len(tmp.evaluated_get(dg).data.polygons)
        dc.ratio = min(1.0, budget / max(n, 1))
        dg = bpy.context.evaluated_depsgraph_get()
        me2 = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg))
        bpy.data.objects.remove(tmp, do_unlink=True)
        bpy.data.meshes.remove(me)
        me2.name = self.name
        for f in me2.polygons:
            f.use_smooth = True
        body = C._link(self.name, me2, None, bone, True, allowed)
        C.auto_weight.add(self.name)
        self.paint(body, colors, ao, top_light, under_dark)
        return body

    # ------------------------------------------------------------------ colour
    def _field(self, p, el):
        c, r, rot, g, neg, stiff = el
        q = rot.to_matrix().inverted() @ (p - c)
        d = math.sqrt((q.x / r.x) ** 2 + (q.y / r.y) ** 2 + (q.z / r.z) ** 2)
        return max(0.0, 1.6 - d) ** 3

    def paint(self, ob, colors, ao, top_light, under_dark):
        """Vertex colours: blended group colours, lit from above, darkened below and in the creases."""
        me = ob.data
        lin = {g: V(srgb(_HEX.get(h, h))) for g, h in colors.items()}
        default = next(iter(lin.values()))
        groups = [e for e in self.els if not e[4]]
        cols = []
        for v in me.vertices:
            acc, tot = V((0, 0, 0)), 0.0
            for el in groups:
                w = self._field(v.co, el)
                if w > 0:
                    acc += lin.get(el[3], default) * w
                    tot += w
            col = acc / tot if tot > 0 else default.copy()
            cols.append(col)
        occ = self._occlusion(ob) if ao else [1.0] * len(cols)
        attr = me.color_attributes.new("Col", 'FLOAT_COLOR', 'POINT')
        shade = me.attributes.new("Shade", 'FLOAT', 'POINT')
        for i, col in enumerate(cols):
            nz = me.vertices[i].normal.z
            k = (1.0 - ao * (1.0 - occ[i])) * (1.0 + top_light * max(0.0, nz) - under_dark * max(0.0, -nz))
            shade.data[i].value = k
            attr.data[i].color = (col.x * k, col.y * k, col.z * k, 1.0)
        me.color_attributes.active_color = attr
        mat = bpy.data.materials.new(self.name + "_paint")
        mat.use_nodes = True
        nt = mat.node_tree
        p = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
        ca = nt.nodes.new("ShaderNodeVertexColor")
        ca.layer_name = "Col"
        nt.links.new(ca.outputs["Color"], p.inputs["Base Color"])
        # glow mask (1 - vertex alpha) lights the colour itself; export swaps this for an alpha link
        nt.links.new(ca.outputs["Color"], p.inputs["Emission Color"])
        inv = nt.nodes.new("ShaderNodeMath")
        inv.operation = 'SUBTRACT'
        inv.inputs[0].default_value = 1.0
        nt.links.new(ca.outputs["Alpha"], inv.inputs[1])
        nt.links.new(inv.outputs[0], p.inputs["Emission Strength"])
        p.inputs["Roughness"].default_value = 0.7
        me.materials.clear()
        me.materials.append(mat)

    def _occlusion(self, ob, rays=14, dist=0.35):
        """Cheap ambient occlusion per vertex: fraction of short hemisphere rays that escape the body."""
        from mathutils.bvhtree import BVHTree
        bvh = BVHTree.FromObject(ob, bpy.context.evaluated_depsgraph_get())
        dirs = []
        golden = math.pi * (3 - math.sqrt(5))
        for i in range(rays):
            z = 1 - (i + 0.5) / rays
            r = math.sqrt(max(0.0, 1 - z * z))
            a = golden * i
            dirs.append(V((math.cos(a) * r, math.sin(a) * r, z)))
        out = []
        for v in ob.data.vertices:
            n = v.normal
            q = V((0, 0, 1)).rotation_difference(n)
            o = v.co + n * 0.004
            free = 0
            for d in dirs:
                hit = bvh.ray_cast(o, q @ d, dist)
                if hit[0] is None:
                    free += 1
            out.append(free / rays)
        # soften
        return out


def recolor(ob, fn, hexcol, soft=True):
    """Blends a colour into a painted body where fn(position, normal) gives a weight 0..1 (bellies, stripes,
    markings), keeping the body's baked light and occlusion."""
    me = ob.data
    attr = me.color_attributes["Col"]
    shade = me.attributes["Shade"]
    c = V(srgb(_HEX.get(hexcol, hexcol)))
    for i, v in enumerate(me.vertices):
        w = max(0.0, min(1.0, fn(v.co, v.normal)))
        if w <= 0:
            continue
        old = V(attr.data[i].color[:3])
        mix = old.lerp(c * shade.data[i].value, w)
        attr.data[i].color = (mix.x, mix.y, mix.z, 1.0)


def smoothstep(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def _h3(i, j, k, s):
    n = (i * 73856093) ^ (j * 19349663) ^ (k * 83492791) ^ (s * 2654435761)
    n = (n ^ (n >> 13)) * 1274126177 & 0xFFFFFFFF
    return (n & 0xFFFF) / 65535.0


def cracks(p, scale=0.12, width=0.18, seed=1):
    """0..1 weight along a web of thin cracks (cell borders of 3D Voronoi cells about `scale` across): magma
    veins, ice fractures, stone seams. width is the crack thickness as a fraction of a cell."""
    q = V((p.x / scale, p.y / scale, p.z / scale))
    ci, cj, ck = math.floor(q.x), math.floor(q.y), math.floor(q.z)
    d1 = d2 = 9.0
    for i in range(ci - 1, ci + 2):
        for j in range(cj - 1, cj + 2):
            for k in range(ck - 1, ck + 2):
                f = V((i + _h3(i, j, k, seed), j + _h3(i, j, k, seed + 7), k + _h3(i, j, k, seed + 13)))
                d = (f - q).length
                if d < d1:
                    d1, d2 = d, d1
                elif d < d2:
                    d2 = d
    return smoothstep(width, 0.0, d2 - d1)


def crease(ob, hexcol, lo=0.6, hi=0.85, strength=1.0, fn=None):
    """Colours the body's creases and seams (where the baked occlusion is darkest) - lava between rock
    plates, moss in the folds. Unlike recolor, the colour is laid on unshaded so it glows. fn(p, n) can
    limit where it applies."""
    me = ob.data
    attr = me.color_attributes["Col"]
    shade = me.attributes["Shade"]
    c = V(srgb(_HEX.get(hexcol, hexcol)))
    for i, v in enumerate(me.vertices):
        w = smoothstep(hi, lo, shade.data[i].value) * strength
        if fn:
            w *= max(0.0, min(1.0, fn(v.co, v.normal)))
        if w <= 0:
            continue
        old = V(attr.data[i].color[:3])
        mix = old.lerp(c, min(1.0, w))
        attr.data[i].color = (mix.x, mix.y, mix.z, 1.0)


def glow(ob, fn, hexcol=None, strength=1.0):
    """Self-lit markings on a painted body (lava veins, runes, glowing eyes): where fn(p, n) gives a weight
    0..1 the vertex alpha holds the glow (the game lights the colour by 1 - alpha) and, with hexcol, that
    colour is laid on unshaded."""
    me = ob.data
    attr = me.color_attributes["Col"]
    c = V(srgb(_HEX.get(hexcol, hexcol))) if hexcol else None
    for i, v in enumerate(me.vertices):
        w = max(0.0, min(1.0, fn(v.co, v.normal))) * strength
        if w <= 0:
            continue
        r, g, b, a = attr.data[i].color
        if c is not None:
            m = V((r, g, b)).lerp(c, min(1.0, w))
            r, g, b = m.x, m.y, m.z
        attr.data[i].color = (r, g, b, min(a, 1.0 - min(1.0, w)))


def glow_crease(ob, hexcol, lo=0.6, hi=0.85, strength=1.0, fn=None):
    """Like crease, but the seams also glow (lava between muscles and plates)."""
    me = ob.data
    attr = me.color_attributes["Col"]
    shade = me.attributes["Shade"]
    c = V(srgb(_HEX.get(hexcol, hexcol)))
    for i, v in enumerate(me.vertices):
        w = smoothstep(hi, lo, shade.data[i].value) * strength
        if fn:
            w *= max(0.0, min(1.0, fn(v.co, v.normal)))
        if w <= 0:
            continue
        w = min(1.0, w)
        r, g, b, a = attr.data[i].color
        m = V((r, g, b)).lerp(c, w)
        attr.data[i].color = (m.x, m.y, m.z, min(a, 1.0 - w))


def noise3(p, scale=0.2, seed=0):
    """Smooth value noise 0..1 at point p (cells `scale` across)."""
    q = V((p.x / scale, p.y / scale, p.z / scale))
    i, j, k = math.floor(q.x), math.floor(q.y), math.floor(q.z)
    fx, fy, fz = q.x - i, q.y - j, q.z - k
    fx, fy, fz = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy), fz * fz * (3 - 2 * fz)

    def h(a, b, c):
        return _h3(a, b, c, seed)
    x00 = h(i, j, k) + (h(i + 1, j, k) - h(i, j, k)) * fx
    x10 = h(i, j + 1, k) + (h(i + 1, j + 1, k) - h(i, j + 1, k)) * fx
    x01 = h(i, j, k + 1) + (h(i + 1, j, k + 1) - h(i, j, k + 1)) * fx
    x11 = h(i, j + 1, k + 1) + (h(i + 1, j + 1, k + 1) - h(i, j + 1, k + 1)) * fx
    y0 = x00 + (x10 - x00) * fy
    y1 = x01 + (x11 - x01) * fy
    return y0 + (y1 - y0) * fz


def fbm(p, scale=0.2, seed=0, octaves=3):
    """Layered noise 0..1 (clouds, nebulae, mottling)."""
    t, amp, tot = 0.0, 1.0, 0.0
    for o in range(octaves):
        t += noise3(p, scale / (2 ** o), seed + o * 31) * amp
        tot += amp
        amp *= 0.5
    return t / tot


def shatter(C, ob, cell=0.17, gap=0.014, thick=0.04, lift=0.012, seed=1, rim="ff7a1a", core_budget=5000,
            keep=None, jitter=0.0, edge=None):
    """Elemental bodies: breaks a painted Clay body into separate plates (3D Voronoi cells about `cell` across)
    floating over a core. Each plate shrinks towards its own centre (leaving `gap`), rises by `lift` and gets
    `thick`ness inwards; its inner side and edges are painted `rim` and glow, so light pours out of the cracks.
    The original body stays underneath as the core (decimated to core_budget faces) for the recipe to paint
    (molten, starry...). keep(p) -> True leaves a face out of the plates (bare core there).
    Plates are rigid-ish pieces weighted by distance to the bones. Returns the plates object."""
    from .core import srgb as _srgb
    me = ob.data
    bm = bmesh.new()
    bm.from_mesh(me)
    col = bm.verts.layers.float_color.get("Col")
    if keep:
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if keep(f.calc_center_median())], context='FACES')

    def cell_of(p):
        q = V((p.x / cell, p.y / cell, p.z / cell))
        ci, cj, ck = math.floor(q.x), math.floor(q.y), math.floor(q.z)
        best, bc = 9.0, None
        for i in range(ci - 1, ci + 2):
            for j in range(cj - 1, cj + 2):
                for k in range(ck - 1, ck + 2):
                    f = V((i + _h3(i, j, k, seed), j + _h3(i, j, k, seed + 7), k + _h3(i, j, k, seed + 13)))
                    d = (f - q).length
                    if d < best:
                        best, bc = d, (i, j, k)
        return bc
    fcell = {f.index: cell_of(f.calc_center_median()) for f in bm.faces}
    cut = [e for e in bm.edges if len(e.link_faces) == 2
           and fcell[e.link_faces[0].index] != fcell[e.link_faces[1].index]]
    bmesh.ops.split_edges(bm, edges=cut)
    bm.verts.ensure_lookup_table()
    # islands of faces sharing vertices
    parent = list(range(len(bm.verts)))

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    for f in bm.faces:
        vs = [v.index for v in f.verts]
        for v in vs[1:]:
            ra, rb = find(vs[0]), find(v)
            if ra != rb:
                parent[ra] = rb
    groups = {}
    for v in bm.verts:
        groups.setdefault(find(v.index), []).append(v)
    for gi, vs in enumerate(groups.values()):
        c = sum((v.co for v in vs), V()) / len(vs)
        n = sum((v.normal for v in vs), V())
        n = n.normalized() if n.length > 1e-6 else V((0, 0, 1))
        lf = lift * (1.0 + jitter * (2 * _h3(gi, 3, 7, seed) - 1))      # some slabs float further out
        for v in vs:
            d = c - v.co
            v.co += (d.normalized() * min(gap, d.length * 0.5) if d.length > 1e-6 else V()) + n * lf
    n_outer = len(bm.verts)
    bmesh.ops.solidify(bm, geom=list(bm.faces), thickness=thick)
    bm.verts.ensure_lookup_table()
    rc = V(_srgb(rim))
    if col:
        for v in bm.verts[n_outer:]:
            v[col] = (rc.x, rc.y, rc.z, 0.0)
        # outer edges of each plate: darkened (edge colour) so the slabs read as solid pieces
        if edge:
            ec = V(_srgb(edge))
            for v in bm.verts[:n_outer]:
                if v.is_boundary:
                    r, g, b, a = v[col]
                    m = V((r, g, b)).lerp(ec, 0.7)
                    v[col] = (m.x, m.y, m.z, 1.0)
    me2 = bpy.data.meshes.new(ob.name + "Plates")
    bm.to_mesh(me2)
    bm.free()
    for mat in me.materials:
        me2.materials.append(mat)
    for f in me2.polygons:
        f.use_smooth = True
    plates = C._link(ob.name + "Plates", me2, None, None, True, None)
    # the core underneath needs far fewer faces
    dc = ob.modifiers.new("Core", 'DECIMATE')
    dc.ratio = min(1.0, core_budget / max(len(me.polygons), 1))
    dg = bpy.context.evaluated_depsgraph_get()
    me3 = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    ob.modifiers.clear()
    old = ob.data
    ob.data = me3
    for f in me3.polygons:
        f.use_smooth = True
    bpy.data.meshes.remove(old)
    return plates
