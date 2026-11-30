extends TestCase
## The 2026-11-30 additions: First Strike, Charge, Choose One, For each (repeat), mill, copies,
## random targets, the new "if" conditions, a 10-card hand and lane needs of at most 2.


func _play(s: GameState, p: int, id: StringName, lane: int = -1, targets: Array[Dictionary] = [], choice: int = -1) -> Array[GameEvent]:
	s.players[p].magic = 10
	return Rules.apply(s, Action.play(p, Fx.give(s, p, id), lane, targets, choice))


func test_first_strike_kill_takes_no_hit_back() -> bool:
	var s: GameState = Fx.blank()
	var striker: CardData = Fx.card(&"striker", CardData.Kind.CREATURE, 2, 3, 2, [&"first_strike"])
	var plain: CardData = Fx.card(&"plain", CardData.Kind.CREATURE, 2, 3, 2)
	var victim: CardData = Fx.card(&"victim", CardData.Kind.CREATURE, 2, 2, 2)
	Fx.put(s, 0, 0, striker)
	Fx.put(s, 1, 0, victim)
	var ev: Array[GameEvent] = Rules.apply(s, Action.attack(0, 0, 0))
	assert_eq(s.players[1].at(0), null, "the defender is destroyed")
	assert_eq(s.players[0].at(0).damage, 0, "First Strike: no hit back from a creature it destroys")
	assert_true(&"first_strike" in Fx.types(ev), "first_strike event")
	# A defender it doesn't destroy still hits back.
	var s2: GameState = Fx.blank()
	Fx.put(s2, 0, 0, striker)
	Fx.put(s2, 1, 0, Fx.card(&"wall", CardData.Kind.CREATURE, 2, 1, 6))
	Rules.apply(s2, Action.attack(0, 0, 0))
	assert_eq(s2.players[0].at(0).damage, 1, "survivor hits back")
	# Without First Strike both blows land together.
	var s3: GameState = Fx.blank()
	Fx.put(s3, 0, 0, plain)
	Fx.put(s3, 1, 0, victim)
	Rules.apply(s3, Action.attack(0, 0, 0))
	assert_eq(s3.players[0].at(0), null, "plain attacker trades")
	return true


func test_charge_hits_the_hero_on_its_first_turn() -> bool:
	var s: GameState = Fx.blank()
	_play(s, 0, &"snow_wolf", 1)
	assert_true(Rules.has_keyword(s, 0, 1, &"charge"), "Snow Wolf has Charge")
	assert_true(Rules.can_attack(s, 0, 1), "can attack the turn it is played")
	assert_true(-1 in Rules.attack_targets(s, 0, 1), "may go for the enemy hero")
	var hp: int = s.players[1].hero_hp
	Rules.apply(s, Action.attack(0, 1, -1))
	assert_eq(s.players[1].hero_hp, hp - 3, "3 damage to the hero")
	# Dash still can't reach the hero on its first turn.
	var s2: GameState = Fx.blank()
	Fx.put(s2, 1, 0, Fx.card(&"foe", CardData.Kind.CREATURE, 1, 1, 5))
	_play(s2, 0, &"sand_fox", 1)
	assert_true(Rules.can_attack(s2, 0, 1), "Dash attacks")
	assert_true(not (-1 in Rules.attack_targets(s2, 0, 1)), "but not the hero")
	return true


func test_choose_one_creature() -> bool:
	var s: GameState = Fx.blank()
	Fx.fill_deck(s, 0, &"mossback", 3)
	s.players[0].magic = 10
	var i: int = Fx.give(s, 0, &"ice_sage")
	assert_eq(Rules.validate(s, Action.play(0, i, 0)), "Choose one first", "a Choose One play must pick")
	assert_true(Rules.can_play(s, 0, i, 0), "still playable: the draw option needs no target")
	var hand: int = s.players[0].hand.size()
	Rules.apply(s, Action.play(0, i, 0, [], 1))
	assert_eq(s.players[0].hand.size(), hand, "option 2 drew a card (the Sage left, one came in)")
	# Option 1 freezes the chosen enemy.
	var s2: GameState = Fx.blank()
	Fx.put_creature(s2, 1, 2, &"mossback")
	var ev: Array[GameEvent] = _play(s2, 0, &"ice_sage", 0, [{"player": 1, "lane": 2}], 0)
	assert_true(s2.players[1].at(2).is_frozen(), "option 1 froze it")
	assert_true(not (&"card_drawn" in Fx.types(ev)), "and drew nothing")
	return true


