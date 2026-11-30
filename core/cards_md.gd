class_name CardsMd
extends RefCounted
## data/cards.md: every card as plain text you can edit (name, stats, keywords, effects...).
## CardDB reads it right after the .tres files and it wins: each "## Name" section fully defines
## its card (a line left out means that field's default). tools/cards_md.gd writes the file from
## the current data, which also refreshes the "> rules text" lines.

const PATH := "res://data/cards.md"
const KINDS: Array[String] = ["creature", "building", "spell"]
const LANDS: Array[String] = ["mushroom", "ember", "candy", "frost", "neutral", "dunes"]
## Card fields written as yes/no.
const BOOLS: Array[String] = ["field", "collectible", "legendary", "deck_legal", "allows_40", "curse"]
## Card fields written as a plain word (StringName).
const WORDS: Array[String] = ["tribe", "merge_with", "merges_into"]
## Card fields written as a whole number.
const INTS: Array[String] = ["level", "cost", "attack", "health", "spell_power"]
## Short names in the file -> CardData field.
const ALIASES: Dictionary = {"note": "rules_note", "follower": "follower_id"}
## Effect fields after "when op", in the order they are written.
const EFFECT_KEYS: Array[String] = ["who", "amount", "amount2", "keyword", "filter_kind", "filter_land", "combo",
	"cond", "card_id", "tribe", "need", "gift", "need_cond", "scale", "scale_per", "option", "repeat"]


## Applies the file's text to `cards` / `list` (CardDB's tables): changes existing cards in place, adds
## new ids. Returns the problems found, as "line N: ..." strings (also pushed as errors).
static func apply(text: String, cards: Dictionary[StringName, CardData], list: Array[CardData]) -> PackedStringArray:
	var problems := PackedStringArray()
	var seen: Dictionary = {}
	for sec: Dictionary in _sections(text, problems):
		var c: CardData = _build(sec, problems)
		if c == null:
			continue
		if seen.has(c.id):
			problems.append("line %d: id '%s' is already used at line %d; section skipped" % [sec["line"], c.id, seen[c.id]])
			continue
		seen[c.id] = sec["line"]
		if cards.has(c.id):
			_copy_into(c, cards[c.id])
		else:
			cards[c.id] = c
			list.append(c)
	for p: String in problems:
		push_error("cards.md " + p)
	return problems


## The file's text for `cards`, grouped by land.
static func write(cards: Array[CardData]) -> String:
	var out: PackedStringArray = [HEADER.replace("%USED%", _used(cards))]
	var order: Array[int] = CardData.REAL_LANDS.duplicate()
	order.append(CardData.Land.NEUTRAL)
	for land: int in order:
		var group: Array[CardData] = []
		for c: CardData in cards:
			if c.land == land:
				group.append(c)
		if group.is_empty():
			continue
		group.sort_custom(_before)
		out.append("# %s\n" % CardData.LAND_NAMES[land])
		for c: CardData in group:
			out.append(_card_text(c))
	return "\n".join(out)


## "    when: a, b ..." lines listing the effect words in use, for the header.
static func _used(cards: Array[CardData]) -> String:
	var sets: Dictionary = {"when": {}, "op": {}, "who": {}}
	for c: CardData in cards:
		for e: EffectData in c.effects:
			for k: String in sets:
				sets[k][String(e.get(k))] = true
	var lines := PackedStringArray()
	for k: String in sets:
		var words: Array = sets[k].keys()
		words.sort()
		var line: String = "    %s:" % k
		for w: String in words:
			if line.length() + w.length() > 98:
				lines.append(line)
				line = "         "
			line += " " + w
		lines.append(line)
	return "
".join(lines)


static func _before(a: CardData, b: CardData) -> bool:
	if a.collectible != b.collectible:
		return a.collectible
	if a.kind != b.kind:
		return a.kind < b.kind
	if a.cost != b.cost:
		return a.cost < b.cost
	return a.display_name < b.display_name


static func _card_text(c: CardData) -> String:
	var d := CardData.new()
	var lines: PackedStringArray = ["## " + c.display_name]
	var rules: String = CardText.render(c).replace("\n", " ")
	if rules != "":
		lines.append("> " + rules)
	lines.append("id: " + String(c.id))
	lines.append("kind: " + KINDS[c.kind])
	lines.append("land: " + LANDS[c.land])
	for k: String in INTS:
		var always: bool = k == "cost" or (c.is_creature() and k in ["level", "attack", "health"])
		if always or c.get(k) != d.get(k):
			lines.append("%s: %d" % [k, c.get(k)])
	if c.is_creature() or not c.keywords.is_empty():
		lines.append("keywords: " + _join(c.keywords))
	if c.is_creature() or c.tribe != &"":
		lines.append("tribe: " + String(c.tribe))
	for k: String in WORDS:
		if k != "tribe" and c.get(k) != d.get(k):
			lines.append("%s: %s" % [k, c.get(k)])
	for k: String in BOOLS:
		if c.get(k) != d.get(k):
			lines.append("%s: %s" % [k, "yes" if c.get(k) else "no"])
	if c.follower_id != &"":
		lines.append("follower: " + String(c.follower_id))
	if c.rules_note != "":
		lines.append("note: " + c.rules_note)
	for e: EffectData in c.effects:
		lines.append("effect: " + _effect_text(e))
	return "\n".join(lines) + "\n"


