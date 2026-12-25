extends "res://ui/reel.gd"
## How the game was made: down through the earth, a layer for every stage, with what was found in it. All quotes are Congo's
## own words, spelling included (making_of/timeline.md): leave them as they are. The pictures come from ui/source/dug.py.

const Outfit := preload("res://ui/outfit.gd")
const Ledger := preload("res://ledger.gd")
const Pages := preload("res://pages.gd")

const START := 3.8  # seconds above ground
const STAY := 3.05  # at every layer
const LOOK := 1.7  # at every torn page that has been found
const CUT := 0.8  # with the shovel, down to the next
const END := 5.0
const DEEP := 640.0  # pixels to a layer
const EARTH := [Color("d6b09c"), Color("c08f86"), Color("b492b2"), Color("9c9cb4"), Color("b0a878"), Color("b98a68")]  # from the top down

## Every find: picture, its middle, how wide, how crooked, and what the label says. `quote` at `at`; `said` is ours, not Congo's.
const LAYERS := [
	{"finds": [["hero", Vector2(352, 352), 640, -0.02, "concept art: Grim & Garden"], ["lantern", Vector2(996, 474), 430, 0.03, "concept art: The Last Lantern"]],
		"title": "Three ideas on the table", "at": Vector2(996, 178), "said": "The third, The Understudy, sent no picture."},
	{"finds": [["room", Vector2(860, 352), 760, 0.012, "19:56, the first test room"]],
		"quote": "Download it", "size": 52, "at": Vector2(240, 300), "said": "Circles on brown squares. It worked."},
	{"finds": [["maps", Vector2(424, 352), 760, -0.015, "20:44, two worlds from above"]],
		"quote": "not sectioned off rooms like it's some 1996 legend of Zelda game", "at": Vector2(1040, 252), "said": "An open world, then. A new one every time."},
	{"finds": [["squares", Vector2(860, 352), 760, 0.015, "21:28, trees to follow"]],
		"quote": "The world still looks made up of squares and we want to avoid that.", "at": Vector2(240, 238), "said": "No squares left. Some lollipops."},
	{"finds": [["storybook", Vector2(640, 268), 1000, -0.008, "21:36, one more for the middle"]],
		"quote": "Old is too jolly cartoony, new is too dark and creepy", "at": Vector2(640, 566), "wide": 900, "said": "So: the middle."},
	{"finds": [["nose", Vector2(420, 352), 750, -0.015, "21:43, before and after"]],
		"quote": "Also please shrink the characters nose a bit.", "at": Vector2(1040, 268), "said": "Shrunk: one (1) nose."},
	{"finds": [["gui_a", Vector2(940, 236), 560, 0.02, "22:07, mockup A", true], ["gui_b", Vector2(800, 466), 540, -0.025, "22:07, mockup B"]],
		"quote": "I can't say I love the GUI", "at": Vector2(236, 290), "wide": 300, "said": "Two new ones, mixed 70 to 30."},
	{"finds": [], "waves": true},
	{"finds": [["sheet", Vector2(860, 352), 700, 0.012, "23:02, a sprite sheet"]], "walks": true,
		"quote": "so it isn't like reading a sprite sheet wuucjly", "at": Vector2(240, 160), "said": "He walks now."},
	{"finds": [["pen", Vector2(196, 338), 276, -0.03, "the first try"], ["standing", Vector2(552, 338), 297, 0.02, "the second"]],
		"quote": "it definitely looks like it's drawn by a middle schooler", "at": Vector2(1014, 262), "said": "He has grown up since."},
	{"finds": [["itself", Vector2(860, 352), 760, -0.012, "this"]],
		"quote": "One last idea, I swear it.", "at": Vector2(240, 270), "said": "It was this one. More followed."},
	{"finds": [["gerald", Vector2(400, 350), 0, 0.0, "Gerald, with tea"]],
		"quote": "If we name Gerald in the credits we have to incorporate him", "at": Vector2(980, 256), "said": "He is somewhere in the garden. Knock first."},
	{"finds": [], "pages": true},
	{"finds": [["now", Vector2(396, 300), 680, -0.012, "the game, as it is now"]], "end": true},
]

