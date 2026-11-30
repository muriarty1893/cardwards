class_name DragCard3D
extends Node3D
## The card you drag, once it is over the board (board look 2, spec 3.2): a real 3D card under the mouse, hovering
## above the tiles and lying almost flat (tilted toward you so it stays readable), swaying a little with the
## mouse's speed, with a soft shadow on the board. The hand hides its 2D card meanwhile.

## Height above the tile surface.
const HOVER := 0.9
## World width of the card (height follows the card's shape).
const WIDTH := 1.6
## Tilt toward the camera from flat.
const TILT_DEG := 18.0
const MAX_ROLL_DEG := 10.0
const MAX_PITCH_DEG := 6.0
## Seconds for the card to fall from upright onto its back when it first crosses onto the board.
const FLATTEN := 0.12

var roll: float = 0.0
var pitch: float = 0.0
var _card: CardData
var _cost: int = -1
var _vp: SubViewport
var _quad: MeshInstance3D
var _shadow: MeshInstance3D
var _target := Vector3.ZERO
var _last_target := Vector3.INF
var _vel := Vector3.ZERO
## 0 upright (facing the camera) .. 1 lying at the drag tilt.
var _flat: float = 0.0
## Released over the board: the card stays where it was let go for a moment, so playback can glide it
## onto its lane (claim + land_on). Unclaimed, it fades away by itself.
var _parked: bool = false
var _park_id: int = 0
var _fade: Tween
const PARK_WAIT := 0.4


func _init() -> void:
	name = "DragCard3D"
	visible = false
	_vp = SubViewport.new()
	_vp.size = Vector2i(CardWidget.SIZE * 2.0)
	_vp.transparent_bg = true
	_vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
	add_child(_vp)
	var q := QuadMesh.new()
	q.size = Vector2(WIDTH, WIDTH * CardWidget.SIZE.y / CardWidget.SIZE.x)
	var mat := StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	mat.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	mat.albedo_texture = _vp.get_texture()
	_quad = MeshInstance3D.new()
	_quad.name = "Card"
	_quad.mesh = q
	_quad.material_override = mat
	_quad.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_quad)
	var sq := QuadMesh.new()
	sq.size = q.size
	sq.orientation = PlaneMesh.FACE_Y
	var smat := StandardMaterial3D.new()
	smat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	smat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	smat.albedo_color = Color(0.1, 0.06, 0.04, 0.28)
	smat.cull_mode = BaseMaterial3D.CULL_DISABLED
	_shadow = MeshInstance3D.new()
	_shadow.name = "Shadow"
	_shadow.mesh = sq
	_shadow.material_override = smat
	_shadow.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_shadow)
	set_process(false)


## Starts showing `c` with `cost` on its gem (printed cost when -1); renders its face once per card and cost.
func show_card(c: CardData, cost: int = -1) -> void:
	if cost < 0:
		cost = c.cost
	if c != _card or cost != _cost:
		_card = c
		_cost = cost
		for ch: Node in _vp.get_children():
			ch.free()
		var w := CardWidget.new()
		w.setup(c, -1)
		w.set_cost(cost)
		w.scale = Vector2.ONE * 2.0
		_vp.add_child(w)
		_vp.render_target_update_mode = SubViewport.UPDATE_ONCE
	if not visible:
		visible = true
		_flat = 0.0
		_last_target = Vector3.INF
		_vel = Vector3.ZERO
		roll = 0.0
		pitch = 0.0
	set_process(true)


## The CardWidget drawn on the card (tests), or null before show_card.
func face_widget() -> CardWidget:
	return _vp.get_child(0) as CardWidget if _vp.get_child_count() > 0 else null


func hide_card() -> void:
	visible = false
	set_process(false)
	_parked = false
	_park_id += 1
	if _fade and _fade.is_valid():
		_fade.kill()
	_set_alpha(1.0, 1.0)
	scale = Vector3.ONE


## Let go over the board: the card stops following and waits to be claimed (or fades away).
func park() -> void:
	if not visible:
		return
	_parked = true
	set_process(false)
	_park_id += 1
	var id: int = _park_id
	get_tree().create_timer(PARK_WAIT).timeout.connect(func() -> void:
		if _parked and _park_id == id:
			fade_out())


func is_parked() -> bool:
	return _parked and visible


## Takes the parked card for a landing animation; false if there is none to take.
func claim() -> bool:
	if not (_parked and visible):
		return false
	_parked = false
	_park_id += 1
	return true


## Fades the card and its shadow away, then hides it.
func fade_out(duration: float = 0.18) -> void:
	if not visible:
		return
	_parked = false
	_fade = create_tween()
	_fade.tween_method(func(a: float) -> void: _set_alpha(a, 1.0), 1.0, 0.0, duration)
	_fade.tween_callback(hide_card)


