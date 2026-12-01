"""Pyrrhos, Spellstorm Stallion (Ember Flats, 8, legend): a nightmare warhorse forged in a volcano's heart.
Sculpted on the shared warhorse (forge/steed.py) with a brute's shoulders: a hide of cracked obsidian armour
plates over a molten core that glows through every seam, a ridge of obsidian blades down the spine, a
skull-like iron chanfron, great demon horns sweeping back over a roaring firestorm mane, eyes that stream
fire, a burning maw, a whip of flame for a tail, erupting hooves, and a ring of spell-runes spinning around
its body: the spellstorm it rides in."""
import math
import random
from mathutils import Vector as V
from forge import steed, fx
from forge.sculpt import recolor, smoothstep, cracks, glow, shatter, fbm
from forge.steed import head_point as hp, FACE_TILT

OBSIDIAN_HORN = [(0.0, "1a1418"), (0.55, "2a1c20"), (0.82, "c83a10"), (0.93, "ff8a1a"), (1.0, "ffe08a")]
SPIKE = [(0.0, "120e14"), (0.6, "2a1a1e"), (0.86, "ff5a14"), (1.0, "ffd27a")]
CORE = [(0.0, "fff8d0"), (0.35, "ffe27a"), (0.8, "ffa82a"), (1.0, "ff5a14")]
RUNE = [(0.0, "ffb43a"), (1.0, "ffb43a")]


