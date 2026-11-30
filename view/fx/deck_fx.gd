class_name DeckFx
extends RefCounted
## Card-pile moments: cards shuffled into a deck (they fan out in the middle, dive into the pile one
## by one, then the pile riffles), cards milled off a deck (they peel off the top, flip and slide onto
## the discard pile), a creature copied, and the small words for For each / First Strike.

const FAN_SCALE := 0.62
const FAN_STEP := 92.0
const FAN_DEG := 7.0


## `n` copies of `d["card"]` go into player `d["player"]`'s deck.
static func shuffled_in(ep: EventPlayer, d: Dictionary) -> void:
	var m: MatchController = ep.m
	var p: int = int(d["player"])
	var n: int = clampi(int(d["count"]), 1, 8)
	var c: CardData = CardDB.card(d["card"])
	var vp: Vector2 = m.hud.get_viewport_rect().size
	var deck: Vector2 = m.hud.deck_screen_pos(p == MatchController.HUMAN)
	var centre := Vector2(vp.x * 0.5, vp.y * 0.4)
	var cards: Array[Control] = []
	# 1. The cards pop up side by side in a loose fan.
	for i: int in n:
		var w := _card(m, c, true)
		var k: float = float(i) - float(n - 1) / 2.0
		var at: Vector2 = centre + Vector2(k * FAN_STEP, absf(k) * absf(k) * 6.0)
		w.position = centre - CardWidget.SIZE / 2.0
		w.scale = Vector2.ZERO
		w.rotation = 0.0
		var tw := w.create_tween().set_parallel(true)
		tw.tween_interval(0.05 * i / ep.speed)
		tw.chain().tween_property(w, "position", at - CardWidget.SIZE / 2.0, 0.28 / ep.speed).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		tw.parallel().tween_property(w, "scale", Vector2.ONE * FAN_SCALE, 0.28 / ep.speed).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		tw.parallel().tween_property(w, "rotation", deg_to_rad(FAN_DEG * k), 0.28 / ep.speed)
		cards.append(w)
	Audio.sfx(&"card_deal")
	await ep._wait(0.28 + 0.05 * n + 0.15)
	# 2. One by one they dive into the deck, spinning and shrinking on an arc.
	for i: int in n:
		var w: Control = cards[i]
		var start: Vector2 = w.position + CardWidget.SIZE / 2.0
		var peak: Vector2 = start.lerp(deck, 0.5) - Vector2(0, 120)
		var tw := w.create_tween().set_parallel(true)
		tw.tween_interval(0.07 * i / ep.speed)
		tw.chain().tween_method(func(t: float) -> void:
			if is_instance_valid(w):
				var a: Vector2 = start.lerp(peak, t)
				var b: Vector2 = peak.lerp(deck, t)
				w.position = a.lerp(b, t) - CardWidget.SIZE / 2.0, 0.0, 1.0, 0.36 / ep.speed).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN)
		tw.parallel().tween_property(w, "scale", Vector2.ONE * 0.22, 0.36 / ep.speed).set_ease(Tween.EASE_IN)
		tw.parallel().tween_property(w, "rotation", w.rotation + TAU * (1.0 if i % 2 == 0 else -1.0), 0.36 / ep.speed)
		tw.chain().tween_callback(func() -> void:
			if is_instance_valid(w):
				w.queue_free()
			Audio.sfx(&"card_flip", 0.08))
	await ep._wait(0.36 + 0.07 * n)
	# 3. The pile riffles: two halves split apart and snap back together, twice.
	await riffle(ep, p)
	DamageNumber.spawn(m, FxDirector._hero_pos(m, p) + Vector3(0, 0.8, 0), "+%d IN DECK" % n, DarkMoonFx.CURSE_PURPLE.lightened(0.45), 40)
	m.refresh_ui()


## The deck pile of player p shuffles: card backs split left and right and slide back in.
static func riffle(ep: EventPlayer, p: int) -> void:
	var m: MatchController = ep.m
	var deck: Vector2 = m.hud.deck_screen_pos(p == MatchController.HUMAN)
	var backs: Array[Control] = []
	for i: int in 6:
		var b := _back(m, p)
		b.position = deck - CardWidget.SIZE / 2.0
		b.scale = Vector2.ONE * 0.3
		backs.append(b)
	Audio.sfx(&"card_deal")
	for round_: int in 2:
		var tw := m.hud.create_tween().set_parallel(true)
		for i: int in backs.size():
			var side: float = -1.0 if i % 2 == 0 else 1.0
			var lift: float = float(i / 2) * 7.0
			var b: Control = backs[i]
			tw.tween_property(b, "position", deck - CardWidget.SIZE / 2.0 + Vector2(side * 34.0, -lift - 10.0), 0.1 / ep.speed).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)
			tw.tween_property(b, "rotation", side * 0.22, 0.1 / ep.speed)
		tw.chain()
		for i: int in backs.size():
			var b: Control = backs[i]
			tw.tween_property(b, "position", deck - CardWidget.SIZE / 2.0 + Vector2(0, -float(i) * 1.5), 0.09 / ep.speed).set_delay(0.012 * i / ep.speed).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
			tw.tween_property(b, "rotation", 0.0, 0.09 / ep.speed).set_delay(0.012 * i / ep.speed)
		await tw.finished
		Audio.sfx(&"card_flip", 0.1)
	for b: Control in backs:
		b.queue_free()


