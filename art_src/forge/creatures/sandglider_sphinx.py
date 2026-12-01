"""Sandglider Sphinx (Sunny Dunes, 6, legend): a sand-djinn sphinx, the living statue of a desert temple. It has
no hind legs: below a lion's chest and great clawed forearms its body pours away into the whirling sandstorm
it glides on. A gold pharaoh's death-mask for a face with eyes of glowing turquoise and a third eye on the brow,
a striped nemes headdress with a cobra crown, a sandstone body cracked with turquoise light and banded with
glowing hieroglyphs, a jewelled collar, a temple fan of falcon wings, and a blazing sun disc turning behind it."""
import math
import random
from mathutils import Vector as V, Matrix
from forge import fx
from forge.core import srgb
from forge.sculpt import Clay, recolor, smoothstep, glow, cracks, _h3

PRIM = [(0.0, "ffd23a"), (0.55, "f0b030"), (0.62, "fff0c0"), (0.68, "2a5ad8"), (1.0, "16226a")]
SEC = [(0.0, "ffd23a"), (0.6, "e8a828"), (0.66, "c8302a"), (0.74, "2a5ad8"), (1.0, "1a2a8a")]
COV = [(0.0, "1ec8b8"), (0.55, "1ec8b8"), (0.62, "1a3a9a"), (1.0, "1a3a9a")]
LESSER = [(0.0, "ffd23a"), (0.55, "ffd23a"), (0.65, "c8302a"), (1.0, "c8302a")]
SAND = [(0.0, "c89a4a"), (0.35, "e8c070"), (0.75, "f4d48a"), (1.0, "fff4d8")]


def rigid(C, ob):
    """A sculpted part that moves with its one bone instead of being heat weighted (masks, headdresses)."""
    C.auto_weight.discard(ob.name)


