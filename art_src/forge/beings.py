"""Beings: building blocks for the fantasy legends (not animals): humanoid upper bodies to stand on any base
(centaurs, djinn, titans, queens), mask faces, vortex tails, orbiting things, feathered and membrane wings.

All face -y, z up. Functions take the Creature C and return useful points; clay functions add lumps to a Clay.
"""
import math
from mathutils import Vector as V, Matrix
from . import fx
from .sculpt import Clay, recolor, smoothstep


def upper_body(C, cl, waist, height=0.7, width=1.0, arms=2, parent="hips", group="skin", bulk=1.0, prefix="",
               reach=None, head=True):
    """Humanoid upper body rising from `waist` (x, y, z): bones <prefix>torso, tchest, tneck, thead and
    arm/forearm pairs (arms=4 adds a lower pair: arm2/forearm2), clay lumps for chest, shoulders, arms, neck and
    (head=True) a skull. Spine/neck/head/arms are registered on C. Returns anchors: chest, neck, head (centre),
    face (front of the head), shoulders {L, R}, hands {L, R[, L2, R2]}, head_r."""
    w = V(waist)
    h, k, b = height, width, bulk
    p = prefix
    chest_z, neck_z, head_z = w.z + h * 0.62, w.z + h * 0.86, w.z + h * 1.06
    C.bone(p + "torso", tuple(w), (w.x, w.y - 0.01, w.z + h * 0.42), parent)
    C.bone(p + "tchest", (w.x, w.y - 0.01, w.z + h * 0.42), (w.x, w.y - 0.02, neck_z), p + "torso")
    C.bone(p + "tneck", (w.x, w.y - 0.02, neck_z), (w.x, w.y - 0.03, neck_z + h * 0.1), p + "tchest")
    C.bone(p + "thead", (w.x, w.y - 0.03, neck_z + h * 0.1), (w.x, w.y - 0.03, head_z + h * 0.22), p + "tneck")
    C.spine = C.spine + [p + "torso", p + "tchest"] if C.spine else [p + "torso", p + "tchest"]
    C.neck, C.head = [p + "tneck"], p + "thead"
    sh_x, sh_z = 0.26 * h * k * b + 0.04, chest_z + h * 0.16
    cl.add((w.x, w.y, w.z + h * 0.12), (0.17 * h * k * b + 0.04, 0.13 * h * b + 0.03, 0.14 * h), group=group)
    cl.add((w.x, w.y - 0.01, chest_z), (0.27 * h * k * b + 0.03, 0.18 * h * b + 0.02, 0.2 * h), group=group)
    cl.mirror((w.x + sh_x * 0.85, w.y, sh_z), (0.11 * h * b + 0.02, 0.11 * h * b + 0.02, 0.1 * h * b + 0.02),
              group=group)
    cl.chain([(w.x, w.y - 0.02, neck_z - 0.02), (w.x, w.y - 0.03, neck_z + h * 0.12)], [0.07 * h + 0.02,
                                                                                        0.06 * h + 0.02], group=group)
    head_r = 0.13 * h + 0.03
    hc = V((w.x, w.y - 0.04, head_z))
    if head:
        cl.add(tuple(hc), (head_r * 0.9, head_r, head_r * 1.1), group=group)
        cl.add(tuple(hc + V((0, -head_r * 0.55, -head_r * 0.55))), (head_r * 0.55, head_r * 0.5, head_r * 0.45),
               group=group)
    A = dict(chest=(w.x, w.y - 0.2 * h, chest_z), neck=(w.x, w.y, neck_z), head=tuple(hc),
             face=tuple(hc + V((0, -head_r, 0))), head_r=head_r, shoulders={}, hands={})
    pairs = [("", 0.0)] + ([("2", -0.24 * h)] if arms >= 4 else [])
    for sfx, dz in pairs:
        for side, sx in (("L", -1), ("R", 1)):
            sh = V((w.x + sh_x * sx, w.y, sh_z + dz))
            if reach and side in reach:
                hd = V(reach[side]) if not sfx else V(reach[side]) + V((0.05 * sx, 0.05, -0.2 * h))
            else:
                hd = sh + V((0.12 * sx * h, -0.2 * h, -0.55 * h))
            el = (sh + hd) / 2 + V((0.08 * sx * h, 0.1 * h, 0.0))
            up = C.bone(f"{p}arm{sfx}.{side}", tuple(sh), tuple(el), p + "tchest")
            lo = C.bone(f"{p}forearm{sfx}.{side}", tuple(el), tuple(hd), up)
            if not sfx:
                C.arms.append((up, lo, side))
            cl.chain([tuple(sh), tuple(el)], [0.07 * h * b + 0.015, 0.055 * h * b + 0.012], group=group)
            cl.chain([tuple(el), tuple(hd)], [0.055 * h * b + 0.012, 0.045 * h * b + 0.01], group=group)
            cl.add(tuple(hd), (0.05 * h * b + 0.012, 0.06 * h * b + 0.012, 0.045 * h * b + 0.01), group=group)
            A["shoulders"][side + sfx] = tuple(sh)
            A["hands"][side + sfx] = tuple(hd)
            A.setdefault("elbows", {})[side + sfx] = tuple(el)
    return A