var layer := -1  # -1: still above ground
var cut := 1.0  # how far the shovel has got with the way to this layer
var starts: Array[float] = []  # when the shovel sets out for each layer
var _finds := {}
var _torn := {}
var _outfit: Array[String] = []


func _ready() -> void:
	super()
	texture_filter = TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	for one in LAYERS:
		for find: Array in one.finds:
			for path in ["res://ui/dug/%s.jpg" % find[0], "res://ui/dug/%s.png" % find[0], "res://ui/pictures/%s.png" % find[0]]:
				if ResourceLoader.exists(path):
					_finds[find[0]] = load(path)
					break
	var at := START
	for one in LAYERS:
		starts.append(at)
		at += CUT + STAY + (LOOK * Ledger.pages.size() if one.has("pages") else 0.0)
	for id: String in Pages.PAGES:
		_torn[id] = load("res://ui/pages/%s.png" % id)
	_outfit = Outfit.layers(JSON.parse_string(FileAccess.get_file_as_string("res://art/sprites.json")).characters)


func lasts() -> float:
	return starts[-1] + CUT + END


func _process(delta: float) -> void:
	super(delta)
	var before := layer
	layer = starts.filter(func(at): return clock > at).size() - 1
	cut = clampf((clock - starts[layer]) / CUT, 0.0, 1.0) if layer >= 0 else 1.0
	if layer > before:
		Ink.sound("shovel_earth", randf_range(0.8, 0.95))


## Where a layer begins, counted from the top of the first screen.
func _top(i: int) -> float:
	return 680.0 + i * DEEP


func _draw() -> void:
	var slide := smoothstep(0.3, 1.0, cut)
	var way := 0.0 if layer < 0 else lerpf(maxf(0.0, _top(layer - 1) - 40.0) if layer > 0 else 0.0, _top(layer) - 40.0, slide)
	var jolt := 5.0 * sin(clock * 90.0) * clampf(1.0 - absf(cut - 0.3) / 0.12, 0.0, 1.0) if layer >= 0 else 0.0
	draw_set_transform(Vector2(0, jolt))
	if way < 720.0:
		_draw_surface(-way)
	for i in range(maxi(0, layer - 2), mini(LAYERS.size(), layer + 2)):
		_draw_earth(i, _top(i) - way)
	for i in range(maxi(0, layer - 2), layer + 1):
		if absf(_top(i) - way) < 720.0 and (i < layer or slide > 0.0):
			_draw_layer(i, Vector2(0, _top(i) - 40.0 - way + jolt), slide if i == layer else 1.0)
	if layer >= 0 and cut < 1.0:
		_draw_shovel(_top(layer) - way + jolt)
	draw_set_transform(Vector2.ZERO)
	_draw_ways()


## The title, before anybody hung planks on it. The turnip has not been dug up yet.
func _draw_surface(y: float) -> void:
	Ink.draw(self, "title_back", Vector2(0, y))
	Ink.draw(self, "open_grave", Vector2(870, 335 + y))
	Outfit.undertaker(self, _outfit, "scoop", clock, 2, Vector2(938, 392 + y), 0.82)
	_write("\"We are making a small game as a project to burn through some usage.\"", Vector2(318, 96 + y), 520, 38, Ink.INK)
	Ink.write_middle(self, "Congo, December 23. It got out of hand.", Vector2(318, 270 + y), 23, Ink.BLOOD)


func _tint(i: int) -> Color:
	var here := float(i) / (LAYERS.size() - 1) * (EARTH.size() - 1)
	return EARTH[int(here)].lerp(EARTH[mini(int(here) + 1, EARTH.size() - 1)], fmod(here, 1.0))


func _rim(i: int, x: float) -> float:
	return 9.0 * sin(x * 0.009 + i * 2.1) + 5.0 * sin(x * 0.031 + i) + 2.5 * sin(x * 0.083 + i * 3.0)


