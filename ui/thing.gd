extends "res://ui/tag.gd"
## Something in the greenhouse. The button is all of it, with its label at the foot. Chosen, it stands in its own light.

const LABEL := 46.0

var light: Texture2D
var light_at := Vector2.ZERO
var wide := 0.0  # of the label
var shift := 0.0  # of the same, to leave room for the hand


func _init(text: String, box: Rect2, id: String, at: Vector2, label_wide: float, lean: float, beside := 0.0) -> void:
	super(text, box, lean)
	light = picture(id)
	light_at = at - box.position
	wide = label_wide
	shift = beside


## Not among those Ink keeps: they are large, and go when the room does.
static func picture(id: String) -> Texture2D:
	return load("res://ui/pictures/x_room_%s.png" % id)


func _draw() -> void:
	var foot := Vector2(size.x / 2.0 + shift, size.y - LABEL / 2.0)
	if lit > 0.0:
		draw_texture_rect(light, Rect2(light_at, light.get_size() / 2.0), false, Color(1, 1, 1, lit))
		Ink.draw(self, "hand", foot + Vector2(-wide / 2.0 - 78.0 + sin(Time.get_ticks_msec() / 160.0) * 3.0, -18), 0.5, Color(1, 1, 1, lit))
	paper(Transform2D(tilt + shudder * sin(shudder * 40.0) * 0.05, Vector2.ONE * (1.0 + 0.06 * lit - 0.08 * kick), 0.0, foot), Vector2(wide, LABEL))
