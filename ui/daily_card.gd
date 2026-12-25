extends Control
## Before the Daily Grave: what it is, and that there is one chance. When that is gone: how it went, and when the next one opens.

signal leave
signal dig

const Ink := preload("res://ui/ink.gd")
const Plank := preload("res://ui/plank.gd")
const Daily := preload("res://daily.gd")
const Ledger := preload("res://ledger.gd")
const Content := preload("res://content.gd")

const CARD := Rect2(300, 160, 680, 360)
const MIDDLE := 640.0
const MONTHS := ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
const SHORT := {"won": "came back up", "lost": "filled in", "gave_up": "gave up", "left": "walked out"}

var busy := false  # another grave is waiting for you
var yes := Plank.new("Dig", Rect2(384, 432, 180, 54), -0.015)
var no := Plank.new("Not yet", Rect2(712, 432, 180, 54), 0.02)
var _was_open = null


func _init(is_busy := false) -> void:
	busy = is_busy


func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	mouse_filter = MOUSE_FILTER_STOP
	for plank: Plank in [yes, no]:
		plank.finger = Ink.INK
		add_child(plank)
	yes.pressed.connect(_dig)
	no.pressed.connect(leave.emit)
	_look()


func _dig() -> void:
	if Daily.is_open() and not busy:
		dig.emit()


## Midnight may pass while this is on the screen.
func _look() -> void:
	var open := Daily.is_open() and not busy
	if _was_open == open:
		return
	_was_open = open
	yes.visible = open
	no.label = "Not yet" if open else "Back"
	no.position.x = 712.0 if open else MIDDLE - no.size.x / 2.0
	for pair: Array in [[yes, no], [no, yes]]:  # the keys must not reach what lies below
		for way in ["neighbor_left", "neighbor_right", "neighbor_top", "neighbor_bottom", "next", "previous"]:
			pair[0].set("focus_" + way, pair[0].get_path_to(pair[1]) if pair[1].visible else NodePath("."))
	no.grab_focus()  # one press too many must not cost the day


func _input(event: InputEvent) -> void:
	Ink.notice(event)
	if event.is_action_pressed("ui_cancel"):
		get_viewport().set_input_as_handled()
		Ink.sound("menu_back")
		leave.emit()


func _process(_delta: float) -> void:
	_look()
	queue_redraw()


func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), Color(Ink.INK, 0.62))
	Ink.card(self, CARD)
	var open := Daily.is_open()
	Ink.poster(self, "The Daily Grave", Vector2(MIDDLE, 238), 42, Ink.INK, true)
	Ink.write_middle(self, day(shown()), Vector2(MIDDLE, 278), 28, Ink.BLOOD, Ink.tall)
	if open and busy:
		Ink.write_column(self, "You are still lying in another one.\nCome back when that is filled in.", Vector2(MIDDLE, 326), 540, 24)
	elif open:
		Ink.write_middle(self, "One grave, one chance, the same for everybody.", Vector2(MIDDLE, 326), 26)
		Ink.write_column(self, "It is used up as soon as you jump in. The tools are ours,\nand nothing you find in there comes home.", Vector2(MIDDLE, 362), 580, 22)
	else:
		var went: Dictionary = Ledger.daily.get(shown(), {})
		if not went.is_empty():
			Ink.write_middle(self, told(went), Vector2(MIDDLE, 326), Ink.fitting(told(went), 600, 27))
		Ink.write_middle(self, "One chance, and that was it.", Vector2(MIDDLE, 362), 22)
		Ink.write_middle(self, "The next grave opens at midnight.", Vector2(MIDDLE, 394), 23, Ink.BLOOD)


## The day all this is about.
static func shown() -> String:
	return Daily.today()


static func day(date: String, brief := false) -> String:
	var month: String = MONTHS[clampi(int(date.substr(5, 2)), 1, 12) - 1]
	return "%s %d" % [month.left(3) if brief else month, int(date.substr(8, 2))]


static func short(went: Dictionary) -> String:
	return SHORT.get(went.get("result", ""), "filled in")


static func told(went: Dictionary) -> String:
	var strata: Dictionary = Content.STRATA[clampi(int(went.world), 1, Content.STRATA.size()) - 1]
	var there: String = strata.name.replace("The ", "the ")
	var time := "%d:%02d" % [int(went.time) / 60, int(went.time) % 60]
	match went.result:
		"won":
			return "You came back up from %s in %s." % [there, time]
		"lost":
			return "You lasted %s in %s." % [time, there]
		"gave_up":
			return "You gave up in %s after %s." % [there, time]
	return "You walked out of %s." % there
