extends Control
## Something to watch: it runs by itself, faster while a key is held, and Escape has seen enough. The credits and the timelapse.

signal leave

const Ink := preload("res://ui/ink.gd")
const Sound := preload("res://sound.gd")

const FASTER := 6.0

var clock := 0.0
var _left := false


func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	mouse_filter = MOUSE_FILTER_STOP
	focus_mode = FOCUS_ALL
	for side in [SIDE_LEFT, SIDE_TOP, SIDE_RIGHT, SIDE_BOTTOM]:
		set_focus_neighbor(side, ".")
	grab_focus()


func _exit_tree() -> void:
	Ink.put_away()


func _input(event: InputEvent) -> void:
	Ink.notice(event)
	if event.is_action_pressed("ui_cancel") or event.is_action_pressed("pause"):
		get_viewport().set_input_as_handled()
		Ink.sound("menu_back")
		_close()
	elif event.is_action_pressed("restart") and not event.is_action_pressed("ui_accept"):
		get_viewport().set_input_as_handled()


func _close() -> void:
	if not _left:
		_left = true
		leave.emit()


func is_hurried() -> bool:
	return Input.is_action_pressed("ui_accept") or Input.is_action_pressed("ui_down") or Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT)


func _process(delta: float) -> void:
	clock += delta * (FASTER if is_hurried() and clock > 0.4 else 1.0)
	if clock > lasts() and not _goes_on():
		_close()
	queue_redraw()


## Whether there is something after the end.
func _goes_on() -> bool:
	return false


## How long it takes when nobody hurries it.
func lasts() -> float:
	return 1.0


func _draw_ways() -> void:
	Ink.strip(self, "pill", Rect2(1044, 672, 250, 50), 40)
	var x := 1262.0 - Ink.width("skip", 20)
	Ink.write(self, "skip", Vector2(x, 704), 20, Ink.BONE)
	x -= 52.0
	Ink.hint(self, "back", Vector2(x, 697), 28)
	x -= Ink.width("faster", 20) + 18.0
	Ink.write(self, "faster", Vector2(x, 704), 20, Ink.BONE)
	Ink.hint(self, "take", Vector2(x - 40.0, 697), 28)