func _draw_earth(i: int, y: float) -> void:
	var around := PackedVector2Array()
	var uv := PackedVector2Array()
	for k in 65:
		var x := k * 20.0
		around.append(Vector2(x, y + _rim(i, x)))
	var line := around.duplicate()
	around.append_array([Vector2(1280, y + 720), Vector2(0, y + 720)])
	for at in around:
		uv.append(Vector2(at.x / 1280.0 if i % 2 == 0 else 1.0 - at.x / 1280.0, clampf((at.y - y) / 720.0, 0.0, 1.0)))
	draw_colored_polygon(around, _tint(i), uv, Ink.picture("x_dug_soil"))
	draw_polyline(line, Ink.INK, 5.0, true)
	for k in 90:
		var x := k * 14.3 + 5.0 * sin(k * 2.3)
		draw_line(Vector2(x, y + _rim(i, x)), Vector2(x + 7.0 * sin(k * 1.7), y + _rim(i, x) + 12.0 + 9.0 * sin(k * 4.1)), Color(Ink.INK, 0.8), 2.0, true)


func _draw_layer(i: int, at: Vector2, seen: float) -> void:
	var one: Dictionary = LAYERS[i]
	for find: Array in one.finds:
		_draw_find(find, at, lerpf(0.3, 1.0, seen), i)
	if one.has("quote"):
		var wide: float = one.get("wide", 400)
		var size: int = one.get("size", 36)
		var high := _write("\"" + one.quote + "\"", at + one.at, wide, size, Ink.BONE)
		Ink.write_column(self, one.said, at + one.at + Vector2(0, high + 14.0), maxf(wide - 20.0, 370.0), 23, Color("f2c46c"))
	elif one.has("title"):
		Ink.write_middle(self, one.title, at + one.at, 34, Ink.BONE, Ink.tall)
		Ink.write_middle(self, one.said, at + one.at + Vector2(0, 42), 23, Color("f2c46c"))
	if one.has("waves"):
		_draw_waves(at)
	if one.has("walks"):
		_draw_hollow(at + Vector2(240, 482), Vector2(138, 146), i)
		Outfit.undertaker(self, _outfit, "walk", clock, 1, at + Vector2(240, 604), 0.95)
	if one.has("pages"):
		_draw_pages(at)
	if one.has("end"):
		_draw_end(at)


func _write(text: String, at: Vector2, wide: float, size: int, color: Color) -> float:
	return Ink.write_column(self, text, at, wide, size, color)


## A print with a white edge, stuck in the soil a little crooked, with a paper label.
func _draw_find(find: Array, at: Vector2, light: float, i: int) -> void:
	var texture: Texture2D = _finds.get(find[0])
	if texture == null:
		return
	var middle: Vector2 = at + find[1]
	var tint := Color(light, light, light)
	var wide: float = find[2]
	if wide == 0.0:  # no print: the turnip himself
		_draw_hollow(middle, Vector2(270, 268), i)
		draw_set_transform(middle + Vector2(0, 236), 0.008 * sin(clock * 0.9), Vector2(1.0, 1.0 + 0.008 * sin(clock * 1.7)))
		draw_texture_rect(texture, Rect2(-184, -450, 368, 450), false, tint)
		_label(find[4], Vector2(0, 14))
		draw_set_transform(Vector2.ZERO)
		return
	var size := texture.get_size() * wide / texture.get_width()
	var box := Rect2(-size / 2.0, size)
	draw_set_transform(middle, find[3])
	draw_rect(box.grow(11).grow_individual(-8, -8, 8, 8), Color(Ink.INK, 0.55))
	draw_rect(box.grow(10), Ink.INK)
	var paper := box.grow(8)
	var piece := paper.size * minf(1080.0 / paper.size.x, 540.0 / paper.size.y)  # of the sheet, above its fold
	draw_texture_rect_region(Ink.picture("sheet"), paper, Rect2(Vector2(120 if middle.x < 400.0 else 860.0 - piece.x, 110), piece), tint)
	draw_texture_rect(texture, box, false, tint)
	for k in 3:  # earth that will not let go of it
		var corner: Vector2 = [Vector2(box.end.x, box.position.y), box.end, Vector2(box.position.x, box.end.y)][k]
		var clod := PackedVector2Array()
		for step in 24:
			var turn := step * TAU / 24.0
			clod.append(corner + Vector2.from_angle(turn) * Vector2(27, 17) * (1.0 + 0.16 * sin(turn * 3.0 + k * 2.0 + i) + 0.07 * sin(turn * 7.0 + i)))
		draw_colored_polygon(clod, _tint(i) * Color("84727a") * tint)
		clod.append(clod[0])
		draw_polyline(clod, Ink.INK, 3.0, true)
	_label(find[4], Vector2(0, box.position.y if find.size() > 5 else box.end.y + 8.0))
	draw_set_transform(Vector2.ZERO)


