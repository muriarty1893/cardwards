class_name ModelStage
extends SubViewportContainer
## A little 3D stage for menus: one creature (its board model, playing Idle) on a strip of its land,
## turning slowly, lit and outlined like the card pictures. show_card() swaps what stands on it.

const FOV := 30.0
## Radians per second the creature turns.
const TURN_SPEED := 0.45
const VIEW_DIR := Vector3(0.0, 0.42, 1.0)

var _vp: SubViewport
var _env: Environment
var _cam: Camera3D
var _stage: Node3D
var _pivot: Node3D
var _card_id: StringName = &""


func _init(px: Vector2i = Vector2i(300, 392)) -> void:
	name = "ModelStage"
	stretch = true
	custom_minimum_size = Vector2(px)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_vp = SubViewport.new()
	_vp.own_world_3d = true
	_vp.transparent_bg = false
	_vp.msaa_3d = Viewport.MSAA_4X
	_vp.size = px
	_vp.render_target_update_mode = SubViewport.UPDATE_WHEN_VISIBLE
	add_child(_vp)
	var root := Node3D.new()
	_vp.add_child(root)
	_env = Environment.new()
	_env.background_mode = Environment.BG_COLOR
	_env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	_env.ambient_light_color = Color.WHITE
	_env.ambient_light_energy = 0.45
	_env.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	var we := WorldEnvironment.new()
	we.environment = _env
	root.add_child(we)
	var sun := DirectionalLight3D.new()
	sun.light_color = Color("#fff4e0")
	sun.light_energy = 0.95
	sun.shadow_enabled = true
	root.add_child(sun)
	sun.look_at_from_position(Vector3(4, 9, 6), Vector3.ZERO)
	_cam = Camera3D.new()
	_cam.fov = FOV
	root.add_child(_cam)
	_cam.current = true
	Outline.attach(_cam)
	_stage = Node3D.new()
	root.add_child(_stage)


## Puts this card's creature on the stage; anything that isn't a creature leaves it empty (returns false).
func show_card(c: CardData) -> bool:
	if c == null or c.kind != CardData.Kind.CREATURE:
		_clear()
		_card_id = &""
		return false
	if c.id == _card_id:
		return true
	_clear()
	_card_id = c.id
	_env.background_color = VisualDB.ART_SKY[c.land]
	if c.land != CardData.Land.NEUTRAL:
		var isl := Island.new()
		isl.setup(c.land, 0, 0)
		isl.position = Vector3(0, -Island.TOP_Y, -0.2)
		isl.scale = Vector3(1.3, 1.0, 1.3)
		var props: Node = isl.find_child("Dressing", true, false)
		if props:
			props.free()
		_stage.add_child(isl)
	_pivot = Node3D.new()
	_stage.add_child(_pivot)
	var v := CreatureView.create(c)
	# Just the model and its idle: no wandering, hopping or fidget timers on a menu stage.
	v.set_process(false)
	if v.wanderer:
		v.wanderer.process_mode = Node.PROCESS_MODE_DISABLED
	v.position.y = CreatureView.BASE_Y - Island.TOP_Y
	_pivot.add_child(v)
	_pivot.rotation.y = 0.35
	var h: float = v.height
	var center := Vector3(0, h * 0.5, 0)
	var need: float = maxf(h, CreatureView.MAX_WIDTH) * 0.5 * 1.7
	var dist: float = need / tan(deg_to_rad(FOV) / 2.0) + 0.4
	_cam.look_at_from_position(center + VIEW_DIR.normalized() * dist, center)
	return true


func card_id() -> StringName:
	return _card_id


func _process(delta: float) -> void:
	if _pivot and is_visible_in_tree():
		_pivot.rotation.y += TURN_SPEED * delta


func _clear() -> void:
	_pivot = null
	for ch: Node in _stage.get_children():
		ch.queue_free()
