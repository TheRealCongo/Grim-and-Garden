extends Control
## Letters to pick with a controller, over whatever field is being written in. A takes one, X takes one back, B puts it away.

const Ink := preload("res://ui/ink.gd")

const ROWS := ["abcdefghijkl", "mnopqrstuvwx", "yz0123456789", ".,!?'-:()&/+"]
const KEYS := ["Capitals", "Space", "Erase", "Done"]
const CELL := Vector2(46, 42)
const SIZE := Vector2(12 * 46 + 32, 5 * 42 + 34)

var field: Control  # a LineEdit or a TextEdit
var at := Vector2i.ZERO
var capitals := true


func _init(of: Control, place: Vector2) -> void:
	field = of
	position = place
	size = SIZE
	focus_mode = FOCUS_ALL
	mouse_filter = MOUSE_FILTER_STOP


## Whether somebody with a controller wants to write in this field.
static func wanted(event: InputEvent, of: Control) -> bool:
	return event is InputEventJoypadButton and event.is_action_pressed("ui_accept") and of.has_focus() and of.editable


func _ready() -> void:
	for way in ["left", "right", "top", "bottom"]:
		set("focus_neighbor_" + way, ".")
	grab_focus()


func _gui_input(event: InputEvent) -> void:
	var step := Vector2i(int(event.is_action_pressed("ui_right", true)) - int(event.is_action_pressed("ui_left", true)), int(event.is_action_pressed("ui_down", true)) - int(event.is_action_pressed("ui_up", true)))
	if step != Vector2i.ZERO:
		var third := at.x / 3 if at.y == ROWS.size() else 0
		at.y = posmod(at.y + step.y, ROWS.size() + 1)
		at.x = posmod(third + step.x, KEYS.size()) * 3 + 1 if at.y == ROWS.size() and step.y == 0 else posmod(at.x + step.x, 12)
		Ink.sound("menu_move")
		accept_event()
	elif event is InputEventJoypadButton and event.pressed and event.button_index == JOY_BUTTON_X:
		_take_back()
		accept_event()
	elif event is InputEventMouseMotion or event is InputEventMouseButton:
		var over := Vector2i(((event.position - Vector2(16, 14)) / CELL).floor())
		if over.x in range(12) and over.y in range(ROWS.size() + 1):
			at = over
			if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
				_take()
				accept_event()
	elif event.is_action_pressed("ui_accept"):
		_take()
		accept_event()


## Before the screen below hears it.
func _input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_cancel"):
		get_viewport().set_input_as_handled()
		_leave()


func _leave() -> void:
	Ink.sound("menu_back")
	field.grab_focus()
	queue_free()


func _take_back() -> void:
	if field is LineEdit:
		field.delete_char_at_caret()
		field.text_changed.emit(field.text)
	else:
		field.backspace()
	Ink.sound("menu_back")


func _take() -> void:
	if at.y == ROWS.size():
		match at.x / 3:
			0: capitals = not capitals
			1: _write(" ")
			2: _take_back()
			3: _leave()
		return
	_write(ROWS[at.y][at.x].to_upper() if capitals else ROWS[at.y][at.x])
	capitals = false


func _write(letter: String) -> void:
	field.insert_text_at_caret(letter)
	if field is LineEdit:
		field.text_changed.emit(field.text)
	Ink.sound("menu_confirm", 1.3)


func _process(_delta: float) -> void:
	queue_redraw()


func _draw() -> void:
	draw_rect(Rect2(Vector2(5, 7), size), Color(Ink.INK, 0.4))
	draw_rect(Rect2(Vector2.ZERO, size), Ink.INK)
	draw_rect(Rect2(Vector2(4, 4), size - Vector2(8, 8)), Color("33253a"))
	for y in ROWS.size() + 1:
		for x in (12 if y < ROWS.size() else KEYS.size()):
			var last := y == ROWS.size()
			var box := Rect2(Vector2(16, 14) + Vector2(x * (3 if last else 1), y) * CELL, Vector2(CELL.x * (3 if last else 1), CELL.y))
			var chosen := at.y == y and (at.x / 3 if last else at.x) == x
			if chosen:
				draw_rect(box.grow(-2), Ink.RUST)
			var text: String = KEYS[x] if last else ROWS[y][x].to_upper() if capitals else ROWS[y][x]
			Ink.write_middle(self, text, box.get_center() + Vector2(0, 8), 22 if last else 26, Ink.BONE if chosen or not last or x > 0 or not capitals else Ink.OCHRE)