static func _effect_text(e: EffectData) -> String:
	var d := EffectData.new()
	var bits: PackedStringArray = [String(e.when), String(e.op)]
	for k: String in EFFECT_KEYS:
		var v: Variant = e.get(k)
		if k != "who" and v == d.get(k):
			continue
		if k == "filter_kind":
			v = KINDS[v] if v >= 0 else "any"
		elif k == "filter_land":
			v = LANDS[v] if v >= 0 else "any"
		elif v is bool:
			v = "yes" if v else "no"
		bits.append("%s=%s" % [k, v])
	return " ".join(bits)


## [{name, line, rows: [[key, value, line], ...]}] for each "## " section. Lines before the first
## section, "#" headings, "> " rules text, "<!-- -->" lines and blank lines are skipped.
static func _sections(text: String, problems: PackedStringArray) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	var lines: PackedStringArray = text.split("\n")
	var cur: Dictionary = {}
	for i: int in lines.size():
		var line: String = lines[i].strip_edges()
		if line.begins_with("## "):
			cur = {"name": line.substr(3).strip_edges(), "line": i + 1, "rows": []}
			out.append(cur)
			continue
		if cur.is_empty() or line == "" or line.begins_with("#") or line.begins_with(">") or line.begins_with("<!--"):
			continue
		var colon: int = line.find(":")
		if colon < 0:
			problems.append("line %d: expected 'key: value', got '%s'" % [i + 1, line])
			continue
		cur["rows"].append([line.substr(0, colon).strip_edges().to_lower(), line.substr(colon + 1).strip_edges(), i + 1])
	return out


static func _build(sec: Dictionary, problems: PackedStringArray) -> CardData:
	var c := CardData.new()
	c.display_name = sec["name"]
	var effects: Array[EffectData] = []
	for row: Array in sec["rows"]:
		var key: String = row[0]
		var val: String = row[1]
		var at: String = "line %d: " % row[2]
		key = ALIASES.get(key, key)
		if key == "id":
			c.id = StringName(val)
		elif key == "kind":
			if not val.to_lower() in KINDS:
				problems.append(at + "kind must be one of %s" % _join(KINDS))
			else:
				c.kind = KINDS.find(val.to_lower()) as CardData.Kind
		elif key == "land":
			if not val.to_lower() in LANDS:
				problems.append(at + "land must be one of %s" % _join(LANDS))
			else:
				c.land = LANDS.find(val.to_lower()) as CardData.Land
		elif key in INTS:
			if not val.is_valid_int():
				problems.append(at + "%s must be a whole number, got '%s'" % [key, val])
			else:
				c.set(key, val.to_int())
		elif key in BOOLS:
			var b: Variant = _bool(val)
			if b == null:
				problems.append(at + "%s must be yes or no, got '%s'" % [key, val])
			else:
				c.set(key, b)
		elif key in WORDS or key == "follower_id":
			c.set(key, StringName(val))
		elif key == "rules_note":
			c.rules_note = val
		elif key == "keywords":
			var kws: Array[StringName] = []
			for w: String in val.replace(",", " ").split(" ", false):
				var kw := StringName(w.to_lower())
				if not kw in Keywords.ORDER:
					problems.append(at + "unknown keyword '%s' (known: %s)" % [w, _join(Keywords.ORDER)])
				elif not kw in kws:
					kws.append(kw)
			c.keywords = kws
		elif key == "effect":
			var e: EffectData = _parse_effect(val, at, problems)
			if e != null:
				effects.append(e)
		else:
			problems.append(at + "unknown field '%s'" % row[0])
	c.effects = effects
	if c.id == &"":
		problems.append("line %d: section '%s' has no id; skipped" % [sec["line"], sec["name"]])
		return null
	if c.tribe != &"" and not c.tribe in Tribes.ORDER:
		problems.append("line %d: unknown tribe '%s' (known: %s)" % [sec["line"], c.tribe, _join(Tribes.ORDER)])
		c.tribe = &""
	return c


