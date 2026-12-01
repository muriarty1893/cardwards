extends Node3D
## Dev: grids of monster models in the cartoon style.
##   --cards            the 24 creatures as VisualDB maps them, one land per row, sized by level
##   --group=<dir>      every model under res://assets/monsters/<dir> (for picking alternates)
##   --ids=a,b,c        just these cards, in a row, closer up (for checking new models); --yaw=<deg> turns them
##   godot --path . res://tools/contact_sheet.tscn -- --cards --shot=/tmp/sheet.png

## Standing height by level (spec 5.2).
const SIZES: Array[float] = [1.0, 1.0, 1.3, 1.7]


func _ready() -> void:
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color("#8fd3ff")
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color.WHITE
	env.ambient_light_energy = 0.45
	var we := WorldEnvironment.new()
	we.environment = env
	add_child(we)
	var sun := DirectionalLight3D.new()
	sun.light_energy = 0.9
	add_child(sun)
	sun.look_at_from_position(Vector3(3, 8, 6), Vector3.ZERO)
	var cam := Camera3D.new()
	add_child(cam)
	var ids: PackedStringArray = []
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with("--ids="):
			ids = a.substr(6).split(",")
	if not ids.is_empty():
		_ids(ids)
		cam.fov = 32
		var far: float = 3.0 + 1.55 * ids.size()
		cam.look_at_from_position(Vector3(0, far * 0.56, far), Vector3(0, 0.55, 0))
	elif "--cards" in OS.get_cmdline_user_args():
		_cards()
		cam.projection = Camera3D.PROJECTION_ORTHOGONAL
		cam.size = 13.5
		cam.look_at_from_position(Vector3(0, 9.0, 13.0), Vector3(0, 0.4, 0.2))
	else:
		_group()
		cam.fov = 40
		cam.look_at_from_position(Vector3(0, 13, 17), Vector3(0, 0.5, 0))
	cam.make_current()
	Outline.attach(cam)
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with("--turntable="):
			_spin_dir = a.substr(12)
			get_window().size = Vector2i(960, 720)
	if _spin_dir != "" and not ids.is_empty():
		# Stage it like its card picture: the land's sky and a strip of its ground.
		var c: CardData = CardDB.card(StringName(ids[0]))
		env.background_color = VisualDB.ART_SKY[c.land]
		sun.shadow_enabled = true
		if c.land != CardData.Land.NEUTRAL:
			var isl := Island.new()
			isl.setup(c.land, 0, 0)
			isl.position = Vector3(0, -Island.TOP_Y, 0)
			isl.scale = Vector3(1.6, 1.0, 1.6)
			var props: Node = isl.find_child("Dressing", true, false)
			if props:
				props.free()
			add_child(isl)
		for ch: Node in get_children():
			if ch is Label3D:
				ch.visible = false
		cam.look_at_from_position(Vector3(0, 2.2, 4.6), Vector3(0, 0.85, 0))
	set_process(_spin_dir != "")


## --turntable=<dir> (with --ids): spins the row once and saves 72 frames there, then quits.
var _spin_dir: String = ""
var _spin_frame: int = 0


func _process(_delta: float) -> void:
	_spin_frame += 1
	var k: int = _spin_frame - 30
	if k < 0:
		return
	for ch: Node in get_children():
		if ch is Node3D and not (ch is Camera3D or ch is Label3D or ch is DirectionalLight3D or ch is Island):
			(ch as Node3D).rotation.y = _yaw() + TAU * k / 72.0
	if k > 0:
		var img: Image = get_viewport().get_texture().get_image()
		img.save_png("%s/f%03d.png" % [_spin_dir, k - 1])
	if k >= 72:
		get_tree().quit()


func _cards() -> void:
	var rows: Array[Array] = [[], [], [], []]
	for c: CardData in CardDB.all_cards():
		if c.is_creature() and c.land < rows.size():
			rows[c.land].append(c)
	for r: int in 4:
		var cards: Array = rows[r]
		for i: int in cards.size():
			var c: CardData = cards[i]
			var pos := Vector3((i - 2.5) * 2.75, 0, (r - 1.5) * 3.4)
			var mdl: Node3D = Palette.model(VisualDB.model_path(c.id), SIZES[c.level])
			Toon.apply(mdl, VisualDB.tint(c.id))
			mdl.position = pos
			add_child(mdl)
			_idle(mdl)
			_label("%s L%d" % [c.display_name, c.level], pos + Vector3(0, -0.1, 1.2))


func _ids(ids: PackedStringArray) -> void:
	for i: int in ids.size():
		var c: CardData = CardDB.card(StringName(ids[i]))
		var pos := Vector3((i - (ids.size() - 1) / 2.0) * 2.2, 0, 0)
		var path: String = VisualDB.spell_model_path(c.id) if c.id in VisualDB.SPELL_MODELS else VisualDB.model_path(c.id)
		var mdl: Node3D = Palette.model(path, 1.6)
		Toon.apply(mdl, VisualDB.tint(c.id))
		mdl.position = pos
		mdl.rotation.y = _yaw()
		add_child(mdl)
		_idle(mdl)
		_label(c.display_name, pos + Vector3(0, -0.1, 1.0))


## --yaw=<degrees> turns every model in an --ids row (0 = facing the camera).
func _yaw() -> float:
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with("--yaw="):
			return deg_to_rad(a.substr(6).to_float())
	return 0.0


func _group() -> void:
	var group: String = "blob"
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with("--group="):
			group = a.substr(8)
	var names: Array[String] = []
	for f: String in ResourceLoader.list_directory("res://assets/monsters/" + group):
		if f.ends_with(".gltf"):
			names.append(f)
	var cols: int = 6
	for i: int in names.size():
		var mdl: Node3D = Palette.model("res://assets/monsters/%s/%s" % [group, names[i]], 1.3)
		Toon.apply(mdl)
		var pos := Vector3((i % cols - (cols - 1) / 2.0) * 2.6, 0, (i / cols) * 3.0 - 3.0)
		mdl.position = pos
		add_child(mdl)
		_idle(mdl)
		_label(names[i].get_basename(), pos + Vector3(0, -0.15, 0.95))


func _idle(mdl: Node3D) -> void:
	var ap := mdl.find_child("AnimationPlayer", true, false) as AnimationPlayer
	if ap:
		for n: String in ["Idle", "Flying_Idle"]:
			if ap.has_animation(n):
				ap.play(n)
				return


func _label(text: String, pos: Vector3) -> void:
	var l := Label3D.new()
	l.text = text
	l.font_size = 30
	l.pixel_size = 0.008
	l.outline_size = 12
	l.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	l.no_depth_test = true
	l.position = pos
	add_child(l)
