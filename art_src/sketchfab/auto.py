"""Finds, builds and checks Sketchfab models for many cards in one unattended run.

    python3 art_src/sketchfab/auto.py <queries.tsv> [--tries=3]

queries.tsv: card_id <TAB> search|search|... <TAB> must-words (a candidate's name or tags must contain one).
Per card, candidates (downloadable, CC BY or CC0, franchise rips filtered out, animated first) are tried in
order: build.py makes the .glb, Godot imports it, then two automatic checks:
  board  the model in the middle of a row of five known-good ones (tools/contact_sheet.tscn) must be visible
         in its slot and not flood the sheet;
  art    its baked card picture must show something in the sky band without running off the edges.
The first candidate that passes is kept (VisualDB, models.py, forged model retired); a failure is undone.
Run one at a time: it drives Blender and Godot (8 GB laptop).
"""
import json, os, re, subprocess, sys, time, urllib.parse, urllib.request
import numpy as np

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
os.chdir(ROOT)
W = os.path.expanduser("~/.cache/cardwars-assets/work")
LOG = open(os.path.join(W, "auto.log"), "a", buffering=1)
REFS = ["flame_tiki", "glacier_tortoise", None, "magma_hog", "snowdrift_sage"]
CAP = ["systemd-run", "--user", "--scope", "-q", "-p", "MemoryMax=3500M", "-p", "MemorySwapMax=1G"]
RIP = re.compile(r"(lost ark|mir4|tarisland|doom|elden|souls|warcraft|\bwow\b|league|\blol\b|dota|genshin|monster hunter|"
                 r"pok[eé]mon|digimon|minecraft|fortnite|zelda|diablo|bloodborne|skyrim|elder scrolls|hearthstone|overwatch|"
                 r"final fantasy|ffxiv|ripped|fan ?art|fanart|godzilla|marvel|halo|witcher|sekiro|starcraft|ragnarok|"
                 r"maplestory|metin|black desert|aion|lineage|smite|paragon|lotr|lord of the rings|hobbit|hollow knight|"
                 r"terraria|undertale|roblox|sonic|mario|nintendo|disney|pixar|dreamworks|shrek|harry potter|star wars|"
                 r"warhammer|resident evil|silent hill|five nights|fnaf|scp|dead space|necromorph|gears of war|god of war|"
                 r"path of exile|guild wars|runescape|albion|tibia|clash|brawl|valorant|apex|destiny|palworld|arknights|"
                 r"honkai|wuthering|azur|mobile legends|free fire|pubg|identity v|spyro|crash bandicoot|ark survival|dnd|"
                 r"d&d|magic the gathering|berserk|naruto|one piece|bleach|dragon ball|attack on titan|evangelion|gundam|"
                 r"jojo|demon slayer|jujutsu|chainsaw|hololive|vtuber|nijisanji|how to train|night fury|toothless|kirby|"
                 r"zootopia|frozen|olaf|winnie|pooh|garfield|hello kitty|sanrio|animal crossing|stardew|cult of the lamb|"
                 r"don't starve|plants vs|angry birds|among us|cuphead|spongebob|helluva|metroid|ultrakill|bendy|batim|"
                 r"hamtaro|slender|superman|batman|spider-man|spiderman|backrooms|cod:|call of duty|loona|furry|vrchat|"
                 r"nsfw|nude|naked|sexy)", re.I)


OBJECT = re.compile(r"\b(house|home|room|plant|pot|vase|tree|flower|can|cup|mug|book|flag|crown|sword|weapon|gun|lamp|"
                    r"lantern|aquarium|tank|skybox|environment|scene|diorama|bakery|shop|pie|cake stand|chocolate|statue|"
                    r"bust|sculpt|figurine|toy|plush|keychain|pin|badge|logo|icon|car|truck|vehicle|ship|boat|hangar|"
                    r"building|castle|tower|altar|portal|machine|robot|costume|mask|helmet|armor|armour|clothes|skull|"
                    r"skeleton|fossil|bone|scan|photogrammetry|kit|pack|collection|set|prop|food|drink|soda|fusca|"
                    r"volkswagen)s?\b", re.I)


def log(*a):
    line = time.strftime("%H:%M:%S ") + " ".join(str(x) for x in a)
    print(line, flush=True)
    LOG.write(line + "\n")


def api(url, auth=False):
    h = {"User-Agent": "cardwars-asset-tool"}
    if auth:
        h["Authorization"] = "Token " + open(os.path.expanduser("~/.config/sketchfab_token")).read().strip()
    return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=60))


def tried_uids():
    s = open("art_src/sketchfab/models.py").read()
    done = set(re.findall(r'uid="([0-9a-f]{32})"', s))
    p = os.path.join(W, "auto_tried.json")
    if os.path.exists(p):
        done |= set(json.load(open(p)))
    return done


