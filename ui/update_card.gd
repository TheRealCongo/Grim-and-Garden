extends Control
## A newer version is there: asks, and then shows how far updater.gd has got. Nothing is fetched before somebody says yes.

signal leave

const Ink := preload("res://ui/ink.gd")
const Plank := preload("res://ui/plank.gd")
const Updater := preload("res://updater.gd")

const CARD := Rect2(300, 166, 680, 350)
const MIDDLE := 640.0
const BAR := Rect2(400, 338, 480, 26)
const WORDS := {"loading": "Digging it up...", "checking": "Checking that nobody has been at it...", "unpacking": "Opening the lid...", "swapping": "Changing places. Please do not pull the plug.", "starting": "The new one is waking up. Goodbye.", "done": "The new one is waking up. Goodbye."}

var updater: Updater
var yes := Plank.new("Get it", Rect2(400, 432, 220, 54), -0.015)
var no := Plank.new("Not now", Rect2(664, 432, 200, 54), 0.02)
var _before := ""


func _init(the_updater: Updater) -> void:
	updater = the_updater


func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	mouse_filter = MOUSE_FILTER_STOP
	for plank: Plank in [yes, no]:
		plank.finger = Ink.INK
		add_child(plank)
	yes.pressed.connect(func():
		if updater.by_hand:
			OS.shell_open(Updater.home + "releases")
		else:
			updater.fetch())
	no.pressed.connect(_no)
	yes.grab_focus()


func _no() -> void:
	if updater.can_stop():
		updater.stop()
	elif not updater.is_busy():
		leave.emit()


func _input(event: InputEvent) -> void:
	Ink.notice(event)
	if event.is_action_pressed("ui_cancel"):
		get_viewport().set_input_as_handled()
		Ink.sound("menu_back")
		_no()


func _process(_delta: float) -> void:
	if updater.state != _before:
		_before = updater.state
		yes.visible = not updater.is_busy()
		no.visible = yes.visible or updater.can_stop()
		yes.label = "Open the page" if updater.by_hand else "Try again" if updater.state == "failed" else "Get it"
		no.label = "Stop" if updater.can_stop() else "Back" if updater.state == "failed" else "Not now"
		for pair: Array in [[yes, no], [no, yes]]:  # the keys must not reach what lies below
			for way in ["neighbor_left", "neighbor_right", "neighbor_top", "neighbor_bottom", "next", "previous"]:
				pair[0].set("focus_" + way, pair[0].get_path_to(pair[1]) if pair[1].visible else NodePath("."))
		no.position.x = 664.0 if yes.visible else MIDDLE - no.size.x / 2.0
		if yes.visible:
			yes.grab_focus()
		elif no.visible:
			no.grab_focus()
	queue_redraw()


func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), Color(Ink.INK, 0.62))
	Ink.card(self, CARD)
	Ink.poster(self, updater.found.version + " is out", Vector2(MIDDLE, 250), 42, Ink.INK, true)
	var whole: float = updater.found.size / 1e6
	match updater.state:
		"idle":
			Ink.write_column(self, "The game fetches it (%s), checks it, puts it in its own place and starts again.\nYour seeds, keys and hats stay where they are." % megabytes(whole), Vector2(MIDDLE, 300), 540, 22)
		"failed":
			Ink.write_column(self, updater.why, Vector2(MIDDLE, 300), 540, 23, Ink.BLOOD)
			Ink.write_middle(self, "You can get it by hand from the download page." if updater.by_hand else "Your game is as it was.", Vector2(MIDDLE, 380), 20)
		_:
			Ink.write_middle(self, WORDS[updater.state], Vector2(MIDDLE, 306), 23)
			if updater.can_stop():
				draw_rect(BAR, Color(Ink.INK, 0.15))
				draw_rect(Rect2(BAR.position, Vector2(BAR.size.x * updater.part, BAR.size.y)), Ink.RUST)
				draw_rect(BAR, Ink.INK, false, 2.5, true)
				var far := "%s of %s" % [megabytes(whole * updater.part), megabytes(whole)] if updater.state == "loading" else "%d%%" % roundi(updater.part * 100.0)
				Ink.write_middle(self, far, Vector2(MIDDLE, 394), 20)


static func megabytes(many: float) -> String:
	return "%.1f GB" % (many / 1000.0) if many >= 1000.0 else "%d MB" % ceili(many)
