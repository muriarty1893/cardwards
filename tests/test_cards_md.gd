extends TestCase
## data/cards.md, the editable card list: it loads cleanly, and writing then reading it loses nothing.


func test_file_has_no_problems() -> bool:
	assert_true(FileAccess.file_exists(CardsMd.PATH), "data/cards.md exists")
	var cards: Dictionary[StringName, CardData] = {}
	var list: Array[CardData] = []
	var problems: PackedStringArray = CardsMd.apply(FileAccess.get_file_as_string(CardsMd.PATH), cards, list)
	assert_eq(problems.size(), 0, "cards.md problems: %s" % "; ".join(problems))
	return true


func test_round_trip() -> bool:
	var before: String = NetVersion.cards_fingerprint()
	var text: String = CardsMd.write(CardDB.all_cards())
	var cards: Dictionary[StringName, CardData] = {}
	var list: Array[CardData] = []
	assert_eq(CardsMd.apply(text, cards, list).size(), 0, "written text reads back without problems")
	assert_eq(list.size(), CardDB.all_cards().size(), "every card comes back")
	for c: CardData in CardDB.all_cards():
		assert_eq(var_to_str(NetVersion._fields(cards[c.id])), var_to_str(NetVersion._fields(c)), "%s reads back the same" % c.id)
	assert_eq(NetVersion.cards_fingerprint(), before, "the live cards are untouched")
	return true


func test_edit_changes_card() -> bool:
	var text := "## Test Pup\nid: test_pup\nkind: creature\nland: ember\ncost: 3\nattack: 4\nhealth: 5\n" \
		+ "keywords: guard, dash\nlegendary: yes\neffect: on_play damage who=enemy_hero amount=2\n"
	var cards: Dictionary[StringName, CardData] = {}
	var list: Array[CardData] = []
	assert_eq(CardsMd.apply(text, cards, list).size(), 0, "no problems")
	var c: CardData = cards[&"test_pup"]
	assert_eq(c.display_name, "Test Pup", "name from the heading")
	assert_eq([c.land, c.cost, c.attack, c.health, c.legendary], [CardData.Land.EMBER, 3, 4, 5, true], "stats")
	assert_eq(c.keywords, [&"guard", &"dash"] as Array[StringName], "keywords")
	assert_eq([c.effects[0].when, c.effects[0].op, c.effects[0].who, c.effects[0].amount], [&"on_play", &"damage", &"enemy_hero", 2], "effect")
	return true


func test_bad_lines_are_reported() -> bool:
	var text := "## Oops\nid: oops\ncost: lots\nkeywords: guard, flying\ncolour: red\n"
	var cards: Dictionary[StringName, CardData] = {}
	var list: Array[CardData] = []
	var problems: PackedStringArray = CardsMd.apply(text, cards, list)
	assert_eq(problems.size(), 3, "bad number, unknown keyword, unknown field: %s" % "; ".join(problems))
	assert_true(problems[0].begins_with("line 3:"), "problems name their line")
	assert_eq(cards[&"oops"].keywords, [&"guard"] as Array[StringName], "the good keyword is kept")
	return true
