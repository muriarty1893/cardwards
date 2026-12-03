"""Per-card adjustments for build.py, and each card's budget tier (3 legend, 2 level 2, 1 common).

TWEAKS keys: drop=[object name parts to remove], side="neg_x"/"pos_x" (keep one half of a pair),
clips={Target: source clip name or None}, yaw=degrees, faces=budget, tex=pixels, glow=emission strength.
"""
import os, re

_cards = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "data", "cards.md")).read()
LEVEL = {}
for sec in _cards.split("\n## ")[1:]:
    f = dict(re.findall(r"^(\w+):\s*(.*)$", sec, re.M))
    if f.get("kind") == "creature":
        LEVEL[f["id"]] = 3 if f.get("legendary") == "yes" else (2 if f.get("level") == "2" else 1)

TWEAKS = {
    "hot_head": dict(normalize=True),
    "twinflame_hound": dict(normalize=True),
    "blizzard_titan": dict(normalize=True),
    "ignis_ember_storm": dict(normalize=True),
    "mawra_grave_glutton": dict(normalize=True),
    "dune_raptor": dict(normalize=True),
    "bog_biter": dict(normalize=True),
    "caravan_master": dict(normalize=True),
    "hailmother_ysra": dict(normalize=True),
    "barkbeetle": dict(normalize=True),
    "grave_toad": dict(normalize=True),
    "snow_wolf": dict(normalize=True),
    "taffy_serpent": dict(normalize=True),
    "snowman": dict(normalize=True),
    "glacial_archmage": dict(normalize=True),

    "flame_tiki": dict(side="pos_x"),
    "glacial_wisp": dict(side="neg_x"),
}
