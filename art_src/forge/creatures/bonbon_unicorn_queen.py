"""Bonbon Unicorn Queen (Candy Hills, 7, legend): a centaur queen of sugar and crystal. From the waist down she is a
unicorn-mare cut from faceted rock-candy crystal that glows pink from within; above rises a regal queen in gold
armour: a porcelain mask of a face with glowing eyes, a jewelled crown with a sugar-glass horn at its brow, long
cotton-candy hair falling down her back, a sceptre crowned with a heart of crystal, sugar-glass wings at her
withers, a silk caparison with a gold hem, and a halo of sugar crystals turning above her head."""
import math
import random
from mathutils import Vector as V, Matrix
from forge import steed, fx, props
from forge.sculpt import Clay, recolor, smoothstep, glow, fbm

CANDY = [(0.0, "ff4aa8"), (0.45, "ff7ac8"), (0.8, "b06aff"), (1.0, "e8c8ff")]
GLASS = [(0.0, "ff9ad8"), (0.6, "ffd8f4"), (1.0, "ffffff")]
WING = [(0.0, "fff0fa"), (0.45, "ffc8ec"), (0.75, "d8a8ff"), (1.0, "ffffff")]
COVERT = [(0.0, "ffc83a"), (0.3, "fff0fa"), (1.0, "ffb8e8")]


