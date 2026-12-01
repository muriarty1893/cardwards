"""Self-lit parts for forged creatures: flame tongues, glowing gradients.

A tongue is a tapered bent tube painted along its length (white-hot root -> orange -> red tip by default) in
vertex colours whose alpha carries the glow, so the game's toon shader lights it (see sculpt.glow).

    tongue(C, "Mane3", [(0, -0.5, 1.8), (0, -0.4, 2.0), (0, -0.2, 2.1)], 0.06, allowed=["neck", "neck2"])
"""
import math
import bpy
from mathutils import Vector as V
from .core import srgb

FIRE = [(0.0, "ffe27a"), (0.18, "ffa82a"), (0.55, "ff5a14"), (1.0, "b8141e")]


def paint_mat(name="Fx"):
    """Vertex-coloured, self-lit material (alpha holds 1 - glow; previewed as emission in Blender)."""
    full = name + "_paint"
    if full in bpy.data.materials:
        return bpy.data.materials[full]
    mat = bpy.data.materials.new(full)
    mat.use_nodes = True
    nt = mat.node_tree
    p = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    ca = nt.nodes.new("ShaderNodeVertexColor")
    ca.layer_name = "Col"
    nt.links.new(ca.outputs["Color"], p.inputs["Base Color"])
    nt.links.new(ca.outputs["Color"], p.inputs["Emission Color"])
    inv = nt.nodes.new("ShaderNodeMath")
    inv.operation = 'SUBTRACT'
    inv.inputs[0].default_value = 1.0
    nt.links.new(ca.outputs["Alpha"], inv.inputs[1])
    nt.links.new(inv.outputs[0], p.inputs["Emission Strength"])
    p.inputs["Roughness"].default_value = 0.8
    return mat


def _ramp(stops, t):
    t = max(0.0, min(1.0, t))
    for (t0, c0), (t1, c1) in zip(stops, stops[1:]):
        if t <= t1:
            u = (t - t0) / max(t1 - t0, 1e-6)
            return V(srgb(c0)).lerp(V(srgb(c1)), u)
    return V(srgb(stops[-1][1]))


def _param(p, pts, lens, total):
    """Arc-length parameter 0..1 of the polyline point nearest to p."""
    best, bt = 1e9, 0.0
    acc = 0.0
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]
        ab = b - a
        u = max(0.0, min(1.0, (p - a).dot(ab) / max(ab.length_squared, 1e-9)))
        d = (a + ab * u - p).length
        if d < best:
            best, bt = d, (acc + lens[i] * u) / total
        acc += lens[i]
    return bt


def paint_along(ob, pts, stops=FIRE, glow=1.0, shade=0.0):
    """Paints a part's vertex colours along a path (0 at pts[0], 1 at the end), self-lit by glow.
    shade darkens the side facing away from the path's bend (gives flames some body)."""
    pts = [V(p) for p in pts]
    lens = [(b - a).length for a, b in zip(pts, pts[1:])]
    total = max(sum(lens), 1e-6)
    me = ob.data
    attr = me.color_attributes.get("Col") or me.color_attributes.new("Col", 'FLOAT_COLOR', 'POINT')
    for i, v in enumerate(me.vertices):
        t = _param(v.co, pts, lens, total)
        c = _ramp(stops, t)
        k = 1.0 - shade * max(0.0, -v.normal.z)
        attr.data[i].color = (c.x * k, c.y * k, c.z * k, 1.0 - glow)
    me.color_attributes.active_color = attr


def tongue(C, name, pts, r, stops=FIRE, glow=1.0, bone=None, allowed=None, flat=1.0, res=3):
    """A flame tongue: a tube through pts swelling from the root to a belly a third of the way and drawn to a
    point at the tip, painted with the stops. flat < 1 squashes it sideways (x) into a blade of fire."""
    n = len(pts)
    radii = []
    for i in range(n):
        t = i / (n - 1)
        radii.append(r * (0.55 + 1.6 * t) if t < 0.3 else r * max(0.02, (1.0 - t) / 0.7 * 1.03))
    ob = C.tube(name, pts, radii, paint_mat("Fire"), bone, res=res, allowed=allowed, bevel=1)
    if flat != 1.0:
        c = sum((V(p) for p in pts), V()) / n
        for v in ob.data.vertices:
            v.co.x = c.x + (v.co.x - c.x) * flat
    paint_along(ob, pts, stops, glow)
    return ob


