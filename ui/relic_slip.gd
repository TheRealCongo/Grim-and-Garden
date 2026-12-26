extends "res://ui/plank.gd"
## One relic on his belt, that could go back into the ground.

const Content := preload("res://content.gd")

var id := ""
var _key := ""
var _then := ""  # which pairs it would wake or end
var _spent := false


func _init(what: String, box: Rect2, lean: float, key: String, then: String, spent: bool) -> void:
	super("", box, lean)
	id = what
	_key = key
	_then = then
	_spent = spent


func _draw() -> void:
	draw_set_transform_matrix(pose())
	var box := Rect2(-size / 2.0, size)
	var about: Dictionary = Content.CURSED.get(id, Content.RELICS.get(id))
	Ink.card(self, box.grow(16.0))
	if lit > 0.0:
		draw_rect(box.grow(-3.0), Color(Ink.RUST, lit), false, 3.0)
	Ink.icon(self, id, box.position + Vector2(48, 54), 68.0)
	Ink.write_middle(self, _key, box.position + Vector2(48, 114), 19)
	Ink.write(self, about.name, box.position + Vector2(92, 32), Ink.fitting(about.name, 264.0, 23), Ink.BLOOD if Content.CURSED.has(id) else Ink.INK)
	var text: String = "Used up." if _spent else about.text.left(1).to_upper() + about.text.substr(1) + "."
	draw_multiline_string(Ink.plain, box.position + Vector2(92, 54), text, HORIZONTAL_ALIGNMENT_LEFT, 266.0, 17, -1, Ink.INK)
	if _then != "":
		Ink.write(self, _then, box.position + Vector2(92, 120), Ink.fitting(_then, 264.0, 17), Ink.BLOOD)
