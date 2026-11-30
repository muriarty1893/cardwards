extends SceneTree
## Writes data/cards.md from the current cards (the .tres files with data/cards.md on top), which
## tidies the file and refreshes its "> rules text" lines. Exits 1 if cards.md has problems.
##   godot --headless --path . --script res://tools/cards_md.gd


func _initialize() -> void:
	var problems := PackedStringArray()
	if FileAccess.file_exists(CardsMd.PATH):
		# Check the file first: a broken line would otherwise be lost when it is rewritten.
		var cards: Dictionary[StringName, CardData] = {}
		var list: Array[CardData] = []
		problems = CardsMd.apply(FileAccess.get_file_as_string(CardsMd.PATH), cards, list)
	if not problems.is_empty():
		printerr("cards.md not rewritten; fix these first:\n  " + "\n  ".join(problems))
		quit(1)
		return
	# Build the text before opening the file: opening empties it, and CardDB may not have read it yet.
	var text: String = CardsMd.write(CardDB.all_cards())
	var f := FileAccess.open(CardsMd.PATH, FileAccess.WRITE)
	f.store_string(text)
	f.close()
	print("wrote %s (%d cards)" % [CardsMd.PATH, CardDB.all_cards().size()])
	quit(0)
