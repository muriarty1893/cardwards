class_name CardText
extends RefCounted
## Rules text generated from a card's keywords and effects (spec 5.2). The only source of card
## text, so the words on a card always match what it does.

const _PREFIX: Dictionary = {
	&"on_boop": "Boop: ", &"on_destroyed": "Last Breath: ", &"on_draw": "When drawn: ", &"in_hand": "",
	&"start_of_turn": "Start of your turn: ", &"end_of_turn": "End of your turn: ",
	&"after_damage": "After this damages a creature, ", &"on_hurt": "After this takes damage, ",
	&"on_any_death": "Whenever a creature dies, ",
	&"on_level_up": "Level up: ", &"field_start": "Start of each turn: ", &"field_end": "End of each turn: ",
}
## How each `who` reads as the object of a sentence.
const _WHO: Dictionary = {
	&"chosen_creature": "a creature", &"chosen_own_creature": "one of your creatures",
	&"opposing": "the opposing creature", &"enemy_hero": "the enemy hero", &"own_hero": "your hero",
	&"all_enemy_creatures": "all enemy creatures", &"all_own_creatures": "all your creatures",
	&"self": "this creature", &"lane_creature": "the creature in this lane",
	&"damaged_creature": "it", &"same_target": "it",
	&"chosen_enemy_creature": "an enemy creature", &"chosen_damaged_enemy": "a damaged enemy creature",
	&"chosen_undamaged_creature": "an undamaged creature", &"chosen_frozen_enemy": "a frozen enemy creature",
	&"other_enemies": "every other enemy", &"all_creatures": "all creatures",
	&"all_away_creatures": "every creature that isn't at home",
	&"random_enemy": "a random enemy", &"random_enemy_creature": "a random enemy creature",
	&"random_own_creature": "another random creature of yours",
}
const _LANE_AURAS: Array[StringName] = [&"lane_atk", &"lane_hp", &"lane_keyword"]
const _KIND_WORDS: Array[String] = ["creature", "building", "spell"]
## True while rendering a spell's text ("for each creature" has no "other" there).
static var _spell: bool = false


static func render(c: CardData) -> String:
	return _render(c, false)


## Same text with mechanic names in [b]bold[/b] for a RichTextLabel.
static func render_bbcode(c: CardData) -> String:
	return _render(c, true)


## One "Name: rule" line per mechanic the card uses; empty if none.
static func tooltip(c: CardData) -> String:
	var lines: Array[String] = []
	for k: StringName in mechanics(c):
		lines.append("%s: %s" % [Keywords.NAMES[k], Keywords.RULES[k]])
	if c.tribe != &"":
		lines.append("%s: %s" % [Tribes.NAMES[c.tribe], Tribes.rules_text(c.tribe)])
	return "\n".join(lines)


## True when one of the card's effects needs Combo.
static func has_combo(c: CardData) -> bool:
	for e: EffectData in c.effects:
		if e.combo:
			return true
	return false


## The mechanics (Keywords.NAMES keys) the card uses, in the order its notes list them.
static func mechanics(c: CardData) -> Array[StringName]:
	var used: Array[StringName] = []
	for k: StringName in Keywords.ORDER:
		if k in c.keywords:
			used.append(k)
	if c.spell_power > 0:
		used.append(&"spell_power")
	for e: EffectData in c.effects:
		var k: StringName = &""
		if e.op == &"hush" or e.op == &"dream_up":
			k = e.op
			if e.gift:
				k = &"dark_gift"
		elif e.op == &"echo":
			k = &"echo"
		elif e.op == &"lane_keyword" or e.op == &"give_keyword":
			k = e.keyword
		if k != &"" and not k in used:
			used.append(k)
		if e.combo and not &"combo" in used:
			used.append(&"combo")
		if e.option > 0 and not &"choose_one" in used:
			used.append(&"choose_one")
		if e.op == &"armour" and not &"armour" in used:
			used.append(&"armour")
		if e.when == &"on_level_up" and not &"level_up" in used:
			used.append(&"level_up")
		if e.op == &"dream_up" and e.gift and not &"dark_gift" in used:
			used.append(&"dark_gift")
		if e.when == &"on_destroyed" and not &"last_breath" in used:
			used.append(&"last_breath")
		if (e.when == &"on_draw" or (e.op == &"shuffle_into_deck" and CardDB.has_card(e.card_id)
				and CardDB.card(e.card_id).has_effect(&"on_draw"))) and not &"when_drawn" in used:
			used.append(&"when_drawn")
	if c.field:
		used.push_front(&"field")
	if c.curse:
		used.push_front(&"curse")
	if c.follower_id != &"":
		used.append(&"follower")
	return used