def build(C):
    C.palette(iron="1e1a22", gold="ffb43a", hoof="120e14", ear="1a1620")
    C.mat("eye", "fff0a0", glow=1.0)
    C.mat("ember", "ff8a2a", glow=1.0)
    C.mat("maw", "ff6a1a", glow=1.0)
    C.mat("rune", "ffc04a", glow=1.0)
    C.lean = True
    C.plan, C.attack = "quad", "ram"

    def brute(cl):
        # heavier shoulders and chest, armour ridges on the neck and croup, brow bosses for the horns
        cl.mirror((0.27, -0.4, 1.2), (0.12, 0.2, 0.22), rot=(-25, 0, 0), group="hide")
        cl.add((0, -0.56, 1.12), (0.24, 0.16, 0.22), group="hide")
        cl.mirror((0.2, 0.44, 1.28), (0.1, 0.22, 0.1), group="hide")
        for k in range(4):
            t = k / 3
            cl.mirror((0.1, -0.42 - 0.2 * t, 1.42 + 0.36 * t), (0.05, 0.1, 0.05), rot=(-50, 0, 0), group="hide")
        cl.mirror(hp(0.075, 0.06, 0.07), (0.05, 0.06, 0.05), group="hide")
    body, A = steed.warhorse(C, {"hide": "1a1620", "muzzle": "241c28", "feather": "5a1a10", "belly": "100c12"},
                             extra=brute, budget=6500)
    # ---- a construct of obsidian slabs floating apart over a molten core, fire pouring out of every gap
    recolor(body, lambda p, n: smoothstep(0.35, 1.0, n.z) * 0.5, "4a3e5e")
    recolor(body, lambda p, n: smoothstep(0.45, 0.15, p.z) * 0.5, "3a1a14")
    plates = shatter(C, body, cell=0.27, gap=0.012, thick=0.06, lift=0.045, seed=3, rim="ff7a1a", core_budget=5000,
                     jitter=0.7, edge="0e0a10")
    glow(body, lambda p, n: 1.0, "ff5a14")
    glow(body, lambda p, n: smoothstep(0.5, 0.72, fbm(p, 0.18, 5)), "ffd27a")
    rnd = random.Random(7)

    # ---- erupting hooves
    for k, at in A["hooves"].items():
        tag, side = k.split(".")
        steed.hoof(C, "Hoof" + k, at, "hoof", f"shin_{tag}.{side}")
        x, y, _ = at
        for j in range(6):
            a = j / 6 * 2 * math.pi + 0.4
            base = (x + 0.075 * math.cos(a), y + 0.075 * math.sin(a), 0.14)
            fx.tongue(C, f"Fet{k}{j}", fx.sweep(base, (0.3 * math.cos(a), 0.3 * math.sin(a), 1.0), (0, 1, 0.2),
                                                0.2 + 0.06 * (j % 2), flick=0.3), 0.034, bone=f"shin_{tag}.{side}")

    # ---- ridge of obsidian blades down the spine, molten at the edges
    for k in range(9):
        t = k / 8
        p = V((0, -0.3, 1.5)).lerp(V((0, 0.62, 1.42)), t)
        p.z += 0.05 * math.sin(t * math.pi)
        ln = 0.2 + 0.1 * math.sin(t * math.pi)
        tip = p + V((0, 0.12, 1.0)).normalized() * ln
        sp = C.tube(f"Spine{k}", [tuple(p - V((0, 0, 0.04))), tuple(p.lerp(tip, 0.5) + V((0, 0.02, 0))), tuple(tip)],
                    [0.06, 0.035, 0.003], fx.paint_mat("Fire"), "hips" if t > 0.45 else "chest", res=3, bevel=1)
        fx.flatten(sp, [p, tip], (1, 0, 0), 0.35)
        fx.paint_along(sp, [p - V((0, 0, 0.04)), tip], SPIKE, glow=0.9)

    # ---- firestorm mane: a molten core of short white-hot tongues under long streaming flames
    crest = A["crest"]
    for k, (i, parent) in enumerate([(5, "chest"), (3, "neck"), (1, "neck2")]):
        c = V(crest[i])
        C.bone(f"mane{k + 1}", tuple(c), tuple(c + V((0, 0.3, 0.08))), parent, fx=True)

    def flicker(P, t):
        for k in range(3):
            P.r(f"mane{k + 1}", 'X', 8 * math.sin(2 * math.pi * (2 * t) + k * 1.3))
            P.r(f"mane{k + 1}", 'Z', 6 * math.sin(2 * math.pi * (3 * t) + k * 0.9))
    C.extra_idle.append(flicker)
    for i in range(len(crest) - 1):
        bone = "mane%d" % (1 if i >= 4 else 2 if i >= 2 else 3)
        for j in range(4):
            t = (i + j / 4) / (len(crest) - 1)
            p = V(crest[i]).lerp(V(crest[i + 1]), j / 4)
            dx = rnd.uniform(-0.06, 0.06)
            ln = (0.45 + 0.35 * math.sin(math.pi * min(1.0, t * 1.15))) * rnd.uniform(0.8, 1.2)
            fx.tongue(C, f"Mane{i}{j}", fx.sweep((p.x + dx, p.y + 0.03, p.z - 0.07), (dx * 2, -0.25, 1.0),
                                                 (dx * 3, 1.0, 0.15), ln, flick=rnd.uniform(0.25, 0.6),
                                                 sway=rnd.uniform(-0.1, 0.1)),
                      rnd.uniform(0.065, 0.085), bone=bone)
            if j % 2 == 0:
                fx.tongue(C, f"Core{i}{j}", fx.sweep((p.x, p.y + 0.02, p.z - 0.05), (0, -0.2, 1.0), (0, 1.0, 0.3),
                                                     ln * 0.45, flick=0.3), 0.06, stops=CORE, bone=bone)

    # ---- whip of flame for a tail: a short iron-shod dock bursting into a long lashing plume
    root = V(A["tail_root"])
    C.tube("TailDock", [tuple(root + V((0, -0.06, 0.02))), tuple(root + V((0, 0.1, -0.02))),
                        tuple(root + V((0, 0.2, -0.1)))], [0.075, 0.065, 0.05], "iron", None, res=8,
           allowed=["tail1", "tail2"])
    tip = root + V((0, 0.2, -0.1))
    for j in range(9):
        a = (j - 4) / 4
        lift = [0.9, 0.2, 0.6, -0.1, 0.4, 0.8, 0.0, 0.5, 0.3][j]
        fx.tongue(C, f"Tail{j}", fx.sweep(tuple(tip + V((0.04 * a, -0.04, 0.02 * lift))), (0.35 * a, 0.6, 1.0),
                                          (0.3 * a, 1.0, -0.3 + 0.45 * lift), 0.5 - 0.1 * abs(a) + 0.12 * (j % 2),
                                          flick=0.6, sway=0.07 * a), 0.075 - 0.012 * abs(a),
                  allowed=["tail1", "tail2"])

    # ---- head: skull-like chanfron, demon horns, eyes streaming fire, burning maw and nostrils
    C.ellipsoid("ChanfronRim", hp(0, 0.25, 0.085), (0.092, 0.24, 0.028), "gold", "head", rot=(FACE_TILT, 0, 0))
    C.ellipsoid("Chanfron", hp(0, 0.245, 0.1), (0.082, 0.225, 0.026), "iron", "head", rot=(FACE_TILT, 0, 0))
    for k in range(3):                                         # chanfron ridge of small blades
        b = V(hp(0, 0.12 + 0.11 * k, 0.12))
        C.cone(f"FaceBlade{k}", tuple(b), tuple(b + V((0, -0.05, 0.07)) * (1.0 - 0.2 * k)), 0.02, "iron", "head",
               segs=4)
    C.ellipsoid("ChanfronGem", hp(0, 0.17, 0.125), (0.03, 0.03, 0.014), "ember", "head", rot=(FACE_TILT, 0, 0))
    for mx in (-1, 1):
        C.ellipsoid(f"CheekGuard{mx}", hp(0.1 * mx, 0.16, -0.06), (0.022, 0.08, 0.07), "iron", "head",
                    rot=(FACE_TILT, 0, 0))
        C.cone(f"Ear{mx}", hp(0.06 * mx, 0.02, 0.0), hp(0.09 * mx, -0.14, 0.1), 0.035, "ear", "head", segs=6,
               smooth=True)
        # great horns: out from the brow bosses, sweeping back over the mane and hooking up at the tips
        b = V(hp(0.08 * mx, 0.06, 0.08))
        pts = [b, b + V((0.1 * mx, 0.12, 0.1)), b + V((0.2 * mx, 0.32, 0.12)), b + V((0.26 * mx, 0.5, 0.04)),
               b + V((0.28 * mx, 0.64, 0.12))]
        h = C.tube(f"Horn{mx}", pts, [0.055, 0.045, 0.032, 0.018, 0.003], fx.paint_mat("Fire"), "head", res=8)
        fx.paint_along(h, pts, OBSIDIAN_HORN, glow=0.9)
        for k in range(3):
            C.ellipsoid(f"HornRing{mx}{k}", tuple(V(pts[0]).lerp(V(pts[2]), 0.2 + 0.3 * k)),
                        (0.05 - 0.008 * k,) * 3, "iron", "head")
        # blazing eyes, fire streaming back from them
        e = V(A["eye"])
        e = V((e.x * mx * 0.98, e.y, e.z))
        C.ellipsoid(f"Eye{mx}", tuple(e), (0.024, 0.036, 0.018), "eye", "head", rot=(FACE_TILT - 75, 0, 28 * mx))
        fx.tongue(C, f"EyeFire{mx}", fx.sweep(tuple(e + V((0.012 * mx, 0.01, 0.0))), (0.5 * mx, 0.3, 0.6),
                                              (0.2 * mx, 1.0, 0.25), 0.22, flick=0.35), 0.016, bone="head")
        C.ellipsoid(f"Nostril{mx}", hp(0.052 * mx, 0.6, 0.02), (0.02, 0.022, 0.02), "maw", "head")
    C.ellipsoid("Maw", hp(0, 0.58, -0.08), (0.07, 0.012, 0.04), "maw", "head", rot=(FACE_TILT, 0, 0))

    # ---- the spellstorm: a ring of runes spinning around the body, with embers caught in it
    C.bone("storm", (0, 0.05, 0.95), (0, 0.05, 1.35), "hips", fx=True)
    C.extra_idle.append(lambda P, t: P.r("storm", 'Z', 360 * t))
    ring = []
    for s in range(49):
        a = 2 * math.pi * s / 48
        ring.append((math.cos(a) * 0.62, 0.05 + math.sin(a) * 1.05, 1.0 + 0.16 * math.sin(a + 0.6)))
    r = C.tube("StormRing", ring, [0.02] * 49, fx.paint_mat("Fire"), "storm", res=2, bevel=1)
    fx.flatten(r, ring, (0, 0, 1), 0.4)
    fx.paint_along(r, ring, [(0, "ffb43a"), (0.5, "ff6a1a"), (1, "ffb43a")], glow=1.0)
    for k in range(12):
        a = 2 * math.pi * k / 12
        c = V((math.cos(a) * 0.62, 0.05 + math.sin(a) * 1.05, 1.0 + 0.16 * math.sin(a + 0.6)))
        out = V((math.cos(a), math.sin(a) * 0.6, 0)).normalized()
        if k % 3 == 0:
            fx.star(C, f"RuneStar{k}", tuple(c), 0.08, "rune", "storm", facing=tuple(out), points=4)
        else:
            C.box(f"Rune{k}", tuple(c), (0.05, 0.05, 0.1), "rune", "storm",
                  rot=(0, 0, math.degrees(math.atan2(out.y, out.x))), bevel=0.2)
    for k in range(8):
        a = rnd.uniform(0, 2 * math.pi)
        c = (math.cos(a) * rnd.uniform(0.45, 0.8), 0.05 + math.sin(a) * rnd.uniform(0.7, 1.2), rnd.uniform(0.6, 1.7))
        C.ellipsoid(f"Ember{k}", c, (0.016, 0.016, 0.026), "ember", "storm")