def remember_tried(uid):
    p = os.path.join(W, "auto_tried.json")
    t = json.load(open(p)) if os.path.exists(p) else []
    t.append(uid)
    json.dump(t, open(p, "w"))


def candidates(queries, must, skip, n):
    seen = {}
    for q in queries:
        for anim in ("true", None):
            for lic in ("by", "cc0"):
                p = {"type": "models", "q": q, "downloadable": "true", "license": lic, "sort_by": "-likeCount",
                     "count": 24, "max_face_count": 60000}
                if anim:
                    p["animated"] = anim
                try:
                    d = api("https://api.sketchfab.com/v3/search?" + urllib.parse.urlencode(p))
                except Exception as e:
                    log("   search error", e)
                    continue
                for m in d["results"]:
                    tags = " ".join(x["name"] for x in m.get("tags", []))
                    txt = m["name"] + " " + tags + " " + (m.get("description") or "")[:500]
                    if RIP.search(txt) or m["uid"] in skip or m["likeCount"] < 5:
                        continue
                    # The card's word must be in the model's own name (tags matched a VW Beetle to "beetle"),
                    # and names that sound like objects or scenery are skipped.
                    if not any(re.search(r"\b" + re.escape(w) + r"[a-z]{0,3}\b", m["name"].lower()) for w in must) or OBJECT.search(m["name"]):
                        continue
                    a = m.get("animationCount") or 0
                    score = m["likeCount"] * (1 + min(a, 5) * 0.8) * (2.0 if a > 0 else 1.0)
                    seen.setdefault(m["uid"], (score, m["uid"], m["name"]))
    return [(u, nm) for _, u, nm in sorted(seen.values(), reverse=True)[:n]]


def run(cmd, timeout):
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return None


def godot_import():
    run(CAP + ["godot", "--headless", "--path", ".", "--import"], 1500)


def rgb(path):
    out = subprocess.run(["magick", "identify", "-format", "%w %h", path], capture_output=True, text=True).stdout.split()
    w, h = int(out[0]), int(out[1])
    return np.frombuffer(subprocess.run(["magick", path, "-depth", "8", "rgb:-"], capture_output=True).stdout, np.uint8).reshape(h, w, 3).astype(int)


def mask_not(img, color, tol=26):
    return np.abs(img - np.array(color)).sum(axis=2) > tol


def board_ok(cid):
    ids = ",".join(r if r else cid for r in REFS)
    shot = os.path.join(W, "auto_board.png")
    if os.path.exists(shot):
        os.remove(shot)
    env = dict(os.environ, DISPLAY=":1")
    subprocess.run(CAP + ["timeout", "180", "godot", "--path", ".", "res://tools/contact_sheet.tscn", "--",
                          "--ids=" + ids, "--shot=" + shot], capture_output=True, env=env)
    if not os.path.exists(shot):
        return False, "no board shot"
    img = rgb(shot)
    bg = img[4, 4]
    m = mask_not(img, bg)
    m[455:, :] = False  # labels
    whole = m.mean()
    slot = m[30:455, 500:780]
    cov = slot.mean()
    ys = np.where(slot.any(axis=1))[0]
    if whole > 0.30:
        return False, f"floods the sheet ({whole:.0%})"
    if cov < 0.02 or len(ys) == 0:
        return False, f"not visible in its slot ({cov:.1%})"
    # The good reference models stand with their tops around y 150-170 of the sheet: a top far above that
    # is a giant or a model lying on its side.
    if ys[0] + 30 < 95:
        return False, f"too tall / sideways (top at {ys[0] + 30}px)"
    h = (ys[-1] - ys[0]) / 425.0
    if h < 0.15:
        return False, f"too small ({h:.0%} of the slot)"
    if h > 0.70:
        return False, f"too tall ({h:.0%} of the slot)"
    return True, f"slot {cov:.0%}, h {h:.0%}"


def _bake(cid, extra=()):
    env = dict(os.environ, DISPLAY=":1")
    subprocess.run(CAP + ["timeout", "300", "godot", "--path", ".", "res://tools/bake_card_art.tscn", "--",
                          "--only=" + cid] + list(extra), capture_output=True, env=env)
    return rgb(f"assets/card_art/{cid}.png")


def art_ok(cid):
    """Bakes the card picture with the creature and again with it hidden (same camera): the pixels that differ
    are the creature. Fails when there are hardly any, or they run off the top or a side of the picture."""
    bare = _bake(cid, ["--hide-subject"])
    full = _bake(cid)
    m = np.abs(full - bare).sum(axis=2) > 30
    cov = m.mean()
    if cov < 0.04:
        return False, f"card picture empty ({cov:.1%})"
    if m[:3, :].mean() > 0.04:
        return False, f"card picture runs off the top ({m[:3, :].mean():.0%})"
    side = max(m[:, :3].mean(), m[:, -3:].mean())
    if side > 0.25:
        return False, f"card picture cropped ({side:.0%} on a side)"
    return True, f"art {cov:.0%}"


