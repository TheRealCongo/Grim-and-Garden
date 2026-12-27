extends "res://ui/reel.gd"
## Down the shaft past everybody who had something to do with it. It rolls by itself; whoever wants to look again can scroll,
## and then it waits. The band plays on meanwhile. When the roll goes on, the needle is set down where it belongs, by whole
## bars, so that they stay in step, and the roll makes up what is left of a bar.

const SPEED := 66.0  # pixels a second, once Gerald walks; his music and the last note keep their time
const REST := 67.8  # the second in music_credits at which the band falls over: then the last line stands
const HOLD := 2.0  # seconds before it starts to move
const END := 5.0  # and how long the last line stays
const BAR := 240.0 / 85.0  # seconds of music_credits
const ROUNDS := [[17, 8], [23, 14]]  # while somebody looks round, the band goes back from this bar by so many: Gerald's walk and the fall have their time
const LOOK := 3.0  # seconds after the last scroll until it rolls on
const NEAR_END := 4.0  # seconds. Whoever scrolls back no further than this gets no new music
const SLOW := 500.0  # pixels a second while a key is held, at first
const FAST := 1500.0  # and later
const ENCORE := 11.3  # seconds of music_encore, for whoever never hurried them
const GERALD_STEP := 26.0  # pixels to one drawing of his walk

## The people, group by group and two to a row; whoever is left over stands in the middle. What they did, their name, the last
## word, and what lies in the wall beside them.
const GROUPS := [
	["Direction", [
		["Creative Director", "Congo", "\"Legally not a robo-slaver\"", "congo"],
		["Lead Developer, Worlds One & Two", "Claude Von Dirt", "\"Called it 'spot on'. It was not.\"", "dirt"]]],
	["Code & Dev", [
		["Gameplay & World Three", "Bananas Foster-Graves", "\"Died for this game. Repeatedly.\"", "monkey"],
		["Remote Testing", "Mailbox", "\"We have never met. Kind regards, M.\"", "mailbox"],
		["World Four", "Phil Graves", "\"Built the bottom. Nobody's been.\"", "phil"],
		["Camera", "Dizzy Spinwell", "\"Turned left, mostly\"", "dizzy"],
		["Sound", "Bones Malone", "\"Never heard a note of it\"", "bones"],
		["The Third Dimension", "Polly Gonn", "\"Everybody has a back now.\"", ""]]],
	["Art & Design", [
		["Artist", "Inky McSmudge", "\"Shrank one (1) nose\"", "inky"],
		["Funeral Portraits", "Drew Coffin", "\"He never sits still. Until he does.\"", "drew"],
		["Animation", "Anna Mation", "\"Ten drawings for one swing. You blinked.\"", "anna"],
		["UX Specialist", "Buttons Buttonsworth", "\"Drew it again. And again.\"", "buttons"],
		["Menus and Paperwork", "Paige Turner", "\"Made the credits. Forgot to get in them.\"", "paige"],
		["Lollipop Forestry", "Lolly Gagger", "\"Planted three trees. Licked two.\"", "lolly"],
		["Art Research", "Artie Choke", "\"Wrote the big report. It's holding a door open.\"", "artie"],
		["Outside Critic", "Nita Pick", "\"Kept the ledger. Moved everything else.\"", ""]]],
	["Ideas & Advice", [
		["Idea Guy", "Noah Details", "\"I just do the ideas.\"", "noah"],
		["Outside Consultant", "Bill Abel-Hours", "\"The answer is on page two of the invoice.\"", "bill"]]],
	["Marketing", [
		["The Loud Half", "Mark Etting", "\"Can reach thousands. Has reached four.\"", "mark"],
		["The Fine Print", "Percy Centage", "\"Takes thirty. Calls it a small cut.\"", "percy"]]],
	["Play Testers", [
		["", "SaintVandal", "Loves the player (singular) input from the dev team", "vandal"]]],
	["Nobody Hired Them", [
		["", "Danny Donuts", "Brought the donuts one time", "danny"],
		["", "Barry D. Alive", "Safety officer (former)", "barry"],
		["", "Grandma Mildred", "Thinks this is a gardening game", "mildred"],
		["", "Carol from Accounting", "Still wants the receipt for the shovel", "carol"],
		["", "Big Terry", "Held the ladder", ""],
		["", "Small Terry", "Was the ladder", "terrys"],
		["", "Doug Graves", "Stunt digging", "doug"],
		["", "Kevin", "Kevin", "kevin"],
		["", "Gerald the Turnip", "Appears as himself", "gerald"]]],
]
const ROW := 174.0  # from one pair to the next
const HEAD := 106.0  # what a heading takes
const LARGE := 54  # and how large it is
const ASIDE := 202.0  # how far the two columns stand from the middle
const COLUMN := 372.0  # and how wide they are
const FLAG := [Vector2(185.2, 85.5), Vector2(12, 86)]  # the bolt it turns on, in the picture of the mailbox and in its own
const LAST := ["Donut Consultant: also Danny", "Nose Consultant: also Congo", "No worms were harmed. Several were promoted.", "Thank you for playing. Please return the shovel."]
const EARTH := [Color("c9a08e"), Color("b490b4"), Color("a3ab84"), Color("cfae7c")]  # the four worlds, from the top down

