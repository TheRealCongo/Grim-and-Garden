extends Control
## Everything about the game that is not the game: how to play it, how it was dug, and by whom. A card over the title.

signal leave

const Ink := preload("res://ui/ink.gd")
const Plank := preload("res://ui/plank.gd")
const HowTo := preload("res://ui/how_to.gd")
const Timelapse := preload("res://ui/timelapse.gd")
const Credits := preload("res://ui/credits.gd")
const Sound := preload("res://sound.gd")

const CARD := Rect2(352, 96, 576, 520)

var planks := {
	"how_to": Plank.new("How to Play", Rect2(534, 208, 300, 66), -0.03),
	"timelapse": Plank.new("How it was dug", Rect2(520, 296, 300, 66), 0.025),
	"credits": Plank.new("Credits", Rect2(561, 384, 250, 66), -0.02),
	"back": Plank.new("Back", Rect2(572, 504, 200, 56), 0.03),
}


func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	mouse_filter = MOUSE_FILTER_STOP
	var row: Array = planks.values()
	for plank: Plank in row:
		plank.finger = Ink.INK
		add_child(plank)
	for i in row.size():  # the keys must not reach what lies below
		for way in ["neighbor_top", "previous"]:
			row[i].set("focus_" + way, row[i].get_path_to(row[i - 1]))
		for way in ["neighbor_bottom", "next"]:
			row[i].set("focus_" + way, row[i].get_path_to(row[(i + 1) % row.size()]))
		row[i].focus_neighbor_left = "."
		row[i].focus_neighbor_right = "."
	planks.how_to.pressed.connect(func(): Ink.go_into(self, HowTo.new()))
	planks.timelapse.pressed.connect(func(): Ink.go_into(self, Timelapse.new()))
	planks.credits.pressed.connect(func(): Ink.go_into(self, Credits.new(), Sound.music.bind("title")))  # they have their own
	planks.back.pressed.connect(leave.emit)
	planks.how_to.grab_focus()


func _input(event: InputEvent) -> void:
	Ink.notice(event)
	if event.is_action_pressed("ui_cancel"):
		get_viewport().set_input_as_handled()
		Ink.sound("menu_back")
		leave.emit()


func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), Color(Ink.INK, 0.72))
	Ink.card(self, CARD)
	Ink.poster(self, "Extras", Vector2(CARD.get_center().x, 176), 58, Ink.INK, true)
