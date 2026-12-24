extends "res://ui/reel.gd"
## Down the shaft past everybody who had something to do with it.

const SPEED := 66.0  # pixels a second
const HOLD := 2.0  # seconds before it starts to move
const END := 5.0  # and how long the last line stays
const ENCORE := 11.3  # seconds of music_encore, for whoever never hurried them
const GERALD_STEP := 26.0  # pixels to one drawing of his walk

## The people, from the top down: what they did, their name, the last word, and what lies in the earth beside them.
const PEOPLE := [
	["Creative Director", "Congo", "\"Legally not a robo-slaver\"", "congo"],
	["", "Danny Donuts", "Brought the donuts one time", "danny"],
	["Lead Developer", "Claude Von Dirt", "\"Called it 'spot on'. It was not.\"", "dirt"],
	["", "Big Terry", "Held the ladder", "terrys"],
	["", "Small Terry", "Was the ladder", ""],
	["Gameplay Monkey", "Bananas Foster-Graves", "\"Died for this game. Repeatedly.\"", "monkey"],
	["", "Doug Graves", "Stunt digging", "doug"],
	["Artist", "Inky McSmudge", "\"Shrank one (1) nose\"", "inky"],
	["", "Barry D. Alive", "Safety officer (former)", "barry"],
	["UX Specialist", "Buttons Buttonsworth", "\"Drew it again. And again.\"", "buttons"],
	["", "Carol from Accounting", "Still wants the receipt for the shovel", "carol"],
	["Sound", "Bones Malone", "\"Never heard a note of it\"", "bones"],
	["", "Grandma Mildred", "Thinks this is a gardening game", "mildred"],
	["Camera", "Dizzy Spinwell", "\"Turned left, mostly\"", "dizzy"],
	["", "Gerald the Turnip", "Appears as himself", "gerald"],
	["", "Kevin", "Kevin", "kevin"],
]
const LAST := ["Donut Consultant: also Danny", "Nose Consultant: also Congo", "No worms were harmed. Several were promoted.", "Thank you for playing. Please return the shovel."]
const EARTH := [Color("c9a08e"), Color("b490b4"), Color("a3ab84"), Color("cfae7c")]  # the four worlds, from the top down

var _hurried := false
var _encore := false
var way := 0.0  # how far down we are
var lines := []  # {y, kind, person, side}
var bottom := 0.0  # where the last line stands
var tunnel := 0.0  # the floor Gerald walks on


func _init() -> void:
	var y := 800.0
	var side := 0
	for person: Array in PEOPLE:
		var large: bool = person[0] != ""
		lines.append({"y": y, "person": person, "side": side})
		if person[3] not in ["", "gerald"]:
			side = 1 - side
		y += 212.0 if large else 140.0
		if person[3] == "gerald":
			tunnel = y + 190.0
			y += 330.0
	y += 130.0
	for text: String in LAST:
		lines.append({"y": y, "text": text})
		bottom = y
		y += 230.0


func _ready() -> void:
	super()
	Sound.music("credits")
	Sound.ambience("")


func _process(delta: float) -> void:
	_hurried = _hurried or (is_hurried() and clock > 0.4)
	super(delta)
	way = clampf((clock - HOLD) * SPEED, 0.0, bottom - 350.0)


## One more bar, badly. A key ends it.
func _goes_on() -> bool:
	if _hurried or clock > lasts() + ENCORE:
		return false
	if not _encore:
		_encore = true
		Sound.music("encore")
	return true


func lasts() -> float:
	return HOLD + (bottom - 350.0) / SPEED + END


func _draw() -> void:
	for i in range(int(way / 720.0), int(way / 720.0) + 2):
		if i == 0:
			Ink.draw(self, "x_credits_top", Vector2(0, -way))
			continue
		var y := i * 720.0 - way
		var above := _earth(i * 720.0)
		var under := _earth(i * 720.0 + 720.0)
		draw_polygon(PackedVector2Array([Vector2(0, y), Vector2(1280, y), Vector2(1280, y + 720), Vector2(0, y + 720)]), PackedColorArray([above, above, under, under]),
			PackedVector2Array([Vector2.ZERO, Vector2(1, 0), Vector2.ONE, Vector2(0, 1)]), Ink.picture("x_credits_soil"))
	if way < 720.0:
		Ink.draw(self, "logo", Vector2(640 - Ink.picture("logo").get_size().x * 0.22, 60 - way), 0.88)
	_draw_tunnel()
	for line in lines:
		var y: float = line.y - way
		if y > -420.0 and y < 960.0:
			if line.has("text"):
				var last: bool = line.y == bottom
				Ink.write_column(self, line.text.replace(". ", ".\n"), Vector2(640, y), 500, 34 if last else 25, Ink.OCHRE if last else Ink.BONE, Ink.tall if last else Ink.plain)
			else:
				_draw_person(line, y)
	_draw_kept_shovel()
	_draw_ways()


## The colour of the ground so far down; it starts as the soil under the grass.
func _earth(deep: float) -> Color:
	var here := clampf((deep - 720.0) / (bottom - 720.0), 0.0, 1.0) * EARTH.size()
	var last: Color = Color.WHITE if here < 1.0 else EARTH[int(here) - 1]
	return last.lerp(EARTH[mini(int(here), EARTH.size() - 1)], fmod(here, 1.0))


