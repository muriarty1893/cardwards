"""Gluttonous Dreamer (Neutral, 6, legend): a sleeping star-titan. A hunched giant made of the night sky (nebulae
drifting through its hide, constellations glowing on it) with short pillar legs, long heavy arms and a vast gut.
Its head, a pale cratered moon wearing a nightcap between crescent horns, is fast asleep, but the great fanged
mouth that splits its belly is wide awake and hungry, a spiral galaxy swirling down its throat. It carries a
giant spoon, its dreams rise from its head as glowing bubbles, and little dream-planets orbit its brow."""
import math
import random
from mathutils import Vector as V, Matrix
from forge import fx
from forge.sculpt import Clay, recolor, smoothstep, glow, fbm

HORN = [(0.0, "8a7ab8"), (0.35, "d8d0f0"), (0.7, "fff4d0"), (0.88, "ffe27a"), (1.0, "ffffff")]


def seg_dist(p, a, b):
    ab = b - a
    t = max(0.0, min(1.0, (p - a).dot(ab) / max(ab.length_squared, 1e-9)))
    return (a + ab * t - p).length


def build(C):
    C.palette(cap="6a2aa8", capw="f0e8ff", tooth="f4eee0", tongue="e04a9a", spoon="c8c8e8", lid="b8b0a0",
              nail="14102a")
    C.mat("moonglow", "fff2b0", glow=1.0)
    C.mat("stardust", "ffe8a8", glow=1.0)
    C.mat("drool", "b8e8ff", glow=0.8)
    for k, h in enumerate(("8ae8ff", "ffa8f0", "fff09a", "b8a8ff")):
        C.mat(f"dream{k}", h, glow=0.9)
    C.mat("planet0", "ffb86a", glow=0.6)
    C.mat("planet1", "6ad8ff", glow=0.6)
    C.mat("planetring", "fff0c0", glow=0.8)
    C.lean = True
    C.plan, C.attack = "biped", "slam"
    # ---- skeleton (faces -y): hunched upright giant
    C.bone("root", (0, 0, 0), (0, 0, 0.3), deform=False)
    C.bone("hips", (0, 0.04, 0.62), (0, 0.0, 1.1), "root")
    C.bone("chest", (0, 0.0, 1.1), (0, -0.04, 1.58), "hips")
    C.bone("neck", (0, -0.04, 1.58), (0, -0.2, 1.66), "chest")
    C.bone("head", (0, -0.2, 1.66), (0, -0.24, 2.0), "neck")
    C.spine, C.neck, C.head = ["hips", "chest"], ["neck"], "head"
    limbs = {}
    for side, sx in (("L", -1), ("R", 1)):
        sh, el, hd = (0.5 * sx, 0.02, 1.6), (0.8 * sx, 0.1, 1.22), (0.76 * sx, -0.16, 0.74)
        up = C.bone(f"arm.{side}", sh, el, "chest")
        lo = C.bone(f"forearm.{side}", el, hd, up)
        C.arms.append((up, lo, side))
        hp_, kn, ft = (0.24 * sx, 0.04, 0.62), (0.28 * sx, -0.06, 0.32), (0.3 * sx, -0.04, 0.05)
        lu = C.bone(f"leg.{side}", hp_, kn, "hips")
        ll = C.bone(f"shin.{side}", kn, ft, lu)
        C.legs.append((lu, ll, 0.0 if side == "L" else 0.5))
        limbs[side] = (sh, el, hd, hp_, kn, ft)

    # ---- sculpted night-sky body: vast gut with a mouth across it, hunched shoulders, pillar legs, long arms
    cl = Clay(C, "Body", res=0.026)
    cl.add((0, -0.08, 0.96), (0.5, 0.46, 0.46), group="sky")                       # vast gut
    cl.add((0, 0.02, 1.46), (0.46, 0.34, 0.3), group="sky")                        # chest
    cl.add((0, 0.14, 1.66), (0.34, 0.26, 0.2), rot=(-20, 0, 0), group="sky")       # hunched back
    cl.mirror((0.46, 0.02, 1.6), (0.24, 0.24, 0.22), group="sky")                  # shoulders
    cl.add((0, -0.12, 1.6), (0.2, 0.16, 0.14), group="sky")                        # neck pad
    # the belly maw: heavy lips round a deep mouth
    cl.add((0, -0.48, 1.08), (0.38, 0.13, 0.09), group="lip")                      # upper lip
    cl.add((0, -0.46, 0.7), (0.36, 0.13, 0.1), group="lip")                        # lower lip
    cl.add((0, -0.54, 0.9), (0.34, 0.22, 0.16), group="maw", neg=True)             # mouth
    for side, sx in (("L", -1), ("R", 1)):
        sh, el, hd, hp_, kn, ft = limbs[side]
        cl.chain([sh, el], [(0.19, 0.2, 0.19), 0.14], group="sky")
        cl.chain([el, hd], [0.15, 0.13], group="sky")
        cl.add((hd[0], hd[1] - 0.02, hd[2] - 0.08), (0.18, 0.19, 0.17), group="sky")       # fist
        for k in (-1, 0, 1):
            cl.add((hd[0] + 0.07 * k * sx * 0.3, hd[1] - 0.14, hd[2] - 0.14 + 0.02 * abs(k)), (0.06, 0.07, 0.06),
                   group="sky")                                                             # knuckles
        cl.chain([hp_, kn, ft], [(0.2, 0.2, 0.2), 0.17, 0.16], group="sky")                # pillar legs
        cl.add((ft[0], ft[1] - 0.06, 0.08), (0.18, 0.21, 0.09), group="sky")               # broad feet
    body = cl.build({"sky": "2a2870", "lip": "4a3a8e", "maw": "ff6ad8"}, voxel=0.012, relax=3, budget=16000,
                    texture={"type": 'CLOUDS', "scale": 0.06, "strength": 0.01}, ao=0.6)
    # nebulae and a darker night along the back
    recolor(body, lambda p, n: smoothstep(0.55, 0.75, fbm(p, 0.32, 2)) * 0.6, "6a2a9a")
    recolor(body, lambda p, n: smoothstep(0.58, 0.78, fbm(p, 0.28, 11)) * 0.55, "1a5a8a")
    recolor(body, lambda p, n: smoothstep(0.5, 1.0, n.z) * 0.45, "5a5ab8")
    # the galaxy swirling down its throat
    mc = V((0, -0.44, 0.9))

    def throat(p, n):
        q = p - mc
        if q.y < -0.14 or abs(q.x) > 0.36 or abs(q.z) > 0.2:
            return 0.0
        r = math.hypot(q.x * 0.6, q.z)
        a = math.atan2(q.z, q.x)
        arms = smoothstep(0.5, 0.95, abs(math.sin(2 * (a - 9.0 * r))))
        return 0.55 + 0.45 * max(arms * smoothstep(0.2, 0.02, r), smoothstep(0.05, 0.0, r))
    glow(body, throat, "ff7ae0")
    glow(body, lambda p, n: smoothstep(0.05, 0.0, (p - mc).length - 0.02) if p.y > mc.y - 0.1 else 0.0, "fff4d8")
    # constellations: stars joined by lines over the shoulders, arms and gut
    rnd = random.Random(9)
    cand = [v.co.copy() for v in body.data.vertices if v.normal.z > -0.3 and v.co.z > 0.5
            and not ((v.co - mc).length < 0.42 and v.co.y < -0.3)]
    stars = []
    while len(stars) < 40:
        p = rnd.choice(cand)
        if all((p - s).length > 0.14 for s in stars):
            stars.append(p)
    lines = []
    for i, s in enumerate(stars):
        for j in sorted((j for j in range(len(stars)) if j != i), key=lambda j: (stars[j] - s).length)[:2]:
            if (stars[j] - s).length < 0.32 and (j, i) not in lines and rnd.random() < 0.75:
                lines.append((i, j))
    big = set(rnd.sample(range(len(stars)), 9))

    def sky(p, n):
        w = 0.0
        for i, s in enumerate(stars):
            d = (p - s).length
            if d < 0.06:
                w = max(w, smoothstep(0.048 if i in big else 0.03, 0.0, d))
        for i, j in lines:
            if (p - stars[i]).length < 0.34:
                w = max(w, smoothstep(0.015, 0.004, seg_dist(p, stars[i], stars[j])) * 0.85)
        return w
    glow(body, sky, "fff0c0")

    # ---- the mouth's teeth and lolling tongue
    for k in range(9):
        t = (k - 4) / 4
        x = t * 0.31
        big_t = abs(k - 4) == 3
        ln = 0.15 if big_t else 0.085
        y = -0.5 + 0.12 * t * t
        zu, zl = 1.04 - 0.06 * t * t, 0.75 + 0.05 * t * t
        C.cone(f"ToothU{k}", (x, y, zu), (x, y - 0.01, zu - ln), 0.04 if big_t else 0.03, "tooth", "hips", segs=6)
        C.cone(f"ToothL{k}", (x * 0.95, y + 0.01, zl), (x * 0.95, y, zl + ln * 0.8), 0.035 if big_t else 0.026,
               "tooth", "hips", segs=6)
    tg = [(0.05, -0.42, 0.82), (0.07, -0.58, 0.78), (0.09, -0.66, 0.66), (0.08, -0.64, 0.54)]
    C.tube("Tongue", tg, [0.08, 0.075, 0.06, 0.04], "tongue", "hips", res=8)
    fx.flatten(C.parts[-1][0], tg, (0, 0, 1), 0.4)
    C.tube("Drool", [(-0.16, -0.58, 0.78), (-0.17, -0.6, 0.62), (-0.17, -0.59, 0.5)], [0.016, 0.011, 0.004], "drool",
           "hips", res=6)
    C.ellipsoid("DroolDrop", (-0.17, -0.59, 0.49), (0.02, 0.02, 0.026), "drool", "hips")

    # ---- the sleeping moon head: cratered, eyes shut in glowing arcs, crescent horns, nightcap
    hc = V((0, -0.28, 1.8))
    mh = Clay(C, "Moon", res=0.014)
    mh.add(tuple(hc), (0.25, 0.23, 0.25), group="m")
    mh.add(tuple(hc + V((0, -0.17, -0.08))), (0.13, 0.12, 0.1), group="m")                    # snout
    mh.mirror(tuple(hc + V((0.06, -0.28, -0.08))), (0.026, 0.024, 0.022), group="m", neg=True)  # nostrils
    rc = random.Random(3)
    for k in range(7):
        d = V((rc.uniform(-1, 1), rc.uniform(-1, 0.2), rc.uniform(-0.2, 1))).normalized()
        mh.add(tuple(hc + d * 0.25), (0.045, 0.045, 0.045), group="m", neg=True, stiff=1.5)   # craters
    mo = mh.build({"m": "e8e2cc"}, voxel=0.007, relax=2, budget=5000, ao=0.7, bone="head")
    C.auto_weight.discard(mo.name)
    glow(mo, lambda p, n: smoothstep(0.3, 1.0, n.z) * 0.25, None)
    for mx in (-1, 1):
        e = hc + V((0.1 * mx, -0.2, 0.06))
        arc = [tuple(e + V((math.cos(a) * 0.055 * mx, -0.005 * math.sin(a), -math.sin(a) * 0.025)))
               for a in (0.0, 0.8, 1.6, 2.4, 3.14)]
        C.tube(f"ShutEye{mx}", arc, [0.008, 0.012, 0.014, 0.012, 0.008], "moonglow", "head", res=4)
        for k in range(3):
            b = V(arc[0]).lerp(V(arc[-1]), k / 2)
            C.cone(f"Lash{mx}{k}", tuple(b + V((0, -0.005, -0.015))), tuple(b + V((0.004 * mx, -0.012, -0.04))),
                   0.004, "lid", "head", segs=4)
        base = hc + V((0.2 * mx, 0.02, 0.1))
        pts = [base, base + V((0.28 * mx, 0.06, -0.02)), base + V((0.52 * mx, 0.02, 0.2)),
               base + V((0.56 * mx, -0.12, 0.52)), base + V((0.38 * mx, -0.24, 0.74))]
        h = C.tube(f"Horn{mx}", pts, [0.09, 0.075, 0.05, 0.028, 0.004], fx.paint_mat("Horn"), "head", res=10)
        fx.paint_along(h, pts, HORN, glow=0.35)
    hb = hc + V((-0.2, 0.02, 0.1)) + V((-0.38, -0.24, 0.74))
    C.cone("Cap", tuple(hb + V((0, 0, -0.05))), tuple(hb + V((-0.18, 0.12, -0.26))), 0.1, "cap", "head", segs=14,
           smooth=True)
    C.ellipsoid("CapBand", tuple(hb + V((0, 0, -0.05))), (0.1, 0.1, 0.03), "capw", "head")
    C.ellipsoid("CapPom", tuple(hb + V((-0.19, 0.12, -0.28))), (0.045,) * 3, "capw", "head")
    # little glowing stars drifting up from the sleeping head
    for k in range(3):
        c = hc + V((0.2 + 0.07 * k, -0.08, 0.3 + 0.13 * k))
        fx.star(C, f"Zz{k}", tuple(c), 0.03 + 0.012 * k, "moonglow", "head", points=4)

    # ---- the giant spoon in its right fist
    hd = V(limbs["R"][2])
    sp0 = hd + V((0.0, -0.02, -0.1))
    sp1 = hd + V((0.06, -0.2, 0.62))
    C.tube("SpoonHandle", [tuple(sp0), tuple(sp0.lerp(sp1, 0.5)), tuple(sp1)], [0.025, 0.022, 0.03], "spoon",
           "forearm.R", res=6)
    bowl = sp1 + (sp1 - sp0).normalized() * 0.14
    C.ellipsoid("SpoonBowl", tuple(bowl), (0.1, 0.035, 0.15), "spoon", "forearm.R", rot=(-18, 0, 5))
    for k in range(5):
        C.ellipsoid(f"Stardust{k}", tuple(bowl + V((0.05 * math.cos(k * 1.3), -0.04, 0.06 * math.sin(k * 1.3)))),
                    (0.022, 0.022, 0.022), "stardust", "forearm.R")
    for side in ("L", "R"):
        f = V(limbs[side][5])
        for k in (-1, 0, 1):
            C.ellipsoid(f"Nail{side}{k}", (f.x + 0.08 * k, f.y - 0.25, 0.05), (0.045, 0.04, 0.035), "nail",
                        f"shin.{side}")

    # ---- dreams rising from the head, dream-planets orbiting the brow
    C.bone("dreams", tuple(hc + V((0, 0.05, 0.3))), tuple(hc + V((0, 0.05, 0.7))), "head", fx=True)
    for k, (x, y, z, s) in enumerate([(0.1, 0.05, 0.4, 0.08), (-0.14, 0.12, 0.55, 0.065), (0.04, 0.2, 0.68, 0.05),
                                      (-0.04, -0.05, 0.75, 0.04), (0.16, 0.18, 0.82, 0.03)]):
        c = hc + V((x, y, z))
        C.ellipsoid(f"Dream{k}", tuple(c), (s, s, s), f"dream{k % 4}", "dreams")
        C.ellipsoid(f"DreamShine{k}", tuple(c + V((-s * 0.35, -s * 0.6, s * 0.4))), (s * 0.25,) * 3, "moonglow",
                    "dreams")
    C.extra_idle.append(lambda P, t: (P.l("dreams", z=0.06 * math.sin(6.283 * t)),
                                      P.r("dreams", 'Z', 20 * math.sin(6.283 * t))))
    C.bone("orbit", tuple(hc), tuple(hc + V((0, 0, 0.3))), "head", fx=True)
    C.extra_idle.append(lambda P, t: P.r("orbit", 'Z', 360 * t))
    for k, (a, r, dz, size, m) in enumerate([(0.4, 0.42, 0.06, 0.07, "planet0"), (3.4, 0.4, 0.12, 0.05, "planet1")]):
        c = hc + V((math.cos(a) * r, math.sin(a) * r, dz))
        C.ellipsoid(f"Planet{k}", tuple(c), (size,) * 3, m, "orbit")
        if k == 0:
            C.lathe("PlanetRing", [(size * 1.4, -0.005), (size * 1.9, 0.0), (size * 1.4, 0.005)], "planetring",
                    "orbit", segs=24)
            C.parts[-1][0].data.transform(Matrix.Translation(c) @ Matrix.Rotation(math.radians(24), 4, 'X'))
