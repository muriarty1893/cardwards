extends Node
## Fetches the newest data/cards.md from the live site at startup and applies it over the packed
## copy, so pushing a cards.md edit changes the game without a re-export. Vercel copies
## data/cards.md to /cards.md on every deploy (vercel.json buildCommand).
## Skipped in the editor and headless runs (tests, tools): those use the local file.

signal updated

const LIVE_URL := "https://dream-isles.vercel.app/cards.md"
## Generous: the first web load stalls the main thread for several seconds, which counts here.
const TIMEOUT_S := 45.0
const MATCH_SCENE := "res://view/match.tscn"

## "packed" until a live file is applied, then "live"; "failed" if the fetch did not work.
var status: String = "packed"


func _ready() -> void:
	if OS.has_feature("editor") or DisplayServer.get_name() == "headless" \
			or "--no-live-cards" in OS.get_cmdline_user_args():
		return
	var http := HTTPRequest.new()
	http.timeout = TIMEOUT_S
	add_child(http)
	http.request_completed.connect(_on_done.bind(http))
	var err: Error = http.request(_url())
	if err != OK:
		status = "failed"
		push_warning("LiveCards: request failed to start (%d)" % err)
		http.queue_free()


func _url() -> String:
	var base: String = LIVE_URL
	if OS.has_feature("web"):
		var here: Variant = JavaScriptBridge.eval("new URL('cards.md', window.location.href).href")
		if here is String and not (here as String).is_empty():
			base = here
	# Cache-buster so a just-pushed edit is picked up straight away.
	return "%s?v=%d" % [base, Time.get_unix_time_from_system()]


func _on_done(result: int, code: int, _headers: PackedStringArray, body: PackedByteArray, http: HTTPRequest) -> void:
	http.queue_free()
	var text: String = body.get_string_from_utf8()
	if result != HTTPRequest.RESULT_SUCCESS or code != 200 or not text.contains("## "):
		status = "failed"
		push_warning("LiveCards: no live cards.md (result %d, HTTP %d); using the packed one" % [result, code])
		return
	var scene: Node = get_tree().current_scene
	if scene != null and scene.scene_file_path == MATCH_SCENE:
		status = "failed"
		push_warning("LiveCards: arrived mid-match; keeping the packed cards until next start")
		return
	var problems: PackedStringArray = CardDB.apply_live(text)
	status = "live"
	print("LiveCards: applied live cards.md (%d problems)" % problems.size())
	updated.emit()
