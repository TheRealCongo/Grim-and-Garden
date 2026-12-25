extends Control
## "New in the wardrobe": slides in at the right while you dig, one treat after the other.

const Ink := preload("res://ui/ink.gd")
const Ledger := preload("res://ledger.gd")
const Outfit := preload("res://ui/outfit.gd")

const SHOWN := 5.0
const BOX := Vector2(328, 92)

var hud: Control  # says nothing while one of its screens is open
var treat := ""
var left := 0.0


func _init(the_hud: Control) -> void:
	hud = the_hud
	mouse_filter = MOUSE_FILTER_IGNORE


func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)


func _process(delta: float) -> void:
	visible = hud.screen == null and hud.is_visible_in_tree()
	if not visible:
		return
	left = maxf(left - delta, 0.0)
	if left == 0.0:
		if treat != "":
			treat = ""
			Ink.put_away()
			queue_redraw()
		if not Ledger.news.is_empty():
			treat = Ledger.news.pop_front()
			left = SHOWN
			Ink.sound("wax_seal", 1.2)
		return
	queue_redraw()


func _draw() -> void:
	if treat == "":
		return
	var out := 1.0 - ease(clampf(minf((SHOWN - left) * 3.5, left * 3.0), 0.0, 1.0), 0.3)
	draw_set_transform(Vector2(size.x - BOX.x + 12.0 + out * (BOX.x + 20.0), 208), 0.0)
	Ink.strip(self, "slip", Rect2(Vector2.ZERO, BOX), 24)
	var picture := treat
	var whole := Outfit.place(picture).size
	var grown := minf(64.0 / whole.x, 76.0 / whole.y)
	Ink.draw(self, "x_" + picture, Vector2(50, 46) - whole * grown / 2.0, grown)
	Ink.write(self, "New in the wardrobe", Vector2(96, 36), 19, Ink.BLOOD)
	Ink.write(self, Ledger.TREATS[treat].name, Vector2(96, 66), Ink.fitting(Ledger.TREATS[treat].name, 206, 26, Ink.tall), Ink.INK, Ink.tall)
	draw_set_transform(Vector2.ZERO)
