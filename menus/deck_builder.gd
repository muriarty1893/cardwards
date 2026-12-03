class_name DeckBuilder
extends Control
## Deck viewer and builder, opened from the main menu. A workbench: the top bar switches decks (the 6
## starters are view only, COPY TO EDIT makes one yours), names yours, and plays one. The collection
## fills the page, filtered by land, cost and words; click a card to add it, right-click to take one
## out (badges show copies in the deck). The tray on the right is the deck: count, cost curve, land mix
## and its cards by cost (click a row to take one out). Hovering any card pops it out big, with its
## 3D model turning on its land when it is a creature. Your decks save on every change.

signal closed
signal deck_chosen(id: StringName)

const FILTERS: Array[String] = ["ALL", "MUSHROOM", "EMBER", "CANDY", "FROST", "DUNES", "NEUTRAL", "SPELLS"]
## Cost chips: any cost, then 0-1, 2 .. 6, 7+.
const COSTS: Array[String] = ["ANY COST", "0-1", "2", "3", "4", "5", "6", "7+"]
const THUMB := 0.72
## The hovered card's pop-out: the card this many times its size, and the 3D stage beside it.
const PREVIEW_SCALE := 2.0
const STAGE_SIZE := Vector2i(300, 392)
const TRAY_WIDTH := 300.0
const GRID_SEP := 12
## A creature's model joins the pop-out after the pointer rests this long (moving across the grid stays light).
const MODEL_DELAY := 0.12
## The second neutral layer: the tray and top bar sit on this, the collection on the page's parchment.
const TRAY_BG := Color("#ecd9ae")

var deck_id: StringName = &""
var cards: Array[CardData] = []
var editable: bool = false
var _filter: int = 0
var _grid: GridContainer
var _grid_scroll: ScrollContainer
var _list: VBoxContainer
var _name_edit: LineEdit
var _name_label: Label
## The deck's card back (CardBacks), updated as its cards change.
var _back: TextureRect
var _lands: Array[int] = [0, 1, 2, 3]
var _count: Label
var _status: Label
var _curve: CostCurve
var _mix: LandMix
var _mix_note: Label
var _copy_b: Button
var _delete_b: Button
var _use_b: Button
var _deck_menu: PopupMenu
var _menu_ids: Array[StringName] = []
var _filter_buttons: Array[Button] = []
var _cost_filter: int = 0
var _cost_buttons: Array[Button] = []
var _search: LineEdit
var _empty_note: Label
var _list_note: Label
var _thumbs: Dictionary = {}
var _pop: PanelContainer
var _pop_card_box: Control
var _preview: CardWidget
var _stage: ModelStage
var _hover_id: StringName = &""
var _pop_tween: Tween


func _init() -> void:
	name = "DeckBuilder"
	set_anchors_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	var dim := ColorRect.new()
	dim.color = Color(0, 0, 0, 0.5)
	dim.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(dim)
	var margin := MarginContainer.new()
	margin.set_anchors_preset(Control.PRESET_FULL_RECT)
	for side: String in ["left", "right", "top", "bottom"]:
		margin.add_theme_constant_override("margin_" + side, 16)
	add_child(margin)
	var panel := PanelContainer.new()
	panel.add_theme_stylebox_override("panel", UiStyle.parchment_panel(22))
	margin.add_child(panel)
	var vb := VBoxContainer.new()
	vb.add_theme_constant_override("separation", 12)
	panel.add_child(vb)
	vb.add_child(_build_top_bar())
	var main := HBoxContainer.new()
	main.size_flags_vertical = Control.SIZE_EXPAND_FILL
	main.add_theme_constant_override("separation", 16)
	vb.add_child(main)
	main.add_child(_build_collection())
	main.add_child(_build_tray())
	_build_pop_out()
	_refresh_decks()
	open_deck(CardDB.DECK_ORDER[0])


# --- Layout ------------------------------------------------------------------------------------