## The claimed card glides onto `target` on the board, lies flat, flashes and is gone (the creature
## comes out of the flash). `duration` in seconds.
func land_on(target: Vector3, duration: float = 0.22) -> void:
	set_process(false)
	var from: Vector3 = global_position
	var to: Vector3 = Vector3(target.x, Island.TOP_Y + 0.12, target.z)
	var rot0: Vector3 = _quad.rotation
	var flat := Vector3(deg_to_rad(-90.0), 0.0, 0.0)
	var tw := create_tween()
	tw.tween_method(func(k: float) -> void:
		global_position = from.lerp(to, k) + Vector3(0, sin(k * PI) * 0.35, 0)
		_quad.rotation = rot0.lerp(flat, k)
		scale = Vector3.ONE * lerpf(1.0, 0.72, k)
		_place_shadow(), 0.0, 1.0, duration).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN_OUT)
	tw.tween_method(func(k: float) -> void: _set_alpha(1.0 - k, 1.0 + k * 1.2), 0.0, 1.0, duration * 0.6)
	await tw.finished
	hide_card()


## Card opacity `a` and brightness `glow` (1 = as printed); the shadow fades with it.
func _set_alpha(a: float, glow: float) -> void:
	var mat := _quad.material_override as StandardMaterial3D
	if mat:
		mat.albedo_color = Color(glow, glow, glow, a)
	var smat := _shadow.material_override as StandardMaterial3D
	if smat:
		smat.albedo_color.a = 0.28 * a


## Puts the card under `screen` (on the plane HOVER above the tiles).
func follow(cam: Camera3D, screen: Vector2) -> void:
	var o: Vector3 = cam.project_ray_origin(screen)
	var d: Vector3 = cam.project_ray_normal(screen)
	if absf(d.y) < 0.0001:
		return
	var t: float = (Island.TOP_Y + HOVER - o.y) / d.y
	if t <= 0.0:
		return
	_target = o + d * t
	if not _last_target.is_finite():
		_last_target = _target
		global_position = _target
		_place_shadow()


## The card face's normal in world space.
func card_normal() -> Vector3:
	return (_quad.global_basis * Vector3(0, 0, 1)).normalized()


func _process(delta: float) -> void:
	step(delta)


## One frame of following and swaying (tests call this directly).
func step(delta: float) -> void:
	if delta <= 0.0:
		return
	var moved: Vector3 = _target - _last_target if _last_target.is_finite() else Vector3.ZERO
	_last_target = _target
	_vel = _vel.lerp(moved / delta, clampf(delta * 12.0, 0.0, 1.0))
	global_position = _target
	_flat = minf(_flat + delta / FLATTEN, 1.0)
	var max_roll: float = deg_to_rad(MAX_ROLL_DEG)
	var max_pitch: float = deg_to_rad(MAX_PITCH_DEG)
	var want_roll: float = clampf(-_vel.x * 0.05, -max_roll, max_roll)
	var want_pitch: float = clampf(_vel.z * 0.03, -max_pitch, max_pitch)
	roll = clampf(lerpf(roll, want_roll, clampf(delta * 10.0, 0.0, 1.0)), -max_roll, max_roll)
	pitch = clampf(lerpf(pitch, want_pitch, clampf(delta * 10.0, 0.0, 1.0)), -max_pitch, max_pitch)
	# Flat on the board is -90 degrees about x; tilted back toward the camera by TILT_DEG; upright when just
	# crossing onto the board.
	var lying: float = deg_to_rad(-90.0 + TILT_DEG) + pitch
	var upright: float = deg_to_rad(-25.0)
	var e: float = 1.0 - pow(1.0 - _flat, 3.0)
	_quad.rotation = Vector3(lerpf(upright, lying, e), 0.0, roll)
	_place_shadow()


## The shadow is the card's own footprint on the board (as if lit from straight above, nudged a little
## toward the camera): it turns, leans and narrows exactly as the card rolls and tilts.
func _place_shadow() -> void:
	var b: Basis = _quad.global_basis
	# The quad's width runs along its x axis and its height along y; the shadow plane's along x and z.
	var across := Vector3(b.x.x, 0.0, b.x.z)
	var along := Vector3(b.y.x, 0.0, b.y.z)
	if along.length() < 0.05:
		along = along.normalized() * 0.05 if along.length() > 0.0001 else Vector3(0, 0, 0.05)
	# -along keeps the basis right-handed (the card's height points away from the camera when it lies down).
	_shadow.global_basis = Basis(across, Vector3.UP, -along)
	_shadow.global_position = Vector3(_quad.global_position.x + 0.08, Island.TOP_Y + 0.02, _quad.global_position.z + 0.12)
