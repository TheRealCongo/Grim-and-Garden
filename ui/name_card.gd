extends Control
## "Name on the headstone?": asked once, at the very first start, and again whenever somebody wants to change it in the settings.

signal leave

const Ink := preload("res://ui/ink.gd")
const Plank := preload("res://ui/plank.gd")
const Writing := preload("res://ui/writing.gd")
const Letters := preload("res://ui/letters.gd")
const Ledger := preload("res://ledger.gd")

const CARD := Rect2(330, 176, 620, 330)
const MIDDLE := 640.0

var first := false
var field := Writing.line(Rect2(420, 286, 440, 52), Ledger.LONGEST_NAME, 34)
var carve := Plank.new("Carve it", Rect2(424, 420, 200, 54), -0.015)
var back := Plank.new("Back", Rect2(660, 420, 190, 54), 0.02)


func _init(is_first := false) -> void:
	first = is_first
	process_mode = PROCESS_MODE_ALWAYS
	add_to_group("over")


func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	mouse_filter = MOUSE_FILTER_STOP
	field.text = Ledger.called
	field.placeholder_text = "the undertaker"
	field.keep_editing_on_text_submit = true
	field.text_changed.connect(_only_ours)
	field.text_submitted.connect(func(_text): _carve())
	add_child(field)
	if first:
		back.label = "Rather not"
	for plank: Plank in [carve, back]:
		plank.finger = Ink.INK
		add_child(plank)
	carve.pressed.connect(_carve)
	back.pressed.connect(_leave_it)
	Writing.undisturbed(field, [carve, back])
	for ways: Array in [[field, field, field, carve, carve, carve], [carve, back, back, field, field, back], [back, carve, carve, field, field, field]]:
		for i in 4:
			ways[0].set("focus_neighbor_" + ["left", "right", "top", "bottom"][i], ways[0].get_path_to(ways[i + 1]))
		ways[0].focus_next = ways[0].get_path_to(ways[5])
	carve.focus_previous = carve.get_path_to(field)
	back.focus_previous = back.get_path_to(carve)
	field.focus_previous = field.get_path_to(back)
	field.grab_focus()
	field.caret_column = field.text.length()


## Letters that our fonts cannot draw would come out as boxes on the stone.
func _only_ours(text: String) -> void:
	var kept := ""
	for letter in text:
		if Writing.can_write(letter):
			kept += letter
	if kept != text:
		var at := field.caret_column - (text.length() - kept.length())
		field.text = kept
		field.caret_column = maxi(at, 0)


func _carve() -> void:
	Ledger.name_him(field.text)
	Ink.sound("wax_seal", 0.9)
	leave.emit()


## Not now. Whoever has been asked is not asked again.
func _leave_it() -> void:
	if first:
		Ledger.name_him("")
	leave.emit()


func _input(event: InputEvent) -> void:
	Ink.notice(event)
	if get_child(-1) is Letters:
		return
	if event.is_action_pressed("ui_cancel"):
		get_viewport().set_input_as_handled()
		Ink.sound("menu_back")
		_leave_it()
	elif Letters.wanted(event, field):
		get_viewport().set_input_as_handled()
		add_child(Letters.new(field, Vector2(MIDDLE - Letters.SIZE.x / 2.0, 410)))


func _process(_delta: float) -> void:
	queue_redraw()


func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), Color(Ink.INK, 0.62))
	Ink.card(self, CARD)
	Ink.poster(self, "Name on the headstone?", Vector2(MIDDLE, 256), 38, Ink.INK, true)
	draw_polyline(PackedVector2Array([Vector2(424, 340), Vector2(MIDDLE, 338), Vector2(856, 341)]), Color(Ink.INK, 0.75 if field.has_focus() else 0.45), 2.0, true)
	Ink.write_column(self, "We carve it in advance. It saves time.\nLeave it empty and you stay \"the undertaker\"." if first else "The old one can be sanded off.\nLeave it empty and you are \"the undertaker\" again.", Vector2(MIDDLE, 370), 520, 20)