## Deck switcher (card back, name, list of decks), deck actions, then PLAY and CLOSE.
func _build_top_bar() -> Control:
	var bar := HBoxContainer.new()
	bar.add_theme_constant_override("separation", 10)
	var picker := Button.new()
	picker.name = "DeckPicker"
	picker.tooltip_text = "Switch deck"
	picker.custom_minimum_size = Vector2(0, 56)
	_style_chip(picker, TRAY_BG, TRAY_BG.darkened(0.06), 12)
	var inner := HBoxContainer.new()
	inner.set_anchors_preset(Control.PRESET_FULL_RECT)
	inner.add_theme_constant_override("separation", 10)
	inner.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var pad := MarginContainer.new()
	pad.set_anchors_preset(Control.PRESET_FULL_RECT)
	pad.mouse_filter = Control.MOUSE_FILTER_IGNORE
	pad.add_theme_constant_override("margin_left", 8)
	pad.add_theme_constant_override("margin_right", 12)
	pad.add_theme_constant_override("margin_top", 5)
	pad.add_theme_constant_override("margin_bottom", 5)
	pad.add_child(inner)
	picker.add_child(pad)
	_back = TextureRect.new()
	_back.custom_minimum_size = Vector2(33, 46)
	_back.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_back.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	_back.mouse_filter = Control.MOUSE_FILTER_IGNORE
	inner.add_child(_back)
	var chev := Chevron.new()
	chev.custom_minimum_size = Vector2(16, 46)
	chev.mouse_filter = Control.MOUSE_FILTER_IGNORE
	inner.add_child(chev)
	picker.custom_minimum_size.x = 33 + 16 + 30
	_deck_menu = PopupMenu.new()
	_deck_menu.name = "DeckMenu"
	_style_menu(_deck_menu)
	_deck_menu.id_pressed.connect(func(i: int) -> void: open_deck(_menu_ids[i]))
	picker.add_child(_deck_menu)
	picker.pressed.connect(func() -> void:
		var r := Rect2(picker.global_position, picker.size)
		_deck_menu.popup(Rect2i(Vector2i(r.position + Vector2(0, r.size.y + 4)), Vector2i(260, 0))))
	UiStyle.sound_button(picker)
	bar.add_child(picker)
	# The deck's name: typed into for your decks, plain for starters.
	_name_edit = LineEdit.new()
	_name_edit.name = "DeckName"
	_name_edit.max_length = 24
	_name_edit.custom_minimum_size = Vector2(260, 0)
	_name_edit.add_theme_font_size_override("font_size", 26)
	_name_edit.add_theme_color_override("font_color", UiStyle.WOOD_INK)
	_name_edit.add_theme_color_override("caret_color", UiStyle.WOOD_INK)
	_name_edit.add_theme_color_override("selection_color", Color(UiStyle.BRASS, 0.45))
	UiStyle.title(_name_edit)
	for st: String in ["normal", "focus", "read_only"]:
		var sb := StyleBoxFlat.new()
		sb.bg_color = Color(1, 1, 1, 0.0) if st == "normal" else Color(1, 1, 1, 0.45)
		sb.border_color = UiStyle.WOOD
		sb.border_width_bottom = 3
		sb.content_margin_left = 6
		sb.content_margin_right = 6
		_name_edit.add_theme_stylebox_override(st, sb)
	_name_edit.tooltip_text = "Rename this deck"
	_name_edit.text_changed.connect(func(_t: String) -> void:
		if editable:
			_save())
	bar.add_child(_name_edit)
	_name_label = UiStyle.title(UiStyle.label("", 26, UiStyle.WOOD_INK)) as Label
	_name_label.custom_minimum_size = Vector2(260, 0)
	bar.add_child(_name_label)
	var new_b := MenuButtons.big("NEW DECK", Color.WHITE, 15)
	new_b.name = "NewDeck"
	new_b.pressed.connect(new_deck)
	bar.add_child(new_b)
	_copy_b = MenuButtons.big("COPY TO EDIT", Color.WHITE, 15)
	_copy_b.name = "CopyDeck"
	_copy_b.pressed.connect(copy_deck)
	bar.add_child(_copy_b)
	_delete_b = MenuButtons.big("DELETE", Color.WHITE, 15)
	_delete_b.name = "DeleteDeck"
	_delete_b.pressed.connect(delete_deck)
	bar.add_child(_delete_b)
	var spacer := Control.new()
	spacer.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	bar.add_child(spacer)
	_use_b = MenuButtons.big("PLAY WITH IT", Palette.GOLD, 18)
	_use_b.name = "PlayDeck"
	_use_b.pressed.connect(func() -> void:
		if DeckStore.validate(cards) == "":
			deck_chosen.emit(deck_id)
			close())
	bar.add_child(_use_b)
	var close_b := MenuButtons.big("CLOSE", Color.WHITE, 15)
	close_b.name = "Close"
	close_b.pressed.connect(close)
	bar.add_child(close_b)
	return bar