static func _render(c: CardData, bold: bool) -> String:
	var parts: Array[String] = []
	var partners: Array[CardData] = []
	if c.kind == CardData.Kind.CREATURE:
		partners = CardDB.merge_partners(c.id)
	if partners.size() >= 2:
		parts.append("%s of %s + %s." % [_b("Merged form", bold), partners[0].display_name, partners[1].display_name])
	if c.field:
		parts.append(_b("Field", bold) + ".")
	for k: StringName in Keywords.ORDER:
		if k in c.keywords:
			parts.append(_b(Keywords.NAMES[k], bold) + ".")
	if c.spell_power > 0:
		parts.append("%s +%d." % [_b("Spell Power", bold), c.spell_power])
	_spell = c.kind == CardData.Kind.SPELL
	# Choose One steps are written together at the end ("Choose one: A; or B.").
	var effs: Array[EffectData] = []
	for e: EffectData in c.effects:
		if e.option == 0:
			effs.append(e)
	var run_key: String = ""
	var i: int = 0
	while i < effs.size():
		var e: EffectData = effs[i]
		if e.when == &"aura" and e.who == &"lane_creature" and e.op in _LANE_AURAS:
			var bits: Array[String] = []
			while i < effs.size() and effs[i].when == &"aura" and effs[i].who == &"lane_creature" and effs[i].op in _LANE_AURAS:
				bits.append(_aura_part(effs[i], bold))
				i += 1
			parts.append("The creature in this lane has %s." % " and ".join(bits))
			run_key = ""
			continue
		var key: String = "%s|%s|%s%d|%s" % [e.when, e.combo, e.tribe, e.need, e.need_cond]
		var prefix: String = "" if key == run_key else _prefix(c, e, bold)
		run_key = key
		# "Freeze X. If it was already frozen, deal N damage to it instead." (Icicle)
		if e.cond == &"target_frozen" and i + 1 < effs.size() and effs[i + 1].who == &"same_target" and effs[i + 1].cond == &"target_not_frozen":
			var other: EffectData = effs[i + 1]
			parts.append(prefix + _phrase(_as_who(other, e.who), bold) + ".")
			parts.append("If it was already frozen, %s instead." % _phrase(_as_who(e, &"same_target"), bold))
			i += 2
			continue
		var sentence: String = _phrase(e, bold)
		# A prefix ending in a comma ("After this takes damage, ") continues the sentence.
		if prefix.ends_with(", ") and not sentence.begins_with("["):
			sentence = sentence.substr(0, 1).to_lower() + sentence.substr(1)
		i += 1
		while i < effs.size() and effs[i].who == &"same_target" and effs[i].combo == e.combo:
			sentence += " and " + _phrase(effs[i], bold)
			i += 1
		parts.append(prefix + sentence + ".")
	if c.has_choice(&"on_play"):
		parts.append(_choice_text(c, bold))
	_spell = c.kind == CardData.Kind.SPELL
	if c.follower_id != &"" and CardDB.has_card(c.follower_id):
		var f: CardData = CardDB.card(c.follower_id)
		parts.append("Comes with a %d/%d %s %s." % [f.attack, f.health, f.display_name, _b("follower", bold)])
	if c.rules_note != "":
		parts.push_front(c.rules_note)
	if c.merge_with != &"":
		var other: CardData = CardDB.card(c.merge_with) if CardDB.has_card(c.merge_with) else null
		parts.append("%s %s." % [_b("Merges with", bold), other.display_name if other else String(c.merge_with)])
	return " ".join(parts)