def build(C):
    C.palette(gold="ffd23a", blue="1a3a9a", kohl="0a0a14", claw="2a1a0a", fang="fff8e8")
    C.mat("eye", "3affe0", glow=1.0)
    C.mat("gem", "2ae0c8", glow=0.7)
    C.mat("ruby", "ff2a4a", glow=0.5)
    C.mat("sun", "ffb43a", glow=0.9)
    C.mat("sunray", "ffd86a", glow=1.0)
    C.mat("sand", "f4d48a", glow=0.3)
    C.lean = True
    C.plan, C.attack, C.hover = "flyer", "swipe", 0.3
    # ---- skeleton (faces -y): an upright torso over a tail of sand
    C.bone("root", (0, 0, 0), (0, 0, 0.3), deform=False)
    C.bone("hips", (0, 0, 0.75), (0, -0.02, 1.05), "root")
    C.bone("chest", (0, -0.02, 1.05), (0, -0.04, 1.38), "hips")
    C.bone("neck", (0, -0.04, 1.38), (0, -0.06, 1.52), "chest")
    C.bone("head", (0, -0.06, 1.52), (0, -0.06, 1.86), "neck")
    C.spine, C.neck, C.head = ["hips", "chest"], ["neck"], "head"
    tail = [(0, 0.0, 0.75), (0, 0.06, 0.42), (0, 0.1, 0.06)]
    for i in range(2):
        C.bone(f"tail{i + 1}", tail[i], tail[i + 1], "hips" if i == 0 else f"tail{i}")
        C.tail.append(f"tail{i + 1}")
    arms = {}
    for side, sx in (("L", -1), ("R", 1)):
        sh, el, pw = (0.3 * sx, -0.04, 1.3), (0.48 * sx, 0.1, 0.98), (0.4 * sx, -0.36, 0.74)
        up = C.bone(f"arm.{side}", sh, el, "chest")
        lo = C.bone(f"forearm.{side}", el, pw, up)
        C.arms.append((up, lo, side))
        arms[side] = (sh, el, pw)

    # ---- sculpted sandstone torso: lion's chest, mighty forearms and paws, pouring away into sand
    cl = Clay(C, "Body", res=0.022)
    cl.add((0, -0.04, 1.15), (0.3, 0.24, 0.28), group="stone")                         # chest
    cl.mirror((0.13, -0.2, 1.18), (0.13, 0.1, 0.13), group="stone")                    # pectorals
    cl.mirror((0.27, -0.02, 1.27), (0.15, 0.16, 0.15), group="stone")                  # shoulders
    cl.add((0, 0.06, 1.24), (0.24, 0.16, 0.2), group="stone")                          # back
    cl.add((0, -0.02, 0.92), (0.22, 0.18, 0.2), group="stone")                         # belly
    cl.mirror((0.07, -0.16, 0.95), (0.07, 0.05, 0.06), group="stone")                  # abdominal plates
    cl.chain([(0, 0.0, 0.76), (0, 0.04, 0.55), (0, 0.08, 0.34)], [(0.17, 0.14, 0.12), 0.1, 0.045], group="sand")
    cl.chain([(0, -0.04, 1.34), (0, -0.06, 1.5)], [0.13, 0.1], group="stone")          # neck
    for side, sx in (("L", -1), ("R", 1)):
        sh, el, pw = arms[side]
        cl.chain([sh, el], [(0.15, 0.16, 0.16), 0.11], group="stone")                  # upper arm
        cl.add(tuple(V(sh).lerp(V(el), 0.45) + V((0.03 * sx, -0.04, 0))), (0.09, 0.1, 0.12), group="stone")  # biceps
        cl.chain([el, pw], [0.11, 0.09], group="stone")                                # forearm
        cl.add((pw[0], pw[1] - 0.04, pw[2] - 0.02), (0.13, 0.14, 0.08), group="stone") # great paw
        for k in (-1, 0, 1):
            cl.add((pw[0] + 0.05 * k, pw[1] - 0.14, pw[2] - 0.03), (0.035, 0.05, 0.035), group="stone")
    body = cl.build({"stone": "d4a35a", "sand": "e8c070"}, voxel=0.011, relax=3, budget=12000,
                    texture={"type": 'CLOUDS', "scale": 0.05, "strength": 0.008})
    recolor(body, lambda p, n: smoothstep(0.4, 1.0, n.z) * 0.3, "f0c880")
    recolor(body, lambda p, n: smoothstep(0.0, -0.8, n.z) * 0.4, "8a5a2a")
    glow(body, lambda p, n: cracks(p, 0.27, 0.045, seed=5) * smoothstep(0.82, 0.9, p.z), "2ae0c8", strength=0.9)

    def glyphs(p, n):
        """Bands of glowing hieroglyphs round the upper arms and across the belly."""
        for z0, z1, xmin in ((0.86, 0.98, 0.0), (1.1, 1.2, 0.33)):
            if z0 - 0.01 < p.z < z1 + 0.01 and abs(p.x) >= xmin:
                edge = max(smoothstep(0.008, 0.0, abs(p.z - z0)), smoothstep(0.008, 0.0, abs(p.z - z1)))
                if not (z0 + 0.015 < p.z < z1 - 0.015):
                    return edge
                u = math.atan2(p.x, -p.y) * 0.3 if xmin == 0 else p.y
                i, j = math.floor(u / 0.028), math.floor((p.z - z0) / 0.028)
                cell = 1.0 if _h3(i, j, 1 if p.x > 0 else 2, 5) > 0.5 else 0.0
                return max(edge, cell * (1.0 if i % 4 != 3 else 0.0) * 0.9)
        return 0.0
    glow(body, glyphs, "2ae0c8")
    for side, sx in (("L", -1), ("R", 1)):
        sh, el, pw = arms[side]
        for k in (-1, 0, 1):
            b = V((pw[0] + 0.05 * k, pw[1] - 0.17, pw[2] - 0.03))
            C.cone(f"Claw{side}{k}", tuple(b), tuple(b + V((0.01 * k, -0.05, -0.06))), 0.018, "claw",
                   f"forearm.{side}", segs=6)
        for k in range(2):
            c = V(el).lerp(V(pw), 0.3 + 0.35 * k)
            C.ellipsoid(f"Bracer{side}{k}", tuple(c), (0.1, 0.1, 0.035), "gold" if k == 0 else "blue",
                        f"forearm.{side}", rot=(-60, 0, 0))

    # ---- the gold death-mask face
    hc = V((0, -0.06, 1.64))
    mk = Clay(C, "Mask", res=0.012)
    mk.add(tuple(hc + V((0, -0.06, 0.0))), (0.11, 0.08, 0.14), group="g")             # face
    mk.add(tuple(hc + V((0, -0.09, 0.08))), (0.1, 0.05, 0.05), group="g")             # forehead
    mk.mirror(tuple(hc + V((0.045, -0.13, 0.045))), (0.045, 0.02, 0.015), rot=(0, 0, -10), group="g")   # brows
    mk.chain([tuple(hc + V((0, -0.14, 0.03))), tuple(hc + V((0, -0.165, -0.04)))], [0.02, 0.028], group="g")  # nose
    mk.mirror(tuple(hc + V((0.07, -0.11, -0.02))), (0.04, 0.03, 0.035), group="g")     # cheekbones
    mk.add(tuple(hc + V((0, -0.14, -0.085))), (0.042, 0.02, 0.013), group="g")         # upper lip
    mk.add(tuple(hc + V((0, -0.135, -0.105))), (0.036, 0.018, 0.012), group="g")       # lower lip
    mk.add(tuple(hc + V((0, -0.12, -0.14))), (0.045, 0.035, 0.035), group="g")         # chin
    mk.mirror(tuple(hc + V((0.045, -0.14, 0.005))), (0.03, 0.02, 0.014), group="g", neg=True, stiff=1.5)
    mb = mk.build({"g": "ffcf4a"}, voxel=0.006, relax=2, budget=5000, ao=0.5, bone="head")
    rigid(C, mb)
    for mx in (-1, 1):
        e = hc + V((0.045 * mx, -0.13, 0.005))
        C.ellipsoid(f"Eye{mx}", tuple(e), (0.028, 0.012, 0.012), "eye", "head", rot=(0, 0, -8 * mx))
        C.tube(f"Kohl{mx}", [tuple(e + V((-0.03 * mx, -0.005, 0.012))), tuple(e + V((0.02 * mx, -0.004, 0.014))),
                             tuple(e + V((0.07 * mx, 0.02, 0.0)))], [0.005, 0.006, 0.002], "kohl", "head", res=6)
        C.tube(f"Brow{mx}", [tuple(e + V((-0.025 * mx, -0.012, 0.04))), tuple(e + V((0.03 * mx, -0.008, 0.045))),
                             tuple(e + V((0.065 * mx, 0.01, 0.03)))], [0.007, 0.008, 0.003], "blue", "head", res=6)
    C.tube("Beard", [tuple(hc + V((0, -0.12, -0.17))), tuple(hc + V((0, -0.12, -0.27))),
                     tuple(hc + V((0, -0.1, -0.36)))], [0.03, 0.027, 0.024], "blue", "head")
    for k in range(3):
        C.ellipsoid(f"BeardBand{k}", tuple(hc + V((0, -0.12, -0.21 - 0.05 * k))), (0.033, 0.033, 0.008), "gold",
                    "head")
    # ---- nemes headdress framing the mask, cobra crown and third eye
    cr = hc + V((0, 0.02, 0.02))
    ne = Clay(C, "Nemes", res=0.016)
    ne.add(tuple(cr + V((0, 0.04, 0.07))), (0.17, 0.18, 0.13), group="g")
    ne.mirror(tuple(cr + V((0.16, 0.04, -0.06))), (0.07, 0.13, 0.15), rot=(0, 10, 0), group="g")
    ne.add(tuple(cr + V((0, 0.16, -0.06))), (0.15, 0.08, 0.15), group="g")
    for sx in (-1, 1):
        ne.chain([tuple(cr + V((0.15 * sx, -0.02, -0.12))), tuple(cr + V((0.15 * sx, -0.08, -0.3))),
                  tuple(cr + V((0.14 * sx, -0.1, -0.42)))], [(0.06, 0.03, 0.05), (0.065, 0.025, 0.05),
                                                              (0.06, 0.025, 0.04)], group="g")
    ne.add(tuple(cr + V((0, -0.12, -0.06))), (0.115, 0.1, 0.15), group="g", neg=True)
    nb = ne.build({"g": "ffd23a"}, voxel=0.01, relax=2, budget=5000, ao=0.35, bone="head")
    rigid(C, nb)
    recolor(nb, lambda p, n: smoothstep(0.42, 0.5, (p.z * 13) % 1.0) * smoothstep(0.92, 0.84, (p.z * 13) % 1.0),
            "1a3a9a")
    C.cone("Uraeus", tuple(cr + V((0, -0.13, 0.11))), tuple(cr + V((0, -0.18, 0.26))), 0.03, "gold", "head", segs=8,
           smooth=True)
    C.ellipsoid("UraeusHood", tuple(cr + V((0, -0.17, 0.21))), (0.045, 0.015, 0.05), "gold", "head")
    C.ellipsoid("UraeusGem", tuple(cr + V((0, -0.185, 0.21))), (0.02, 0.01, 0.024), "ruby", "head")
    C.ellipsoid("ThirdEye", tuple(cr + V((0, -0.165, 0.07))), (0.032, 0.012, 0.018), "eye", "head")

    # ---- broad collar across the chest
    co = Clay(C, "Collar", res=0.014)
    for k in range(11):
        a = math.pi * (0.02 + 0.96 * k / 10)
        co.add((math.cos(a) * 0.22, -0.06 - math.sin(a) * 0.16, 1.36 - math.sin(a) * 0.1), (0.075, 0.05, 0.1),
               rot=(30, 0, math.degrees(a) - 90), group="g")
    cb = co.build({"g": "ffd23a"}, voxel=0.01, relax=2, budget=2500, ao=0.3, bone="chest")
    rigid(C, cb)
    c0 = V((0, -0.02, 1.42))
    recolor(cb, lambda p, n: smoothstep(0.02, 0.0, abs((p - c0).length - 0.22) - 0.015), "1a3a9a")
    recolor(cb, lambda p, n: smoothstep(0.02, 0.0, abs((p - c0).length - 0.28) - 0.012), "1ec8b8")
    C.ellipsoid("CollarGem", (0, -0.27, 1.22), (0.05, 0.025, 0.055), "gem", "chest")

    # ---- the sandstorm it glides on: tongues of sand spiralling down from the waist to a point
    rs = random.Random(4)
    for j in range(10):
        a0 = 2 * math.pi * j / 10
        pts = []
        for s in range(8):
            t = s / 7
            a = a0 + t * math.pi * 1.4
            r = 0.2 * (1 - t) + 0.06 + 0.1 * math.sin(t * math.pi)
            pts.append((math.cos(a) * r, 0.03 + 0.07 * t + math.sin(a) * r, 0.8 - 0.74 * t))
        fx.tongue(C, f"Storm{j}", pts, 0.07, stops=SAND, glow=0.15, allowed=["tail1", "tail2"])
    C.bone("sand", (0, 0.05, 0.1), (0, 0.05, 0.5), "root", fx=True)
    C.extra_idle.append(lambda P, t: P.r("sand", 'Z', -360 * t))
    for j in range(8):
        a = 2 * math.pi * j / 8 + rs.uniform(-0.2, 0.2)
        b = V((math.cos(a) * 0.4, 0.08 + math.sin(a) * 0.4, 0.04))
        tang = V((-math.sin(a), math.cos(a), 0.0))
        fx.tongue(C, f"Gust{j}", fx.sweep(tuple(b), (0.1 * math.cos(a), 0.1 * math.sin(a), 1.0), tuple(tang),
                                          rs.uniform(0.3, 0.5), flick=0.4), 0.032, stops=SAND, glow=0.2, bone="sand")
        for g in range(2):
            q = b + tang * rs.uniform(0.15, 0.35) + V((0, 0, rs.uniform(0.2, 0.5)))
            C.ellipsoid(f"Grain{j}{g}", tuple(q), (0.013, 0.013, 0.013), "sand", "sand")

    # ---- temple fan of falcon wings from the upper back
    nrm = V((0, -1, 0.08)).normalized()
    for side, sx in (("L", -1), ("R", 1)):
        sh = V((0.14 * sx, 0.12, 1.3))
        el = sh + V((0.22 * sx, 0.04, 0.45))
        tip = sh + V((0.55 * sx, 0.08, 0.8))
        u = C.bone(f"wing.{side}", tuple(sh), tuple(el), "chest", fx=True)
        lo = C.bone(f"wing2.{side}", tuple(el), tuple(tip), u, fx=True)
        C.wings.append((u, lo, side))
        C.tube(f"WingArm{side}", [sh, (sh + el) / 2 + V((0, -0.01, 0.03)), el], [0.06, 0.05, 0.04], "gold", u)
        C.tube(f"WingHand{side}", [el, (el + tip) / 2 + V((0, 0, 0.02)), tip], [0.04, 0.032, 0.014], "gold", lo)

        def fdir(t):
            return V((0.25 * sx, 0.06, -1.0)).lerp(V((1.0 * sx, 0.06, 0.55)),
                                                    max(0.0, t - 0.3) / 0.7 if t > 0.3 else 0.0).normalized()

        def along(t):
            return sh.lerp(el, t / 0.4) if t < 0.4 else el.lerp(tip, (t - 0.4) / 0.6)
        for k in range(15):
            t = k / 14
            ln = 0.5 + 0.2 * smoothstep(0.3, 0.8, t) - 0.08 * smoothstep(0.9, 1.0, t)
            fx.feather(C, f"Fl{side}{k}", tuple(along(t)), tuple(fdir(t)), ln, 0.068, tuple(nrm),
                       PRIM if t > 0.4 else SEC, bone=u if t < 0.4 else lo, bend=0.03)
        for k in range(13):
            t = k / 12
            fx.feather(C, f"Gc{side}{k}", tuple(along(t * 0.97) + nrm * 0.025), tuple(fdir(t)), 0.27, 0.062,
                       tuple(nrm), COV, bone=u if t < 0.4 else lo, bend=0.02)
        for k in range(11):
            t = k / 10
            fx.feather(C, f"Lc{side}{k}", tuple(along(t * 0.95) + nrm * 0.045), tuple(fdir(t)), 0.14, 0.058,
                       tuple(nrm), LESSER, bone=u if t < 0.4 else lo, bend=0.01)

    # ---- sun disc blazing behind the head, its rays turning
    sc = V((0, 0.2, 2.02))
    C.bone("halo", tuple(sc), tuple(sc + V((0, -0.3, 0))), "chest", fx=True)
    C.extra_idle.append(lambda P, t: P.r("halo", 'Y', 360 * t))
    C.lathe("SunDisc", [(0.0, -0.025), (0.07, -0.03), (0.15, -0.025), (0.165, 0.0), (0.15, 0.025), (0.0, 0.025)],
            fx.paint_mat("Fire"), "halo", segs=40)
    disc = C.parts[-1][0]
    disc.data.transform(Matrix.Translation(sc) @ Matrix.Rotation(math.radians(90), 4, 'X'))
    col = disc.data.color_attributes.new("Col", 'FLOAT_COLOR', 'POINT')
    for i, v in enumerate(disc.data.vertices):
        t = (V((v.co.x, 0, v.co.z)) - V((sc.x, 0, sc.z))).length / 0.165
        c = V(srgb("fff6c8")).lerp(V(srgb("ffc83a")), smoothstep(0.0, 0.5, t)).lerp(V(srgb("ff7a1a")),
                                                                                    smoothstep(0.6, 1.0, t))
        c = c.lerp(V(srgb("c8501a")), smoothstep(0.04, 0.0, abs(t - 0.72)) * 0.8)
        col.data[i].color = (c.x, c.y, c.z, 0.05)
    C.lathe("SunRim", [(0.19, -0.02), (0.215, 0.0), (0.19, 0.02)], "gold", "halo", segs=40)
    C.parts[-1][0].data.transform(Matrix.Translation(sc + V((0, -0.01, 0))) @ Matrix.Rotation(math.radians(90), 4, 'X'))
    for k in range(16):
        a = 2 * math.pi * k / 16
        d = V((math.cos(a), 0, math.sin(a)))
        ln = 0.14 if k % 2 == 0 else 0.08
        C.cone(f"SunRay{k}", tuple(sc + d * 0.2 + V((0, 0.01, 0))), tuple(sc + d * (0.2 + ln)), 0.022, "sunray",
               "halo", segs=4)
