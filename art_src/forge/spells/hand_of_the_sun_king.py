"""Hand of the Sun King (Sunny Dunes legendary spell): the golden hand of a buried pharaoh-god bursting out of the
dunes to seize what it wants. A colossal gold hand with long jewelled fingers clawing open, a lapis-and-gold
bracer, the glowing Eye of the Sun opening in its palm, rings set with turquoise, sand pouring from its
fingers and swirling round the mound it rises from."""
import math
import random
from mathutils import Vector as V
from forge import fx
from forge.sculpt import Clay, recolor, smoothstep, glow

SAND = [(0.0, "c89a4a"), (0.4, "e8c070"), (1.0, "fff0c8")]


def build(C):
    C.palette(gold="ffcc3a", lapis="1a3a9a", nail="fff0c8")
    C.mat("eye", "3affe0", glow=1.0)
    C.mat("gem", "2ae0c8", glow=0.8)
    C.mat("sand", "f0d080", glow=0.2)
    rnd = random.Random(3)
    cl = Clay(C, "Hand", res=0.024)
    cl.chain([(0, 0.06, -0.1), (0, 0.04, 0.5), (0, 0.0, 0.92)], [(0.27, 0.24, 0.2), 0.24, 0.21], group="g")   # forearm
    cl.add((0, -0.02, 1.25), (0.36, 0.15, 0.34), group="g")                     # palm
    cl.add((0, 0.02, 1.08), (0.24, 0.12, 0.14), group="g")                     # heel of the hand
    fingers = []
    for k, (x, ln, lean) in enumerate([(-0.2, 0.52, -0.18), (-0.07, 0.62, -0.05), (0.07, 0.6, 0.05),
                                       (0.2, 0.48, 0.16)]):
        b = V((x, -0.02, 1.5))
        p1 = b + V((lean * 0.3, -0.08, ln * 0.4))
        p2 = p1 + V((lean * 0.3, -0.12, ln * 0.33))
        p3 = p2 + V((lean * 0.2, -0.14, ln * 0.22))                           # fingertips curl towards you
        cl.chain([tuple(b), tuple(p1), tuple(p2), tuple(p3)], [0.09, 0.08, 0.07, 0.058], group="g")
        for j in (p1, p2):
            cl.add(tuple(j), (0.09, 0.09, 0.085), group="g")                   # knuckles
        fingers.append((b, p1, p2, p3))
    th = [V((-0.3, -0.05, 1.15)), V((-0.44, -0.12, 1.32)), V((-0.5, -0.2, 1.5))]   # thumb
    cl.chain([tuple(p) for p in th], [0.11, 0.09, 0.07], group="g")
    hand = cl.build({"g": "e8b030"}, voxel=0.012, relax=2, budget=7000, ao=0.6)
    recolor(hand, lambda p, n: smoothstep(0.3, 1.0, n.z) * 0.5 + smoothstep(0.2, 0.9, -n.y) * 0.25, "fff0a0")
    recolor(hand, lambda p, n: smoothstep(0.5, 0.0, p.z) * 0.5, "8a5a1a")
    # the Eye of the Sun opening in the palm
    pc = V((0, -0.16, 1.25))
    glow(hand, lambda p, n: smoothstep(0.06, 0.0, abs((V((p.x, 0, (p.z - pc.z) * 1.9))).length - 0.17))
         * smoothstep(-0.05, -0.12, p.y), "2ae0c8")
    C.ellipsoid("Eye", tuple(pc + V((0, -0.01, 0))), (0.11, 0.03, 0.06), "eye")
    C.ellipsoid("Pupil", tuple(pc + V((0, -0.035, 0))), (0.03, 0.01, 0.05), "lapis")
    C.tube("EyeTail", [tuple(pc + V((0.02, -0.02, -0.06))), tuple(pc + V((0.04, -0.02, -0.16))),
                       tuple(pc + V((0.1, -0.02, -0.2)))], [0.014, 0.012, 0.004], "lapis", None, res=6)
    C.tube("EyeBrow", [tuple(pc + V((-0.13, -0.02, 0.09))), tuple(pc + V((0, -0.03, 0.12))),
                       tuple(pc + V((0.14, -0.02, 0.08)))], [0.012, 0.016, 0.006], "lapis", None, res=6)
    # nails and rings
    for k, (b, p1, p2, p3) in enumerate(fingers):
        d = (p3 - p2).normalized()
        C.ellipsoid(f"Nail{k}", tuple(p3 + d * 0.035 + V((0, -0.02, 0))), (0.04, 0.025, 0.05), "nail")
        if k in (1, 3):
            C.ellipsoid(f"Ring{k}", tuple(p1), (0.085, 0.085, 0.035), "gold", rot=(-15, 0, 0))
            C.ellipsoid(f"RingGem{k}", tuple(p1 + V((0, -0.08, 0))), (0.03, 0.02, 0.03), "gem")
    # lapis-and-gold bracer
    for k, z in enumerate((0.55, 0.65, 0.75, 0.85)):
        C.lathe(f"Bracer{k}", [(0.255, -0.04), (0.275, 0.0), (0.255, 0.04)], "lapis" if k % 2 else "gold", None,
                segs=28)
        from mathutils import Matrix
        C.parts[-1][0].data.transform(Matrix.Translation((0, 0.03, z)))
    C.ellipsoid("BracerGem", (0, -0.24, 0.7), (0.06, 0.03, 0.07), "gem")
    # the dune it bursts from, sand pouring from the fingers and swirling round
    cl2 = Clay(C, "Dune", res=0.04)
    cl2.add((0, 0.05, 0.0), (0.7, 0.62, 0.2), group="s")
    for k in range(6):
        a = 2 * math.pi * k / 6
        cl2.add((math.cos(a) * 0.42, 0.05 + math.sin(a) * 0.38, 0.05), (0.24, 0.22, 0.11), group="s")
    dune = cl2.build({"s": "e8c070"}, voxel=0.025, relax=3, budget=2500, ao=0.5)
    recolor(dune, lambda p, n: smoothstep(0.3, 1.0, n.z) * 0.4, "fff0c0")
    for k, (b, p1, p2, p3) in enumerate(fingers):
        if k in (0, 2):
            pts = [tuple(p3 + V((0, -0.02, -0.02))), tuple(p3 + V((0.02, -0.1, -0.4))), tuple(p3 + V((0.04, -0.12, -0.9)))]
            fx.tongue(C, f"Pour{k}", pts, 0.04, stops=SAND[::-1], glow=0.15)
    for j in range(8):
        a = 2 * math.pi * j / 8
        b = V((math.cos(a) * 0.55, 0.05 + math.sin(a) * 0.48, 0.1))
        tang = V((-math.sin(a), math.cos(a), 0.15))
        fx.tongue(C, f"Gust{j}", fx.sweep(tuple(b), (0, 0, 1), tuple(tang), rnd.uniform(0.4, 0.6), flick=0.4), 0.05,
                  stops=SAND, glow=0.2)