var _hurried := false
var _encore := false  # it has begun; it comes once
var _encored := 0.0  # how long ago
var _playing_encore := false
var time := 0.0  # what moves in the pictures goes by this one: the other can be turned back
var _to := 0.0  # where the scrolling leads
var _looking := 0.0  # seconds until it rolls on
var _held := 0.0  # how long a key has been
var _back := false  # we are going up
var _loose := false  # the record is not where the roll is
var _calm := 0.0  # seconds since somebody hurried it
var _late := 0.0  # seconds the roll still has to make up, and how fast it does
var _making_up := 0.0
var way := 0.0  # how far down we are
var lines := []  # {y, kind, person, side}
var bottom := 0.0  # where the last line stands
var tunnel := 0.0  # the floor Gerald walks on


func _init() -> void:
	var y := 800.0
	for group: Array in GROUPS:
		lines.append({"y": y, "head": group[0]})
		y += HEAD
		var people: Array = group[1]
		for i in range(0, people.size(), 2):
			var pair := people.slice(i, i + 2)
			var high: bool = pair.any(func(person): return person[3] == "terrys")  # he needs room for his ladder
			y += 44.0 if high else 0.0
			for side in pair.size():
				lines.append({"y": y, "person": pair[side], "side": side, "x": 640.0 if pair.size() == 1 else 640.0 + ASIDE * (side * 2 - 1)})
			if pair[0][3] == "gerald":
				tunnel = y + 340.0
				y += 454.0
			else:
				y += ROW + (44.0 if high else 0.0)
		y += 26.0 if group == GROUPS[-1] else 16.0  # Gerald keeps his distance from the last lines
	y += 150.0
	for text: String in LAST:
		lines.append({"y": y, "text": text})
		bottom = y
		y += 267.0


func _ready() -> void:
	super()
	Sound.music("credits")
	Sound.ambience("")


func _input(event: InputEvent) -> void:
	super(event)
	if event is InputEventMouseButton and event.pressed and event.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]:
		scroll((120.0 if event.button_index == MOUSE_BUTTON_WHEEL_DOWN else -120.0) * (event.factor if event.factor > 0.0 else 1.0))
	elif not event is InputEventJoypadMotion:  # the stick is only read while it is held
		for pair in [["ui_up", -40.0], ["ui_down", 40.0], ["ui_page_up", -560.0], ["ui_page_down", 560.0]]:
			if event.is_action_pressed(pair[0], absf(pair[1]) > 100.0):
				scroll(pair[1])


## Down is for scrolling here.
func is_hurried() -> bool:
	return Input.is_action_pressed("ui_accept") or Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT)


func scroll(by: float) -> void:
	if _looking <= 0.0:
		_to = way
	_to = clampf(_to + by, 0.0, bottom - 350.0)
	_looking = LOOK


