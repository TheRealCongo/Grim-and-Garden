extends RefCounted
## What the undertaker wears: which sheets the game draws him from, and the paper doll in the wardrobe.

const Ink := preload("res://ui/ink.gd")
const Ledger := preload("res://ledger.gd")
const Model := preload("res://world3d/model.gd")
const Figures := preload("res://world3d/figures.gd")

const USUAL: Array[String] = ["undertaker"]
const FEET := Vector2(240, 880)  # where the doll stands on the sheet its pieces were cut from
const BAREHEADED := ["halo", "gerald_bowler"]  # these show his hair

const ORDERS := [[0, 1, 2, 3], [0, 1, 3, 2], [0, 2, 3, 1], [0, 3, 1, 2]]  # of bare, coat, hat, shovel: which comes first, furthest back

static var tools := {"hand": "shovel", "back": "sprayer"}  # what he goes to work with, out of the shed: whoever draws him first sets it
static var _places := {}  # picture -> [x, y, width, height] on that sheet
static var _lying := {}  # picture -> [x, y] on the picture "lying"


## The sheets to draw one over the other, from the back to the front. Whatever is not drawn yet: he looks as always.
## The sheet of a tool out of the shed is "wear_" and its id. The wardrobe's shovels are shovels: with another tool in his hand none of
## them is shown.
static func layers(characters: Dictionary) -> Array[String]:
	var other: bool = tools.hand != "shovel" and characters.has("wear_" + tools.hand)
	var wheezes: bool = tools.back != "sprayer" and characters.has("wear_" + tools.back)
	if not other and not wheezes and not Ledger.wearing.has("coat") and not Ledger.wearing.has("hat") and not (tools.hand == "shovel" and Ledger.wearing.has("shovel")):
		return USUAL
	var all: Array[String] = ["undertaker_bare"]
	for slot: String in ["coat", "hat"]:
		all.append("wear_" + Ledger.wearing.get(slot, slot))
	all.append("wear_" + (tools.hand if other else "shovel" if tools.hand != "shovel" else Ledger.wearing.get("shovel", "shovel")))
	if wheezes:
		all.append("wear_" + tools.back)
	return all if all.all(func(id): return characters.has(id)) else USUAL


## The layers in the order this one frame needs: the shovel may pass behind his coat or his hat. The sheet "undertaker_bare" knows
## that for shovels, every other tool knows it for itself, and besides where Old Wheezer goes; with a shovel he knows that himself.
static func in_order(outfit: Array[String], characters: Dictionary, column: int, row: int) -> Array:
	if outfit.size() < 4:
		return outfit
	var tool: Dictionary = characters.get(outfit[3], {})
	var orders: Array = tool.get("order", characters.get(outfit[0], {}).get("order", []))
	if orders.is_empty():
		return outfit
	var order: Array = ORDERS[int(orders[row][column])].map(func(i): return outfit[i])
	if outfit.size() > 4:
		var back: Array = tool.get("back", characters.get(outfit[4], {}).get("back", []))
		order.insert(1 if back.is_empty() else int(back[row][column]), outfit[4])
	return order


## He himself on a menu, as Ink.character() draws anybody.
static func undertaker(canvas: CanvasItem, outfit: Array[String], pose: String, clock: float, row: int, at: Vector2, size: float) -> void:
	if outfit.all(Model.has):
		Figures.draw(canvas, outfit, pose, clock, row, at, size)
		return
	var sheet := Ink._sheet(outfit[0])
	var column := 0
	if not sheet.is_empty():
		column = int(sheet.anims[pose].start) + int(clock * sheet.anims[pose].fps) % int(sheet.anims[pose].count)
	var sheets := {}
	for id: String in outfit:
		sheets[id] = Ink._sheet(id)
	for id: String in in_order(outfit, sheets, column, row):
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


## In his grave, in what he had on. `awake`: he gave up, and is still looking.
static func lying(canvas: CanvasItem, wearing: Dictionary, awake: bool, at: Vector2, size: float) -> void:
	if _lying.is_empty():
		_lying = JSON.parse_string(FileAccess.get_file_as_string("res://ui/pictures/z_places.json"))
	for id: String in lying_layers(wearing, awake):
		var from: Array = _lying.get(id.trim_prefix("z_"), [0, 0])
		Ink.draw(canvas, id, at + Vector2(from[0], from[1]) * size, size)


## His pictures from the back to the front. In his own clothes he is one picture; no tool lies with him.
static func lying_layers(wearing: Dictionary, awake: bool) -> Array[String]:
	if not wearing.has("hat") and not wearing.has("coat"):
		return ["lying_awake" if awake else "lying"]
	var hat: String = wearing.get("hat", "hat")
	var all: Array[String] = ["z_body"]
	if hat in BAREHEADED + ["hat", "nest"]:  # his own hat stands on his boots
		all.append("z_tuft")
	all.append_array(["z_" + wearing.get("coat", "coat"), "z_head"])
	if awake:
		all.append("z_awake")
	all.append_array(["z_hands", "z_" + hat])
	return all


static func piece(canvas: CanvasItem, id: String) -> void:
	Ink.draw(canvas, "x_" + id, place(id).position - FEET)


static func place(id: String) -> Rect2:
	if _places.is_empty():
		_places = JSON.parse_string(FileAccess.get_file_as_string("res://ui/pictures/x_places.json"))
	var at: Array = _places[id]
	return Rect2(at[0], at[1], at[2], at[3])
