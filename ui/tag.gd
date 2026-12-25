extends "res://ui/plank.gd"
## A paper label to press, for the ways that lead off to the side.


func _draw() -> void:
	paper(pose(), size)


func paper(base: Transform2D, whole: Vector2) -> void:
	draw_set_transform_matrix(base)
	var box := Rect2(-whole / 2.0, whole)
	Ink.strip(self, other("label_plain"), box, 26)
	if lit > 0.0:
		Ink.strip(self, "label_lit", box, 26, Color(1, 1, 1, lit))
	Ink.write_middle(self, label, Vector2(-2, 7), Ink.fitting(label, whole.x - 32.0, 22), Ink.WRITTEN.lerp(Ink.BONE, lit))
	ticket(base, whole / 2.0 * Vector2(1, -1) + Vector2(-12, -2))