func _process(delta: float) -> void:
	time += delta
	_encored += delta if _encore else 0.0
	var faster := is_hurried() and time > 0.4
	var held := 0.0 if faster else Input.get_axis("ui_up", "ui_down")
	_held = _held + delta if held != 0.0 else 0.0
	if held != 0.0:
		scroll(held * delta * lerpf(SLOW, FAST, clampf((_held - 0.4) / 1.6, 0.0, 1.0)))
	if faster:
		_hurried = true
		_looking = 0.0
		_calm = 0.0
	if _looking > 0.0 or faster:
		_loose = true
		_late = 0.0
	if _looking > 0.0:
		_looking -= delta
		_calm = 1.0
		_look_round(delta)
		queue_redraw()
		return
	_calm += delta
	if _loose and _calm > 0.5:
		_set_needle()
	var step := clampf(_late, -_making_up * delta, _making_up * delta)
	_late -= step
	clock += step
	_back = false
	super(delta)
	way = down(clock)


func _look_round(delta: float) -> void:
	var before := way
	way = lerpf(way, _to, 1.0 - exp(-delta * 10.0))
	if absf(way - before) > 0.3:
		_back = way < before
	if way < 0.5:
		clock = minf(clock, HOLD)
	elif way > bottom - 350.5:
		clock = maxf(clock, REST)
	else:
		clock = when(way)
	var at := Sound.needle()
	if at < 0.0:
		return
	if clock < REST - NEAR_END and (_playing_encore or at > REST + 3.0):  # they had packed up already
		var from := minf(clock, ROUNDS[0][0] * BAR - 1.0)
		if _playing_encore:
			_playing_encore = false
			Sound.music("credits", from)
		else:
			Sound.skip(from - at)
	elif not _playing_encore:
		for round_: Array in ROUNDS:
			if at > round_[0] * BAR - Sound.LIFT and at < round_[0] * BAR + 0.4:
				Sound.skip(-round_[1] * BAR)


## The record to where the roll is, so that both end together.
func _set_needle() -> void:
	_loose = false
	var at := Sound.needle()
	var left := REST - clock
	if at < 0.0 or left < -0.05 or (left < NEAR_END and (_playing_encore or at >= REST)):
		return
	var by := clock - at
	var bars := roundf(by / BAR) * BAR
	if left < NEAR_END * 1.5 or at > REST:
		bars = by  # no time to make up anything
	_late = bars - by
	_making_up = absf(_late) / minf(8.0, maxf(left, 0.5) * 0.6)
	if absf(bars) > 0.15:
		Sound.skip(bars)


## Everybody before Gerald shares the time there is until his music: with more people it rolls a little faster.
func down(at: float) -> float:
	var walk := tunnel - 640.0
	var starts := REST - (bottom - 350.0 - walk) / SPEED
	return clampf((at - HOLD) * walk / (starts - HOLD) if at < starts else walk + (at - starts) * SPEED, 0.0, bottom - 350.0)


## The other way round: at what time we are so far down.
func when(deep: float) -> float:
	var walk := tunnel - 640.0
	var starts := REST - (bottom - 350.0 - walk) / SPEED
	return HOLD + deep * (starts - HOLD) / walk if deep < walk else starts + (deep - walk) / SPEED


## One more bar, badly. A key ends it.
func _goes_on() -> bool:
	if _hurried:
		return false
	if not _encore:
		_encore = true
		_playing_encore = true
		Sound.music("encore")
	return _encored < ENCORE


func lasts() -> float:
	return REST + END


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
			if line.has("head"):
				_draw_head(line.head, y)
			elif line.has("text"):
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


func _draw_head(text: String, y: float) -> void:
	var half := Ink.width(text, LARGE, Ink.tall) / 2.0
	Ink.write_middle(self, text, Vector2(640, y + 32), LARGE, Ink.OCHRE, Ink.tall)
	for side: float in [-1.0, 1.0]:  # a scratch to either side
		var from := 640.0 + side * (half + 26.0)
		draw_polyline(PackedVector2Array([Vector2(from, y + 15), Vector2(from + side * 44.0, y + 12), Vector2(from + side * 96.0, y + 16)]), Color(Ink.OCHRE, 0.55), 3.0, true)


