"""Turns a downloaded Sketchfab model into a game creature: assets/monsters/sf/<card id>.glb.

    blender -b --factory-startup -P art_src/sketchfab/build.py -- <card_id> [<card_id> ...]

Per model: drop props/stands, decimate to the level's face budget, keep only the colour texture
(shrunk; a glow map is baked into it, since the toon shader ignores normal and emission maps),
and give it the five clips CreatureView plays: Idle, Walk, Punch, HitReact, Death (+ Yes fidget).
The model's own clips are used when it has them; missing ones are made by moving the whole body
(bob, lunge, recoil, topple) on a "Root" node, over the idle pose so skinned models never T-pose.
"""
import bpy, sys, os, re, math, json, subprocess
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from models import MODELS
from tweaks import TWEAKS, LEVEL

CACHE = os.path.expanduser("~/.cache/cardwars-assets")
OUT = os.path.normpath(os.path.join(HERE, "..", "..", "assets", "monsters", "sf"))
FPS = 30
TARGETS = ["Idle", "Walk", "Punch", "HitReact", "Death", "Yes"]
KEYS = {  # first matching pattern wins, in this order
    "Idle": [r"^idle$", r"idle(?!.*(break|sit|sleep|still|crawl|stun|win|petty))", r"stand", r"hover", r"fight ?idle", r"idle", r"fly(ing)?$"],
    "Walk": [r"walk", r"trot", r"move", r"prowl", r"swim", r"crawl$", r"run", r"fly"],
    "Punch": [r"^attack_?1$", r"attack ?0?1", r"light.?attack", r"attack(?!.*(jump|crit))", r"bite", r"slash", r"claw", r"strike", r"skill", r"attack"],
    "HitReact": [r"hit", r"damage(?!.*(return|shock))", r"hurt ?small", r"hurtsmall", r"take.?damage", r"stun$", r"stun", r"hurt"],
    "Death": [r"death", r"die", r"dead"],
    "Yes": [r"taunt", r"roar", r"win ?idle", r"winidle", r"cheer", r"idle.?break"],
}
BUDGET = {1: 5000, 2: 8000, 3: 14000}   # faces: common / level 2 / legend
TEX = {1: 256, 2: 256, 3: 512}
MAX_LEN = {"Idle": 120, "Walk": 60, "Punch": 60, "HitReact": 30, "Death": 75, "Yes": 75}


def fetch(src, uid):
    path = os.path.join(CACHE, src)
    if os.path.exists(path):
        return path
    tok = open(os.path.expanduser("~/.config/sketchfab_token")).read().strip()
    out = subprocess.run(["curl", "-s", "-H", f"Authorization: Token {tok}",
                          f"https://api.sketchfab.com/v3/models/{uid}/download"], capture_output=True, text=True).stdout
    url = json.loads(out)["glb"]["url"]
    os.makedirs(os.path.dirname(path), exist_ok=True)
    subprocess.run(["curl", "-sL", url, "-o", path], check=True)
    return path


def short(name):
    return name.split("|")[-1].strip().lower()


def pick_clips(actions, over):
    chosen = {}
    used = set()
    for t in TARGETS:
        if t in over:
            if over[t]:
                hit = next((a for a in actions if a.name == over[t] or short(a.name) == over[t].lower()), None)
                if hit is None:
                    print(f"  !! clip override {t}={over[t]} not found")
                chosen[t] = hit
            else:
                chosen[t] = None
            continue
        hit = None
        for pat in KEYS[t]:
            hit = next((a for a in actions if a not in used and re.search(pat, short(a.name))), None)
            if hit:
                break
        chosen[t] = hit
    if chosen["Idle"] is None and len(actions) >= 1:
        ob = [a for a in actions if any(sl.identifier.startswith("OB") for sl in a.slots)]
        if ob:
            chosen["Idle"] = max(ob, key=lambda a: sum(sl.identifier.startswith("OB") for sl in a.slots))
    for t, a in list(chosen.items()):
        if a is not None and not any(sl.identifier.startswith("OB") for sl in a.slots):
            chosen[t] = None
    for a in chosen.values():
        if a:
            used.add(a)
    return chosen