## "On play: Choose one: Deal 3 damage to a creature; or Draw 2 cards."
static func _choice_text(c: CardData, bold: bool) -> String:
	var opts: Array[String] = []
	for o: int in [1, 2]:
		var tmp := CardData.new()
		tmp.kind = CardData.Kind.SPELL
		tmp.land = c.land
		for e: EffectData in c.effects:
			if e.when == &"on_play" and e.option == o:
				var d: EffectData = e.duplicate()
				d.option = 0
				tmp.effects.append(d)
		var t: String = _render(tmp, bold).strip_edges().trim_suffix(".")
		if c.kind == CardData.Kind.SPELL:
			_spell = true
		opts.append(t)
	var lead: String = "" if c.kind == CardData.Kind.SPELL else "On play: "
	return "%s%s: %s; or %s." % [lead, _b("Choose one", bold), opts[0], opts[1].substr(0, 1).to_lower() + opts[1].substr(1)]


## A copy of `e` aimed at `who` (to reword a step's target).
static func _as_who(e: EffectData, who: StringName) -> EffectData:
	var c: EffectData = e.duplicate()
	c.who = who
	return c


static func _count_word(n: int) -> String:
	var words: Array[String] = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten"]
	return words[n] if n < words.size() else str(n)


static func _b(word: String, bold: bool) -> String:
	return "[b]%s[/b]" % word if bold else word


static func _prefix(c: CardData, e: EffectData, bold: bool) -> String:
	var base: String = ""
	if e.when == &"on_play":
		base = "" if c.kind == CardData.Kind.SPELL else ("When merged: " if not c.collectible and c.kind == CardData.Kind.CREATURE and not CardDB.merge_partners(c.id).is_empty() else "On play: ")
	else:
		base = _PREFIX.get(e.when, "")
	if e.need_cond != &"":
		var cond_t: String = Conditions.text(e.need_cond)
		base = cond_t + ": " if base == "" else "%s, %s: " % [base.trim_suffix(": "), cond_t.substr(0, 1).to_lower() + cond_t.substr(1)]
	if e.need > 0:
		var other: String = "another %s" % Tribes.NAMES[e.tribe] if e.need == 1 else "%d other %s" % [e.need, Tribes.PLURALS[e.tribe]]
		var cond: String = "if you control %s" % other
		base = cond.capitalize().left(1) + cond.substr(1) + ": " if base == "" else "%s, %s: " % [base.trim_suffix(": "), cond]
	if not e.combo:
		return base
	var combo: String = _b("Combo", bold)
	return "%s: " % combo if base == "" else "%s, %s: " % [base.trim_suffix(": "), combo]


static func _aura_part(e: EffectData, bold: bool) -> String:
	match e.op:
		&"lane_atk":
			return "+%d ATK" % e.amount
		&"lane_hp":
			return "+%d HP" % e.amount
	return _b(Keywords.NAMES.get(e.keyword, String(e.keyword)), bold)