## The top cards of player d["player"]'s deck peel off, flip face up and slide onto their discard pile.
static func milled(ep: EventPlayer, d: Dictionary) -> void:
	var m: MatchController = ep.m
	var p: int = int(d["player"])
	var ids: Array = d.get("cards", [])
	if ids.is_empty():
		return
	var human: bool = p == MatchController.HUMAN
	var deck: Vector2 = m.hud.deck_screen_pos(human)
	var discard: Vector2 = m.hud.discard_screen_pos(human)
	var vp: Vector2 = m.hud.get_viewport_rect().size
	var lift := Vector2(clampf(deck.x, 160.0, vp.x - 160.0), deck.y + (-170.0 if human else 170.0))
	Audio.sfx(&"card_deal")
	for i: int in ids.size():
		var c: CardData = CardDB.card(StringName(ids[i]))
		var w := _card(m, c, false, p)
		w.position = deck - CardWidget.SIZE / 2.0
		w.scale = Vector2.ONE * 0.3
		var up: Vector2 = lift + Vector2((float(i) - float(ids.size() - 1) / 2.0) * 70.0, 0)
		var tw := w.create_tween()
		tw.tween_interval(0.09 * i / ep.speed)
		tw.tween_property(w, "position", up - CardWidget.SIZE / 2.0, 0.22 / ep.speed).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		tw.parallel().tween_property(w, "scale", Vector2(0.0, 0.62), 0.11 / ep.speed)
		tw.tween_callback(func() -> void:
			if is_instance_valid(w):
				_show_face(w))
		tw.tween_property(w, "scale", Vector2.ONE * 0.62, 0.11 / ep.speed)
		tw.tween_interval(0.25 / ep.speed)
		tw.tween_property(w, "position", discard - CardWidget.SIZE / 2.0, 0.3 / ep.speed).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN)
		tw.parallel().tween_property(w, "scale", Vector2.ONE * 0.3, 0.3 / ep.speed)
		tw.parallel().tween_property(w, "rotation", 0.3, 0.3 / ep.speed)
		tw.parallel().tween_property(w, "modulate", Color(0.6, 0.6, 0.7, 0.0), 0.3 / ep.speed).set_ease(Tween.EASE_IN)
		tw.tween_callback(w.queue_free)
	await ep._wait(0.09 * ids.size() + 0.22 + 0.22 + 0.25 + 0.3)
	DamageNumber.spawn(m, FxDirector._hero_pos(m, p) + Vector3(0, 0.8, 0), "-%d FROM DECK" % ids.size(), Color("#bfe8ff"), 44)
	m.refresh_ui()


## A creature copied (Spore Mirror): a mirror flash on the original before its copy appears.
static func cloned(ep: EventPlayer, d: Dictionary) -> void:
	var m: MatchController = ep.m
	var at: Vector3 = FxDirector.spot(m, int(d["from_player"]), int(d["from_lane"]))
	Burst.spawn(m, &"stars", at + Vector3(0, 0.8, 0), Color("#e8f4ff"), 1.5)
	Burst.spawn(m, &"sparks", at + Vector3(0, 0.5, 0), Color("#bfe8ff"), 1.2)
	ShockRing.spawn(m, at + Vector3(0, 0.05, 0), Color("#cfeaff"), 1.0, 0.35 / ep.speed)
	DamageNumber.stamp(m, at + Vector3(0, 1.5, 0.2), "COPIED!")
	Audio.sfx(&"magic_gain")
	await ep._wait(0.35)


## The card shows its picture face (milled cards start as backs).
static func _show_face(w: Control) -> void:
	for ch: Node in w.get_children():
		(ch as CanvasItem).visible = ch is CardWidget


## A flying card holder: face up, or a back that turns into `c`'s face later (_show_face).
static func _card(m: MatchController, c: CardData, face_up: bool, p: int = 0) -> Control:
	var w := Control.new()
	w.mouse_filter = Control.MOUSE_FILTER_IGNORE
	w.size = CardWidget.SIZE
	w.pivot_offset = CardWidget.SIZE / 2.0
	w.z_index = 40
	if c:
		var face := CardWidget.new()
		face.setup(c, -1)
		face.mouse_filter = Control.MOUSE_FILTER_IGNORE
		face.visible = face_up
		w.add_child(face)
	if not face_up:
		var b: Control = FlyingCard.back_rect(m.card_backs[p]) if m.card_backs[p] else _plain_back()
		w.add_child(b)
	m.hud.add_child(w)
	return w


static func _back(m: MatchController, p: int) -> Control:
	var w := Control.new()
	w.mouse_filter = Control.MOUSE_FILTER_IGNORE
	w.size = CardWidget.SIZE
	w.pivot_offset = CardWidget.SIZE / 2.0
	w.z_index = 40
	w.add_child(FlyingCard.back_rect(m.card_backs[p]) if m.card_backs[p] else _plain_back())
	m.hud.add_child(w)
	return w


static func _plain_back() -> Control:
	var back := Panel.new()
	back.size = CardWidget.SIZE
	back.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var sb := StyleBoxFlat.new()
	sb.bg_color = Palette.TRAY_LIGHT
	sb.border_color = Palette.INK
	sb.set_border_width_all(4)
	sb.set_corner_radius_all(12)
	back.add_theme_stylebox_override("panel", sb)
	return back
