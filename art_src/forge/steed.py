"""Steed: the sculpted warhorse shared by the horse legends (Pyrrhos, the Bonbon Unicorn Queen, Twinstripe
Peppermare). A heroic draft-horse build: deep chest and heavy shoulders, a high arched neck with a thick crest,
a wedge head with a strong cheek and flared nostrils, slim cannons over big feathered fetlocks and broad hooves.

    body, A = warhorse(C, {"hide": "1a1620", "muzzle": "2a2230", "feather": "2a2230"})

Clay groups: hide, muzzle, feather (fetlock hair), belly (underside, defaults to hide). Returns the body and a
dict of anchor points: crest (points along the top of the neck, poll to withers), poll, brow, eye (right side;
mirror x), nostril, tail_root, hooves {f.L, f.R, b.L, b.R}, chest, withers, croup, flank (right; mirror x).
"""
import math
from mathutils import Vector as V
from forge.sculpt import Clay

# head frame: the poll, the face line running down to the muzzle, and the forehead side of it
POLL = (0, -0.76, 2.0)
FACE = (0, -0.571, -0.821)
FACE_UP = (0, -0.821, 0.571)
FACE_TILT = 55     # degrees about x that line an ellipsoid's y radius up with the face


def head_point(x, a, b):
    """World point in the head frame (a down the face from the poll, b towards the forehead)."""
    q = V(POLL) + V(FACE) * a + V(FACE_UP) * b
    return (x, q.y, q.z)


PIVOT = (0, -0.44, 1.28)     # where the neck leaves the chest; extra heads swing about it


def head_xform(dx=0.0, yaw=0.0):
    """Maps a point of the standard neck and head to a neck leaving the chest dx to the side and turned yaw
    degrees (positive turns it towards +x). Identity for (0, 0)."""
    c, s_ = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    pv = V(PIVOT)

    def T(p):
        q = V(p) - pv
        return (q.x * c - q.y * s_ + pv.x + dx, q.x * s_ + q.y * c + pv.y, q.z + pv.z)
    return T


def skeleton(C, heads=((0.0, 0.0),)):
    C.bone("root", (0, 0, 0), (0, 0, 0.3), deform=False)
    C.bone("hips", (0, 0.5, 1.18), (0, 0.0, 1.2), "root")
    C.bone("chest", (0, 0.0, 1.2), (0, -0.42, 1.26), "hips")
    for h, (dx, yaw) in enumerate(heads):
        T, sfx = head_xform(dx, yaw), "" if h == 0 else "B" * h
        C.bone("neck" + sfx, T((0, -0.46, 1.32)), T((0, -0.6, 1.66)), "chest")
        C.bone("neck2" + sfx, T((0, -0.6, 1.66)), T(POLL), "neck" + sfx)
        C.bone("head" + sfx, T(POLL), T(head_point(0, 0.6, 0)), "neck2" + sfx)
    C.spine, C.neck, C.head = ["hips", "chest"], ["neck", "neck2"], "head"
    tail = [(0, 0.76, 1.3), (0, 0.98, 1.12), (0, 1.12, 0.86)]
    for i in range(2):
        C.bone(f"tail{i + 1}", tail[i], tail[i + 1], "hips" if i == 0 else f"tail{i}")
        C.tail.append(f"tail{i + 1}")
    legs = {}
    for side, sx in (("L", -1), ("R", 1)):
        fx, bx = 0.21 * sx, 0.2 * sx
        legs[side] = dict(
            # shoulder, knee, fetlock, hoof
            f=[(fx, -0.46, 1.02), (fx, -0.5, 0.5), (fx, -0.5, 0.2), (fx, -0.52, 0.05)],
            # hip, hock, fetlock, hoof
            b=[(bx, 0.46, 1.06), (bx, 0.66, 0.52), (bx, 0.58, 0.2), (bx, 0.57, 0.05)])
        f, b = legs[side]["f"], legs[side]["b"]
        C.bone(f"leg_f.{side}", f[0], f[1], "chest")
        C.bone(f"shin_f.{side}", f[1], f[3], f"leg_f.{side}")
        C.bone(f"leg_b.{side}", b[0], b[1], "hips")
        C.bone(f"shin_b.{side}", b[1], b[3], f"leg_b.{side}")
        C.legs += [(f"leg_f.{side}", f"shin_f.{side}", 0.0 if side == "L" else 0.5),
                   (f"leg_b.{side}", f"shin_b.{side}", 0.5 if side == "L" else 0.0)]
    return legs