## Land and cost filters, the search box and the card grid.
func _build_collection() -> Control:
	var col := VBoxContainer.new()
	col.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	col.add_theme_constant_override("separation", 8)
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 6)
	col.add_child(row)
	for i: int in FILTERS.size():
		var b := Button.new()
		b.text = FILTERS[i]
		b.toggle_mode = true
		b.add_theme_font_size_override("font_size", 14)
		UiStyle.title(b)
		var base: Color = Palette.LAND_CARD[CardData.REAL_LANDS[i - 1]] if i >= 1 and i <= CardData.REAL_LANDS.size() else UiStyle.PARCHMENT.darkened(0.08)
		if i == CardData.REAL_LANDS.size() + 1:
			base = Palette.LAND_CARD[CardData.Land.NEUTRAL]
		_style_chip(b, base.lerp(Color.WHITE, 0.4), base, 10)
		b.pressed.connect(set_filter.bind(i))
		UiStyle.sound_button(b)
		row.add_child(b)
		_filter_buttons.append(b)
	# Second row: cost chips and a search box (name or rules text).
	var row2 := HBoxContainer.new()
	row2.add_theme_constant_override("separation", 6)
	col.add_child(row2)
	for i: int in COSTS.size():
		var cb := Button.new()
		cb.name = "Cost_%d" % i
		cb.text = COSTS[i]
		cb.toggle_mode = true
		cb.add_theme_font_size_override("font_size", 14)
		UiStyle.title(cb)
		_style_chip(cb, Palette.MAGIC.lightened(0.6), Palette.MAGIC.lightened(0.25), 10)
		cb.pressed.connect(set_cost_filter.bind(i))
		UiStyle.sound_button(cb)
		row2.add_child(cb)
		_cost_buttons.append(cb)
	_search = LineEdit.new()
	_search.name = "Search"
	_search.placeholder_text = "Search names and rules"
	_search.clear_button_enabled = true
	_search.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_search.add_theme_font_size_override("font_size", 15)
	_search.add_theme_color_override("font_color", UiStyle.WOOD_INK)
	_search.add_theme_color_override("font_placeholder_color", Color(UiStyle.WOOD_INK, 0.6))
	_search.add_theme_color_override("caret_color", UiStyle.WOOD_INK)
	_search.add_theme_color_override("selection_color", Color(UiStyle.BRASS, 0.45))
	for st: String in ["normal", "focus"]:
		var ssb := UiStyle.panel(Color.WHITE.lerp(UiStyle.PARCHMENT, 0.35), 10)
		ssb.set_border_width_all(3 if st == "focus" else 2)
		ssb.border_color = UiStyle.BRASS_DARK if st == "focus" else UiStyle.WOOD
		ssb.content_margin_left = 10
		ssb.content_margin_right = 6
		_search.add_theme_stylebox_override(st, ssb)
	_search.text_changed.connect(set_search)
	row2.add_child(_search)
	_grid_scroll = ScrollContainer.new()
	_grid_scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_grid_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	_grid_scroll.resized.connect(_fit_columns)
	col.add_child(_grid_scroll)
	# Cost and stat bubbles stick out past a card's edge: keep them inside the scroll area.
	var pad := MarginContainer.new()
	for side: String in ["left", "top", "right", "bottom"]:
		pad.add_theme_constant_override("margin_" + side, 10)
	_grid_scroll.add_child(pad)
	_grid = GridContainer.new()
	_grid.columns = 6
	_grid.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	_grid.add_theme_constant_override("h_separation", GRID_SEP)
	_grid.add_theme_constant_override("v_separation", GRID_SEP)
	pad.add_child(_grid)
	# Cheapest first, creatures before buildings and spells at the same cost, then by name.
	var pool: Array[CardData] = CardDB.collectible_cards().filter(func(c: CardData) -> bool: return c.deck_legal and not c.curse)
	pool.sort_custom(func(a: CardData, b: CardData) -> bool:
		if a.cost != b.cost:
			return a.cost < b.cost
		if a.kind != b.kind:
			return a.kind < b.kind
		return a.display_name < b.display_name)
	for c: CardData in pool:
		_grid.add_child(_make_thumb(c))
	_empty_note = UiStyle.label("No cards match. Try another land, cost or word.", 18, UiStyle.WOOD_INK)
	_empty_note.name = "NoMatches"
	_empty_note.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_empty_note.visible = false
	col.add_child(_empty_note)
	set_filter(0)
	set_cost_filter(0)
	return col


func _make_thumb(c: CardData) -> Control:
	var holder := Control.new()
	holder.name = String(c.id)
	holder.custom_minimum_size = CardWidget.SIZE * THUMB
	holder.mouse_filter = Control.MOUSE_FILTER_STOP
	holder.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	var w := CardWidget.new()
	w.setup(c, 0)
	w.mouse_filter = Control.MOUSE_FILTER_IGNORE
	w.scale = Vector2.ONE * THUMB
	holder.add_child(w)
	var badge := UiStyle.title(UiStyle.label("", 15, Color.WHITE)) as Label
	badge.position = Vector2(CardWidget.SIZE.x * THUMB - 34, -6)
	badge.size = Vector2(38, 24)
	badge.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	badge.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	var sb := StyleBoxFlat.new()
	sb.bg_color = UiStyle.BRASS_DARK
	sb.border_color = UiStyle.WOOD_INK
	sb.set_border_width_all(2)
	sb.set_corner_radius_all(10)
	badge.add_theme_stylebox_override("normal", sb)
	badge.add_theme_color_override("font_outline_color", UiStyle.WOOD_INK)
	badge.add_theme_constant_override("outline_size", 4)
	badge.visible = false
	holder.add_child(badge)
	holder.gui_input.connect(func(e: InputEvent) -> void:
		var mb := e as InputEventMouseButton
		if mb and mb.pressed and mb.button_index == MOUSE_BUTTON_LEFT:
			add_card(c.id)
		elif mb and mb.pressed and mb.button_index == MOUSE_BUTTON_RIGHT:
			remove_card(c.id))
	holder.mouse_entered.connect(func() -> void:
		_show_preview(c, Rect2(holder.global_position, holder.size)))
	holder.mouse_exited.connect(_hide_preview.bind(c.id))
	_thumbs[c.id] = {"holder": holder, "badge": badge, "card": c}
	return holder


