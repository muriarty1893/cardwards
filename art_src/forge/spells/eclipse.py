"""Eclipse (Dark Moon legendary spell): the black sun that opens its eye. A disc of perfect darkness ringed by a
burning corona of violet-and-gold fire, a great eye opening at its heart with a glowing violet iris and a slit
pupil, a ring of runes circling it and two little moons caught in its pull."""
import math
import random
from mathutils import Vector as V, Matrix
from forge import fx, beings
from forge.sculpt import Clay, recolor, smoothstep, glow

CORONA = [(0.0, "fff6d0"), (0.2, "ffd86a"), (0.55, "ff7ad8"), (1.0, "6a2ac8")]


def build(C):
    C.palette(void="0c0814", lid="1a1028", pupil="06040a")
    C.mat("rune", "c88aff", glow=1.0)
    C.mat("moon", "e8e2f8", glow=0.4)
    C.mat("sclera", "ffe8a8", glow=0.8)
    rnd = random.Random(4)
    c0 = V((0, 0, 1.25))
    disc = Clay(C, "Void", res=0.03)
    disc.add(tuple(c0), (0.75, 0.3, 0.75), group="v")
    disc.add(tuple(c0 + V((0, -0.26, 0))), (0.42, 0.12, 0.24), group="v", neg=True)     # eye socket
    vb = disc.build({"v": "120c1e"}, voxel=0.018, relax=3, budget=4000, ao=0.6)
    recolor(vb, lambda p, n: smoothstep(0.55, 0.75, (V((p.x, 0, p.z)) - V((c0.x, 0, c0.z))).length) * 0.7, "5a2a8a")
    glow(vb, lambda p, n: smoothstep(0.62, 0.76, (V((p.x, 0, p.z)) - V((c0.x, 0, c0.z))).length), "ffb84a")
    # the corona: flames radiating from the rim in the disc's plane
    for k in range(28):
        a = 2 * math.pi * k / 28
        d = V((math.cos(a), 0, math.sin(a)))
        b = c0 + d * 0.66 + V((0, rnd.uniform(-0.08, 0.08), 0))
        ln = rnd.uniform(0.35, 0.6) * (1.25 if k % 4 == 0 else 1.0)
        side = V((-math.sin(a), 0, math.cos(a)))
        fx.tongue(C, f"Corona{k}", fx.sweep(tuple(b), tuple(d), tuple(d + side * 0.4), ln, flick=0.15,
                                           sway=rnd.uniform(-0.08, 0.08)), rnd.uniform(0.06, 0.09), stops=CORONA)
    # the eye opening at its heart
    e0 = c0 + V((0, -0.22, 0))
    C.ellipsoid("Sclera", tuple(e0), (0.4, 0.06, 0.2), "sclera")
    from forge.core import srgb
    beings.disc(C, "Iris", tuple(e0 + V((0, -0.05, 0))), 0.18, (0, -1, 0),
                [(0.0, "fff0ff"), (0.35, "d88aff"), (0.8, "8a3ae8"), (1.0, "3a1a8a")], None, glow=0.95)
    C.ellipsoid("Pupil", tuple(e0 + V((0, -0.08, 0))), (0.04, 0.02, 0.15), "pupil")
    for mx in (-1, 1):                                            # heavy lids, lashes of shadow
        C.ellipsoid(f"Lid{mx}", tuple(e0 + V((0, -0.03, 0.17 * mx))), (0.42, 0.08, 0.06), "lid", rot=(0, 0, 0))
    for k in range(7):
        a = math.pi * (0.15 + 0.7 * k / 6)
        b = e0 + V((math.cos(a) * 0.36, -0.06, math.sin(a) * 0.17))
        C.cone(f"Lash{k}", tuple(b), tuple(b + V((math.cos(a) * 0.08, -0.03, math.sin(a) * 0.12))), 0.012, "void",
               None, segs=4)
    # ring of runes circling it, two little moons
    ring = [(c0.x + math.cos(2 * math.pi * s / 48) * 1.05, c0.y + math.sin(2 * math.pi * s / 48) * 0.35,
             c0.z + math.sin(2 * math.pi * s / 48 + 1) * 0.25) for s in range(49)]
    r = C.tube("RuneRing", ring, [0.016] * 49, fx.paint_mat("Fire"), None, res=2, bevel=1)
    fx.paint_along(r, ring, [(0, "c88aff"), (0.5, "ffd86a"), (1, "c88aff")], glow=1.0)
    for k in range(10):
        p = V(ring[k * 5])
        C.box(f"Rune{k}", tuple(p), (0.05, 0.05, 0.08), "rune", None, rot=(0, 0, k * 36), bevel=0.2)
    for k, (a, s) in enumerate([(2.3, 0.11), (5.4, 0.07)]):
        p = V(ring[int(a / (2 * math.pi) * 48)])
        C.ellipsoid(f"Moon{k}", tuple(p + V((0, 0, 0.12))), (s, s, s), "moon")
