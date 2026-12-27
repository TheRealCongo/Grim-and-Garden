extends "res://ui/plank.gd"
## One thing you can carry, in the table on the pause page: its picture, grey while you have not got it, and how many you have.

const GREY := Color(0.36, 0.33, 0.34, 0.34)

var id := ""
var count := 0
var most := 1  # more than one: it has levels, and they add up


func _init(what: String, box: Rect2) -> void:
	super("", box)
	id = what


func place(box: Rect2) -> void:
	position = box.position
	size = box.size


func _pressed() -> void:
	pass  # there is nothing to do with it, only to read


func _draw() -> void:
	draw_set_transform_matrix(pose())
	var half := size / 2.0
	if lit > 0.0:
		draw_colored_polygon(PackedVector2Array([Vector2(-half.x + 2, -half.y + 3), Vector2(half.x - 3, -half.y + 1), Vector2(half.x - 1, half.y - 3), Vector2(-half.x + 4, half.y - 1)]), Color(Ink.RUST, 0.22 * lit))
		draw_polyline(PackedVector2Array([Vector2(-half.x + 2, -half.y + 3), Vector2(half.x - 3, -half.y + 1), Vector2(half.x - 1, half.y - 3), Vector2(-half.x + 4, half.y - 1), Vector2(-half.x + 2, -half.y + 3)]), Color(Ink.RUST, lit), 2.0, true)
	Ink.icon(self, id, Vector2.ZERO, minf(size.x, size.y) - 3.0, Color.WHITE if count > 0 else GREY)
	if count > 0:
		var at := half - Vector2(8, 8)
		draw_circle(at, 9.5, Ink.INK)
		draw_circle(at, 8.0, Ink.RUST)
		Ink.write_middle(self, str(count), at + Vector2(0, 5), 15, Ink.BONE)
