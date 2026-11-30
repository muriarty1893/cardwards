class_name Results
extends Control
## End-of-match overlay: VICTORY / DEFEAT, turn count, REMATCH and MENU.

signal rematch
signal menu

var _again: Button
var _reason: Label


func _init() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	visible = false


## `reason` (online endings) goes under the title; `title` replaces VICTORY!/DEFEAT (NO CONTEST).
## `stats`: rows of [label, your number, rival's number] shown as a small table.
func show_result(won: bool, turns: int, reason: String = "", title_text: String = "", stats: Array = []) -> void:
	for c: Node in get_children():
		c.queue_free()
	var dim := ColorRect.new()
	dim.color = Color(0, 0, 0, 0.35)
	dim.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(dim)
	var panel := PanelContainer.new()
	panel.add_theme_stylebox_override("panel", UiStyle.parchment_panel(22))
	panel.set_anchors_preset(Control.PRESET_CENTER)
	panel.grow_horizontal = Control.GROW_DIRECTION_BOTH
	panel.grow_vertical = Control.GROW_DIRECTION_BOTH
	add_child(panel)
	var vb := VBoxContainer.new()
	vb.add_theme_constant_override("separation", 14)
	vb.alignment = BoxContainer.ALIGNMENT_CENTER
	panel.add_child(vb)
	var heading: String = title_text if title_text != "" else ("VICTORY!" if won else "DEFEAT")
	var title := UiStyle.title(UiStyle.label(heading, 64, Palette.GOLD.darkened(0.2) if won else Palette.HP)) as Label
	title.add_theme_color_override("font_outline_color", Palette.INK)
	title.add_theme_constant_override("outline_size", 10)
	title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	title.custom_minimum_size = Vector2(360, 0)
	vb.add_child(title)
	_reason = UiStyle.title(UiStyle.label(reason, 22)) as Label
	_reason.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_reason.visible = reason != ""
	vb.add_child(_reason)
	var sub := UiStyle.label("The match lasted %d turns." % turns, 18)
	sub.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	vb.add_child(sub)
	if not stats.is_empty():
		vb.add_child(_stats_table(stats))
	var hb := HBoxContainer.new()
	hb.alignment = BoxContainer.ALIGNMENT_CENTER
	hb.add_theme_constant_override("separation", 16)
	vb.add_child(hb)
	var again := MenuButtons.big("REMATCH", Palette.GOLD)
	again.pressed.connect(func() -> void: rematch.emit())
	hb.add_child(again)
	_again = again
	var back := MenuButtons.big("MENU", Color.WHITE)
	back.pressed.connect(func() -> void: menu.emit())
	hb.add_child(back)
	visible = true
	Audio.sfx(&"victory" if won else &"defeat", 0.0)
	if won:
		Confetti.burst(self)
	else:
		var vp: Vector2 = get_viewport_rect().size
		Confetti.rain_cloud(self, Vector2(vp.x / 2.0, vp.y / 2.0 - 190.0))
	panel.scale = Vector2.ONE * 0.6
	panel.pivot_offset = panel.size / 2.0
	var tw := create_tween()
	tw.tween_property(panel, "scale", Vector2.ONE, 0.35).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	again.grab_focus()


## You and the rival side by side: a header row, then one row per stat; the better number is gold.
func _stats_table(stats: Array) -> Control:
	var grid := GridContainer.new()
	grid.name = "Stats"
	grid.columns = 3
	grid.add_theme_constant_override("h_separation", 28)
	grid.add_theme_constant_override("v_separation", 4)
	grid.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	for h: String in ["", "YOU", "RIVAL"]:
		var hl := UiStyle.title(UiStyle.label(h, 16, UiStyle.WOOD_INK)) as Label
		hl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		grid.add_child(hl)
	for row: Array in stats:
		var name_l := UiStyle.label(String(row[0]), 17, UiStyle.WOOD_INK)
		grid.add_child(name_l)
		for k: int in 2:
			var mine: int = int(row[1 + k])
			var other: int = int(row[2 - k])
			var v := UiStyle.title(UiStyle.label(str(mine), 20, Palette.GOLD.darkened(0.25) if mine > other else UiStyle.WOOD_INK)) as Label
			v.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
			grid.add_child(v)
	return grid


## Online: the REMATCH button's text and whether it can be pressed ("Waiting for rival…", "Rival left").
func set_rematch(text: String, enabled: bool) -> void:
	if _again:
		_again.text = text
		_again.disabled = not enabled


func rematch_enabled() -> bool:
	return _again != null and not _again.disabled


func rematch_text() -> String:
	return _again.text if _again else ""


func set_reason(text: String) -> void:
	if _reason:
		_reason.text = text
		_reason.visible = text != ""


func reason_text() -> String:
	return _reason.text if _reason else ""
