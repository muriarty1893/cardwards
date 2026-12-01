"""Eternal Winter (Frost Peaks legendary spell): a glacier spire torn from the mountain's heart. A cluster of
towering hexagonal ice crystals, deep blue at the root and white at the points, with aurora light (green into
violet) burning inside, rising from a drift of snow, ringed with icicles and glittering snowflakes."""
import math
import random
from mathutils import Vector as V, Matrix
from forge import fx
from forge.core import srgb
from forge.sculpt import Clay, recolor, smoothstep, fbm


def crystal(C, name, base, axis, r, h, rnd):
    """A six-sided ice crystal with a faceted point, painted deep blue -> cyan -> white with aurora bands."""
    prof = [(r * 0.9, 0.0), (r, h * 0.15), (r * 0.96, h * 0.72), (0.0, h)]
    C.lathe(name, prof, fx.paint_mat("Ice"), None, segs=6, smooth=False)
    ob = C.parts[-1][0]
    q = V((0, 0, 1)).rotation_difference(V(axis).normalized())
    ob.data.transform(Matrix.Translation(V(base)) @ q.to_matrix().to_4x4() @
                      Matrix.Rotation(rnd.uniform(0, 1), 4, 'Z'))
    col = ob.data.color_attributes.new("Col", 'FLOAT_COLOR', 'POINT')
    bb, ax = V(base), V(axis).normalized()
    for i, v in enumerate(ob.data.vertices):
        t = max(0.0, min(1.0, (v.co - bb).dot(ax) / h))
        c = V(srgb("123a8a")).lerp(V(srgb("3ad8ff")), smoothstep(0.0, 0.6, t)).lerp(V(srgb("f4ffff")),
                                                                                  smoothstep(0.65, 0.95, t))
        a = fbm(v.co, 0.25, 9)
        aur = smoothstep(0.48, 0.62, a) * smoothstep(0.85, 0.3, t)
        c = c.lerp(V(srgb("4affa8")) if a < 0.58 else V(srgb("b06aff")), aur * 0.8)
        col.data[i].color = (c.x, c.y, c.z, 1.0 - (0.25 + 0.5 * aur + 0.25 * t))
    return ob


def build(C):
    C.mat("flake", "f0fcff", glow=1.0)
    C.mat("icicle", "bfefff", glow=0.3)
    rnd = random.Random(8)
    # snow drift
    cl = Clay(C, "Drift", res=0.04)
    cl.add((0, 0, 0.0), (1.0, 0.9, 0.28), group="s")
    for k in range(8):
        a = 2 * math.pi * k / 8
        cl.add((math.cos(a) * 0.7, math.sin(a) * 0.6, 0.05), (0.3, 0.3, 0.16), group="s")
    drift = cl.build({"s": "f4faff"}, voxel=0.025, relax=3, budget=2500, ao=0.6)
    recolor(drift, lambda p, n: smoothstep(0.2, -0.5, n.z) * 0.6, "9ac8f0")
    # the spire: one great crystal and a crown of lesser ones leaning out
    crystal(C, "Spire", (0, 0, 0.0), (0, 0, 1), 0.3, 2.5, rnd)
    for k in range(7):
        a = 2 * math.pi * k / 7 + 0.4
        lean = rnd.uniform(0.35, 0.6)
        b = V((math.cos(a) * 0.32, math.sin(a) * 0.32, 0.05))
        crystal(C, f"Shard{k}", tuple(b), (math.cos(a) * lean, math.sin(a) * lean, 1.0), rnd.uniform(0.12, 0.2),
                rnd.uniform(0.9, 1.6), rnd)
    for k in range(6):
        a = 2 * math.pi * k / 6
        b = V((math.cos(a) * 0.72, math.sin(a) * 0.65, 0.08))
        crystal(C, f"Small{k}", tuple(b), (math.cos(a) * 0.5, math.sin(a) * 0.5, 1.0), 0.07, rnd.uniform(0.35, 0.6), rnd)
    # icicles hanging round the drift and snowflakes glittering in the air
    for k in range(10):
        a = 2 * math.pi * k / 10
        b = V((math.cos(a) * 0.95, math.sin(a) * 0.85, 0.16))
        C.cone(f"Icicle{k}", tuple(b), tuple(b + V((0, 0, -rnd.uniform(0.15, 0.3)))), 0.035, "icicle", None, segs=5)
    for k in range(10):
        a = rnd.uniform(0, 6.28)
        r = rnd.uniform(0.6, 1.2)
        fx.star(C, f"Flake{k}", (math.cos(a) * r, math.sin(a) * r, rnd.uniform(0.6, 2.4)), rnd.uniform(0.05, 0.09),
                "flake", None, facing=(rnd.uniform(-1, 1), -1, 0.2), points=6)