static func _parse_effect(val: String, at: String, problems: PackedStringArray) -> EffectData:
	var words: PackedStringArray = val.split(" ", false)
	if words.size() < 2:
		problems.append(at + "effect needs at least 'when op', got '%s'" % val)
		return null
	var e := EffectData.new()
	e.when = StringName(words[0])
	e.op = StringName(words[1])
	for i: int in range(2, words.size()):
		var eq: int = words[i].find("=")
		var k: String = words[i].substr(0, eq) if eq > 0 else ""
		var v: String = words[i].substr(eq + 1) if eq > 0 else ""
		if not k in EFFECT_KEYS:
			problems.append(at + "effect part '%s' is not key=value with a known key (%s)" % [words[i], _join(EFFECT_KEYS)])
			continue
		var cur: Variant = e.get(k)
		if k == "filter_kind" or k == "filter_land":
			var names: Array[String] = KINDS if k == "filter_kind" else LANDS
			if v == "any":
				e.set(k, -1)
			elif v in names:
				e.set(k, names.find(v))
			else:
				problems.append(at + "%s must be any or one of %s" % [k, _join(names)])
		elif cur is bool:
			var b: Variant = _bool(v)
			if b == null:
				problems.append(at + "%s must be yes or no" % k)
			else:
				e.set(k, b)
		elif cur is int:
			if not v.is_valid_int():
				problems.append(at + "%s must be a whole number, got '%s'" % [k, v])
			else:
				e.set(k, v.to_int())
		else:
			e.set(k, StringName(v))
	return e


static func _join(items: Array) -> String:
	var parts := PackedStringArray()
	for x: Variant in items:
		parts.append(String(x))
	return ", ".join(parts)


static func _bool(v: String) -> Variant:
	match v.to_lower():
		"yes", "true", "y":
			return true
		"no", "false", "n":
			return false
	return null


## Copies every saved field of `src` onto `dst` (same object the decks hold), keeping dst.
static func _copy_into(src: CardData, dst: CardData) -> void:
	for prop: Dictionary in src.get_property_list():
		var usage: int = prop["usage"]
		if usage & PROPERTY_USAGE_SCRIPT_VARIABLE and usage & PROPERTY_USAGE_STORAGE:
			dst.set(prop["name"], src.get(prop["name"]))


const HEADER := """<!--
  DREAM ISLES CARD LIST. Edit this file to change cards; the game reads it every time it starts.
  To refresh the "> rules text" lines after editing (and tidy the file):
    ~/tools/godot/Godot_v4.7.2-stable_win64_console.exe --headless --path . --script res://tools/cards_md.gd

  Each card is a "## Name" heading (the name shown on the card) followed by "key: value" lines.
  A field you leave out gets its default (0, no, empty). "# Land" headings are only for finding
  your way around: the card's land is its land: line. Lines starting with > are the rules text the
  game shows, written by the tool above; editing them does nothing.

  Fields
    id:           the card's internal name. Don't change it (art, models and decks find cards by it).
                  A section with a new id is a new card. Removing a section does NOT delete a card:
                  it just goes back to its old built-in version.
    kind:         creature | building | spell
    land:         mushroom | ember | candy | frost | dunes | neutral
    cost, attack, health, level, spell_power:   whole numbers
    keywords:     comma list of guard, bubble, dash, venom, leech, flurry, hidden, second_wind,
                  sturdy, bask, hardened, charge, first_strike  (empty = none)
    tribe:        beast | flyer | blob | sprout | spirit  (empty = none)
    legendary, field, curse, allows_40:   yes/no (default no)
    collectible, deck_legal:              yes/no (default yes)
    merge_with, merges_into, follower:    another card's id
    note:         extra rules text shown first on the card
    effect:       one line per ability step:  effect: <when> <op> key=value key=value ...
                  e.g.  effect: on_play damage who=chosen_enemy_creature amount=3
                  keys: who amount amount2 keyword filter_kind filter_land combo cond card_id
                        tribe need gift need_cond scale scale_per option repeat
                  The whens, ops and whos the cards use today are listed below; copying a
                  line from a similar card is the easiest way to get one right.

  Building blocks (see the cards named after each for a working example)
    Choose one    give on_play steps option=1 or option=2; the player picks one when playing it.
                  Steps without option= always run.             (Fork in the Path, Twin Tides)
    For each      repeat=<count> runs the step once per point of the count:
                    effect: on_play damage who=random_enemy amount=1 repeat=all_creatures
                  counts: all_creatures own_creatures enemy_creatures hand enemy_hand own_deck
                          enemy_deck deaths own_deaths spells armour max_magic cards_played
                  (scale=<count> scale_per=N instead adds N to the amount per point.)
    Mill          op mill amount=N who=enemy_hero: the top N cards of that deck go to its discard.
    Copies        op copy_to_hand who=<creature>: a copy of that creature's card to your hand.
                  op clone who=<creature>: summon a copy of that creature on your side.
    If ...        need_cond=<name>:<number> makes a step happen only if it is true:
                    own_creatures_at_least enemy_creatures_at_least enemy_deck_at_most
                    enemy_hand_at_least hand_at_most hero_hp_at_most enemy_hero_hp_at_most
                    cards_played_at_least max_magic_at_least deaths_at_least
                  e.g.  effect: on_play mill who=enemy_hero amount=5 need_cond=enemy_hand_at_least:6
    Random        who=random_enemy (a creature or the hero), random_enemy_creature, random_own_creature

  Effect words in use
%USED%

  Playing online: both players need the same cards, so share the edited file (the version check
  refuses a match between different card lists).
-->
"""
