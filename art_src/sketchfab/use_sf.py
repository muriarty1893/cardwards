"""Points VisualDB entries at the Sketchfab models: python3 art_src/sketchfab/use_sf.py id [id...].
Merged forms lose their partner pair and show their own model. A "turn" already there is kept."""
import re, sys
sys.path.insert(0, "art_src/sketchfab")
from tweaks import TWEAKS
p = "view/visual_db.gd"
s = open(p).read()
for cid in sys.argv[1:]:
    pat = re.compile(r'(\t&"%s": )\{([^}\n]*)\}' % re.escape(cid))
    m = pat.search(s)
    if not m:
        print(cid, "NOT FOUND"); continue
    turn = TWEAKS.get(cid, {}).get("turn")
    old = re.search(r'"turn": ([-0-9.]+)', m.group(2))
    t = turn if turn is not None else (float(old.group(1)) if old else None)
    body = '"model": "sf/%s.glb", "tint": &"none"' % cid + (', "turn": %.1f' % t if t else "")
    s = s[:m.start()] + m.group(1) + "{" + body + "}" + s[m.end():]
    print(cid, "ok")
open(p, "w").write(s)