static func _phrase(e: EffectData, bold: bool) -> String:
	var x: String = _WHO.get(e.who, String(e.who))
	if e.who == &"own_on_land":
		x = "that player's creatures on %s" % CardData.LAND_NAMES[e.filter_land]
	var s: String = ""
	match e.op:
		&"damage":
			s = "Deal %d %sdamage to %s" % [e.amount, "more " if e.combo and e.who == &"same_target" else "", x]
		&"heal":
			s = "Heal %s %d" % [x, e.amount]
		&"draw":
			s = "Draw a card" if e.amount == 1 else "Draw %d cards" % e.amount
		&"gain_magic":
			s = "Gain %d magic" % e.amount
		&"freeze":
			s = "Freeze %s" % x
		&"hush":
			s = "%s %s" % [_b("Hush", bold), x]
		&"return_building":
			s = "Return the opposing building to its owner's hand"
		&"move":
			s = "Move this creature to one of your empty lanes"
		&"swap":
			s = "Swap two of your creatures between lanes"
		&"return_from_discard":
			s = "Return a creature from your discard pile to your hand"
		&"dream_up":
			var land: String = CardData.LAND_NAMES[e.filter_land] + " " if e.filter_land >= 0 else ""
			var kind: String = _KIND_WORDS[e.filter_kind] if e.filter_kind >= 0 else "card"
			var noun: String = land + kind
			if e.gift:
				s = "%s (Dream Up a creature: each choice shows its own bonus)" % _b("Dark Gift", bold)
			else:
				s = "%s %s %s" % [_b("Dream Up", bold), "an" if noun.substr(0, 1).to_lower() in ["a", "e", "i", "o", "u"] else "a", noun]
		&"lane_damage_taken":
			s = "The creature in this lane takes %d less damage from attacks and hit-back (minimum 1)" % e.amount
		&"opposing_atk":
			s = "The opposing creature has −%d ATK (minimum 0)" % e.amount
		&"lane_atk", &"lane_hp", &"lane_keyword":
			s = "The creature in this lane has %s" % _aura_part(e, bold)
		&"buff":
			s = "Give %s +%d/+%d" % [x, e.amount, e.amount2]
		&"give_keyword":
			s = "Give %s %s" % [x, _b(Keywords.NAMES.get(e.keyword, String(e.keyword)), bold)]
		&"destroy":
			s = "Destroy %s" % x
		&"armour":
			s = "Gain %d %s" % [e.amount, _b("armour", bold)]
		&"temp_atk":
			s = "Give %s +%d ATK this turn" % [x, e.amount]
		&"doom":
			s = "Destroy %s at the end of your turn" % x
		&"grow_magic":
			s = "Gain %d max magic" % e.amount
		&"bounce":
			s = "Return %s to its owner's hand" % x
		&"spell_discount":
			s = "Your next spell this turn costs %d less" % e.amount
		&"transform":
			var into: CardData = CardDB.card(e.card_id) if CardDB.has_card(e.card_id) else null
			s = "Turn %s into a %d/%d %s with no abilities" % [x, into.attack if into else 1, into.health if into else 1, into.display_name if into else String(e.card_id).capitalize()]
		&"sprout_meadow":
			s = "That player's first Meadow lane grows into Mushroom Forest"
		&"land_draw":
			s = "If that player has a creature on %s, they draw a card" % CardData.LAND_NAMES[e.filter_land]
		&"on_land_atk":
			s = "Creatures on %s have %+d ATK" % [CardData.LAND_NAMES[e.filter_land], e.amount]
		&"off_land_atk":
			s = "Creatures not on %s have %s ATK" % [CardData.LAND_NAMES[e.filter_land], ("−%d" % -e.amount) if e.amount < 0 else "+%d" % e.amount]
		&"on_land_hp":
			s = "Creatures on %s have %+d HP" % [CardData.LAND_NAMES[e.filter_land], e.amount]
		&"no_quirk":
			s = "%s give no home bonus" % CardData.LAND_NAMES[e.filter_land]
		&"dark_moon":
			s = "Choose left or right: every creature moves to the next occupied land around the board. Crossing sides changes owner"
		&"steal_hand":
			if e.amount2 > 0:
				s = "Steal the most expensive card in your rival's hand" if e.amount <= 1 else "Steal the %d most expensive cards in your rival's hand" % e.amount
			else:
				s = "Steal a random card from your rival's hand" if e.amount <= 1 else "Steal %d random cards from your rival's hand" % e.amount
		&"copy_rival":
			s = "Copy a random card from your rival's hand or deck" if e.amount <= 1 else "Copy %d random cards from your rival's hand or deck" % e.amount
		&"steal_creature":
			s = "Take control of %s%s" % [x, " with %d or less ATK" % e.amount if e.amount > 0 else ""]
		&"split_damage":
			s = "Deal %d damage randomly split among enemies" % e.amount
		&"double_stats":
			s = "Double the ATK and HP of %s" % x
		&"next_spell_twice":
			s = "Your next spell happens twice" if e.amount <= 1 else "Your next %d spells happen twice" % e.amount
		&"replay_spells":
			var sl: String = CardData.LAND_NAMES[e.filter_land] + " " if e.filter_land >= 0 else ""
			s = "Cast every %sspell you've cast this game again (random targets)" % sl
		&"mill":
			var whose: String = "your" if e.who == &"own_hero" else "your rival's"
			s = "Remove the top card of %s deck" % whose if e.amount <= 1 else "Remove the top %d cards of %s deck" % [e.amount, whose]
		&"copy_to_hand":
			s = "Add a copy of %s to your hand" % x
		&"clone":
			s = "Summon a copy of %s" % x if e.amount <= 1 else "Summon %d copies of %s" % [e.amount, x]
		&"add_to_hand", &"shuffle_into_deck", &"summon":
			var made: CardData = CardDB.card(e.card_id) if CardDB.has_card(e.card_id) else null
			var nm: String = made.display_name if made else String(e.card_id).capitalize()
			if made and made.is_creature():
				nm = "%d/%d %s" % [made.attack, made.health, nm]
			var n: int = maxi(e.amount, 1)
			var what: String = ("a " + nm) if n == 1 else "%s %s" % [_count_word(n), nm + ("s" if not nm.ends_with("s") else "")]
			match e.op:
				&"add_to_hand":
					s = "Add %s to %s hand" % [what, "your rival's" if e.who == &"enemy_hero" else "your"]
				&"shuffle_into_deck":
					s = "Shuffle %s into %s deck" % [what, "your rival's" if e.who == &"enemy_hero" else "your"]
				_:
					s = "Summon %s%s" % [what, " for your rival" if e.who == &"enemy_hero" else ""]
		&"buff_hand":
			s = "Give the creatures in your hand +%d/+%d" % [e.amount, e.amount2]
		&"cost_per_death":
			s = "Costs %d less for each creature that died this game" % e.amount
		&"grow_on_spell":
			s = "While in your hand, gets +%d/+%d each time you cast a spell" % [e.amount, e.amount2]
		&"echo":
			s = "Your %s happen twice" % _b("on-play effects", bold)
		&"echo_death":
			s = "Your creatures' %s happen twice" % _b("Last Breaths", bold)
		&"drain":
			s = "%s %d from %s" % [_b("Drain", bold), e.amount, x]
		&"resurrect":
			if e.keyword == &"last_breath":
				s = "Summon every other creature of yours with %s that died this game" % _b("Last Breath", bold)
			else:
				s = "Summon a random creature of yours that died this game" if e.amount <= 1 else "Summon %d random creatures of yours that died this game" % e.amount
		_:
			s = String(e.op)
	if e.scale != &"":
		s = _scaled(e, s, x, bold)
	if e.repeat != &"":
		var each: String = Scaling.each_text(e.repeat)
		if _spell:
			each = each.replace("each other ", "each ")
		s += " " + each
	# "it" sentences continue an earlier clause, so they start lower-case.
	if x == "it" and not s.begins_with("["):
		s = s.substr(0, 1).to_lower() + s.substr(1)
	return s


