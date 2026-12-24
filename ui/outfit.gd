extends RefCounted
## What the undertaker wears: which sheets the game draws him from, and the paper doll in the wardrobe.

const Ink := preload("res://ui/ink.gd")
const Ledger := preload("res://ledger.gd")

const USUAL: Array[String] = ["undertaker"]
const FEET := Vector2(240, 880)  # where the doll stands on the sheet its pieces were cut from
const BAREHEADED := ["halo", "gerald_bowler"]  # these show his hair

const ORDERS := [[0, 1, 2, 3], [0, 1, 3, 2], [0, 2, 3, 1], [0, 3, 1, 2]]  # of bare, coat, hat, shovel: which comes first, furthest back

static var _places := {}  # picture -> [x, y, width, height] on that sheet


## The sheets to draw one over the other, from the back to the front. Whatever is not drawn yet: he looks as always.
static func layers(characters: Dictionary) -> Array[String]:
	if Ledger.wearing.is_empty():
		return USUAL
	var all: Array[String] = ["undertaker_bare"]
	for slot: String in ["coat", "hat", "shovel"]:
		all.append("wear_" + Ledger.wearing.get(slot, slot))
	return all if all.all(func(id): return characters.has(id)) else USUAL


## The layers in the order this one frame needs: the shovel may pass behind his coat or his hat. `bare` is the sheet "undertaker_bare".
static func in_order(outfit: Array[String], bare: Dictionary, column: int, row: int) -> Array:
	if outfit.size() < 4 or not bare.has("order"):
		return outfit
	return ORDERS[int(bare.order[row][column])].map(func(i): return outfit[i])


## He himself on a menu, as Ink.character() draws anybody.
static func undertaker(canvas: CanvasItem, outfit: Array[String], pose: String, clock: float, row: int, at: Vector2, size: float) -> void:
	var sheet := Ink._sheet(outfit[0])
	var column := 0
	if not sheet.is_empty():
		column = int(sheet.anims[pose].start) + int(clock * sheet.anims[pose].fps) % int(sheet.anims[pose].count)
	for id: String in in_order(outfit, sheet, column, row):
		Ink.character(canvas, id, pose, clock, row, at, size)


## Whether the game has sprites for this piece, so that it can be worn.
static func is_sewn(characters: Dictionary, treat: String) -> bool:
	return ["undertaker_bare", "wear_coat", "wear_hat", "wear_shovel", "wear_" + treat].all(func(id): return characters.has(id))


## The doll: a flat cardboard figure on a stick, turned by `angle`; 0 is his front.
static func doll(canvas: CanvasItem, wearing: Dictionary, feet: Vector2, size: float, angle: float, lean := 0.0) -> void:
	var across := cos(angle)
	var back := "_back" if across < 0.0 else ""
	canvas.draw_set_transform(feet, lean)
	for pen in [[Ink.INK, 17.0], [Color("8a5f43"), 10.0]]:
		canvas.draw_line(Vector2(0, -330 * size), Vector2(0, 4), pen[0], pen[1] * size)
	if absf(across) < 0.07:  # only the edge of the cardboard
		canvas.draw_line(Vector2(0, -700 * size), Vector2(0, -20 * size), Ink.INK, 13.0 * size)
		canvas.draw_line(Vector2(0, -694 * size), Vector2(0, -26 * size), Color("c9b07c"), 6.0 * size)
	else:
		canvas.draw_set_transform(feet, lean, Vector2(across * size, size))
		var hat: String = wearing.get("hat", "hat")
		piece(canvas, "doll_body" + back)
		piece(canvas, wearing.get("coat", "coat") + back)
		piece(canvas, wearing.get("shovel", "shovel"))
		piece(canvas, "doll_hands" + back)
		piece(canvas, "doll_head" + back)
		if hat in BAREHEADED:
			piece(canvas, "doll_tuft")
		piece(canvas, hat + back)
	canvas.draw_set_transform(Vector2.ZERO)


static func piece(canvas: CanvasItem, id: String) -> void:
	Ink.draw(canvas, "x_" + id, place(id).position - FEET)


static func place(id: String) -> Rect2:
	if _places.is_empty():
		_places = JSON.parse_string(FileAccess.get_file_as_string("res://ui/pictures/x_places.json"))
	var at: Array = _places[id]
	return Rect2(at[0], at[1], at[2], at[3])