def warhorse(C, colors, texture=None, voxel=0.011, budget=16000, slim=1.0, extra=None, groups=None,
             heads=((0.0, 0.0),)):
    """Skeleton plus the sculpted body. slim < 1 makes a lighter, more elegant build (mares, unicorns).
    extra(cl) adds more clay before the build (armour ridges, horns bosses, extra heads); groups maps any extra
    clay group names to colours. heads: (dx, yaw) per neck and head (two for a two-headed steed); the extra
    heads' bones are neckB/neck2B/headB... and A["heads"] has each head's transform and anchors."""
    legs = skeleton(C, heads)
    k = slim
    cl = Clay(C, "Body", res=0.022)
    # ---- trunk: deep chest, barrel, tucked belly, round croup
    cl.add((0, -0.36, 1.14), (0.3 * k, 0.3, 0.34), group="hide")                       # deep chest
    cl.mirror((0.15, -0.6, 1.02), (0.13 * k, 0.12, 0.2), rot=(-12, 0, 8), group="hide")   # breast muscles
    cl.add((0, -0.66, 1.0), (0.07, 0.06, 0.12), group="hide", neg=True, stiff=1.2)      # groove between them
    cl.add((0, 0.02, 1.14), (0.3 * k, 0.38, 0.3), group="hide")                         # ribcage barrel
    cl.add((0, 0.06, 0.94), (0.24 * k, 0.3, 0.16), group="belly")                      # belly
    cl.add((0, 0.44, 1.24), (0.28 * k, 0.3, 0.24), group="hide")                       # croup
    cl.mirror((0.17 * k, 0.54, 1.08), (0.14, 0.24, 0.3), rot=(14, 0, 0), group="hide")  # haunches
    cl.add((0, 0.7, 1.14), (0.18 * k, 0.12, 0.2), group="hide")                        # buttock
    cl.add((0, -0.34, 1.42), (0.11, 0.24, 0.1), group="hide")                          # withers
    cl.add((0, 0.1, 1.38), (0.14, 0.34, 0.06), group="hide")                           # back
    # shoulder blades slanting down to the point of the shoulder, triceps behind
    cl.mirror((0.24 * k, -0.42, 1.18), (0.1, 0.18, 0.26), rot=(-28, 0, 0), group="hide")
    cl.mirror((0.23 * k, -0.3, 0.98), (0.1, 0.14, 0.14), group="hide")
    for h, (dx, yaw) in enumerate(heads):
        T = head_xform(dx, yaw)
        tw = 0.88 if len(heads) > 1 else 1.0     # twin necks are a little slimmer

        def add(c, r, rot=(0, 0, 0), group="hide", neg=False, stiff=2.0):
            cl.add(T(c), r, (rot[0], rot[1], rot[2] + yaw), group, neg, stiff)

        def mirror(c, r, rot=(0, 0, 0), group="hide", neg=False, stiff=2.0):
            for sx in (-1, 1):
                add((c[0] * sx, c[1], c[2]), r, (rot[0], rot[1] * sx, rot[2] * sx), group, neg, stiff)

        def chain(pts, radii, group="hide"):
            cl.chain([T(p) for p in pts], radii, group=group)
        # ---- neck: rises steeply from the withers in an arch, narrowing to a clean throat latch
        chain([(0, -0.44, 1.28), (0, -0.58, 1.6), (0, -0.7, 1.88)],
              [(0.21 * k * tw, 0.26 * tw, 0.26), (0.15 * k * tw, 0.17 * tw, 0.17), (0.1, 0.1, 0.11)])
        chain([(0, -0.34, 1.46), (0, -0.47, 1.8), (0, -0.66, 2.02)], [(0.1 * tw, 0.12, 0.1), 0.09, 0.06])  # crest
        chain([(0, -0.62, 1.34), (0, -0.78, 1.7)], [(0.09, 0.08, 0.1), (0.06, 0.06, 0.07)])               # throat
        # ---- head, in its own frame: a runs down the face from the poll to the muzzle, b towards the forehead
        hp = head_point
        R = (FACE_TILT, 0, 0)
        add(hp(0, 0.04, 0.0), (0.12, 0.13, 0.1), rot=R)                                 # poll / skull
        mirror(hp(0.075, 0.13, -0.1), (0.068, 0.13, 0.13), rot=R)                        # cheeks (jowl)
        add(hp(0, 0.24, -0.11), (0.06, 0.12, 0.07), rot=R)                               # jaw underline
        chain([hp(0, 0.1, 0.04), hp(0, 0.3, 0.03), hp(0, 0.46, 0.0)],
              [(0.1, 0.08, 0.09), (0.085, 0.08, 0.09), (0.09, 0.08, 0.09)])               # face
        add(hp(0, 0.54, -0.03), (0.1, 0.09, 0.095), rot=R, group="muzzle")              # muzzle
        add(hp(0, 0.5, -0.12), (0.07, 0.07, 0.045), rot=R, group="muzzle")              # chin
        mirror(hp(0.052, 0.6, 0.02), (0.026, 0.03, 0.03), group="muzzle", neg=True, stiff=1.5)   # nostrils
        mirror(hp(0.064, 0.58, 0.02), (0.035, 0.045, 0.045), rot=R, group="muzzle")      # nostril flare
        add(hp(0, 0.58, -0.08), (0.08, 0.008, 0.05), rot=R, group="muzzle", neg=True)   # mouth line
        mirror(hp(0.09, 0.12, 0.07), (0.055, 0.06, 0.03), rot=(FACE_TILT - 10, 0, -12))  # brow ridge
        mirror(hp(0.112, 0.15, 0.02), (0.03, 0.032, 0.028), neg=True, stiff=1.5)        # eye socket
    # ---- legs
    for side, sx in (("L", -1), ("R", 1)):
        f, b = legs[side]["f"], legs[side]["b"]
        x = f[0][0]
        # foreleg: elbow, big forearm, knee, slim cannon, feathered fetlock
        cl.add((x, -0.36, 0.9), (0.09, 0.1, 0.1), group="hide")                          # elbow
        cl.chain([(x, -0.46, 0.92), (x, -0.5, 0.56)], [(0.12, 0.13, 0.12), (0.075, 0.08, 0.07)], group="hide")
        cl.add((x, -0.505, 0.5), (0.072, 0.075, 0.075), group="hide")                   # knee
        cl.chain([(x, -0.5, 0.48), (x, -0.5, 0.24)], [0.052, 0.05], group="hide")
        cl.add((x, -0.5, 0.19), (0.07, 0.075, 0.07), group="feather")
        cl.add((x, -0.52, 0.11), (0.095, 0.105, 0.07), group="feather")
        # hind leg: big gaskin from the stifle down to a pointed hock, slim cannon, feathered fetlock
        x = b[0][0]
        cl.add((x * 1.05, 0.34, 0.9), (0.1, 0.12, 0.13), group="hide")                   # stifle
        cl.chain([(x, 0.44, 0.9), (x, 0.64, 0.58)], [(0.12, 0.17, 0.13), (0.065, 0.08, 0.07)], group="hide")
        cl.add((x, 0.68, 0.52), (0.055, 0.075, 0.07), group="hide")                      # point of hock
        cl.chain([(x, 0.64, 0.5), (x, 0.58, 0.24)], [0.054, 0.05], group="hide")
        cl.add((x, 0.58, 0.19), (0.07, 0.075, 0.07), group="feather")
        cl.add((x, 0.56, 0.11), (0.095, 0.105, 0.07), group="feather")
    if extra:
        extra(cl)
    cols = {"hide": colors["hide"], "muzzle": colors.get("muzzle", colors["hide"]),
            "feather": colors.get("feather", colors["hide"]), "belly": colors.get("belly", colors["hide"])}
    cols.update(groups or {})
    body = cl.build(cols, voxel=voxel, relax=3, budget=budget, texture=texture, ao=0.6, top_light=0.22)
    hooves = {}
    for side in ("L", "R"):
        hooves["f." + side] = legs[side]["f"][3]
        hooves["b." + side] = legs[side]["b"][3]
    crest = [(0, -0.72, 2.1), (0, -0.62, 2.04), (0, -0.54, 1.94), (0, -0.48, 1.82), (0, -0.42, 1.7),
             (0, -0.36, 1.6), (0, -0.3, 1.52)]
    hs = []
    for h, (dx, yaw) in enumerate(heads):
        T = head_xform(dx, yaw)
        hs.append(dict(T=T, yaw=yaw, sfx="" if h == 0 else "B" * h,
                       hp=(lambda T_: (lambda x, a, b: T_(head_point(x, a, b))))(T),
                       crest=[T(p) for p in crest], poll=T(head_point(0, 0.0, 0.1))))
    A = dict(
        crest=crest, heads=hs,
        poll=head_point(0, 0.0, 0.1), brow=head_point(0, 0.14, 0.1), eye=head_point(0.11, 0.15, 0.035),
        nostril=head_point(0.06, 0.6, 0.03), tail_root=(0, 0.78, 1.32), hooves=hooves, chest=(0, -0.7, 1.06),
        withers=(0, -0.34, 1.52), croup=(0, 0.44, 1.48), flank=(0.3, 0.06, 1.12), legs=legs)
    return body, A


def hoof(C, name, at, m, bone, r=0.085, h=0.09):
    """A broad hoof under a fetlock (a squat cone with a rounded rim)."""
    x, y, z = at
    return C.tube(name, [(x, y - 0.012, 0.0), (x, y - 0.006, h * 0.6), (x, y, h)], [r, r * 0.92, r * 0.78], m, bone,
                  res=14)