## The deck: its count and problems, cost curve, land mix, then its cards by cost.
func _build_tray() -> Control:
	var tray := PanelContainer.new()
	tray.name = "Tray"
	tray.custom_minimum_size = Vector2(TRAY_WIDTH, 0)
	var tsb := UiStyle.panel(TRAY_BG, 14)
	tsb.set_border_width_all(3)
	tsb.border_color = UiStyle.WOOD
	tsb.content_margin_left = 14
	tsb.content_margin_right = 14
	tsb.content_margin_top = 12
	tsb.content_margin_bottom = 12
	tray.add_theme_stylebox_override("panel", tsb)
	var col := VBoxContainer.new()
	col.add_theme_constant_override("separation", 6)
	tray.add_child(col)
	_count = UiStyle.title(UiStyle.label("0 / 30 cards", 24, UiStyle.WOOD_INK)) as Label
	_count.name = "Count"
	col.add_child(_count)
	_status = UiStyle.label("", 14, Palette.HP.darkened(0.25))
	_status.name = "Status"
	_status.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	col.add_child(_status)
	col.add_child(_gap(4))
	col.add_child(_section("Cost curve"))
	_curve = CostCurve.new()
	_curve.custom_minimum_size = Vector2(0, 74)
	col.add_child(_curve)
	col.add_child(_gap(4))
	col.add_child(_section("Lands"))
	_mix = LandMix.new()
	_mix.custom_minimum_size = Vector2(0, 14)
	col.add_child(_mix)
	_mix_note = UiStyle.label("", 13, UiStyle.WOOD_DARK)
	_mix_note.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	col.add_child(_mix_note)
	col.add_child(_gap(6))
	var scroll := ScrollContainer.new()
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	col.add_child(scroll)
	var lv := VBoxContainer.new()
	lv.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	lv.add_theme_constant_override("separation", 3)
	scroll.add_child(lv)
	_list = VBoxContainer.new()
	_list.add_theme_constant_override("separation", 3)
	_list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	lv.add_child(_list)
	_list_note = UiStyle.label("", 14, UiStyle.WOOD_DARK)
	_list_note.name = "ListNote"
	_list_note.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_list_note.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	lv.add_child(_list_note)
	return tray


## The pop-out: the hovered card big, and beside it the creature's model turning on its land.
func _build_pop_out() -> void:
	var holder := Control.new()
	holder.name = "PopOut"
	# Floats above everything (top_level), placed next to whatever card is hovered.
	holder.top_level = true
	holder.z_index = 50
	holder.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(holder)
	_pop = PanelContainer.new()
	_pop.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var psb := UiStyle.panel(UiStyle.WOOD_DARK, 18)
	psb.set_border_width_all(3)
	psb.border_color = UiStyle.WOOD_INK
	for side: String in ["left", "right", "top", "bottom"]:
		psb.set("content_margin_" + side, 12)
	psb.shadow_color = Color(0, 0, 0, 0.35)
	psb.shadow_size = 14
	psb.shadow_offset = Vector2(0, 6)
	_pop.add_theme_stylebox_override("panel", psb)
	_pop.visible = false
	holder.add_child(_pop)
	var hb := HBoxContainer.new()
	hb.add_theme_constant_override("separation", 12)
	hb.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_pop.add_child(hb)
	_pop_card_box = Control.new()
	_pop_card_box.custom_minimum_size = CardWidget.SIZE * PREVIEW_SCALE
	_pop_card_box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	hb.add_child(_pop_card_box)
	_preview = CardWidget.new()
	_preview.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_preview.visible = false
	_preview.scale = Vector2.ONE * PREVIEW_SCALE
	_pop_card_box.add_child(_preview)
	# The stage, with an ink frame drawn over its edge.
	var frame := Control.new()
	frame.name = "StageFrame"
	frame.custom_minimum_size = Vector2(STAGE_SIZE)
	frame.mouse_filter = Control.MOUSE_FILTER_IGNORE
	hb.add_child(frame)
	_stage = ModelStage.new(STAGE_SIZE)
	_stage.visible = false
	frame.add_child(_stage)
	var ring := Panel.new()
	ring.set_anchors_preset(Control.PRESET_FULL_RECT)
	ring.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var fsb := StyleBoxFlat.new()
	fsb.draw_center = false
	fsb.set_border_width_all(3)
	fsb.border_color = UiStyle.WOOD_INK
	ring.add_theme_stylebox_override("panel", fsb)
	frame.add_child(ring)


# --- Actions (also used by tests) --------------------------------------------------------

func open_deck(id: StringName) -> void:
	deck_id = id
	editable = DeckStore.is_custom(id)
	var d: DeckData = DeckStore.find(id) if editable else CardDB.deck(id)
	cards = d.cards.duplicate() if d else []
	_lands = d.lands.duplicate() if d else [0, 1, 2, 3]
	_name_edit.visible = editable
	_name_label.visible = not editable
	_name_edit.text = d.display_name if d else ""
	_name_label.text = d.display_name if d else ""
	_copy_b.visible = not editable
	_delete_b.visible = editable
	_refresh_decks()
	_refresh()


func new_deck() -> void:
	var id: StringName = DeckStore.new_id()
	DeckStore.put(DeckStore.make(id, "My deck %s" % String(id).trim_prefix(DeckStore.ID_PREFIX), []))
	open_deck(id)


