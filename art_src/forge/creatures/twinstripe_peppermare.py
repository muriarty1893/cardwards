"""Twinstripe Peppermare (Candy Hills, 5, legend): a two-headed peppermint warmare: everything she does, she
does twice. Sculpted on the shared warhorse (forge/steed.py) with twin necks splaying from one great chest:
a snow-white coat wound with twin candy-cane stripes that spiral down the legs, two heads crowned with
curling ram horns striped red and white, eyes glowing mint, manes and a tail of cold mint fire, a peppermint
medallion on the breast strap and a wrapped-candy saddle, and two peppermints orbiting her like moons."""
import math
import random
from mathutils import Vector as V
from forge import steed, fx
from forge.sculpt import recolor, smoothstep, shatter, glow, fbm
from forge.steed import head_point, FACE_TILT

MINT = [(0.0, "e8fff6"), (0.25, "8af8d0"), (0.6, "2ad8a0"), (1.0, "108a6a")]
HEADS = ((-0.15, -24.0), (0.15, 24.0))


def twin(u):
    """Twin stripes: two bands close together in every repeat of u."""
    f = u - math.floor(u)
    return max(smoothstep(0.025, 0.0, abs(f - 0.1) - 0.065), smoothstep(0.025, 0.0, abs(f - 0.32) - 0.045))


def stripes(legs):
    def fn(p, n):
        if p.z < 0.62:
            c = min((V(leg) for leg in legs), key=lambda q: (q.x - p.x) ** 2 + (q.y - p.y) ** 2)
            a = math.atan2(p.y - c.y, p.x - c.x) / (2 * math.pi)
            return twin(p.z * 2.6 + a) * smoothstep(0.1, 0.16, p.z)
        return twin((p.z * 0.7 - p.y * 0.7) * 2.0)
    return fn


def swirl(C, name, c, r, bone, facing):
    """A peppermint candy: white disc with red swirl arms, laid flat facing `facing`."""
    d = V(facing).normalized()
    q = V((0, 0, 1)).rotation_difference(d)
    C.ellipsoid(name, c, (r, r, r * 0.32), "white", bone, rot=tuple(math.degrees(a) for a in q.to_euler()))
    for k in range(5):
        a0 = k * 2 * math.pi / 5
        pts = []
        for s in range(6):
            t = s / 5
            ang = a0 + t * 1.7
            loc = V((math.cos(ang) * r * (0.12 + 0.76 * t), math.sin(ang) * r * (0.12 + 0.76 * t), r * 0.3))
            pts.append(tuple(V(c) + q @ loc))
        C.tube(f"{name}Arm{k}", pts, [r * 0.1, r * 0.14, r * 0.16, r * 0.15, r * 0.12, r * 0.05], "red", bone, res=3,
               bevel=1)


def ram_horn(base, mx, r0=0.15, turns=1.15, steps=22):
    """Points of a ram horn curling up, back, down and forward round the side of the head."""
    b = V(base)
    U, W = V((0, 0, 1)), V((0, 1, 0))
    c = b + W * r0
    out = []
    for i in range(steps):
        t = i / (steps - 1)
        a = -math.pi / 2 + t * turns * 2 * math.pi
        r = r0 * (1.0 - 0.55 * t)
        p = c + U * (r * math.cos(a)) + W * (r * math.sin(a)) + V((mx * (0.03 + 0.2 * t), 0, 0))
        out.append(tuple(p))
    return out


