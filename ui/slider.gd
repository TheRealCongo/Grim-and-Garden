extends "res://ui/plank.gd"
## A line on a page with a pen stroke to slide along: left and right, or the mouse.

const FROM := 260.0  # where the stroke begins, from the left side
const LONG := 200.0

var least := 0.0
var most := 1.0
var value := Callable()  # gives something from least to most
var slid := Callable()  # takes it


func _gui_input(event: InputEvent) -> void:
	var step := -0.1 if event.is_action_pressed("ui_left", true) else 0.1 if event.is_action_pressed("ui_right", true) else 0.0
	if step != 0.0:
		_slide(value.call() + step)
	elif (event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT) or (event is InputEventMouseMotion and event.button_mask & MOUSE_BUTTON_MASK_LEFT):
		_slide(lerpf(least, most, (event.position.x - FROM) / LONG))


func _slide(to: float) -> void:
	accept_event()
	var before: float = value.call()
	slid.call(to)
	if value.call() != before:
		Ink.sound("menu_move")


func _pressed() -> void:
	pass


func _draw() -> void:
	draw_set_transform(Vector2(0, size.y / 2.0))
	var color := Ink.INK.lerp(Ink.BLOOD, lit)
	Ink.write(self, label, Vector2(4, 8), 23, color)
	for i in 11:  # a ruler, drawn by hand
		var x := FROM + LONG * i / 10.0
		draw_line(Vector2(x, 4 if i % 5 else -3), Vector2(x + sin(i * 2.7), 14), Color(Ink.INK, 0.6), 1.5, true)
	draw_polyline(PackedVector2Array([Vector2(FROM - 4, 4), Vector2(FROM + LONG * 0.4, 2), Vector2(FROM + LONG + 5, 5)]), Ink.INK, 3.0, true)
	var at: float = FROM + LONG * inverse_lerp(least, most, value.call())
	draw_line(Vector2(FROM, 3), Vector2(at, 3), Ink.RUST, 6.0, true)
	Ink.draw(self, "wax", Vector2(at - 15, -13), 1.0)
	Ink.write(self, "off" if value.call() == 0.0 else "%d%%" % roundi(value.call() * 100.0), Vector2(FROM + LONG + 24, 9), 20, color)
	if lit > 0.0:
		Ink.draw(self, "hand", Vector2(-70.0 + sin(Time.get_ticks_msec() / 160.0) * 3.0, -17), 0.5, Color(Ink.INK, lit))
