extends Control
## "Enter Seed": the letters and digits a land is dug from. The same seed is the same land; everything else about the run stays yours. Asked
## from the four graves (difficulty.gd), once the Count has been beaten.

signal leave

const Ink := preload("res://ui/ink.gd")
const Plank := preload("res://ui/plank.gd")
const Writing := preload("res://ui/writing.gd")
const Letters := preload("res://ui/letters.gd")
const Seeds := preload("res://seeds.gd")

const CARD := Rect2(330, 166, 620, 350)
const MIDDLE := 640.0

var field := Writing.line(Rect2(420, 280, 440, 56), 40, 40)  # so that one can be pasted with whatever stands round it; clean() cuts it
var use := Plank.new("Dig there", Rect2(408, 430, 196, 54), -0.015)
var any := Plank.new("Surprise me", Rect2(628, 430, 236, 54), 0.02)


func _init() -> void:
	process_mode = PROCESS_MODE_ALWAYS
	add_to_group("over")


func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	mouse_filter = MOUSE_FILTER_STOP
	field.text = Seeds.next
	field.placeholder_text = "letters and digits"
	field.keep_editing_on_text_submit = true
	field.text_changed.connect(_clean)
	field.text_submitted.connect(func(_text): _use())
	add_child(field)
	for plank: Plank in [use, any]:
		plank.finger = Ink.INK
		add_child(plank)
	use.pressed.connect(_use)
	any.pressed.connect(func():
		Seeds.next = ""
		leave.emit())
	Writing.undisturbed(field, [use, any])
	for ways: Array in [[field, field, field, use, use, use], [use, any, any, field, field, any], [any, use, use, field, field, field]]:
		for i in 4:
			ways[0].set("focus_neighbor_" + ["left", "right", "top", "bottom"][i], ways[0].get_path_to(ways[i + 1]))
		ways[0].focus_next = ways[0].get_path_to(ways[5])
	use.focus_previous = use.get_path_to(field)
	any.focus_previous = any.get_path_to(use)
	field.focus_previous = field.get_path_to(any)
	field.grab_focus()
	field.caret_column = field.text.length()


func _clean(text: String) -> void:
	var kept := Seeds.clean(text)
	if kept != text:
		var before := Seeds.clean(text.left(field.caret_column)).length()
		field.text = kept
		field.caret_column = before


func _use() -> void:
	if Seeds.clean(field.text) == "":
		Ink.sound("menu_refused")
		use.shudder = 1.0
		field.grab_focus()
		return
	Seeds.next = Seeds.clean(field.text)
	Ink.sound("wax_seal", 0.9)
	leave.emit()


func _input(event: InputEvent) -> void:
	Ink.notice(event)
	if get_child(-1) is Letters:
		return
	if event.is_action_pressed("ui_cancel"):
		get_viewport().set_input_as_handled()
		Ink.sound("menu_back")
		leave.emit()  # with whatever was chosen before
	elif Letters.wanted(event, field):
		get_viewport().set_input_as_handled()
		add_child(Letters.code(field, Vector2(MIDDLE, 412)))


func _process(_delta: float) -> void:
	queue_redraw()


func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), Color(Ink.INK, 0.62))
	Ink.card(self, CARD)
	Ink.poster(self, "Enter Seed", Vector2(MIDDLE, 244), 42, Ink.INK, true)
	draw_polyline(PackedVector2Array([Vector2(424, 340), Vector2(MIDDLE, 338), Vector2(856, 341)]), Color(Ink.INK, 0.75 if field.has_focus() else 0.45), 2.0, true)
	Ink.write_column(self, "Every grave is dug from a seed.\nThe same seed is the same land.", Vector2(MIDDLE, 372), 540, 22)
