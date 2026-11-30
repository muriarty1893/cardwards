class_name Conditions
extends RefCounted
## Player conditions a card step can need (EffectData.need_cond; Dark Moon spec 3.3).
## Written "name" or "name:arg[:arg]".


static func ok(s: GameState, p: int, cond: StringName) -> bool:
	if cond == &"":
		return true
	var bits: PackedStringArray = String(cond).split(":")
	var ps: GameState.PlayerState = s.players[p]
	match bits[0]:
		"start_no_dupes":
			return bool(ps.history["start_no_dupes"])
		"start_40":
			return int(ps.history["start_size"]) >= DeckStore.BIG_DECK_SIZE
		"started_with":
			return GameHistory.started_with(s, p, StringName(bits[1]))
		"holding_land":
			var land: int = int(bits[1])
			for c: CardData in ps.hand:
				if c.land == land:
					return true
			return false
		"holding_big":
			for c: CardData in ps.hand:
				if c.is_creature() and c.attack >= 6:
					return true
			return false
		"max_magic_at_least":
			return ps.max_magic >= int(bits[1])
		"deaths_at_least":
			return GameHistory.deaths_all(s) >= int(bits[1])
		"spells_of_land_at_least":
			return GameHistory.spells_of_land(s, p, int(bits[1])) >= int(bits[2])
		"own_creatures_at_least":
			return Scaling.value(s, p, -1, &"own_creatures") >= int(bits[1])
		"enemy_creatures_at_least":
			return Scaling.value(s, p, -1, &"enemy_creatures") >= int(bits[1])
		"enemy_deck_at_most":
			return s.players[s.opponent(p)].deck.size() <= int(bits[1])
		"enemy_hand_at_least":
			return s.players[s.opponent(p)].hand.size() >= int(bits[1])
		"hand_at_most":
			return ps.hand.size() <= int(bits[1])
		"hero_hp_at_most":
			return ps.hero_hp <= int(bits[1])
		"enemy_hero_hp_at_most":
			return s.players[s.opponent(p)].hero_hp <= int(bits[1])
		"cards_played_at_least":
			return ps.cards_played >= int(bits[1])
	push_warning("Conditions: unknown '%s'" % cond)
	return false


## The condition in words, for card text ("If your deck started with no duplicates").
static func text(cond: StringName) -> String:
	var bits: PackedStringArray = String(cond).split(":")
	match bits[0]:
		"start_no_dupes":
			return "If your deck started with no duplicates"
		"start_40":
			return "If your deck started with 40 cards"
		"started_with":
			var id := StringName(bits[1])
			return "If %s started in your deck" % (CardDB.card(id).display_name if CardDB.has_card(id) else bits[1])
		"holding_land":
			var ln: String = CardData.LAND_NAMES[int(bits[1])]
			return "If you're holding %s %s card" % ["an" if ln.substr(0, 1) in ["A", "E", "I", "O", "U"] else "a", ln]
		"holding_big":
			return "If you're holding a creature with 6 or more ATK"
		"max_magic_at_least":
			return "If you have %s or more max magic" % bits[1]
		"deaths_at_least":
			return "If %s or more creatures died this game" % bits[1]
		"spells_of_land_at_least":
			return "If you've cast %s+ %s spells this game" % [bits[2], CardData.LAND_NAMES[int(bits[1])]]
		"own_creatures_at_least":
			return "If you control %s or more creatures" % bits[1]
		"enemy_creatures_at_least":
			return "If your rival controls %s or more creatures" % bits[1]
		"enemy_deck_at_most":
			return "If your rival's deck has %s or fewer cards" % bits[1]
		"enemy_hand_at_least":
			return "If your rival holds %s or more cards" % bits[1]
		"hand_at_most":
			return "If you hold %s or fewer other cards" % bits[1]
		"hero_hp_at_most":
			return "If your hero has %s or less HP" % bits[1]
		"enemy_hero_hp_at_most":
			return "If the enemy hero has %s or less HP" % bits[1]
		"cards_played_at_least":
			return "If you played %s or more other cards this turn" % bits[1]
	return "If " + String(cond)
