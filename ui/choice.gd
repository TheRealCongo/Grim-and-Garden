extends "res://ui/plank.gd"
## A line on a page with one of several things written behind it. Left and right go through them, and so does a click.

const FROM := 236.0  # where the answer begins, from the left side

var now := Callable()  # gives what is written there
var turned := Callable()  # takes 1 for the next one, -1 for the one before


func _gui_input(event: InputEvent) -> void:
	var step := -1 if event.is_action_pressed("ui_left") else 1 if event.is_action_pressed("ui_right") else 0
	if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
		step = -1 if event.position.x > FROM - 24.0 and event.position.x < (FROM + size.x) / 2.0 else 1
	if step != 0:
		accept_event()
		_go(step)


func _go(step: int) -> void:
	kick = 1.0
	turned.call(step)
	Ink.sound("menu_move")


func _pressed() -> void:
	_go(1)


func _draw() -> void:
	draw_set_transform(Vector2(0, size.y / 2.0))
	var color := Ink.INK.lerp(Ink.BLOOD, lit)
	Ink.write(self, label, Vector2(4, 8), 23, color)
	var middle := (FROM + size.x) / 2.0
	var text: String = now.call()
	Ink.write_middle(self, text, Vector2(middle, 8 - 3.0 * kick), Ink.fitting(text, size.x - FROM - 52.0, 22), color)
	for side in [-1, 1]:  # little arrows of ink
		var tip := Vector2(middle + side * ((size.x - FROM) / 2.0 - 6.0 + 2.0 * lit), 1)
		draw_colored_polygon(PackedVector2Array([tip, tip + Vector2(-side * 11, -8), tip + Vector2(-side * 9, 7)]), color)
	draw_polyline(PackedVector2Array([Vector2(FROM + 18, 17), Vector2(middle, 15), Vector2(size.x - 18, 18)]), Color(color, 0.35 + 0.5 * lit), 1.5 + lit, true)
	if lit > 0.0:
		Ink.draw(self, "hand", Vector2(-70.0 + sin(Time.get_ticks_msec() / 160.0) * 3.0, -17), 0.5, Color(Ink.INK, lit))