## A starter deck copied into a new deck of your own, ready to edit.
func copy_deck() -> void:
	var id: StringName = DeckStore.new_id()
	DeckStore.put(DeckStore.make(id, "%s copy" % _name_label.text, cards))
	open_deck(id)


func delete_deck() -> void:
	if not editable:
		return
	DeckStore.remove(deck_id)
	open_deck(CardDB.DECK_ORDER[0])


func add_card(id: StringName) -> bool:
	var c: CardData = CardDB.card(id)
	if not editable:
		_status.text = "Starter decks are view only: COPY TO EDIT."
		return false
	if not DeckStore.can_add(cards, c):
		if cards.size() >= DeckStore.size_for(cards) and not c.allows_40:
			_status.text = "The deck is full."
		elif c.legendary:
			_status.text = "Only 1 of each legendary."
		else:
			_status.text = "At most %d of each card." % DeckStore.MAX_COPIES
		return false
	cards.append(c)
	Audio.sfx(&"card_deal", 0.05)
	_save()
	_refresh()
	return true


func remove_card(id: StringName) -> bool:
	if not editable:
		return false
	var c: CardData = CardDB.card(id)
	var i: int = cards.find(c)
	if i < 0:
		return false
	cards.remove_at(i)
	Audio.sfx(&"card_flip", 0.05)
	_save()
	_refresh()
	return true


func set_filter(i: int) -> void:
	_filter = i
	for j: int in _filter_buttons.size():
		_filter_buttons[j].set_pressed_no_signal(j == i)
	_apply_filters()


## 0 any cost, 1 cost 0-1, 2..6 that cost, 7 cost 7 or more.
func set_cost_filter(i: int) -> void:
	_cost_filter = i
	for j: int in _cost_buttons.size():
		_cost_buttons[j].set_pressed_no_signal(j == i)
	_apply_filters()


## Shows only cards whose name or rules text contains `text` (any case).
func set_search(text: String) -> void:
	if _search and _search.text != text:
		_search.text = text
	_apply_filters()


## The land / cost / search filters together decide which cards show.
func _apply_filters() -> void:
	var lands: int = CardData.REAL_LANDS.size()
	var words: String = _search.text.strip_edges().to_lower() if _search else ""
	var shown: int = 0
	for id: StringName in _thumbs:
		var c: CardData = _thumbs[id]["card"]
		var i: int = _filter
		var show: bool = i == 0 or (i <= lands and c.land == CardData.REAL_LANDS[i - 1]) \
			or (i == lands + 1 and c.land == CardData.Land.NEUTRAL) or (i == lands + 2 and c.kind == CardData.Kind.SPELL)
		match _cost_filter:
			0:
				pass
			1:
				show = show and c.cost <= 1
			7:
				show = show and c.cost >= 7
			_:
				show = show and c.cost == _cost_filter
		if show and words != "":
			show = c.display_name.to_lower().contains(words) or CardText.render(c).to_lower().contains(words)
		(_thumbs[id]["holder"] as Control).visible = show
		if show:
			shown += 1
	if _empty_note:
		_empty_note.visible = shown == 0


func visible_cards() -> int:
	var n: int = 0
	for id: StringName in _thumbs:
		if (_thumbs[id]["holder"] as Control).visible:
			n += 1
	return n


func close() -> void:
	closed.emit()
	queue_free()


## The card shown in the pop-out, big (tests read it).
func preview() -> CardWidget:
	return _preview


## The pop-out's 3D stage (tests read it).
func model_stage() -> ModelStage:
	return _stage


# --- Internals -------------------------------------------------------------------------------

func _save() -> void:
	if editable:
		var name_: String = _name_edit.text.strip_edges()
		DeckStore.put(DeckStore.make(deck_id, name_ if name_ != "" else "My deck", cards))
		var i: int = _menu_ids.find(deck_id)
		if i >= 0:
			_deck_menu.set_item_text(_deck_menu.get_item_index(i), name_ if name_ != "" else "My deck")


## The deck switcher's list: starters, then yours, the open deck checked.
func _refresh_decks() -> void:
	_deck_menu.clear()
	_menu_ids.clear()
	_deck_menu.add_separator("Starter decks")
	for d: DeckData in CardDB.all_decks():
		_menu_item(d)
	var mine: Array[DeckData] = DeckStore.all()
	if not mine.is_empty():
		_deck_menu.add_separator("Your decks")
		for d: DeckData in mine:
			_menu_item(d)


func _menu_item(d: DeckData) -> void:
	var i: int = _menu_ids.size()
	_menu_ids.append(d.id)
	_deck_menu.add_radio_check_item(d.display_name, i)
	_deck_menu.set_item_checked(_deck_menu.get_item_index(i), d.id == deck_id)