def mask(C, name, face, r, color, bone, ao=0.5, brow=0.6, mouth=True):
    """A stylised mask face (death-mask, porcelain, carved ice...) centred on the head front `face` with radius r:
    forehead, brow ridges, nose, cheekbones, lips, chin and eye sockets. Returns (object, eye points [L, R])."""
    f = V(face)
    mk = Clay(C, name, res=r * 0.12)
    mk.add(tuple(f + V((0, r * 0.35, 0))), (r * 0.82, r * 0.55, r * 1.05), group="g")
    mk.add(tuple(f + V((0, r * 0.12, r * 0.55))), (r * 0.75, r * 0.35, r * 0.35), group="g")
    mk.mirror(tuple(f + V((r * 0.32, -r * 0.08, r * 0.3))), (r * 0.32, r * 0.14, r * 0.1 * brow + 0.002),
              rot=(0, 0, -10), group="g")
    mk.chain([tuple(f + V((0, -r * 0.12, r * 0.18))), tuple(f + V((0, -r * 0.28, -r * 0.25)))],
             [r * 0.13, r * 0.19], group="g")
    mk.mirror(tuple(f + V((r * 0.48, r * 0.05, -r * 0.1))), (r * 0.28, r * 0.2, r * 0.24), group="g")
    if mouth:
        mk.add(tuple(f + V((0, -r * 0.1, -r * 0.58))), (r * 0.3, r * 0.13, r * 0.09), group="g")
        mk.add(tuple(f + V((0, -r * 0.08, -r * 0.72))), (r * 0.26, r * 0.12, r * 0.08), group="g")
    mk.add(tuple(f + V((0, r * 0.05, -r * 0.95))), (r * 0.32, r * 0.25, r * 0.25), group="g")
    eyes = [f + V((r * 0.32 * sx, -r * 0.05, r * 0.05)) for sx in (-1, 1)]
    for e in eyes:
        mk.add(tuple(e), (r * 0.2, r * 0.13, r * 0.1), group="g", neg=True, stiff=1.5)
    ob = mk.build({"g": color}, voxel=r * 0.045, relax=2, budget=3000, ao=ao, bone=bone)
    C.auto_weight.discard(ob.name)
    return ob, [tuple(e) for e in eyes]


def vortex(C, name, top, bottom, r_top, r_bottom, n, stops, bones, glow=0.15, turns=0.7, thick=0.06, spin=1):
    """A whirl of tongues spiralling from a ring at `top` down to `bottom` (sand tails, smoke skirts, blizzards)."""
    t0, b0 = V(top), V(bottom)
    for j in range(n):
        a0 = 2 * math.pi * j / n
        pts = []
        for s in range(8):
            t = s / 7
            a = a0 + spin * t * math.pi * 2 * turns
            r = r_top * (1 - t) + r_bottom * t + 0.04 * math.sin(t * math.pi)
            c = t0.lerp(b0, t)
            pts.append((c.x + math.cos(a) * r, c.y + math.sin(a) * r, c.z))
        fx.tongue(C, f"{name}{j}", pts, thick, stops=stops, glow=glow, allowed=bones)


def orbit(C, name, centre, parent, speed=1, axis='Z'):
    """An effects bone at `centre` that spins `speed` times per idle loop (rings, moons, shards, souls)."""
    c = V(centre)
    C.bone(name, tuple(c), tuple(c + V((0, 0, 0.25))), parent, fx=True)
    C.extra_idle.append(lambda P, t: P.r(name, axis, 360 * speed * t))
    return name


def ring_points(centre, rx, ry, n, z_wave=0.0, phase=0.0):
    c = V(centre)
    return [(c.x + math.cos(2 * math.pi * k / n + phase) * rx, c.y + math.sin(2 * math.pi * k / n + phase) * ry,
             c.z + z_wave * math.sin(2 * math.pi * k / n * 2 + phase)) for k in range(n)]