## A scaling step's sentence (Scaling): "Deal damage equal to your armour to a creature", or the
## plain sentence + ", +1 for each time your hero took damage this game".
static func _scaled(e: EffectData, s: String, x: String, _bold: bool) -> String:
	var total: String = Scaling.total_text(e.scale)
	if e.amount == 0 and e.scale_per == 1:
		match e.op:
			&"damage":
				return "Deal damage equal to %s to %s" % [total, x]
			&"drain":
				return "Drain HP equal to %s from %s" % [total, x]
			&"armour":
				return "Gain armour equal to %s" % total
			&"heal":
				return "Heal %s equal to %s" % [x, total]
			&"draw":
				return "Draw cards equal to %s" % total
			&"split_damage":
				return "Deal damage equal to %s randomly split among enemies" % total
			&"buff":
				if e.who == &"self":
					return "This gets +1/+1 %s" % Scaling.each_text(e.scale)
				return "Give %s +1/+1 %s" % [x, Scaling.each_text(e.scale)]
			&"temp_atk":
				return "Give %s +X ATK this turn, where X is %s" % [x, total]
	if e.op == &"buff":
		return "%s, +%d/+%d %s" % [s, e.scale_per, e.scale_per, Scaling.each_text(e.scale)]
	return "%s, +%d %s" % [s, e.scale_per, Scaling.each_text(e.scale)]