def world_points(objs, step_cap=4000):
    dg = bpy.context.evaluated_depsgraph_get()
    pts = []
    for o in objs:
        if o.type != "MESH":
            continue
        oe = o.evaluated_get(dg)
        me = oe.to_mesh()
        vs = me.vertices
        step = max(1, len(vs) // step_cap)
        pts += [oe.matrix_world @ vs[i].co for i in range(0, len(vs), step)]
        oe.to_mesh_clear()
    return pts


def bounds(pts, lo=0.01, hi=0.99):
    out = []
    for i in range(3):
        v = sorted(p[i] for p in pts)
        out.append((v[int(lo * (len(v) - 1))], v[int(hi * (len(v) - 1))]))
    return out


def shrink_textures(mats, size, glow_boost):
    keep = set()
    for m in mats:
        if not m or not m.use_nodes:
            continue
        nt = m.node_tree
        bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if not bsdf:
            continue
        base_img = None
        bc = bsdf.inputs["Base Color"]
        if bc.is_linked and bc.links[0].from_node.type != "TEX_IMAGE":
            # colour coming through a mix/multiply chain: the exporter can't carry that, so wire the first image straight in
            todo, seen, hit = [bc.links[0].from_node], set(), None
            while todo and hit is None:
                nd = todo.pop(0)
                if nd.name in seen:
                    continue
                seen.add(nd.name)
                if nd.type == "TEX_IMAGE" and nd.image:
                    hit = nd
                    break
                todo += [l.from_node for i in nd.inputs for l in i.links]
            if hit is not None:
                nt.links.new(hit.outputs["Color"], bc)
        if bc.is_linked:
            src = bc.links[0].from_node
            if src.type == "TEX_IMAGE" and src.image:
                base_img = src.image
        emi_img = None
        ec = bsdf.inputs.get("Emission Color")
        if ec is not None and ec.is_linked:
            src = ec.links[0].from_node
            while src.type not in ("TEX_IMAGE",) and src.inputs and any(i.is_linked for i in src.inputs):
                src = next(i for i in src.inputs if i.is_linked).links[0].from_node
            if src.type == "TEX_IMAGE":
                emi_img = src.image
        for name in ("Normal", "Roughness", "Metallic", "Emission Color", "Specular Tint", "Coat Normal"):
            s = bsdf.inputs.get(name)
            if s is not None:
                for l in list(s.links):
                    nt.links.remove(l)
        if bsdf.inputs.get("Emission Strength") is not None:
            bsdf.inputs["Emission Strength"].default_value = 0.0
        bsdf.inputs["Metallic"].default_value = 0.0
        if base_img is None:
            continue
        if base_img.size[0] == 0:
            continue
        w, h = base_img.size
        k = min(1.0, size / max(w, h))
        nw, nh = max(4, int(w * k)), max(4, int(h * k))
        if base_img.name not in keep:
            if (w, h) != (nw, nh):
                base_img.scale(nw, nh)
            if emi_img is not None and emi_img.size[0] > 0 and emi_img != base_img:
                e = emi_img.copy()
                e.scale(nw, nh)
                bp = np.array(base_img.pixels[:], dtype=np.float32).reshape(-1, 4)
                ep = np.array(e.pixels[:], dtype=np.float32).reshape(-1, 4)
                bp[:, :3] = np.clip(bp[:, :3] + ep[:, :3] * glow_boost, 0, 1)
                base_img.pixels.foreach_set(bp.ravel())
                bpy.data.images.remove(e)
            base_img.pack()
            keep.add(base_img.name)
    return keep


def uses_alpha(mats):
    for m in mats:
        if m and m.use_nodes:
            b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
            if b and b.inputs["Alpha"].is_linked:
                return True
    return False


def key_root(root, act, frames):
    """frames: list of (frame, loc(x,y,z), rot(x,y,z) deg, scale)."""
    ad = root.animation_data or root.animation_data_create()
    ad.action = act
    for f, loc, rot, sc in frames:
        root.location = loc
        root.rotation_euler = [math.radians(r) for r in rot]
        root.scale = (sc, sc, sc)
        root.keyframe_insert("location", frame=f)
        root.keyframe_insert("rotation_euler", frame=f)
        root.keyframe_insert("scale", frame=f)
    root.location = (0, 0, 0)
    root.rotation_euler = (0, 0, 0)
    root.scale = (1, 1, 1)


def normalize_rigs(sc):
    """Bakes each armature's world rotation/scale into its bones and skinned meshes (and scales bone location
    keys to match), so Godot draws the skin at the size Blender shows: Sketchfab FBX rigs often sit under
    empties with 0.01/100x scales and -90 degree turns, which Godot's skinning doesn't reproduce."""
    for arm in [o for o in sc.objects if o.type == "ARMATURE"]:
        s = arm.matrix_world.to_scale()
        k = (s.x + s.y + s.z) / 3
        skinned = [o for o in sc.objects if o.type == "MESH" and any(m.type == "ARMATURE" and m.object == arm for m in o.modifiers)]
        group = [arm] + skinned
        for o in group:
            mw = o.matrix_world.copy()
            o.parent = None
            o.matrix_world = mw
        bpy.ops.object.select_all(action="DESELECT")
        for o in group:
            o.select_set(True)
        bpy.context.view_layer.objects.active = arm
        bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
        for o in skinned:
            mw = o.matrix_world.copy()
            o.parent = arm
            o.matrix_world = mw
        if abs(k - 1) > 1e-3:
            for a in bpy.data.actions:
                for layer in a.layers:
                    for strip in layer.strips:
                        for cb in strip.channelbags:
                            if cb.slot.identifier != "OB" + arm.name:
                                continue
                            for fc in cb.fcurves:
                                if fc.data_path.startswith("pose.bones") and fc.data_path.endswith(".location"):
                                    for kp in fc.keyframe_points:
                                        kp.co[1] *= k
                                        kp.handle_left[1] *= k
                                        kp.handle_right[1] *= k
        print(f"  rig {arm.name}: baked scale {k:.3f}, {len(skinned)} skinned")


def build(cid):
    # A candidate being tried (art_src/sketchfab/auto.py) comes in SF_ENTRY instead of models.py.
    e = json.loads(os.environ["SF_ENTRY"]) if os.environ.get("SF_ENTRY") else MODELS[cid]
    tw = TWEAKS.get(cid, {})
    lv = LEVEL.get(cid, 1)
    path = fetch(e["src"], e["uid"])
    print(f"== {cid} <- {path}")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    bpy.ops.import_scene.gltf(filepath=path)
    sc = bpy.context.scene
    sc.render.fps = FPS

    # the importer's bone display shapes (an icosphere) would export as a real 2 m mesh
    shapes = {pb.custom_shape for o in sc.objects if o.type == "ARMATURE" for pb in o.pose.bones if pb.custom_shape}
    for o in list(sc.objects):
        if o in shapes or (o.type == "MESH" and o.name.startswith("Icosphere") and o.parent is None and not o.modifiers):
            for arm in (a for a in sc.objects if a.type == "ARMATURE"):
                for pb in arm.pose.bones:
                    if pb.custom_shape == o:
                        pb.custom_shape = None
            bpy.data.objects.remove(o)
    # props, stands and halves we don't want
    drop = [d.lower() for d in tw.get("drop", [])]
    for o in list(sc.objects):
        if any(d in o.name.lower() for d in drop):
            bpy.data.objects.remove(o)
    side = tw.get("side")
    if side:
        ms = [o for o in sc.objects if o.type == "MESH"]
        cs = {o.name: (sum((o.matrix_world @ Vector(v) for v in o.bound_box), Vector()) / 8).x for o in ms}
        mid = (min(cs.values()) + max(cs.values())) / 2
        for o in ms:
            if (cs[o.name] < mid) != (side == "neg_x"):
                bpy.data.objects.remove(o)

    # ground plates / display stands: flat meshes lying at the very bottom, wider than the body
    if not tw.get("keep_base"):
        ms = [o for o in sc.objects if o.type == "MESH"]
        allp = world_points(ms)
        if allp:
            (ax0, ax1), (ay0, ay1), (az0, az1) = bounds(allp, 0.0, 1.0)
            H = max(az1 - az0, 1e-4)
            for o in ms:
                p = world_points([o])
                if not p or len(ms) < 2:
                    continue
                (ox0, ox1), (oy0, oy1), (oz0, oz1) = bounds(p, 0.0, 1.0)
                flat = (oz1 - oz0) < 0.12 * H and oz0 <= az0 + 0.05 * H
                wide = max(ox1 - ox0, oy1 - oy0) > 0.5 * max(ax1 - ax0, ay1 - ay0)
                if flat and wide:
                    print("  dropped base", o.name)
                    bpy.data.objects.remove(o)
    if tw.get("normalize"):
        normalize_rigs(sc)
    actions = [a for a in bpy.data.actions]
    clips = pick_clips(actions, tw.get("clips", {}))
    print("  clips:", {k: (v.name if v else None) for k, v in clips.items()})
    # measure in the pose the game shows: every object the idle clip moves plays it (the importer leaves most on NLA)
    idle = clips["Idle"]
    for o in sc.objects:
        if o.animation_data:
            for t in list(o.animation_data.nla_tracks):
                o.animation_data.nla_tracks.remove(t)
            o.animation_data.action = None
        if idle is not None:
            sl = next((x for x in idle.slots if x.identifier == "OB" + o.name), None)
            if sl is not None:
                ad = o.animation_data or o.animation_data_create()
                ad.action = idle
                ad.action_slot = sl
    sc.frame_set(int(idle.frame_range[0]) if idle else 0)

    meshes = [o for o in sc.objects if o.type == "MESH"]
    pts = world_points(meshes)
    (x0, x1), (y0, y1), (z0, z1) = bounds(pts)
    h = max(z1 - z0, 1e-4)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    print(f"  size {x1-x0:.2f} x {y1-y0:.2f} x {h:.2f}")

    # one Root over everything, feet at 0, centred, turned by the tweak
    root = bpy.data.objects.new("Root", None)
    sc.collection.objects.link(root)
    for o in list(sc.objects):
        if o is not root and o.parent is None:
            mw = o.matrix_world.copy()
            o.parent = root
            o.matrix_world = mw
    holder = bpy.data.objects.new("Model", None)
    sc.collection.objects.link(holder)
    for o in list(sc.objects):
        if o.parent is root:
            mw = o.matrix_world.copy()
            o.parent = holder
            o.matrix_world = mw
    holder.parent = root
    # the drawn (idle) size, for the game: skinned rigs often store their mesh far from where the bones draw it
    root["sf_fit"] = [round(x1 - x0, 4), round(h, 4), round(y1 - y0, 4)]
    holder.location = (-cx, -cy, -z0)
    yaw = tw.get("yaw", 0.0)
    if yaw:
        holder.rotation_euler = (0, 0, math.radians(yaw))
        holder.location = Vector((-cx, -cy, -z0)).copy()
        from mathutils import Matrix
        holder.matrix_basis = Matrix.Rotation(math.radians(yaw), 4, "Z") @ Matrix.Translation((-cx, -cy, -z0))

    # decimate to budget
    budget = tw.get("faces", BUDGET[lv])
    total = sum(len(o.data.polygons) for o in meshes)
    ratio = min(1.0, budget / max(total, 1))
    if ratio < 0.98:
        for o in meshes:
            if o.data.shape_keys:
                o.shape_key_clear()
            bpy.context.view_layer.objects.active = o
            md = o.modifiers.new("dec", "DECIMATE")
            md.ratio = ratio
            md.use_collapse_triangulate = True
            bpy.ops.object.modifier_move_to_index(modifier="dec", index=0)
            bpy.ops.object.modifier_apply(modifier="dec")
    print(f"  faces {total} -> {sum(len(o.data.polygons) for o in meshes)}")

    mats = {s.material for o in meshes for s in o.material_slots}
    shrink_textures(mats, tw.get("tex", TEX[lv]), tw.get("glow", 1.0))
    alpha = uses_alpha(mats)
    cap = tw.get("tex", TEX[lv])
    used = set()
    for m in mats:
        if m and m.use_nodes:
            for n in m.node_tree.nodes:
                if n.type == "TEX_IMAGE" and n.image and any(o.links for o in n.outputs):
                    used.add(n.image)
    if len(used) > 2:
        cap = max(128, int(2 ** round(math.log2(cap / math.sqrt(len(used) / 2)))))
        print(f"  {len(used)} textures -> {cap}px each")
    for img in bpy.data.images:
        w, hh = img.size[:]
        if w and max(w, hh) > cap:
            k = cap / max(w, hh)
            img.scale(max(4, int(w * k)), max(4, int(hh * k)))
            img.pack()

    # clips
    for a in actions:
        a.name = "src_" + a.name
    fwd = Vector((0, -1, 0))  # glTF +Z (model front) is Blender -Y
    made = []

    def base_copy(src, name, length=None):
        if src is not None:
            a = src.copy()
        elif clips["Idle"] is not None:
            a = clips["Idle"].copy()
        else:
            a = bpy.data.actions.new(name)
        a.name = name
        if length is not None:
            a.use_frame_range = True
            a.frame_start, a.frame_end = 0, length
        elif src is not None:
            a.use_frame_range = True
            f0, f1 = src.frame_range
            a.frame_start, a.frame_end = f0, min(f1, f0 + MAX_LEN.get(name, 90))
        a.use_fake_user = True
        made.append(a)
        return a

    def lp(d, up=0.0):
        v = fwd * d * h
        return (v.x, v.y, up * h)

    # Idle
    a = base_copy(clips["Idle"], "Idle", None if clips["Idle"] else 60)
    if clips["Idle"] is None:
        key_root(root, a, [(0, lp(0), (0, 0, 0), 1.0), (30, lp(0, 0.02), (0, 0, 0), 1.015), (60, lp(0), (0, 0, 0), 1.0)])
    # Walk
    if clips["Walk"] is not None:
        base_copy(clips["Walk"], "Walk")
    else:
        a = base_copy(None, "Walk", 24)
        key_root(root, a, [(0, lp(0), (0, 0, -3), 1.0), (6, lp(0, 0.05), (0, 0, 0), 1.0), (12, lp(0), (0, 0, 3), 1.0),
                           (18, lp(0, 0.05), (0, 0, 0), 1.0), (24, lp(0), (0, 0, -3), 1.0)])
    # Punch: wind up 36%, strike 48%
    if clips["Punch"] is not None:
        base_copy(clips["Punch"], "Punch")
    else:
        a = base_copy(None, "Punch", 25)
        key_root(root, a, [(0, lp(0), (0, 0, 0), 1.0), (9, lp(-0.08, 0.02), (-8, 0, 0), 1.0), (12, lp(0.3, 0.03), (12, 0, 0), 1.0),
                           (16, lp(0.25), (6, 0, 0), 1.0), (25, lp(0), (0, 0, 0), 1.0)])
    # HitReact
    if clips["HitReact"] is not None:
        base_copy(clips["HitReact"], "HitReact")
    else:
        a = base_copy(None, "HitReact", 14)
        key_root(root, a, [(0, lp(0), (0, 0, 0), 1.0), (3, lp(-0.1), (-10, 0, 4), 1.0), (14, lp(0), (0, 0, 0), 1.0)])
    # Death
    if clips["Death"] is not None:
        base_copy(clips["Death"], "Death")
    else:
        a = base_copy(None, "Death", 36)
        key_root(root, a, [(0, lp(0), (0, 0, 0), 1.0), (6, lp(-0.05, 0.05), (-6, 0, 0), 1.0),
                           (24, lp(-0.1, -0.05), (0, 80, 0), 1.0), (36, lp(-0.1, -0.12), (0, 88, 0), 0.92)])
    # Yes (fidget): only when the model has one
    if clips["Yes"] is not None:
        base_copy(clips["Yes"], "Yes")
    else:
        a = base_copy(None, "Yes", 30)
        key_root(root, a, [(0, lp(0), (0, 0, 0), 1.0), (6, lp(0, -0.02), (0, 0, 0), 1.03), (12, lp(0, 0.12), (0, 0, 8), 1.0),
                           (18, lp(0), (0, 0, -8), 1.0), (22, lp(0, 0.05), (0, 0, 0), 1.0), (30, lp(0), (0, 0, 0), 1.0)])

    # only the made clips leave; every animated object plays each through its slot
    for a in list(bpy.data.actions):
        if a not in made:
            bpy.data.actions.remove(a)
    animated = [o for o in sc.objects if o.animation_data or o is root]
    for o in animated:
        ad = o.animation_data or o.animation_data_create()
        ad.action = None
        for a in made:
            slot = next((s for s in a.slots if s.identifier[2:] == o.name or s.name_display == o.name), None)
            if slot is None:
                continue
            tr = ad.nla_tracks.new()
            tr.name = a.name
            st = tr.strips.new(a.name, int(a.frame_range[0]), a)
            st.action_slot = slot
            tr.mute = True

    dropped = 0
    for a in made:
        for layer in a.layers:
            for strip in layer.strips:
                for cb in strip.channelbags:
                    for fc in list(cb.fcurves):
                        if not fc.data_path.startswith("pose.bones") or fc.data_path.endswith("rotation_quaternion") or fc.data_path.endswith("rotation_euler"):
                            continue
                        vals = [k.co[1] for k in fc.keyframe_points]
                        if vals and max(vals) - min(vals) < (0.002 * h if fc.data_path.endswith("location") else 0.01):
                            cb.fcurves.remove(fc)
                            dropped += 1
    print(f"  dropped {dropped} still bone channels")
    os.makedirs(OUT, exist_ok=True)
    out = os.path.join(OUT, f"{cid}.glb")
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", use_selection=True, export_animations=True,
                              export_animation_mode="NLA_TRACKS", export_skins=True, export_yup=True, export_apply=False,
                              export_force_sampling=True, export_frame_step=2, export_optimize_animation_size=True, export_image_format="WEBP",
                              export_image_quality=80, export_morph=False, export_extras=True, export_cameras=False, export_lights=False)
    print(f"  -> {out} {os.path.getsize(out) // 1024} KB")


ids = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
for cid in ids:
    build(cid)