func _refresh() -> void:
	if _back:
		var tmp := DeckData.new()
		tmp.lands = _lands
		tmp.cards = cards
		_back.texture = CardBacks.texture_for(tmp)
	var err: String = DeckStore.validate(cards)
	var want: int = DeckStore.size_for(cards)
	var full: bool = cards.size() == DeckStore.DECK_SIZE or cards.size() == want
	# A deck with a 40-card enabler may stop at 30 or go on to 40.
	_count.text = ("%d / 30 cards" if want == DeckStore.DECK_SIZE else "%d / 30 or 40 cards") % cards.size()
	_count.add_theme_color_override("font_color", UiStyle.WOOD_INK if full else Palette.HP.darkened(0.15))
	_status.text = "" if err == "" or not editable else err
	_status.visible = _status.text != ""
	_use_b.disabled = err != ""
	_use_b.tooltip_text = err if err != "" else "Play your next match with this deck"
	_curve.set_cards(cards)
	_mix.set_cards(cards)
	_mix_note.text = LandMix.describe(cards)
	# Badges and dimming in the collection.
	for id: StringName in _thumbs:
		var c: CardData = _thumbs[id]["card"]
		var n: int = cards.count(c)
		var badge: Label = _thumbs[id]["badge"]
		badge.visible = n > 0
		badge.text = "%d/%d" % [n, 1 if c.legendary else DeckStore.MAX_COPIES]
		(_thumbs[id]["holder"] as Control).modulate = Color.WHITE if (not editable or DeckStore.can_add(cards, c) or n > 0) else Color(1, 1, 1, 0.45)
	# The deck list: one row per card, by cost then name.
	for c: Node in _list.get_children():
		c.free()
	var unique: Array[CardData] = []
	for c: CardData in cards:
		if not c in unique:
			unique.append(c)
	unique.sort_custom(func(a: CardData, b: CardData) -> bool: return a.cost < b.cost if a.cost != b.cost else a.display_name < b.display_name)
	for c: CardData in unique:
		_list.add_child(_deck_row(c, cards.count(c)))
	if not editable:
		_list_note.text = "A starter deck: COPY TO EDIT to make your own version."
	elif cards.is_empty():
		_list_note.text = "Empty so far. Click a card on the left to add it; right-click takes one out."
	else:
		_list_note.text = "Click a row to take one out."
	_list_note.visible = true


## One deck-list row: a cost gem, the name, the copies; tinted with its land. Click takes one out.
func _deck_row(c: CardData, n: int) -> Button:
	var row := Button.new()
	row.name = "Row_%s" % c.id
	row.custom_minimum_size = Vector2(0, 32)
	row.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND if editable else Control.CURSOR_ARROW
	var base: Color = Palette.LAND_CARD[c.land].lerp(Color.WHITE, 0.5)
	for st: String in ["normal", "hover", "pressed", "focus"]:
		var sb := StyleBoxFlat.new()
		sb.bg_color = base.darkened(0.07) if st == "hover" else base
		sb.border_color = UiStyle.WOOD_INK
		sb.set_border_width_all(2)
		sb.set_corner_radius_all(8)
		if st == "focus":
			sb.draw_center = false
			sb.border_color = UiStyle.BRASS_DARK
			sb.set_border_width_all(3)
		row.add_theme_stylebox_override(st, sb)
	var hb := HBoxContainer.new()
	hb.set_anchors_preset(Control.PRESET_FULL_RECT)
	hb.offset_left = 5
	hb.offset_right = -10
	hb.add_theme_constant_override("separation", 8)
	hb.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.add_child(hb)
	var gem := CostGem.new()
	gem.cost = c.cost
	gem.custom_minimum_size = Vector2(24, 24)
	gem.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	gem.mouse_filter = Control.MOUSE_FILTER_IGNORE
	hb.add_child(gem)
	var name_l := UiStyle.title(UiStyle.label(c.display_name, 15, UiStyle.WOOD_INK)) as Label
	name_l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	name_l.clip_text = true
	name_l.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	name_l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	name_l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	hb.add_child(name_l)
	var n_l := UiStyle.title(UiStyle.label("×%d" % n, 15, UiStyle.WOOD_DARK)) as Label
	n_l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	n_l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	hb.add_child(n_l)
	row.pressed.connect(remove_card.bind(c.id))
	UiStyle.sound_button(row)
	row.mouse_entered.connect(func() -> void: _show_preview(c, Rect2(row.global_position, row.size)))
	row.mouse_exited.connect(_hide_preview.bind(c.id))
	return row


## Pops the card out big next to `near` (the hovered card or row), with its creature's 3D model
## joining a moment later. With no `near`, it sits by the left edge, centred.
func _show_preview(c: CardData, near: Rect2 = Rect2()) -> void:
	_hover_id = c.id
	# A fresh widget: setup() builds on top of whatever is there.
	_preview.queue_free()
	_preview = CardWidget.new()
	_preview.setup(c, 0)
	_preview.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_preview.scale = Vector2.ONE * PREVIEW_SCALE
	_pop_card_box.add_child(_preview)
	var creature: bool = c.kind == CardData.Kind.CREATURE
	var stage_frame: Control = _stage.get_parent() as Control
	stage_frame.visible = creature
	_stage.visible = creature
	if creature and _stage.card_id() != c.id:
		_stage.show_card(null)
		get_tree().create_timer(MODEL_DELAY).timeout.connect(func() -> void:
			if is_instance_valid(self) and _hover_id == c.id and _pop.visible:
				_stage.show_card(c))
	_pop.reset_size()
	_place_pop(near)
	if not _pop.visible:
		_pop.visible = true
		_pop.modulate.a = 0.0
		if _pop_tween:
			_pop_tween.kill()
		_pop_tween = create_tween()
		_pop_tween.tween_property(_pop, "modulate:a", 1.0, 0.14).set_trans(Tween.TRANS_EXPO).set_ease(Tween.EASE_OUT)