func test_choose_one_spell_and_legal_actions() -> bool:
	var s: GameState = Fx.blank()
	Fx.fill_deck(s, 0, &"mossback", 4)
	Fx.put_creature(s, 1, 0, &"mossback")
	s.players[0].magic = 10
	Fx.give(s, 0, &"fork_in_the_path")
	var picks: Dictionary = {}
	for a: Action in Rules.legal_actions(s):
		if a.type == Action.Type.PLAY_CARD:
			picks[a.choice] = true
	assert_true(picks.has(0) and picks.has(1), "the AI sees both options")
	Rules.apply(s, Action.play(0, 0, -1, [{"player": 1, "lane": 0}], 0))
	assert_eq(s.players[1].at(0).damage, 3, "option 1: 3 damage")
	var s2: GameState = Fx.blank()
	Fx.fill_deck(s2, 0, &"mossback", 4)
	_play(s2, 0, &"fork_in_the_path", -1, [], 1)
	assert_eq(s2.players[0].hand.size(), 2, "option 2: drew 2")
	assert_eq(CardText.render(CardDB.card(&"fork_in_the_path")), "Choose one: Deal 3 damage to an enemy creature; or draw 2 cards.", "text")
	return true


func test_mill_with_condition() -> bool:
	var s: GameState = Fx.blank()
	Fx.fill_deck(s, 0, &"mossback", 3)
	Fx.fill_deck(s, 1, &"iceling", 8)
	for k: int in 5:
		Fx.give(s, 1, &"mossback")
	var ev: Array[GameEvent] = _play(s, 0, &"memory_frost")
	assert_eq(s.players[1].deck.size(), 3, "5 cards removed from the rival's deck")
	assert_eq(s.players[1].discard.size(), 5, "into their discard pile")
	assert_true(&"milled" in Fx.types(ev), "milled event")
	# Condition not met (rival holds 4): nothing is removed, the draw still happens.
	var s2: GameState = Fx.blank()
	Fx.fill_deck(s2, 0, &"mossback", 3)
	Fx.fill_deck(s2, 1, &"iceling", 8)
	for k: int in 4:
		Fx.give(s2, 1, &"mossback")
	_play(s2, 0, &"memory_frost")
	assert_eq(s2.players[1].deck.size(), 8, "no mill")
	assert_eq(s2.players[0].hand.size(), 1, "drew a card")
	# A short deck just empties.
	var s3: GameState = Fx.blank()
	Fx.fill_deck(s3, 1, &"iceling", 2)
	Rules.mill(s3, 1, 5, [])
	assert_eq(s3.players[1].deck.size(), 0, "deck emptied")
	return true


func test_copies() -> bool:
	var s: GameState = Fx.blank()
	Fx.put_creature(s, 1, 1, &"blazehorn")
	_play(s, 0, &"mirror_bonbon", -1, [{"player": 1, "lane": 1}])
	assert_eq(s.players[0].hand.size(), 1, "a copy in hand")
	assert_eq(s.players[0].hand[0].id, &"blazehorn", "of the chosen creature")
	assert_eq(s.players[1].at(1).card.id, &"blazehorn", "the original stays")
	var s2: GameState = Fx.blank()
	Fx.put_creature(s2, 1, 2, &"glacier_tortoise", 3)
	var ev: Array[GameEvent] = _play(s2, 0, &"spore_mirror", -1, [{"player": 1, "lane": 2}])
	var mine: Array[StringName] = []
	for sp: int in s2.players[0].creature_spots():
		mine.append(s2.players[0].at(sp).card.id)
	assert_eq(mine, [&"glacier_tortoise"] as Array[StringName], "a copy summoned on your side")
	assert_true(&"cloned" in Fx.types(ev), "cloned event")
	return true


