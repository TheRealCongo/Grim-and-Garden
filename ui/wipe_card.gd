extends Control
## "Wipe Player Data?": asked twice, and the two answers trade places in between, so a hand that is too quick ends on the harmless one.

signal leave

const Ink := preload("res://ui/ink.gd")
const Plank := preload("res://ui/plank.gd")

const CARD := Rect2(300, 166, 680, 350)
const MIDDLE := 640.0
const LEFT := Rect2(384, 430, 236, 54)
const RIGHT := Rect2(660, 430, 236, 54)

var wipe: Callable  # does it, and says whether it came to anything
var yes := Plank.new("Yes, wipe it", RIGHT, 0.02)
var no := Plank.new("No, keep it", LEFT, -0.015)
var asked := 1
var failed := false


func _init(the_wipe: Callable) -> void:
	wipe = the_wipe
	add_to_group("over")


func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	mouse_filter = MOUSE_FILTER_STOP
	for plank: Plank in [no, yes]:
		plank.finger = Ink.INK
		add_child(plank)
	for pair: Array in [[yes, no], [no, yes]]:  # the keys must not reach what lies below
		for way in ["neighbor_left", "neighbor_right", "neighbor_top", "neighbor_bottom", "next", "previous"]:
			pair[0].set("focus_" + way, pair[0].get_path_to(pair[1]))
	yes.pressed.connect(_yes)
	no.pressed.connect(func(): leave.emit())
	no.grab_focus()


func _yes() -> void:
	if asked == 1:
		asked = 2
		yes.label = "Wipe all of it"
		yes.position = LEFT.position
		no.position = RIGHT.position
		move_child(no, -1)  # its hand points across the other one
		no.grab_focus()
		return
	failed = not wipe.call()
	if failed:
		yes.label = "Try again"
		no.grab_focus()


func _input(event: InputEvent) -> void:
	Ink.notice(event)
	if event.is_action_pressed("ui_cancel"):
		get_viewport().set_input_as_handled()
		Ink.sound("menu_back")
		leave.emit()


func _process(_delta: float) -> void:
	queue_redraw()


func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), Color(Ink.INK, 0.62))
	Ink.card(self, CARD)
	Ink.poster(self, "Wipe Player Data?" if asked == 1 else "Really all of it?", Vector2(MIDDLE, 250), 42, Ink.INK, true)
	if failed:
		Ink.write_column(self, "Another program has its hands on your save.\nNothing was wiped. Try again in a moment.", Vector2(MIDDLE, 304), 560, 23, Ink.BLOOD)
	elif asked == 1:
		Ink.write_column(self, "Seeds, keys, the bench, the shed, the wardrobe and the Ledger, on every difficulty and on Hardcore.\nYour settings stay as they are.", Vector2(MIDDLE, 304), 560, 23)
	else:
		Ink.write_column(self, "You start again as somebody nobody has heard of.\nThere is no button that brings it back.", Vector2(MIDDLE, 304), 560, 23)