## Its middle at `at`, under the transform of what it belongs to.
func _label(text: String, at: Vector2) -> void:
	var wide := Ink.width(text, 22) + 54.0
	Ink.strip(self, "label_plain" if text.length() % 2 == 0 else "label_plain_2", Rect2(at.x - wide / 2.0, at.y - 21.0, wide, 44), 26)
	Ink.write_middle(self, text, at + Vector2(-2, 8), 22)


func _draw_hollow(middle: Vector2, reach: Vector2, number: int) -> void:
	var around := PackedVector2Array()
	for i in 72:
		var turn := i * TAU / 72.0
		var corner := pow(absf(cos(turn)), 3.0) + pow(absf(sin(turn)), 3.0)
		around.append(middle + Vector2(cos(turn) * reach.x, sin(turn) * reach.y) / pow(corner, 0.33) * (1.0 + 0.02 * sin(turn * 5.0 + number) + 0.012 * sin(turn * 11.0 + number * 2)))
	draw_colored_polygon(around, Color("453442"))
	around.append(around[0])
	draw_polyline(around, Ink.INK, 4.0, true)


## The one stage that cannot be seen: the music, before and after.
func _draw_waves(at: Vector2) -> void:
	for k in 2:
		var y := at.y + 214.0 + k * 262.0
		_draw_hollow(Vector2(840, y), Vector2(390, 104), k)
		var line := PackedVector2Array()
		for i in 261:
			var x := i * 2.75
			var part := x / 717.0
			var turn := x * 0.034 - clock * 3.4
			var high := sin(turn) + 0.45 * sin(turn * 2.0 + 0.6)
			if k == 0:  # eight steps, all corners
				high = roundf(sin(floorf(turn * 2.6) / 2.6) * 2.0) / 2.0 + (0.5 if int(floorf(turn * 1.3)) % 3 == 0 else 0.0)
			line.append(Vector2(482.0 + x, y - high * 50.0 * minf(1.0, minf(part, 1.0 - part) * 9.0)))
		draw_polyline(line, Ink.INK, 13.0, true)
		draw_polyline(line, Color("cf5a34") if k == 0 else Ink.OCHRE, 6.0, true)
		draw_set_transform(Vector2(840, y + 100))
		_label("before" if k == 0 else "after", Vector2.ZERO)
		draw_set_transform(Vector2.ZERO)
	_write("\"it almost sounds like an 8 bit track?\"", at + Vector2(240, 190), 380, 36, Ink.BONE)
	_write("\"new soundtrack is amazing\"", at + Vector2(240, 456), 380, 36, Ink.BONE)


## All of them on one wall: holes where one is missing. Each of the others comes forward once.
func _draw_pages(at: Vector2) -> void:
	var have: int = Ledger.pages.size()
	var all: int = Pages.PAGES.size()
	Ink.poster(self, "Torn pages", at + Vector2(640, 92), 50, Ink.BONE, true)
	var text := "None of %d yet. They lie where the wall only looks solid." % all if have == 0 else "%d of %d. The rest lie where the wall only looks solid." % [have, all]
	if have == all:
		text = "All %d. Somebody has looked behind every wall." % all
	Ink.write_middle(self, text, at + Vector2(640, 132), 24, Color("f2c46c"))
	var since := clock - starts[LAYERS.size() - 2] - CUT - 1.0
	var turn := floori(since / LOOK)  # which of the found ones is in front
	var shown := smoothstep(0.0, 0.22, fposmod(since, LOOK) / LOOK) * smoothstep(1.0, 0.86, fposmod(since, LOOK) / LOOK) if turn >= 0 and turn < have else 0.0
	var front := []
	var found := 0
	for i in all:
		var id: String = Pages.PAGES.keys()[i]
		var texture: Texture2D = _torn[id]
		var middle := at + Vector2(165 + (i % 6) * 190, 274 + (i / 6) * 208)
		var size := texture.get_size() * minf(172.0 / texture.get_width(), 178.0 / texture.get_height())
		var crooked := 0.07 * sin(i * 2.4 + 0.8)
		if id not in Ledger.pages:
			draw_set_transform(middle, crooked)
			draw_texture_rect(texture, Rect2(-size / 2.0, size), false, Color(0, 0, 0, 0.42))
			Ink.write_middle(self, "?", Vector2(0, 13), 38, Color(Ink.BONE, 0.45), Ink.tall)
			continue
		if found == turn and shown > 0.0:
			front = [id, middle, size, crooked]
		else:
			_draw_page(texture, middle, size, crooked, lerpf(1.0, 0.55, shown))
		found += 1
	if not front.is_empty():
		var texture: Texture2D = _torn[front[0]]
		var large := texture.get_size() * minf(860.0 / texture.get_width(), 440.0 / texture.get_height())
		_draw_page(texture, front[1].lerp(at + Vector2(640, 374), shown), front[2].lerp(large, shown), front[3] * (1.0 - shown), 1.0)
		if shown > 0.6:
			draw_set_transform(at + Vector2(640, 616))
			_label(Pages.PAGES[front[0]], Vector2.ZERO)
	draw_set_transform(Vector2.ZERO)