func _hide_preview(id: StringName) -> void:
	if _hover_id != id:
		return
	_hover_id = &""
	_pop.visible = false
	_stage.show_card(null)


## Beside `near` on whichever side has room (right first), vertically centred on it, kept on screen.
func _place_pop(near: Rect2) -> void:
	var vp: Vector2 = get_viewport_rect().size
	var sz: Vector2 = _pop.get_combined_minimum_size()
	var gap: float = 14.0
	var pos: Vector2
	if near.size == Vector2.ZERO:
		pos = Vector2(18.0, (vp.y - sz.y) * 0.5)
	else:
		var right_x: float = near.end.x + gap
		var left_x: float = near.position.x - gap - sz.x
		pos.x = right_x if right_x + sz.x <= vp.x - 8.0 else left_x
		pos.y = near.get_center().y - sz.y * 0.5
	pos.x = clampf(pos.x, 8.0, maxf(8.0, vp.x - sz.x - 8.0))
	pos.y = clampf(pos.y, 8.0, maxf(8.0, vp.y - sz.y - 8.0))
	(_pop.get_parent() as Control).global_position = pos


## As many card columns as fit the collection's width.
func _fit_columns() -> void:
	var w: float = _grid_scroll.size.x - 20.0 - 12.0
	var cell: float = CardWidget.SIZE.x * THUMB + GRID_SEP
	_grid.columns = maxi(3, int((w + GRID_SEP) / cell))


func _section(text: String) -> Label:
	var l := UiStyle.title(UiStyle.label(text, 15, UiStyle.WOOD_DARK)) as Label
	return l


func _gap(h: float) -> Control:
	var c := Control.new()
	c.custom_minimum_size = Vector2(0, h)
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return c


## Chunky toggle chip: `idle` at rest, `on` when hovered or chosen (thicker ring), a brass focus ring.
func _style_chip(b: Button, idle: Color, on: Color, radius: int) -> void:
	for st: String in ["normal", "hover", "pressed", "hover_pressed", "focus", "disabled"]:
		var sb := UiStyle.panel(idle if st in ["normal", "disabled"] else on, radius)
		sb.set_border_width_all(5 if st in ["pressed", "hover_pressed"] else 3)
		sb.content_margin_top = 4
		sb.content_margin_bottom = 4
		sb.content_margin_left = 10
		sb.content_margin_right = 10
		if st == "focus":
			sb.draw_center = false
			sb.border_color = UiStyle.BRASS_DARK
		b.add_theme_stylebox_override(st, sb)
	for c: String in ["font_color", "font_hover_color", "font_pressed_color", "font_focus_color", "font_hover_pressed_color"]:
		b.add_theme_color_override(c, UiStyle.WOOD_INK)


func _style_menu(m: PopupMenu) -> void:
	var sb := UiStyle.panel(UiStyle.PARCHMENT, 12)
	sb.set_border_width_all(3)
	sb.border_color = UiStyle.WOOD_INK
	for side: String in ["left", "right", "top", "bottom"]:
		sb.set("content_margin_" + side, 8)
	m.add_theme_stylebox_override("panel", sb)
	var hover := StyleBoxFlat.new()
	hover.bg_color = Color(UiStyle.BRASS, 0.45)
	hover.set_corner_radius_all(8)
	m.add_theme_stylebox_override("hover", hover)
	var font: Font = load(UiStyle.TITLE_FONT) as Font
	m.add_theme_font_override("font", font)
	m.add_theme_font_override("font_separator", font)
	m.add_theme_font_size_override("font_size", 17)
	m.add_theme_font_size_override("font_separator_size", 13)
	m.add_theme_color_override("font_color", UiStyle.WOOD_INK)
	m.add_theme_color_override("font_hover_color", UiStyle.WOOD_INK)
	m.add_theme_color_override("font_separator_color", UiStyle.WOOD_DARK)
	m.add_theme_constant_override("v_separation", 10)


func _unhandled_key_input(event: InputEvent) -> void:
	var k := event as InputEventKey
	if k and k.pressed and k.keycode == KEY_ESCAPE:
		close()
		get_viewport().set_input_as_handled()


# --- Small drawn pieces ---------------------------------------------------------------------

## The little down-pointing chevron on the deck switcher.
class Chevron:
	extends Control

	func _draw() -> void:
		var c: Vector2 = size * 0.5
		var w: float = 6.0
		draw_polyline(PackedVector2Array([c + Vector2(-w, -3), c + Vector2(0, 3), c + Vector2(w, -3)]), UiStyle.WOOD_INK, 3.0, true)