def visual_db_restore(cid):
    head = subprocess.run(["git", "show", "HEAD:view/visual_db.gd"], capture_output=True, text=True).stdout
    cur = open("view/visual_db.gd").read()
    pat = re.compile(r'\t&"%s": \{[^}\n]*\},?' % re.escape(cid))
    h, c = pat.search(head), pat.search(cur)
    if h and c:
        open("view/visual_db.gd", "w").write(cur[:c.start()] + h.group(0) + cur[c.end():])


def undo(cid):
    visual_db_restore(cid)
    subprocess.run(["python3", "art_src/sketchfab/clean_import.py", cid], capture_output=True)
    f = f"assets/monsters/sf/{cid}.glb"
    if os.path.isfile(f):
        os.remove(f)
    subprocess.run(["git", "checkout", "HEAD", "--", f"assets/card_art/{cid}.png"], capture_output=True)


def keep(cid, entry, meta):
    p = "art_src/sketchfab/models.py"
    s = open(p).read().rstrip()
    line = (f'    "{cid}": dict(src="{entry["src"]}", uid="{entry["uid"]}", title={meta["title"]!r}, '
            f'author={meta["author"]!r}, user="{meta["user"]}", license="{meta["license"]}", url="{meta["url"]}"),')
    open(p, "w").write(s[:-1] + line + "\n}\n")
    for f in (f"assets/monsters/forged/{cid}.glb", f"assets/monsters/forged/{cid}.glb.import"):
        if os.path.isfile(f):
            subprocess.run(["git", "rm", "-q", f])


def try_card(cid, uid, name):
    m = api(f"https://api.sketchfab.com/v3/models/{uid}")
    lic = (m.get("license") or {}).get("label", "")
    if "NonCommercial" in lic or "NoDerivs" in lic or "Non-commercial" in m["name"] or RIP.search(m["name"] + " " + (m.get("description") or "")):
        return False, "license or franchise"
    meta = dict(title=m["name"], author=m["user"].get("displayName") or m["user"]["username"], user=m["user"]["username"],
                license=lic, url=m["viewerUrl"])
    entry = dict(src=f"dl_auto/{uid}.glb", uid=uid)
    env = dict(os.environ, SF_ENTRY=json.dumps(entry))
    r = subprocess.run(CAP + ["timeout", "600", "nice", "blender", "-b", "--factory-startup", "-P",
                              "art_src/sketchfab/build.py", "--", cid], capture_output=True, text=True, env=env)
    if not os.path.isfile(f"assets/monsters/sf/{cid}.glb") or "Traceback" in (r.stdout + r.stderr):
        return False, "build failed"
    subprocess.run(["python3", "art_src/sketchfab/clean_import.py", cid], capture_output=True)
    subprocess.run(["python3", "art_src/sketchfab/use_sf.py", cid], capture_output=True)
    godot_import()
    ok, why = board_ok(cid)
    if not ok:
        return False, why
    ok2, why2 = art_ok(cid)
    if not ok2:
        return False, why2
    keep(cid, entry, meta)
    return True, f"{why}; {why2} | {meta['title']} by {meta['author']}"


def main():
    qfile = sys.argv[1]
    tries = int(next((a.split("=")[1] for a in sys.argv if a.startswith("--tries=")), 3))
    rows = [l.rstrip("\n").split("\t") for l in open(qfile) if l.strip()]
    results = {}
    for cid, qs, must in rows:
        vdb = open("view/visual_db.gd").read()
        if re.search(r'\t&"%s": \{"model": "sf/' % re.escape(cid), vdb):
            log(cid, "already has a Sketchfab model")
            continue
        cands = candidates(qs.split("|"), [w.strip().lower() for w in must.split(",")], tried_uids(), tries)
        log(f"== {cid}: {len(cands)} candidates", [n[:30] for _, n in cands])
        results[cid] = "kept old model (no candidate passed)"
        for uid, name in cands:
            remember_tried(uid)
            try:
                ok, why = try_card(cid, uid, name)
            except Exception as e:
                ok, why = False, f"error {e}"
            log(f"   {'PASS' if ok else 'fail'} {name[:40]}: {why}")
            if ok:
                results[cid] = why
                break
            undo(cid)
        json.dump(results, open(os.path.join(W, "auto_results.json"), "w"), indent=1)
    kept = sum(1 for v in results.values() if not v.startswith("kept old"))
    log(f"DONE: {kept} of {len(results)} cards got a new model")


if __name__ == "__main__":
    main()