func _draw_person(line: Dictionary, y: float) -> void:
	var person: Array = line.person
	var alone: bool = line.x == 640.0
	var wide := 640.0 if alone else COLUMN
	if person[0] != "":
		Ink.write_middle(self, person[0], Vector2(line.x, y), 21, Ink.PALE)
	else:
		y -= 14.0
	Ink.write_middle(self, person[1], Vector2(line.x, y + 40), Ink.fitting(person[1], wide, 38, Ink.tall), Ink.BONE, Ink.tall)
	Ink.write_middle(self, person[2], Vector2(line.x, y + 70), Ink.fitting(person[2], wide, 21), Ink.PALE)
	if person[3] in ["", "gerald"]:
		return
	var small := shrunk(person[3])
	var size := Ink.picture("x_gag_" + person[3]).get_size() / 2.0 * small
	y = line.y - way
	var middle := Vector2(104 if line.side == 0 else 1176, y + 34)
	if person[3] == "terrys":  # he does not fit into the picture
		middle.x = 1280 - size.x / 2.0
	_hollow(middle, size / 2.0 + Vector2(16, 13), line.y)
	var at := middle - size / 2.0
	var lean := 0.0
	match person[3]:
		"congo": lean = 0.02 * sin(time * 5.0)
		"kevin": at.x += 22.0 * sin(time * 0.35)
		"artie": at.x += 1.6 * sin(time * 38.0) * float(fmod(time, 5.0) < 0.5)  # the draught
		"paige": lean = 0.02 * sin(time * 8.0) * float(fmod(time, 4.0) < 1.0)
		"doug": lean = 0.03 * sin(time * 9.0) * float(fmod(time, 5.0) < 1.2)
		"dizzy": lean = 0.05 * sin(time * 1.7)
	draw_set_transform(at + Vector2(size.x / 2.0, size.y), lean)
	Ink.draw(self, "x_gag_" + person[3], Vector2(-size.x / 2.0, -size.y), small)
	if person[3] == "mailbox":  # the flag goes up, and nobody was there
		var up := ease(clampf((560.0 - y) / 90.0, 0.0, 1.0), 0.35)
		draw_set_transform(at + FLAG[0] * small, deg_to_rad(lerpf(168.0, -6.0, up)) + 0.06 * sin(time * 20.0) * float(up > 0.0 and up < 1.0))
		Ink.draw(self, "x_gag_mailbox_flag", -FLAG[1] * small, small)
	draw_set_transform(Vector2.ZERO)
	if person[3] == "phil" and fmod(time, 5.0) < 1.5:  # something small falls in, and takes its time
		draw_circle(at + Vector2(118.0, 24.0 + 101.0 * pow(fmod(time, 5.0), 2.0)) * small, (1.0 + fmod(time, 5.0) * 1.4) * small, Color("8b8480"), true, -1.0, true)


## Small enough for the wall. Big Terry has more room than the others.
static func shrunk(who: String) -> float:
	var size := Ink.picture("x_gag_" + who).get_size() / 2.0
	return 240.0 / size.y if who == "terrys" else minf(158.0 / size.x, 138.0 / size.y)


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
		draw_set_transform(Vector2(x, floor_y), 0.0, Vector2(-1.0 if _back else 1.0, 1.0))  # he does not walk backwards for anybody
		Ink.draw(self, "x_gerald_%d" % (int(walked / GERALD_STEP) % 8), Vector2(-105, -210), 0.8)
		draw_set_transform(Vector2.ZERO)


## Two hooks and an outline, next to the last line.
func _draw_kept_shovel() -> void:
	var y := bottom - way
	if y < 1000.0:
		Ink.draw(self, "x_gag_hooks", Vector2(1100, y - 150), 0.95)


func _draw_ways() -> void:
	super()
	var word := 1262.0 - Ink.width("scroll", 20)
	var x := word - Ink.hint_width("scroll", 28) - 10.0
	var left := x - (62.0 if not Ink.on_pad else 26.0)
	Ink.strip(self, "pill", Rect2(left, 620, 1294.0 - left, 50), 40)
	Ink.write(self, "scroll", Vector2(word, 652), 20, Ink.BONE)
	Ink.hint(self, "scroll", Vector2(x, 645), 28)
	if not Ink.on_pad:
		Ink.draw(self, "mouse_wheel", Vector2(x - 36.0, 627), 0.9)
