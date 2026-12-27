extends Control
## Letters to pick with a controller, over whatever field is being written in. A takes one, X takes one back, B puts it away.

const Ink := preload("res://ui/ink.gd")

const ROWS := ["abcdefghijkl", "mnopqrstuvwx", "yz0123456789", ".,!?'-:()&/+"]
const KEYS := ["Capitals", "Space", "Erase", "Done"]
const CELL := Vector2(46, 42)
const SIZE := Vector2(12 * 46 + 32, 5 * 42 + 34)
const CODE := ["ABCDEFGHIJKL", "MNOPQRSTUVWX", "YZ0123456789"]

var field: Control  # a LineEdit or a TextEdit
var at := Vector2i.ZERO
var capitals := true
var rows: Array = ROWS
var keys: Array = KEYS  # below them, each as wide as the others


func _init(of: Control, place: Vector2) -> void:
	field = of
	position = place
	size = SIZE
	focus_mode = FOCUS_ALL
	mouse_filter = MOUSE_FILTER_STOP


## Capitals and digits and nothing else, for a seed. `middle`: of its upper edge.
static func code(of: Control, middle: Vector2) -> Control:
	var board: Control = load("res://ui/letters.gd").new(of, Vector2.ZERO)
	board.rows = CODE
	board.keys = ["Erase", "Done"]
	board.capitals = false
	board.size = Vector2(12 * CELL.x + 32, 4 * CELL.y + 34)
	board.position = middle - Vector2(board.size.x / 2.0, 0)
	return board


func _wide() -> int:
	return rows[0].length()


## How many letters one of the keys below is wide.
func _span() -> int:
	return _wide() / keys.size()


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
		var key := at.x / _span() if at.y == rows.size() else 0
		at.y = posmod(at.y + step.y, rows.size() + 1)
		at.x = posmod(key + step.x, keys.size()) * _span() + 1 if at.y == rows.size() and step.y == 0 else posmod(at.x + step.x, _wide())
		Ink.sound("menu_move")
		accept_event()
	elif event is InputEventJoypadButton and event.pressed and event.button_index == JOY_BUTTON_X:
		_take_back()
		accept_event()
	elif event is InputEventMouseMotion or event is InputEventMouseButton:
		var over := Vector2i(((event.position - Vector2(16, 14)) / CELL).floor())
		if over.x in range(_wide()) and over.y in range(rows.size() + 1):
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
	if at.y == rows.size():
		match keys[at.x / _span()]:
			"Capitals": capitals = not capitals
			"Space": _write(" ")
			"Erase": _take_back()
			"Done": _leave()
		return
	_write(rows[at.y][at.x].to_upper() if capitals else rows[at.y][at.x])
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
	for y in rows.size() + 1:
		for x in (_wide() if y < rows.size() else keys.size()):
			var last := y == rows.size()
			var span := _span() if last else 1
			var box := Rect2(Vector2(16, 14) + Vector2(x * span, y) * CELL, Vector2(CELL.x * span, CELL.y))
			var chosen := at.y == y and at.x / span == x
			if chosen:
				draw_rect(box.grow(-2), Ink.RUST)
			var text: String = keys[x] if last else rows[y][x].to_upper() if capitals else rows[y][x]
			Ink.write_middle(self, text, box.get_center() + Vector2(0, 8), 22 if last else 26, Ink.BONE if chosen or not last or x > 0 or not capitals else Ink.OCHRE)