func _draw_person(line: Dictionary, y: float) -> void:
	var person: Array = line.person
	if person[0] != "":
		Ink.write_middle(self, person[0], Vector2(640, y), 22, Ink.OCHRE)
		Ink.write_middle(self, person[1], Vector2(640, y + 48), Ink.fitting(person[1], 500, 46, Ink.tall), Ink.BONE, Ink.tall)
		Ink.write_middle(self, person[2], Vector2(640, y + 84), Ink.fitting(person[2], 510, 23), Ink.PALE)
	else:
		Ink.write_middle(self, person[1], Vector2(640, y + 10), 30, Ink.BONE, Ink.tall)
		Ink.write_middle(self, person[2], Vector2(640, y + 40), Ink.fitting(person[2], 510, 21), Ink.PALE)
	if person[3] in ["", "gerald"]:
		return
	var size := Ink.picture("x_gag_" + person[3]).get_size() / 2.0
	var middle := Vector2(158 if line.side == 0 else 1118, y + 40)
	if person[3] == "terrys":  # he does not fit into the picture
		middle = Vector2(1280 - size.x / 2.0, y + 90)
	_hollow(middle, size / 2.0 + Vector2(26, 24), line.y)
	var at := middle - size / 2.0
	var lean := 0.0
	match person[3]:
		"congo": lean = 0.02 * sin(clock * 5.0)
		"kevin": at.x += 22.0 * sin(clock * 0.35)
		"doug": lean = 0.03 * sin(clock * 9.0) * float(fmod(clock, 5.0) < 1.2)
		"dizzy": lean = 0.05 * sin(clock * 1.7)
	draw_set_transform(at + Vector2(size.x / 2.0, size.y), lean)
	Ink.draw(self, "x_gag_" + person[3], Vector2(-size.x / 2.0, -size.y))
	draw_set_transform(Vector2.ZERO)


## A hole in the earth with something in it.
func _hollow(middle: Vector2, reach: Vector2, number: float) -> void:
	var around := PackedVector2Array()
	for i in 24:
		var turn := i * TAU / 24.0
		var corner := pow(absf(cos(turn)), 4.0) + pow(absf(sin(turn)), 4.0)  # nearly a box
		around.append(middle + Vector2(cos(turn) * reach.x, sin(turn) * reach.y) / pow(corner, 0.25) * (1.0 + 0.035 * sin(i * 2.7 + number)))
	draw_colored_polygon(around, Color("4b3947"))
	around.append(around[0])
	draw_polyline(around, Ink.INK, 4.0, true)


## A passage right across, and somebody who happens to be using it.
func _draw_tunnel() -> void:
	var floor_y := tunnel - way
	if floor_y < -40.0 or floor_y > 1000.0:
		return
	var roof := PackedVector2Array()
	var ground := PackedVector2Array()
	for i in 41:
		var x := i * 32.0
		roof.append(Vector2(x, floor_y - 236.0 + 9.0 * sin(i * 1.3) + 6.0 * sin(i * 2.9)))
		ground.append(Vector2(x, floor_y + 4.0 * sin(i * 1.7)))
	var hole := roof.duplicate()
	for i in range(40, -1, -1):
		hole.append(ground[i])
	draw_colored_polygon(hole, Color("4b3947"))
	for i in 74:  # scratches along the roof and in the corners
		var at := Vector2(i * 17.6 + 6.0 * sin(i * 3.1), floor_y - 214.0 + 7.0 * sin(i * 1.9))
		draw_line(at, at + Vector2(-9, 16.0 + 26.0 * absf(sin(i * 0.23)) + 7.0 * sin(i * 5.3)), Color(Ink.INK, 0.75), 1.8, true)
	for x: float in [96.0, 1010.0]:  # somebody has propped it up
		for pen in [[Ink.INK, 26.0], [Color("8a5f43"), 19.0]]:
			draw_line(Vector2(x, floor_y - 226), Vector2(x + 6, floor_y), pen[0], pen[1], true)
			draw_line(Vector2(x - 62, floor_y - 215), Vector2(x + 66, floor_y - 219), pen[0], pen[1], true)
		for i in 3:
			draw_line(Vector2(x - 4 + i * 5, floor_y - 196 + i * 21), Vector2(x - 2 + i * 5, floor_y - 88 + i * 24), Color(Ink.INK, 0.7), 1.6, true)
	draw_polyline(roof, Ink.INK, 5.0, true)
	draw_polyline(ground, Ink.INK, 6.0, true)
	for i in 3:  # a plank over the shaft
		draw_line(Vector2(320, floor_y + 6 + i * 6), Vector2(960, floor_y + 7 + i * 6), [Ink.INK, Color("8a5f43"), Ink.INK][i], [7.0, 9.0, 3.0][i], true)
	var walked := (600.0 - floor_y) * 2.7
	var x := -130.0 + walked
	if x < 1420.0 and walked > 0.0:
		Ink.draw(self, "x_gerald_%d" % (int(walked / GERALD_STEP) % 8), Vector2(x - 105, floor_y - 210), 0.8)


## Two hooks and an outline, next to the last line.
func _draw_kept_shovel() -> void:
	var y := bottom - way
	if y < 1000.0:
		Ink.draw(self, "x_gag_hooks", Vector2(964, y - 150), 0.95)
