"""Forgets Godot's import of the given Sketchfab models so the next `godot --import` redoes them from scratch
(their .import files, the cached .scn/.ctex under .godot/imported, and the textures Godot extracted next to them).

    python3 art_src/sketchfab/clean_import.py <card_id> [...]      (or --all)
"""
import glob, os, re, sys

SF = "assets/monsters/sf"
ids = sys.argv[1:]
if ids == ["--all"]:
    ids = [os.path.basename(p)[:-4] for p in glob.glob(f"{SF}/*.glb")]
n = 0
for cid in ids:
    imports = [f"{SF}/{cid}.glb.import"] + glob.glob(f"{SF}/{cid}_Image*.import")
    for imp in imports:
        if not os.path.isfile(imp):
            continue
        for dest in set(re.findall(r'res://(\.godot/imported/[^"]+)', open(imp).read())):
            for f in (dest, os.path.splitext(dest)[0] + ".md5"):
                if os.path.isfile(f):
                    os.remove(f); n += 1
        os.remove(imp); n += 1
    for tex in glob.glob(f"{SF}/{cid}_Image*"):
        if os.path.isfile(tex):
            os.remove(tex); n += 1
print(f"cleaned {len(ids)} models, {n} files")
