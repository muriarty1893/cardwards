"""Grand Confection (Candy Hills legendary spell): the cake to end all cakes, dropped from the sky at the height
of the party. Three towering tiers (strawberry, vanilla, chocolate) with piped swirls at every rim, icing
dripping down the sides, sprinkles, glossy cherries, a crown of lit candles with flickering flames, a giant
cherry on top, and confetti bursting all around it."""
import math
import random
from mathutils import Vector as V, Matrix
from forge import fx
from forge.sculpt import smoothstep

FLAME = [(0.0, "fff6c8"), (0.4, "ffd24a"), (1.0, "ff7a2a")]
SPRINKLES = ["ff4a8a", "4ad8ff", "ffe04a", "8aff6a", "c86aff", "ffffff"]


def build(C):
    C.palette(strawberry="ff8ac8", vanilla="fff2dc", choco="7a3a1a", icing="ffffff", pink_icing="ffb8e0",
              cherry="e8102a", wax="ffe8f4", wax2="ff6aa8", plate="ffd8ec")
    for i, h in enumerate(SPRINKLES):
        C.mat(f"spr{i}", h, glow=0.25)
    C.mat("conf0", "ffe04a", glow=0.4)
    C.mat("conf1", "4ad8ff", glow=0.4)
    C.mat("conf2", "ff4a8a", glow=0.4)
    rnd = random.Random(6)
    tiers = [(0.82, 0.08, 0.5, "choco", "pink_icing"), (0.62, 0.6, 0.45, "vanilla", "pink_icing"),
             (0.42, 1.07, 0.4, "strawberry", "icing")]
    C.lathe("Plate", [(0.0, 0.0), (0.98, 0.0), (1.02, 0.04), (0.98, 0.08), (0.0, 0.08)], "plate", None, segs=40)
    for t, (r, z0, h, cake, ice) in enumerate(tiers):
        C.lathe(f"Tier{t}", [(0.0, z0), (r, z0), (r * 1.01, z0 + h * 0.5), (r, z0 + h), (0.0, z0 + h)], cake, None,
                segs=40)
        C.lathe(f"Top{t}", [(0.0, z0 + h), (r * 1.02, z0 + h), (r * 1.03, z0 + h + 0.03), (0.0, z0 + h + 0.03)], ice,
                None, segs=40)
        n_sw = int(r * 22)
        for k in range(n_sw):                                       # piped swirls round the rim
            a = 2 * math.pi * k / n_sw
            for zz, rr in ((z0 + h + 0.02, r * 0.97), (z0 + 0.02, r * 1.02)):
                C.ellipsoid(f"Swirl{t}{k}{int(zz * 100)}", (math.cos(a) * rr, math.sin(a) * rr, zz),
                            (0.048, 0.048, 0.042), ice)
        for k in range(int(r * 14)):                                # icing drips
            a = 2 * math.pi * (k + rnd.uniform(-0.3, 0.3)) / int(r * 14)
            ln = rnd.uniform(0.08, 0.22)
            top = V((math.cos(a) * r * 1.01, math.sin(a) * r * 1.01, z0 + h))
            C.tube(f"Drip{t}{k}", [tuple(top), tuple(top - V((0, 0, ln)))], [0.03, 0.036], ice, None, res=4)
            C.ellipsoid(f"DripEnd{t}{k}", tuple(top - V((0, 0, ln))), (0.036, 0.036, 0.04), ice)
        for k in range(int(r * 30)):                                # sprinkles on the sides
            a = rnd.uniform(0, 2 * math.pi)
            z = rnd.uniform(z0 + 0.08, z0 + h * 0.6)
            p = V((math.cos(a) * r * 1.02, math.sin(a) * r * 1.02, z))
            C.ellipsoid(f"Spr{t}{k}", tuple(p), (0.012, 0.012, 0.03), f"spr{k % len(SPRINKLES)}",
                        rot=(rnd.uniform(0, 90), rnd.uniform(0, 90), 0))
        for k in range(int(r * 8)):                                 # cherries on the ledges
            a = 2 * math.pi * (k + 0.5) / int(r * 8)
            C.ellipsoid(f"Cherry{t}{k}", (math.cos(a) * (r - 0.1), math.sin(a) * (r - 0.1), z0 + h + 0.08),
                        (0.06, 0.06, 0.06), "cherry")
    # crown of lit candles and a giant cherry on top
    zt = 1.07 + 0.4 + 0.03
    for k in range(7):
        a = 2 * math.pi * k / 7
        b = V((math.cos(a) * 0.28, math.sin(a) * 0.28, zt))
        C.tube(f"Candle{k}", [tuple(b), tuple(b + V((0, 0, 0.32)))], [0.035, 0.035], "wax" if k % 2 else "wax2", None,
               res=4)
        fx.tongue(C, f"Flame{k}", fx.sweep(tuple(b + V((0, 0, 0.33))), (0, 0, 1), (0, 0.2, 1), 0.16, flick=0.1),
                  0.035, stops=FLAME)
    C.ellipsoid("TopCherry", (0, 0, zt + 0.14), (0.15, 0.15, 0.14), "cherry")
    C.tube("CherryStem", [(0, 0, zt + 0.26), (0.03, 0.02, zt + 0.4), (0.1, 0.02, zt + 0.48)], [0.015, 0.012, 0.01],
           "choco", None, res=4)
    C.ellipsoid("CherryShine", (-0.05, -0.08, zt + 0.2), (0.035, 0.02, 0.03), "icing")
    # confetti bursting around it
    for k in range(26):
        a = rnd.uniform(0, 2 * math.pi)
        r = rnd.uniform(0.9, 1.4)
        p = (math.cos(a) * r, math.sin(a) * r, rnd.uniform(0.3, 2.2))
        C.box(f"Conf{k}", p, (0.06, 0.035, 0.008), f"conf{k % 3}", None,
              rot=(rnd.uniform(0, 180), rnd.uniform(0, 180), rnd.uniform(0, 180)), bevel=0.1)
