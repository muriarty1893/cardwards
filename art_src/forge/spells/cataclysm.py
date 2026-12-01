"""Cataclysm (Ember Flats legendary spell): a mountain of magma falling from the sky. An obsidian-crusted boulder
cracking apart over a white-hot core, a roaring tail of fire streaming up behind it, broken shards and embers
tumbling in its wake."""
import math
import random
from mathutils import Vector as V
from forge import fx
from forge.sculpt import Clay, recolor, smoothstep, glow, shatter, fbm

TAIL = [(0.0, "fff4c0"), (0.15, "ffd04a"), (0.45, "ff7a1a"), (0.8, "d8281a"), (1.0, "7a1a2a")]


def build(C):
    C.palette(rock="1a1418")
    C.mat("ember", "ff8a2a", glow=1.0)
    c0 = V((0, 0, 0.75))
    rnd = random.Random(2)
    cl = Clay(C, "Rock", res=0.03)
    cl.add(tuple(c0), (0.58, 0.55, 0.55), group="r")
    for k in range(14):
        d = V((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))).normalized()
        cl.add(tuple(c0 + d * 0.45), (rnd.uniform(0.18, 0.3),) * 3, group="r")
    for k in range(5):
        d = V((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))).normalized()
        cl.add(tuple(c0 + d * 0.6), (0.12, 0.12, 0.12), group="r", neg=True)
    rock = cl.build({"r": "1e161a"}, voxel=0.016, relax=3, budget=6000, ao=0.6)
    recolor(rock, lambda p, n: smoothstep(0.3, 1.0, n.z) * 0.4, "4a3a4a")
    recolor(rock, lambda p, n: smoothstep(0.0, -0.9, n.y) * 0.5, "6a1a10")      # scorched front
    plates = shatter(C, rock, cell=0.3, gap=0.016, thick=0.07, lift=0.05, seed=4, rim="ffa83a", core_budget=3000,
                     jitter=0.8, edge="0a0608")
    glow(rock, lambda p, n: 1.0, "ff6a14")
    glow(rock, lambda p, n: smoothstep(0.45, 0.7, fbm(p, 0.2, 3)), "ffe08a")
    glow(plates, lambda p, n: smoothstep(-0.2, -0.95, n.y) * 0.85, "ff9a3a")   # leading face burning
    # roaring tail of fire streaming up and back
    for k in range(20):
        a = 2 * math.pi * k / 20
        base = c0 + V((math.cos(a) * 0.42, 0.25 + 0.15 * math.sin(a), 0.3 + math.sin(a) * 0.35))
        ln = rnd.uniform(1.0, 1.7) * (1.0 if k % 3 else 1.25)
        fx.tongue(C, f"Tail{k}", fx.sweep(tuple(base), (math.cos(a) * 0.4, 0.6, 0.8), (math.cos(a) * 0.2, 0.55, 1.0),
                                         ln, flick=0.2, sway=rnd.uniform(-0.1, 0.1)), rnd.uniform(0.2, 0.28),
                  stops=TAIL)
    for k in range(6):
        b = c0 + V((rnd.uniform(-0.2, 0.2), 0.3, rnd.uniform(0.2, 0.4)))
        fx.tongue(C, f"Core{k}", fx.sweep(tuple(b), (0, 0.5, 1.0), (0, 0.5, 1.0), rnd.uniform(0.6, 0.9), flick=0.1),
                  0.16, stops=[(0, "ffffff"), (0.5, "fff0a0"), (1, "ffa83a")])
    # broken shards and embers tumbling behind
    for k in range(6):
        p = c0 + V((rnd.uniform(-0.7, 0.7), rnd.uniform(0.4, 1.0), rnd.uniform(0.6, 1.7)))
        s = rnd.uniform(0.06, 0.12)
        C.box(f"Shard{k}", tuple(p), (s, s * 1.3, s * 0.9), "rock", None, rot=(rnd.uniform(0, 90), rnd.uniform(0, 90), 0),
              bevel=0.2)
    for k in range(14):
        p = c0 + V((rnd.uniform(-0.8, 0.8), rnd.uniform(0.2, 1.2), rnd.uniform(0.2, 2.0)))
        C.ellipsoid(f"Ember{k}", tuple(p), (0.025, 0.025, 0.04), "ember")