func test_for_each_repeats_the_step() -> bool:
	var s: GameState = Fx.blank()
	Fx.put(s, 0, 0, Fx.card(&"a", CardData.Kind.CREATURE, 1, 1, 9))
	Fx.put(s, 0, 1, Fx.card(&"b", CardData.Kind.CREATURE, 1, 1, 9))
	Fx.put(s, 1, 0, Fx.card(&"c", CardData.Kind.CREATURE, 1, 1, 9))
	s.players[1].hero_hp = 30
	var ev: Array[GameEvent] = _play(s, 0, &"cinder_chorus")
	var dealt: int = (30 - s.players[1].hero_hp) + s.players[1].at(0).damage
	assert_eq(dealt, 3, "1 damage to a random enemy for each of the 3 creatures")
	assert_eq(s.players[0].at(0).damage + s.players[0].at(1).damage, 0, "only enemies")
	assert_true(&"for_each" in Fx.types(ev), "for_each event")
	var s2: GameState = Fx.blank()
	Fx.fill_deck(s2, 0, &"mossback", 2)
	Fx.put_creature(s2, 0, 0, &"mossback")
	Fx.put_creature(s2, 0, 1, &"mossback")
	s2.players[0].hero_hp = 20
	_play(s2, 0, &"mycelium_feast")
	assert_eq(s2.players[0].hero_hp, 24, "heal 2 for each of your 2 creatures")
	return true


func test_conditions_and_counts_have_words() -> bool:
	for cond: String in ["own_creatures_at_least:2", "enemy_creatures_at_least:2", "enemy_deck_at_most:5", "enemy_hand_at_least:5",
			"hand_at_most:2", "hero_hp_at_most:10", "enemy_hero_hp_at_most:10", "cards_played_at_least:2"]:
		assert_true(not Conditions.text(StringName(cond)).begins_with("If " + cond), "%s has words" % cond)
	var s: GameState = Fx.blank()
	Fx.put_creature(s, 0, 0, &"mossback")
	Fx.put_creature(s, 0, 1, &"mossback")
	assert_true(Conditions.ok(s, 0, &"own_creatures_at_least:2"), "2 creatures")
	assert_true(not Conditions.ok(s, 0, &"own_creatures_at_least:3"), "not 3")
	assert_eq(Scaling.value(s, 0, -1, &"all_creatures"), 2, "all creatures")
	return true


func test_lane_needs_at_most_two() -> bool:
	for c: CardData in CardDB.all_cards():
		assert_true(c.level <= 2, "%s needs at most 2 lanes" % c.id)
	assert_eq(GameState.HAND_LIMIT, 10, "hand holds 10")
	return true


func test_shuffle_cards_shuffle_five() -> bool:
	for c: CardData in CardDB.all_cards():
		for e: EffectData in c.effects:
			if e.op == &"shuffle_into_deck":
				assert_eq(e.amount, 5, "%s shuffles 5" % c.id)
	return true


func test_cards_md_round_trip_keeps_new_keys() -> bool:
	var text: String = CardsMd.write(CardDB.all_cards())
	var cards: Dictionary[StringName, CardData] = {}
	var list: Array[CardData] = []
	var problems: PackedStringArray = CardsMd.apply(text, cards, list)
	assert_eq(problems.size(), 0, "no problems")
	var fork: CardData = cards[&"fork_in_the_path"]
	assert_eq(fork.effects[0].option, 1, "option survives")
	assert_eq(cards[&"cinder_chorus"].effects[0].repeat, &"all_creatures", "repeat survives")
	return true
