"""Mother Mycelium (Mushroom Forest legendary spell): the mushroom at the heart of the forest, risen from the
ground. A colossal toadstool with a twisted stem of glowing veins, roots clawing across the earth, a vast violet
cap spotted with light, gills that glow underneath, a ring of little glowing mushrooms and spores drifting up."""
import math
import random
from mathutils import Vector as V
from forge import fx
from forge.sculpt import Clay, recolor, smoothstep, glow, cracks


def build(C):
    C.palette(root="5a4030")
    C.mat("spore", "8affd8", glow=1.0)
    C.mat("spore2", "d88aff", glow=1.0)
    rnd = random.Random(5)
    cl = Clay(C, "Shroom", res=0.03)
    stem = [(0, 0, 0.05), (0.06, 0.02, 0.5), (-0.03, -0.02, 0.95), (0.02, 0, 1.32)]
    cl.chain(stem, [(0.36, 0.36, 0.2), 0.24, 0.2, 0.22], group="stem")
    for k in range(7):                                                   # root flare
        a = 2 * math.pi * k / 7 + 0.3
        cl.chain([(math.cos(a) * 0.2, math.sin(a) * 0.2, 0.12), (math.cos(a) * 0.55, math.sin(a) * 0.55, 0.04)],
                 [0.12, 0.05], group="stem")
    cl.add((0, 0, 1.55), (0.92, 0.92, 0.42), group="cap")                # vast cap
    cl.add((0, 0, 1.78), (0.55, 0.55, 0.25), group="cap")
    cl.add((0, 0, 1.33), (0.8, 0.8, 0.2), group="gill", neg=True)        # hollow underside
    cl.add((0, 0, 1.42), (0.86, 0.86, 0.06), group="gill")
    body = cl.build({"stem": "e8dcc8", "cap": "6a2aa0", "gill": "f0b8e8"}, voxel=0.016, relax=3, budget=7000, ao=0.6)
    recolor(body, lambda p, n: smoothstep(1.6, 2.0, p.z) * 0.5, "a84ad8")
    # glowing spots on the cap, glowing gills under it, glowing veins up the stem
    spots = [V((math.cos(a) * r, math.sin(a) * r, 0)) for a, r in
             [(rnd.uniform(0, 6.28), rnd.uniform(0.1, 0.8)) for _ in range(16)]]

    def capspots(p, n):
        if p.z < 1.55 or n.z < 0.1:
            return 0.0
        return max(smoothstep(0.13, 0.08, (V((p.x, p.y, 0)) - s).length) for s in spots)
    glow(body, capspots, "8affd8")

    def gills(p, n):
        if not (1.25 < p.z < 1.5) or n.z > -0.2:
            return 0.0
        a = math.atan2(p.y, p.x)
        return 0.6 + 0.4 * smoothstep(0.3, 0.9, abs(math.sin(a * 18)))
    glow(body, gills, "f08ae8")
    glow(body, lambda p, n: cracks(p, 0.14, 0.08, seed=2) * smoothstep(1.35, 1.2, p.z), "6affc8", strength=0.9)
    # ring of little glowing mushrooms round the foot
    for k in range(7):
        a = 2 * math.pi * k / 7 + 0.7
        r = rnd.uniform(0.6, 0.85)
        b = V((math.cos(a) * r, math.sin(a) * r, 0.0))
        h = rnd.uniform(0.18, 0.35)
        C.tube(f"MiniStem{k}", [tuple(b), tuple(b + V((0.02, 0, h)))], [0.04, 0.03], "root", None, res=4)
        C.ellipsoid(f"MiniCap{k}", tuple(b + V((0.02, 0, h))), (0.09, 0.09, 0.05), "spore" if k % 2 else "spore2")
    # roots clawing across the ground
    for k in range(6):
        a = 2 * math.pi * k / 6
        pts = [(math.cos(a) * 0.4, math.sin(a) * 0.4, 0.06), (math.cos(a + 0.2) * 0.8, math.sin(a + 0.2) * 0.8, 0.03),
               (math.cos(a + 0.1) * 1.15, math.sin(a + 0.1) * 1.15, 0.02)]
        r_ = C.tube(f"Root{k}", pts, [0.06, 0.035, 0.01], fx.paint_mat("Fire"), None, res=4, bevel=1)
        fx.paint_along(r_, pts, [(0, "5a4030"), (0.7, "4a3020"), (1, "6affc8")], glow=0.3)
    # spores drifting up
    for k in range(14):
        a = rnd.uniform(0, 6.28)
        r = rnd.uniform(0.3, 1.1)
        C.ellipsoid(f"Spore{k}", (math.cos(a) * r, math.sin(a) * r, rnd.uniform(0.4, 2.3)), (0.03,) * 3,
                    "spore" if k % 2 else "spore2")
