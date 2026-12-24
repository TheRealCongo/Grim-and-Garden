extends "res://ui/plank.gd"
## A line on the controls page: what it does and the button for it. Press it, then press the button you would rather have.

const Keys := preload("res://keys.gd")

var side := "keys"  # or "pad"
var action := ""
var waiting := false


func _init(what: String, does: String, which: String, box: Rect2) -> void:
	super(does, box)
	action = what
	side = which


func _draw() -> void:
	draw_set_transform(Vector2(0, size.y / 2.0))
	var color := Ink.INK.lerp(Ink.BLOOD, lit)
	if waiting:
		draw_polyline(PackedVector2Array([Vector2(0, -19), Vector2(size.x, -20), Vector2(size.x - 1, 19), Vector2(1, 20), Vector2(0, -19)]), Ink.BLOOD, 2.5, true)
		Ink.write(self, "press a key" if side == "keys" else "press a button", Vector2(8, 7), 21, Color(Ink.BLOOD, 0.95 + 0.05 * sin(Time.get_ticks_msec() / 130.0)))
		return
	Ink.write(self, label, Vector2(4, 7), Ink.fitting(label, size.x - 96.0, 21), color)
	var pad := side == "pad"
	Ink.hint(self, action, Vector2(size.x - 4.0 - Ink.hint_width(action, 29, pad, true), 0), 29, pad, Color.WHITE, true)
	if lit > 0.0:
		draw_polyline(PackedVector2Array([Vector2(4, 18), Vector2(size.x * 0.5, 16), Vector2(size.x - 6, 19)]), Color(Ink.BLOOD, lit), 2.5, true)
