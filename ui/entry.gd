extends "res://ui/plank.gd"
## A line on a page with a tick box, or with something `written` behind it that opens a screen of its own.

const FROM := 330.0  # where the box stands, from the left side

var ticked := Callable()
var written := Callable()


func _draw() -> void:
	draw_set_transform(Vector2(0, size.y / 2.0))
	var color := Ink.INK.lerp(Ink.BLOOD, lit)
	Ink.write(self, label, Vector2(4, 8), 23, color)
	if written.is_valid():
		var text: String = written.call()
		Ink.write_middle(self, text, Vector2(388, 8), Ink.fitting(text, 252, 22), color)
	else:
		Ink.draw(self, "tick_box", Vector2(FROM, -19), 0.8)
		if ticked.call():
			Ink.draw(self, "tick", Vector2(FROM, -21), 0.8 + 0.25 * kick)
	if lit > 0.0:
		var end := 4.0 + Ink.width(label, 23)
		draw_polyline(PackedVector2Array([Vector2(4, 17), Vector2(end * 0.5, 15), Vector2(end, 18)]), Color(Ink.BLOOD, lit), 2.5, true)
		Ink.draw(self, "hand", Vector2(-70.0 + sin(Time.get_ticks_msec() / 160.0) * 3.0, -17), 0.5, Color(Ink.INK, lit))