def membrane_wing(C, side, shoulder, span, up, sweep, m_bone, m_skin, parent, fingers=4, droop=0.5, r=0.035,
                  glow_skin=None):
    """Bat/dragon wing on one side (bones wing.S, wing2.S, fx): arm, finger bones and a membrane between them."""
    sx = -1 if side == "L" else 1
    sh = V(shoulder)
    el = sh + V((span * 0.42 * sx, sweep * 0.35, up))
    tip = sh + V((span * sx, sweep, up * 0.7))
    u = C.bone(f"wing.{side}", tuple(sh), tuple(el), parent, fx=True)
    lo = C.bone(f"wing2.{side}", tuple(el), tuple(tip), u, fx=True)
    C.wings.append((u, lo, side))
    C.tube(f"WingArm{side}", [sh, (sh + el) / 2 + V((0, 0, 0.03)), el], [r * 1.3, r, r * 0.8], m_bone, u)
    C.tube(f"WingHand{side}", [el, (el + tip) / 2, tip], [r * 0.8, r * 0.6, 0.01], m_bone, lo)
    tips = [tip]
    for k in range(1, fingers):
        a = k / fingers
        ft = el + V((span * (0.55 - 0.13 * k) * sx, sweep + 0.22 * k, -droop * (0.5 + 0.6 * a)))
        C.tube(f"WingFinger{side}{k}", [el, (el + ft) / 2, ft], [r * 0.6, r * 0.45, 0.01], m_bone, lo)
        C.cone(f"WingClaw{side}{k}", tuple(ft), tuple(ft + (ft - el).normalized() * 0.06), 0.012, m_bone, lo, segs=4)
        tips.append(ft)
    outline = [tuple(sh), tuple(el)] + [tuple(p) for p in tips] + [tuple(sh + V((0.05 * sx, sweep * 0.5, -droop)))]
    if sx < 0:
        outline = outline[::-1]
    C.membrane(f"Wing{side}", outline, m_skin, None, thick=0.02, allowed=[u, lo])
    return u, lo, tip


def feather_wing(C, side, shoulder, elbow, tip, fdir, stops_flight, stops_covert, normal=None, n=13, length=0.55,
                 width=0.07, parent="chest", glow=0.0, m_arm="gold"):
    """Feathered wing on one side (bones wing.S, wing2.S, fx) from shoulder via elbow to tip; fdir(t) gives the
    feather direction along the wing (t 0 shoulder .. 1 tip)."""
    sx = -1 if side == "L" else 1
    sh, el, tp = V(shoulder), V(elbow), V(tip)
    u = C.bone(f"wing.{side}", tuple(sh), tuple(el), parent, fx=True)
    lo = C.bone(f"wing2.{side}", tuple(el), tuple(tp), u, fx=True)
    C.wings.append((u, lo, side))
    C.tube(f"WingArm{side}", [sh, (sh + el) / 2 + V((0, 0, 0.03)), el], [0.05, 0.042, 0.034], m_arm, u)
    C.tube(f"WingHand{side}", [el, (el + tp) / 2 + V((0, 0, 0.02)), tp], [0.034, 0.028, 0.012], m_arm, lo)
    nrm = V(normal) if normal else (tp - sh).normalized().cross(V(fdir(0.5))).normalized()
    if not normal and nrm.x * sx < 0:
        nrm = -nrm

    def along(t):
        return sh.lerp(el, t / 0.4) if t < 0.4 else el.lerp(tp, (t - 0.4) / 0.6)
    for k in range(n):
        t = k / (n - 1)
        ln = length * (0.85 + 0.35 * smoothstep(0.3, 0.8, t) - 0.15 * smoothstep(0.9, 1.0, t))
        fx.feather(C, f"Fl{side}{k}", tuple(along(t)), tuple(V(fdir(t))), ln, width, tuple(nrm), stops_flight,
                   bone=u if t < 0.4 else lo, bend=0.04, glow=glow)
    for k in range(max(3, n - 3)):
        t = k / max(2, n - 4)
        fx.feather(C, f"Cov{side}{k}", tuple(along(t * 0.96) + nrm * 0.03), tuple(V(fdir(t))), length * 0.45,
                   width * 0.95, tuple(nrm), stops_covert, bone=u if t < 0.4 else lo, bend=0.03, glow=glow * 0.6)
    return u, lo


def disc(C, name, centre, r, facing, stops, bone, glow=0.9, rim=None):
    """A glowing disc (sun, moon, rune circle, portal) facing `facing`, painted from centre to rim with stops."""
    from .core import srgb
    c = V(centre)
    C.lathe(name, [(0.0, -0.02), (r * 0.5, -0.024), (r * 0.92, -0.02), (r, 0.0), (r * 0.92, 0.02), (0.0, 0.02)],
            fx.paint_mat("Fire"), bone, segs=36)
    ob = C.parts[-1][0]
    q = V((0, 0, 1)).rotation_difference(V(facing).normalized())
    ob.data.transform(Matrix.Translation(c) @ q.to_matrix().to_4x4())
    col = ob.data.color_attributes.new("Col", 'FLOAT_COLOR', 'POINT')
    for i, v in enumerate(ob.data.vertices):
        t = min(1.0, (v.co - c).length / r)
        cc = fx._ramp(stops, t)
        col.data[i].color = (cc.x, cc.y, cc.z, 1.0 - glow)
    if rim:
        C.lathe(name + "Rim", [(r * 1.02, -0.018), (r * 1.14, 0.0), (r * 1.02, 0.018)], rim, bone, segs=36)
        C.parts[-1][0].data.transform(Matrix.Translation(c) @ q.to_matrix().to_4x4())
    return ob
