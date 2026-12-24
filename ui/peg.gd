extends "res://ui/plank.gd"
## One piece in the wardrobe. A locked one is only a grey shape with a question mark.

const Ledger := preload("res://ledger.gd")
const Outfit := preload("res://ui/outfit.gd")

const DARK := ["hat", "bee_bonnet", "nest", "widow_veil", "count_topper", "gerald_bowler", "skeleton_suit", "parasol"]  # they would sink into the shelf
const RIM := Color(1.75, 1.75, 1.55)  # over the grey of the shapes: a thin line of light
const SHAPE := Color(1.25, 1.25, 1.25)

var slot := ""
var treat := ""  # empty: his own
var clock := 0.0


func _init(the_slot: String, the_treat: String, box: Rect2) -> void:
	super("", box)
	texture_filter = TEXTURE_FILTER_LINEAR_WITH_MIPMAPS  # shown at a fifth of their size
	slot = the_slot
	treat = the_treat


func is_open() -> bool:
	return treat == "" or Ledger.has(treat)


func is_worn() -> bool:
	return Ledger.wearing.get(slot, "") == treat


func picture() -> String:
	return treat if treat != "" else slot


func _pressed() -> void:
	pass  # the wardrobe knows whether you may


func _process(delta: float) -> void:
	super(delta)
	clock += delta


func _draw() -> void:
	var id := picture()
	var whole := Outfit.place(id).size
	var grown := minf((size.x - 8.0) / whole.x, (size.y - 6.0) / whole.y)
	var middle := Vector2(size.x / 2.0, size.y - whole.y * grown / 2.0 - 2.0) if slot == "hat" else Vector2(size.x / 2.0, whole.y * grown / 2.0 + 3.0)  # hats stand, the rest hangs
	if lit > 0.0:  # somebody holds a light up to it
		var around := PackedVector2Array()
		for i in 13:
			var turn := i * TAU / 13.0
			around.append(size / 2.0 + Vector2(cos(turn) * (size.x * 0.5 + 9.0), sin(turn) * (size.y * 0.5 + 9.0)) * (1.0 + 0.06 * sin(i * 2.6)))
		draw_colored_polygon(around, Color(1, 1, 1, lit), Ink.on_sheet(around), Ink.picture("sheet"))
		around.append(around[0])
		draw_polyline(around, Color(Ink.INK, lit), 3.0, true)
	if slot == "coat":
		draw_line(Vector2(size.x / 2.0, -8), Vector2(size.x / 2.0, 14), Ink.INK, 4.0, true)
	elif slot == "shovel":
		draw_line(Vector2(size.x / 2.0 - 11, 4), Vector2(size.x / 2.0 + 11, 4), Ink.INK, 7.0, true)
	draw_set_transform(middle, shudder * sin(shudder * 40.0) * 0.09 + 0.03 * lit * sin(clock * 3.0), Vector2.ONE * grown * (1.0 + 0.07 * lit - 0.07 * kick))
	if is_open() and id in DARK:
		for i in 8:
			Ink.draw(self, "x_" + id + "_dark", -whole / 2.0 + Vector2.from_angle(i * TAU / 8.0) * 1.5 / grown, 1.0, RIM)
	Ink.draw(self, "x_" + id + ("" if is_open() else "_dark"), -whole / 2.0, 1.0, Color.WHITE if is_open() else SHAPE)
	draw_set_transform(Vector2.ZERO)
	if not is_open():
		var at := middle + Vector2(0, 14)
		draw_string_outline(Ink.tall, at - Vector2(Ink.width("?", 38, Ink.tall) / 2.0, 0), "?", HORIZONTAL_ALIGNMENT_LEFT, -1, 38, 8, Ink.INK)
		Ink.write_middle(self, "?", at, 38, Ink.BONE, Ink.tall)
	elif is_worn():
		_slip("slip", "worn", Ink.INK)
	elif treat in Ledger.fresh:
		_slip("x_treat_new", "new", Ink.BONE)


func _slip(id: String, text: String, color: Color) -> void:
	var box := Rect2(size.x / 2.0 - 30.0, size.y - 21.0, 60, 27)
	draw_set_transform(box.get_center(), -0.06)
	if id == "slip":
		Ink.strip(self, id, Rect2(-box.size / 2.0, box.size), 24)
	else:
		draw_texture_rect(Ink.picture(id), Rect2(-box.size / 2.0, box.size), false)
	Ink.write_middle(self, text, Vector2(0, 6), 18, color)
	draw_set_transform(Vector2.ZERO)