def build(C):
    C.palette(red="e8142c", white="fff8f8", ear="fff4f4", strap="e8142c", hoof="e8142c")
    C.mat("eye", "6affd0", glow=1.0)
    C.mat("gem", "5af0c0", glow=0.6)
    C.lean = True
    C.plan, C.attack = "quad", "ram"
    body, A = steed.warhorse(C, {"hide": "fff8f8", "muzzle": "ffe4e8", "feather": "fff8f8", "belly": "f0e4ec"},
                             slim=0.94, heads=HEADS, budget=7000)
    recolor(body, lambda p, n: smoothstep(0.5, 1.0, n.z) * 0.4, "ffffff")
    recolor(body, lambda p, n: smoothstep(0.0, -0.8, n.z) * 0.25, "d8e8f0")
    feet = [V(A["legs"][s][t][2]) for s in ("L", "R") for t in ("f", "b")]
    recolor(body, stripes(feet), "e8142c")
    # a golem of hard-candy slabs over a glowing mint core
    plates = shatter(C, body, cell=0.24, gap=0.012, thick=0.05, lift=0.035, seed=6, rim="5af0c0", core_budget=4000,
                     jitter=0.6, edge="c8b8c0")
    glow(body, lambda p, n: 1.0, "2ad8a0")
    glow(body, lambda p, n: smoothstep(0.5, 0.72, fbm(p, 0.18, 2)), "c8fff0")
    for side, sx in (("L", -1), ("R", 1)):                      # peppermint joints
        for tag, at, bone in (("sh", A["legs"][side]["f"][0], "leg_f." + side), ("kn", A["legs"][side]["f"][1],
                              "shin_f." + side), ("hk", A["legs"][side]["b"][1], "shin_b." + side),
                              ("hp", A["legs"][side]["b"][0], "leg_b." + side)):
            c = V(at) + V((0.07 * sx if tag in ("kn", "hk") else 0.13 * sx, 0, 0))
            swirl(C, f"Joint{tag}{side}", tuple(c), 0.07 if tag in ("kn", "hk") else 0.11, bone, (sx, 0, 0))
    rnd = random.Random(5)

    # the second head breathes and looks around on its own
    def other_head(P, t):
        P.r("neckB", 'X', 2.5 * math.cos(2 * math.pi * t + 1.5))
        P.r("headB", 'Z', -8 * math.sin(2 * math.pi * t + 2.6))
        P.r("headB", 'X', 4 * math.sin(4 * math.pi * t + 0.7))
    C.extra_idle.append(other_head)

    for h, H in enumerate(A["heads"]):
        hp, T, yaw, sfx = H["hp"], H["T"], H["yaw"], H["sfx"]
        # ---- cold mint fire along each crest
        crest = H["crest"]
        for i in range(len(crest) - 1):
            for j in range(3):
                p = V(crest[i]).lerp(V(crest[i + 1]), j / 3)
                side = -1 if h == 0 else 1
                ln = rnd.uniform(0.36, 0.52) * (1.0 if i > 0 else 0.8)
                fx.tongue(C, f"Mane{h}{i}{j}", fx.sweep((p.x + 0.02 * side, p.y + 0.02, p.z - 0.05),
                                                        (0.4 * side, -0.1, 1.0), (0.6 * side, 1.0, 0.0), ln,
                                                        flick=0.35, sway=0.06 * side),
                          rnd.uniform(0.05, 0.065), stops=MINT, glow=0.35,
                          allowed=["neck" + sfx, "neck2" + sfx] if i > 0 else ["neck2" + sfx, "head" + sfx])
        # ---- head: ears, glowing eyes, ram horns striped like candy canes, brow peppermint, bridle
        for mx in (-1, 1):
            C.cone(f"Ear{h}{mx}", hp(0.06 * mx, 0.03, 0.0), hp(0.09 * mx, -0.13, 0.12), 0.036, "ear", "head" + sfx,
                   segs=8, smooth=True)
            e = head_point(0.11 * mx * 0.97, 0.15, 0.035)
            C.ellipsoid(f"Eye{h}{mx}", T(e), (0.022, 0.036, 0.02), "eye", "head" + sfx,
                        rot=(FACE_TILT - 75, 0, 28 * mx + yaw))
            pts = [T(p) for p in ram_horn(head_point(0.09 * mx, 0.0, 0.06), mx)]
            hr = C.tube(f"Horn{h}{mx}", pts, [0.062 * (1 - 0.8 * (i / 21)) + 0.005 for i in range(22)],
                        fx.paint_mat("Cane"), "head" + sfx, res=3, bevel=2)
            fx.paint_along(hr, pts, fx.stripes("e8142c", "fff8f8", 14, soft=0.012), glow=0.0)
        swirl(C, f"BrowSwirl{h}", hp(0, 0.16, 0.11), 0.05, "head" + sfx,
              tuple(V(T(head_point(0, 0.16, 1.0))) - V(T(head_point(0, 0.16, 0.0)))))
        C.tube(f"Noseband{h}", [hp(-0.1, 0.44, -0.04), hp(0, 0.42, 0.095), hp(0.1, 0.44, -0.04)], [0.013] * 3,
               "strap", "head" + sfx, res=8)

    root = V(A["tail_root"])
    for j in range(7):
        a = (j - 3) / 3
        fx.tongue(C, f"Tail{j}", fx.sweep(tuple(root + V((0.04 * a, -0.02, 0.0))), (0.25 * a, 1.0, 0.7),
                                          (0.3 * a, 0.8, -0.6), 0.75 - 0.12 * abs(a) + 0.06 * (j % 2), flick=0.35,
                                          sway=0.08 * a), 0.075 - 0.012 * abs(a), stops=MINT, glow=0.35,
                  allowed=["tail1", "tail2"])

    # ---- breast strap with a big peppermint, wrapped-candy saddle
    C.tube("BreastStrap", [(-0.3, -0.36, 1.12), (-0.2, -0.62, 1.08), (0, -0.72, 1.06), (0.2, -0.62, 1.08),
                           (0.3, -0.36, 1.12)], [0.022] * 5, "strap", "chest", res=10)
    swirl(C, "ChestSwirl", (0, -0.75, 1.06), 0.1, "chest", (0, -1, 0.15))
    C.ellipsoid("Saddle", (0, 0.08, 1.45), (0.24, 0.3, 0.07), "white", None, allowed=["chest", "hips"])
    for k in range(6):
        C.ellipsoid(f"SaddleStripe{k}", (0, -0.12 + 0.08 * k, 1.47), (0.245, 0.022, 0.065), "red", None,
                    allowed=["chest", "hips"])
    for k, at in A["hooves"].items():
        tag, side = k.split(".")
        steed.hoof(C, "Hoof" + k, at, "hoof", f"shin_{tag}.{side}")

    # ---- two peppermints orbiting her like moons
    C.bone("orbit", (0, 0.0, 1.0), (0, 0.0, 1.4), "hips", fx=True)
    C.extra_idle.append(lambda P, t: P.r("orbit", 'Z', 360 * t))
    for k in range(2):
        a = math.pi * k + 0.6
        c = V((math.cos(a) * 0.62, math.sin(a) * 0.95, 1.6 + 0.15 * k))
        swirl(C, f"Moon{k}", tuple(c), 0.14, "orbit", (math.cos(a), math.sin(a) * 0.5, 0.3))