## A round magic-blue gem with the card's cost, like the one on the card.
class CostGem:
	extends Control
	var cost: int = 0

	func _draw() -> void:
		var r: float = minf(size.x, size.y) * 0.5
		draw_circle(size * 0.5, r, UiStyle.WOOD_INK)
		draw_circle(size * 0.5, r - 2.0, Palette.MAGIC)
		var f: Font = load(UiStyle.TITLE_FONT) as Font
		var s: String = str(cost)
		var fs: int = 15
		var tw: float = f.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x
		var pos := Vector2((size.x - tw) * 0.5, size.y * 0.5 + fs * 0.36)
		draw_string_outline(f, pos, s, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, 4, UiStyle.WOOD_INK)
		draw_string(f, pos, s, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, Color.WHITE)


## Bars of how many cards the deck has at each cost (0-1, 2 .. 6, 7+), the count over each bar.
class CostCurve:
	extends Control
	const BUCKETS: Array[String] = ["0-1", "2", "3", "4", "5", "6", "7+"]
	var counts: Array[int] = [0, 0, 0, 0, 0, 0, 0]

	func set_cards(cards: Array[CardData]) -> void:
		counts = [0, 0, 0, 0, 0, 0, 0]
		for c: CardData in cards:
			counts[clampi(c.cost - 1, 0, 6)] += 1
		queue_redraw()

	func _draw() -> void:
		var f: Font = load(UiStyle.TITLE_FONT) as Font
		var n: int = BUCKETS.size()
		var gap: float = 6.0
		var bw: float = (size.x - gap * (n - 1)) / n
		var label_h: float = 16.0
		var top_h: float = 16.0
		var max_h: float = size.y - label_h - top_h
		var most: int = maxi(1, counts.max())
		for i: int in n:
			var x: float = i * (bw + gap)
			var h: float = max_h * float(counts[i]) / float(most)
			var base_y: float = size.y - label_h
			# A faint slot for every cost, so an empty cost reads as a gap rather than a missing bar.
			draw_rect(Rect2(x, top_h, bw, max_h), Color(UiStyle.WOOD, 0.12))
			if counts[i] > 0:
				var r := Rect2(x, base_y - h, bw, h)
				draw_rect(r, UiStyle.BRASS)
				draw_rect(r, UiStyle.WOOD_INK, false, 2.0)
				var s: String = str(counts[i])
				var tw: float = f.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, 13).x
				draw_string(f, Vector2(x + (bw - tw) * 0.5, base_y - h - 3), s, HORIZONTAL_ALIGNMENT_LEFT, -1, 13, UiStyle.WOOD_INK)
			var lw: float = f.get_string_size(BUCKETS[i], HORIZONTAL_ALIGNMENT_LEFT, -1, 12).x
			draw_string(f, Vector2(x + (bw - lw) * 0.5, size.y - 2), BUCKETS[i], HORIZONTAL_ALIGNMENT_LEFT, -1, 12, UiStyle.WOOD_DARK)


## One bar split by land, each land's share of the deck in its colour.
class LandMix:
	extends Control
	var shares: Array = []

	func set_cards(cards: Array[CardData]) -> void:
		shares = LandMix.tally(cards)
		queue_redraw()

	static func tally(cards: Array[CardData]) -> Array:
		var by: Dictionary = {}
		for c: CardData in cards:
			by[c.land] = int(by.get(c.land, 0)) + 1
		var out: Array = []
		for land: int in by:
			out.append([land, by[land]])
		out.sort_custom(func(a: Array, b: Array) -> bool: return a[1] > b[1])
		return out

	## "Mushroom 14 · Frost 12 · Neutral 4"
	static func describe(cards: Array[CardData]) -> String:
		if cards.is_empty():
			return "No cards yet."
		var parts: PackedStringArray = []
		for s: Array in LandMix.tally(cards):
			parts.append("%s %d" % [CardData.LAND_NAMES[s[0]], s[1]])
		return " · ".join(parts)

	func _draw() -> void:
		var r := Rect2(Vector2.ZERO, size)
		var sb := StyleBoxFlat.new()
		sb.bg_color = Color(UiStyle.WOOD, 0.12)
		sb.set_corner_radius_all(int(size.y * 0.5))
		draw_style_box(sb, r)
		var total: int = 0
		for s: Array in shares:
			total += int(s[1])
		if total == 0:
			return
		var x: float = 0.0
		for i: int in shares.size():
			var w: float = size.x * float(shares[i][1]) / float(total)
			var seg := StyleBoxFlat.new()
			seg.bg_color = Palette.LAND_CARD[shares[i][0]]
			var rad: int = int(size.y * 0.5)
			seg.corner_radius_top_left = rad if i == 0 else 0
			seg.corner_radius_bottom_left = rad if i == 0 else 0
			seg.corner_radius_top_right = rad if i == shares.size() - 1 else 0
			seg.corner_radius_bottom_right = rad if i == shares.size() - 1 else 0
			draw_style_box(seg, Rect2(x, 0, w, size.y))
			x += w
		var ring := StyleBoxFlat.new()
		ring.draw_center = false
		ring.border_color = UiStyle.WOOD_INK
		ring.set_border_width_all(2)
		ring.set_corner_radius_all(int(size.y * 0.5))
		draw_style_box(ring, r)