def curl(base, direction, length, lift=0.35, sway=0.0, steps=5):
    """Points for a licking flame: from base along direction, curling up (z) by lift, swaying in x."""
    b, d = V(base), V(direction).normalized()
    out = []
    for i in range(steps):
        t = i / (steps - 1)
        p = b + d * (length * t)
        p.z += lift * length * t * t
        p.x += sway * length * math.sin(t * math.pi * 1.3)
        out.append(tuple(p))
    return out


def sweep(base, up, back, length, flick=0.35, sway=0.0, steps=7):
    """Points for a streaming flame: rises from base along `up`, is swept along `back` (wind / motion) and
    flicks up again at the tip; sway bends it sideways (x) in an S."""
    b, u, k = V(base), V(up).normalized(), V(back).normalized()
    p0, p1 = b, b + u * length * 0.45
    p2 = b + k * length * 0.7 + u * length * 0.35
    p3 = b + k * length + u * length * (0.35 + flick)
    out = []
    for i in range(steps):
        t = i / (steps - 1)
        m = (1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t * t * p2 + t ** 3 * p3
        m.x += sway * length * math.sin(t * math.pi * 2)
        out.append(tuple(m))
    return out


def flatten(ob, pts, normal, k):
    """Squashes a tube part along `normal` (k = kept thickness, 0..1) about its centre line through pts:
    turns tongues into blades, feathers and leaves."""
    pts = [V(p) for p in pts]
    n = V(normal).normalized()
    for v in ob.data.vertices:
        best, q = 1e9, None
        for a, b in zip(pts, pts[1:]):
            ab = b - a
            u = max(0.0, min(1.0, (v.co - a).dot(ab) / max(ab.length_squared, 1e-9)))
            c = a + ab * u
            d = (v.co - c).length
            if d < best:
                best, q = d, c
        off = v.co - q
        v.co = q + off - n * off.dot(n) * (1.0 - k)


def feather(C, name, base, direction, length, width, normal, stops, bone=None, allowed=None, bend=0.08, glow=0.0):
    """A flat, pointed feather from base along direction, lying in the plane with `normal`, bending a little
    towards -normal along its length; painted base -> tip with stops."""
    b, d, n = V(base), V(direction).normalized(), V(normal).normalized()
    pts = [tuple(b + d * (length * t) - n * (bend * length * t * t)) for t in (0.0, 0.25, 0.5, 0.75, 1.0)]
    radii = [width * 0.35, width * 0.85, width, width * 0.8, width * 0.08]
    ob = C.tube(name, pts, radii, paint_mat("Fire"), bone, res=2, allowed=allowed, bevel=1)
    flatten(ob, pts, n, 0.18)
    paint_along(ob, pts, stops, glow)
    return ob


def stripes(a, b, n, soft=0.02):
    """Stops for paint_along: n alternating bands of colours a and b (candy canes, banded horns)."""
    out = []
    for k in range(n):
        t0, t1 = k / n, (k + 1) / n
        c = a if k % 2 == 0 else b
        out += [(t0 + (soft if k else 0.0), c), (t1 - soft, c)]
    return out


def star(C, name, c, r, m, bone=None, facing=(0, -1, 0), points=4, thick=0.3):
    """A little faceted star (sparkles, glints): a flat burst of `points` cones around c."""
    d = V(facing).normalized()
    q = V((0, 0, 1)).rotation_difference(d)
    C.ellipsoid(name, c, (r * 0.35, r * 0.35, r * 0.35), m, bone)
    for k in range(points):
        a = 2 * math.pi * k / points
        tip = V(c) + q @ V((math.cos(a) * r, math.sin(a) * r, 0))
        C.cone(f"{name}_{k}", c, tuple(tip), r * 0.28, m, bone, segs=4)


def ringlet(base, down, length, curl=0.12, turns=1.2, side=(1, 0, 0), steps=9):
    """Points for a hanging lock of hair that falls along `down` and winds into a curl at the end."""
    b, d, s = V(base), V(down).normalized(), V(side).normalized()
    w = d.cross(s).normalized()
    out = []
    for i in range(steps):
        t = i / (steps - 1)
        p = b + d * (length * (t if t < 0.6 else 0.6 + (t - 0.6) * 0.5))
        if t > 0.45:
            u = (t - 0.45) / 0.55
            a = u * turns * 2 * math.pi
            r = curl * u
            p += s * (math.sin(a) * r) + w * ((1 - math.cos(a)) * r)
        out.append(tuple(p))
    return out
