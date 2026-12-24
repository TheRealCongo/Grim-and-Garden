extends "res://ui/plank.gd"
## A paper label to press, for the ways that lead off to the side. `fresh` counts what is new behind it.

var fresh := Callable()


func _draw() -> void:
	draw_set_transform_matrix(pose())
	var box := Rect2(-size / 2.0, size)
	Ink.strip(self, other("label_plain"), box, 26)
	if lit > 0.0:
		Ink.strip(self, "label_lit", box, 26, Color(1, 1, 1, lit))
	Ink.write_middle(self, label, Vector2(-2, 7), Ink.fitting(label, size.x - 32.0, 22), Ink.WRITTEN.lerp(Ink.BONE, lit))
	if fresh.is_valid() and fresh.call() > 0:
		draw_set_transform_matrix(pose() * Transform2D(0.12, Vector2(size.x / 2.0 - 12.0, -size.y / 2.0 - 2.0)))
		Ink.draw(self, "x_treat_new", Vector2(-33, -17))
		Ink.write_middle(self, "%d new" % fresh.call(), Vector2(3, 6), 18, Ink.BONE)