func _draw_page(texture: Texture2D, middle: Vector2, size: Vector2, crooked: float, light: float) -> void:
	draw_set_transform(middle + Vector2(5, 7), crooked)
	draw_texture_rect(texture, Rect2(-size / 2.0, size), false, Color(0, 0, 0, 0.5))
	draw_set_transform(middle, crooked)
	draw_texture_rect(texture, Rect2(-size / 2.0, size), false, Color(light, light, light))


func _draw_end(at: Vector2) -> void:
	var breath := sin(clock * 0.9)
	draw_set_transform(at + Vector2(1030, 620), 0.0, Vector2(1.0 + breath * 0.008, 1.0 - breath * 0.012) * 0.98)
	Ink.draw(self, "sleeper", Vector2(-200, -340))
	if fmod(clock, 5.0) > 3.4:
		Ink.draw(self, "sleeper_eyes", Vector2(-200, -340))
	Ink.draw(self, "sleeper_leaves", Vector2(-8, -440))
	draw_set_transform(at + Vector2(1034, 328 - breath * 3.5), -0.13)
	Ink.draw(self, "x_gerald_bowler", Vector2(-55, -62), 1.2)
	draw_set_transform(Vector2.ZERO)
	Ink.poster(self, "You are here.", at + Vector2(396, 588), 46, Ink.BONE, true)
	Ink.write_middle(self, "Mind the turnip.", at + Vector2(396, 636), 32, Color("f2c46c"))


## It comes down, bites into the next layer and stays in it while we go past. Earth flies.
func _draw_shovel(ground: float) -> void:
	var picture := Ink.picture("x_shovel")
	var size := picture.get_size() * 0.72
	var x := 640.0
	var bite := ease(clampf(cut / 0.3, 0.0, 1.0), 2.6)
	var deep := lerpf(-700.0, 74.0, bite)  # how far the tip is below the ground
	var shown := size.y - maxf(0.0, deep - _rim(layer, x))
	draw_set_transform(Vector2(x, ground + _rim(layer, x)), 0.02)
	draw_texture_rect_region(picture, Rect2(-size.x / 2.0, -shown if deep > 0.0 else deep - size.y, size.x, shown), Rect2(0, 0, picture.get_width(), shown / 0.72))
	draw_set_transform(Vector2.ZERO)
	var age := (cut - 0.28) * CUT
	if age <= 0.0:
		return
	for i in 34:
		var speed := Vector2((330.0 + 160.0 * sin(i * 3.7)) * sin(i * 2.39), -420.0 - 260.0 * absf(sin(i * 1.3)))
		var at := Vector2(x + 40.0 * sin(i * 2.39), ground) + speed * age + Vector2(0, 1100.0 * age * age)
		var clod := PackedVector2Array()
		for turn in 6:
			clod.append(at + Vector2.from_angle(turn * TAU / 6.0 + i + age * 6.0) * (5.0 + 7.0 * absf(sin(i * 5.1))) * (1.0 + 0.25 * sin(turn * 2.0 + i)))
		draw_colored_polygon(clod, _tint(layer) * Color("84727a"))
		clod.append(clod[0])
		draw_polyline(clod, Ink.INK, 2.5, true)