def build(C):
    C.palette(gold="ffc83a", bonbon="6a2a14", silk="b0206e", porcelain="fff4f8", lips="e8508e", lash="3a1a4a")
    C.mat("gem", "4ae0ff", glow=0.6)
    C.mat("pink_gem", "ff4aa8", glow=0.6)
    C.mat("crystal", "ffd8f8", glow=0.7)
    C.mat("eye", "ff6ad8", glow=1.0)
    C.mat("heart", "ff3a9a", glow=0.9)
    C.lean = True
    C.plan, C.attack = "quad", "cast"
    # ---- faceted rock-candy unicorn body (no horse neck: the queen rises from the withers)
    body, A = steed.warhorse(C, {"hide": "f070c0", "muzzle": "f070c0", "feather": "9a5ae8", "belly": "9a6ae8"},
                             slim=0.9, heads=(), budget=1100, voxel=0.014)
    recolor(body, lambda p, n: smoothstep(0.45, 0.75, fbm(p, 0.3, 21)) * 0.7, "8ab8ff")
    recolor(body, lambda p, n: smoothstep(0.7, 1.0, n.z) * 0.35, "ffd8f4")
    recolor(body, lambda p, n: smoothstep(0.6, 0.15, p.z) * 0.7, "8a4ae0")
    glow(body, lambda p, n: 0.35 * smoothstep(0.55, 0.8, fbm(p, 0.25, 7)), "ffb8ec")
    for f in body.data.polygons:
        f.use_smooth = False                                   # crystal facets
    # ---- the queen's bones
    C.bone("torso", (0, -0.46, 1.3), (0, -0.5, 1.62), "chest")
    C.bone("tchest", (0, -0.5, 1.62), (0, -0.52, 1.94), "torso")
    C.bone("tneck", (0, -0.52, 1.94), (0, -0.54, 2.04), "tchest")
    C.bone("thead", (0, -0.54, 2.04), (0, -0.55, 2.34), "tneck")
    C.spine, C.neck, C.head = ["hips", "chest", "torso", "tchest"], ["tneck"], "thead"
    arm = {}
    for side, sx in (("L", -1), ("R", 1)):
        sh, el, hd = (0.2 * sx, -0.52, 1.88), (0.3 * sx, -0.46, 1.62), (0.3 * sx, -0.7, 1.48)
        up = C.bone(f"arm.{side}", sh, el, "tchest")
        lo = C.bone(f"forearm.{side}", el, hd, up)
        C.arms.append((up, lo, side))
        arm[side] = (sh, el, hd)
    # ---- the queen: slender torso, shoulders, arms, porcelain head
    q = Clay(C, "Queen", res=0.014)
    q.add((0, -0.46, 1.36), (0.17, 0.14, 0.12), group="skin")                          # waist into the withers
    q.add((0, -0.5, 1.55), (0.14, 0.11, 0.14), group="skin")
    q.add((0, -0.52, 1.78), (0.19, 0.13, 0.15), group="skin")                          # chest
    q.mirror((0.17, -0.52, 1.88), (0.08, 0.08, 0.07), group="skin")                    # shoulders
    q.chain([(0, -0.52, 1.92), (0, -0.54, 2.06)], [0.055, 0.05], group="skin")        # neck
    q.add((0, -0.56, 2.16), (0.09, 0.1, 0.12), group="skin")                           # head
    q.add((0, -0.62, 2.09), (0.055, 0.05, 0.05), group="skin")                         # chin
    q.mirror((0.04, -0.64, 2.17), (0.025, 0.015, 0.012), group="skin", neg=True, stiff=1.5)   # eye sockets
    q.add((0, -0.66, 2.15), (0.012, 0.02, 0.025), group="skin")                        # nose
    for side, sx in (("L", -1), ("R", 1)):
        sh, el, hd = arm[side]
        q.chain([sh, el], [0.055, 0.045], group="skin")
        q.chain([el, hd], [0.045, 0.038], group="skin")
        q.add(hd, (0.04, 0.05, 0.035), group="skin")
    qb = q.build({"skin": "fff4f8"}, voxel=0.007, relax=2, budget=7000, ao=0.45)
    recolor(qb, lambda p, n: smoothstep(0.03, 0.0, (V((abs(p.x), p.y, p.z)) - V((0.06, -0.64, 2.12))).length) * 0.6,
            "ffb8d8")                                                                  # blush
    for mx in (-1, 1):
        e = V((0.04 * mx, -0.645, 2.17))
        C.ellipsoid(f"Eye{mx}", tuple(e), (0.022, 0.008, 0.01), "eye", "thead", rot=(0, 0, -12 * mx))
        C.tube(f"Lash{mx}", [tuple(e + V((-0.02 * mx, -0.004, 0.008))), tuple(e + V((0.01 * mx, -0.006, 0.013))),
                             tuple(e + V((0.035 * mx, 0.0, 0.016)))], [0.003, 0.004, 0.001], "lash", "thead", res=4)
    C.ellipsoid("Lips", (0, -0.655, 2.105), (0.02, 0.008, 0.007), "lips", "thead")
    # ---- gold armour: breastplate, pauldrons, bracers, belt with silk-and-gold skirt plates over the join
    bp = Clay(C, "Breastplate", res=0.012)
    bp.mirror((0.08, -0.6, 1.78), (0.1, 0.06, 0.12), group="g")
    bp.add((0, -0.6, 1.62), (0.13, 0.07, 0.08), group="g")
    bpo = bp.build({"g": "ffc83a"}, voxel=0.008, relax=2, budget=2500, ao=0.35, bone="tchest")
    C.auto_weight.discard(bpo.name)
    C.ellipsoid("HeartGem", (0, -0.67, 1.74), (0.045, 0.02, 0.045), "heart", "tchest")
    for side, mx in (("L", -1), ("R", 1)):
        C.ellipsoid(f"Pauldron{side}", (0.2 * mx, -0.52, 1.92), (0.09, 0.09, 0.05), "gold", "tchest",
                    rot=(0, 25 * mx, 0))
        C.ellipsoid(f"PauldronGem{side}", (0.24 * mx, -0.52, 1.95), (0.025, 0.025, 0.02), "pink_gem", "tchest")
        sh, el, hd = arm[side]
        C.ellipsoid(f"Bracer{side}", tuple(V(el).lerp(V(hd), 0.55)), (0.05, 0.06, 0.05), "gold", f"forearm.{side}")
    for k in range(12):
        a = 2 * math.pi * k / 12
        c = (math.cos(a) * 0.2, -0.46 + math.sin(a) * 0.17, 1.36)
        C.ellipsoid(f"Skirt{k}", c, (0.05, 0.03, 0.08), "silk" if k % 2 else "gold", "torso",
                    rot=(math.sin(a) * 25, -math.cos(a) * 25, math.degrees(a) + 90))
    C.lathe("Belt", [(0.17, -0.025), (0.19, 0.0), (0.17, 0.025)], "gold", "torso", segs=24)
    C.parts[-1][0].data.transform(Matrix.Translation((0, -0.46, 1.42)) @ Matrix.Diagonal((1.0, 0.85, 1.0, 1.0)))
    # ---- crown with a sugar-glass horn at its brow, halo of crystals above
    props.crown(C, (0, -0.55, 2.24), 0.085, "gold", "thead", points=5, height=0.09, m_gem="pink_gem", tilt=-8)
    base = V((0, -0.635, 2.25))
    tip = base + V((0, -0.12, 0.34))
    horn = C.tube("Horn", [tuple(base), tuple(base.lerp(tip, 0.5)), tuple(tip)], [0.035, 0.022, 0.002],
                  fx.paint_mat("Glass"), "thead", res=10)
    fx.paint_along(horn, [base, tip], GLASS, glow=0.6)
    spiral = []
    for s in range(24):
        t = s / 23
        r = 0.036 * (1 - t) + 0.004
        a = t * 4 * 2 * math.pi
        ax = base.lerp(tip, t * 0.94)
        spiral.append(tuple(ax + V((r * math.cos(a), r * math.sin(a) * 0.6, r * math.sin(a) * 0.8))))
    C.tube("HornGold", spiral, [0.008 * (1 - i / 28) for i in range(24)], "gold", "thead", res=3, bevel=1)
    hc = V((0, -0.52, 2.62))
    C.bone("halo", tuple(hc), tuple(hc + V((0, 0, 0.2))), "thead", fx=True)
    C.extra_idle.append(lambda P, t: P.r("halo", 'Z', 360 * t))
    for k in range(7):
        a = 2 * math.pi * k / 7
        c = hc + V((math.cos(a) * 0.15, math.sin(a) * 0.15, 0.0))
        ln = 0.12 if k % 2 == 0 else 0.08
        C.cone(f"Shard{k}", tuple(c - V((0, 0, 0.03))), tuple(c + V((0, 0, ln))), 0.026, "crystal", "halo", segs=5)
        C.cone(f"ShardB{k}", tuple(c + V((0, 0, 0.01))), tuple(c - V((0, 0, ln * 0.45))), 0.026, "crystal", "halo",
               segs=5)
    # ---- cotton-candy hair falling down her back, curling at the ends
    rnd = random.Random(11)
    for k in range(9):
        a = math.pi * (0.1 + 0.8 * k / 8)
        b = V((math.cos(a) * 0.09, -0.52 + math.sin(a) * 0.05, 2.22))
        fx.tongue(C, f"Hair{k}", fx.ringlet(tuple(b), (math.cos(a) * 0.35, 0.6, -1.0), rnd.uniform(0.5, 0.65),
                                           curl=0.06, turns=1.2, side=(0, 1, 0)), 0.045, stops=CANDY, glow=0.15,
                  allowed=["thead", "tneck", "tchest"])
    # ---- sceptre in her right hand, a crystal heart at its head
    hd = V(arm["R"][2])
    a0, a1 = hd + V((0, 0, -0.45)), hd + V((0, 0, 0.55))
    C.tube("Sceptre", [tuple(a0), tuple((a0 + a1) / 2), tuple(a1)], [0.018, 0.018, 0.022], "gold", "forearm.R", res=6)
    for mx in (-1, 1):
        C.ellipsoid(f"Heart{mx}", tuple(a1 + V((0.035 * mx, 0, 0.09))), (0.05, 0.03, 0.05), "heart", "forearm.R",
                    rot=(0, -35 * mx, 0))
    C.cone("HeartTip", tuple(a1 + V((0, 0, 0.08))), tuple(a1 + V((0, 0, 0.0))), 0.06, "heart", "forearm.R", segs=8)
    fx.star(C, "SceptreStar", tuple(a1 + V((0, -0.01, 0.2))), 0.05, "crystal", "forearm.R", points=4)

    # ---- sugar-glass wings at the withers
    for side, sx in (("L", -1), ("R", 1)):
        sh = V((0.2 * sx, -0.08, 1.42))
        el = sh + V((0.3 * sx, 0.16, 0.42))
        tip = sh + V((0.56 * sx, 0.48, 0.8))
        u = C.bone(f"wing.{side}", tuple(sh), tuple(el), "chest", fx=True)
        lo = C.bone(f"wing2.{side}", tuple(el), tuple(tip), u, fx=True)
        C.wings.append((u, lo, side))
        C.tube(f"WingArm{side}", [sh, (sh + el) / 2 + V((0, 0, 0.03)), el], [0.055, 0.045, 0.035], "gold", u)
        C.tube(f"WingHand{side}", [el, (el + tip) / 2 + V((0, 0, 0.02)), tip], [0.035, 0.028, 0.012], "gold", lo)
        arm_d = (tip - sh).normalized()

        def fdir(t):
            return V((0.25 * sx, 0.75, -0.65)).lerp(V((0.55 * sx, 0.75, 0.35)), smoothstep(0.35, 1.0, t)).normalized()
        nrm = arm_d.cross(fdir(0.5)).normalized()
        if nrm.x * sx < 0:
            nrm = -nrm

        def along(t):
            return sh.lerp(el, t / 0.4) if t < 0.4 else el.lerp(tip, (t - 0.4) / 0.6)
        for k in range(13):
            t = k / 12
            ln = 0.5 + 0.22 * smoothstep(0.3, 0.8, t) - 0.1 * smoothstep(0.9, 1.0, t)
            fx.feather(C, f"Fl{side}{k}", tuple(along(t)), tuple(fdir(t)), ln, 0.07, tuple(nrm), WING,
                       bone=u if t < 0.4 else lo, bend=0.05, glow=0.25)
        for k in range(10):
            t = k / 9
            fx.feather(C, f"Cov{side}{k}", tuple(along(t * 0.96) + nrm * 0.03), tuple(fdir(t)), 0.24, 0.065,
                       tuple(nrm), COVERT, bone=u if t < 0.4 else lo, bend=0.03, glow=0.15)

    # ---- silk caparison over the crystal back, cotton-candy tail, gold hooves
    cape = Clay(C, "Caparison", res=0.016)
    for k in range(9):
        a = math.radians(-64 + 16 * k)
        cape.add((math.sin(a) * 0.36, 0.22, 1.1 + math.cos(a) * 0.36), (0.09, 0.32, 0.03), rot=(0, math.degrees(a), 0),
                 group="silk")
    for sx in (-1, 1):
        for z in (1.2, 1.08, 0.96):
            cape.add((0.345 * sx, 0.22, z), (0.03, 0.32, 0.08), group="silk")
    cb = cape.build({"silk": "b0206e"}, voxel=0.012, relax=2, budget=3000, ao=0.35)
    recolor(cb, lambda p, n: smoothstep(0.93, 0.88, p.z), "ffc83a")
    root = V(A["tail_root"])
    for j in range(7):
        a = (j - 3) / 3
        fx.tongue(C, f"Tail{j}", fx.sweep(tuple(root + V((0.04 * a, -0.02, 0.0))), (0.25 * a, 1.0, 0.6),
                                          (0.3 * a, 0.25, -1.0), 0.9 - 0.15 * abs(a) + 0.08 * (j % 2), flick=0.1,
                                          sway=0.08 * a), 0.08 - 0.012 * abs(a), stops=CANDY, glow=0.15,
                  allowed=["tail1", "tail2"])
    for k, at in A["hooves"].items():
        tag, side = k.split(".")
        steed.hoof(C, "Hoof" + k, at, "gold", f"shin_{tag}.{side}")
