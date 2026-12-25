extends Control
## A career as earth: the lawn on top, below it a layer for every tenth grave, the oldest deepest, with whatever did it still in it.

const Ink := preload("res://ui/ink.gd")
const Ledger := preload("res://ledger.gd")
const Epitaphs := preload("res://ui/epitaphs.gd")
const Ending := preload("res://ui/ending.gd")
const Timelapse := preload("res://ui/timelapse.gd")
const Outfit := preload("res://ui/outfit.gd")

const SKY := 176.0  # down to the grass
const LOOSE := 92.0  # the earth of the graves since the last layer
const LAYER := 132.0
const THIN := 15.0  # for every further one nobody has written down
const LAST := 118.0
const NOTCH := 88.0  # one turn of the wheel
const SLOW := 420.0  # pixels a second, with a key held
const FAST := 1900.0
const YELLOW := Color("f2c46c")
const THINGS := {"geyser": "geyser_on", "eye": "eye_open", "cocoon": "cocoon", "gun": "gun", "pendulum": "pendulum", "horn": "horn", "seed": "seed", "host": "host_looks"}

var graves := 0
var bands: Array[Dictionary] = []  # {top, high, kind, from, to}
var way := 0.0  # how far down we are looking
var _to := 0.0
var _held := 0.0  # seconds
var _clock := 0.0
var _outfit: Array[String] = []
var _things := {}  # what is drawn has to be kept


func _init() -> void:
	clip_contents = true
	mouse_filter = MOUSE_FILTER_STOP
	texture_filter = TEXTURE_FILTER_LINEAR_WITH_MIPMAPS


func _ready() -> void:
	_outfit = Outfit.layers(JSON.parse_string(FileAccess.get_file_as_string("res://art/sprites.json")).characters)
	graves = Ledger.count("runs")
	bands = layers(graves, Ledger.layers)


## From the top down. Neighbours that nobody has written down are one band.
static func layers(dug: int, known: Dictionary) -> Array[Dictionary]:
	var list: Array[Dictionary] = [{"kind": "loose", "from": dug - dug % 10 + 1, "to": dug, "high": LOOSE if dug > 0 else LAST}]
	for tenth in range(dug - dug % 10, 0, -10):
		if known.has(str(tenth)):
			list.append({"kind": "known", "from": tenth, "to": tenth, "high": LAYER})
		elif list[-1].kind == "undated":
			list[-1].from = tenth - 9
			list[-1].high += THIN if list[-1].high < LAYER * 2.0 else 0.0
		else:
			list.append({"kind": "undated", "from": tenth - 9, "to": tenth, "high": LAYER})
	if dug > 0:
		list.append({"kind": "last", "from": 0, "to": 0, "high": LAST})
	var top := SKY
	for band in list:
		band.top = top
		top += band.high
	return list


func deepest() -> float:
	var more: float = bands[-1].top + bands[-1].high - size.y
	return more if more > 20.0 else 0.0  # so little is only bare earth


func scroll(by: float) -> void:
	_to = clampf(_to + by, 0.0, deepest())


## Up and down belong to the earth as long as there is more of it that way.
func takes(event: InputEvent) -> bool:
	return (event.is_action("ui_down") and _to < deepest()) or (event.is_action("ui_up") and _to > 0.0)


func _gui_input(event: InputEvent) -> void:
	if event is InputEventMouseMotion and event.button_mask & MOUSE_BUTTON_MASK_LEFT:
		scroll(-event.relative.y)
		way = _to


func _process(delta: float) -> void:
	_clock += delta
	if is_visible_in_tree():
		var held := Input.get_axis("ui_up", "ui_down")
		_held = _held + delta if held != 0.0 else 0.0
		scroll(held * delta * lerpf(SLOW, FAST, clampf((_held - 0.6) / 1.6, 0.0, 1.0)))
	way = lerpf(way, _to, 1.0 - exp(-delta * 16.0))
	queue_redraw()


func _draw() -> void:
	if way < SKY + 30.0:
		_draw_lawn(-way)
	for i in bands.size():
		var y: float = bands[i].top - way
		if y < size.y + 20.0 and y + bands[i].high > -20.0:
			_draw_earth(i, y)
	for i in bands.size():
		var y: float = bands[i].top - way
		if y < size.y + 60.0 and y + bands[i].high > -60.0:
			match bands[i].kind:
				"loose": _draw_loose(bands[i], y)
				"known": _draw_known(bands[i], y, i)
				"undated": _draw_undated(bands[i], y)
				"last": _draw_last(y)
	draw_rect(Rect2(Vector2.ZERO, size), Ink.INK, false, 6.0)
	if deepest() > 0.0:
		var high := maxf(size.y * size.y / (size.y + deepest()), 44.0)
		var x := size.x - 14.0
		draw_line(Vector2(x, 14), Vector2(x, size.y - 14), Color(Ink.INK, 0.55), 5.0, true)
		var y := lerpf(14.0, size.y - 14.0 - high, way / deepest())
		draw_line(Vector2(x, y), Vector2(x, y + high), Ink.INK, 11.0, true)
		draw_line(Vector2(x, y + 2), Vector2(x, y + high - 2), Ink.BONE, 6.0, true)


## The sky over the title, and whoever is still up there, in what he wears.
func _draw_lawn(y: float) -> void:
	var sky := Ink.picture("title_back")
	var part := Rect2(120, 70, 1040, 0)
	part.size.y = part.size.x * (SKY + 24.0) / size.x
	draw_texture_rect_region(sky, Rect2(0, y, size.x, SKY + 24.0), Rect2(part.position * sky.get_width() / 1280.0, part.size * sky.get_width() / 1280.0))
	Outfit.undertaker(self, _outfit, "idle", _clock, 1, Vector2(size.x * 0.72, y + SKY + 4.0), 0.5)


func _tint(i: int) -> Color:
	var colors := Timelapse.EARTH
	var here := float(i) / maxi(bands.size() - 1, 5) * (colors.size() - 1)
	return colors[int(here)].lerp(colors[mini(int(here) + 1, colors.size() - 1)], fmod(here, 1.0)) * Color("dcd4d8")


func _rim(i: int, x: float) -> float:
	return (6.0 * sin(x * 0.013 + i * 2.1) + 3.5 * sin(x * 0.041 + i) + 1.8 * sin(x * 0.097 + i * 3.0)) * (0.5 if i == 0 else 1.0)


## A layer reaches one screen down; the next one covers it.
func _draw_earth(i: int, y: float) -> void:
	var line := PackedVector2Array()
	for k in 33:
		var x := size.x * k / 32.0
		line.append(Vector2(x, y + _rim(i, x)))
	var around := line.duplicate()
	var end: float = y + bands[i].high + 40.0 if i < bands.size() - 1 else maxf(y + bands[i].high, size.y) + 10.0
	around.append_array([Vector2(size.x, end), Vector2(0, end)])
	var uv := PackedVector2Array()
	for at in around:
		uv.append(Vector2(at.x if i % 2 == 0 else size.x - at.x, clampf(at.y - y, 0.0, 700.0) + (i * 137) % 300) / Vector2(1280, 1020))
	draw_colored_polygon(around, _tint(i), uv, Ink.picture("x_dug_soil"))
	draw_polyline(line, Ink.INK, 4.0, true)
	for k in 46:
		var x := k * size.x / 45.0 + 4.0 * sin(k * 2.3)
		if i == 0:  # grass
			draw_line(Vector2(x, y + _rim(i, x) + 3.0), Vector2(x + 5.0 * sin(k * 1.7), y + _rim(i, x) - 8.0 - 7.0 * absf(sin(k * 4.1))), Color("4c5a33"), 3.5, true)
		draw_line(Vector2(x, y + _rim(i, x)), Vector2(x + 5.0 * sin(k * 1.7), y + _rim(i, x) + 9.0 + 6.0 * sin(k * 4.1)), Color(Ink.INK, 0.7), 1.8, true)


## The graves that are not a layer yet: a cross for each of them on the lawn.
func _draw_loose(band: Dictionary, y: float) -> void:
	if graves == 0:
		Ink.write_middle(self, "Nobody down here yet.", Vector2(size.x / 2.0, y + 56), 30, Ink.BONE, Ink.tall)
		Ink.write_middle(self, "Such a nice lawn.", Vector2(size.x / 2.0, y + 86), 22, YELLOW)
		return
	var some: int = graves % 10
	for k in some:
		var foot := Vector2(34.0 + k * 31.0 + 5.0 * sin(k * 2.7), y + 2.0)
		draw_set_transform(foot, 0.13 * sin(k * 3.9 + 1.0))
		var tall := 34.0 + 5.0 * sin(k * 1.9)
		for stroke in [[Ink.INK, 9.0, 1.5], [Color("a9886a"), 5.0, 0.0]]:
			draw_line(Vector2(0, 4), Vector2(0, -tall - stroke[2]), stroke[0], stroke[1], true)
			draw_line(Vector2(-10.0 - stroke[2], -tall * 0.66), Vector2(10.0 + stroke[2], -tall * 0.66), stroke[0], stroke[1], true)
	draw_set_transform(Vector2.ZERO)
	var text := "Fresh earth. Settles after ten." if some == 0 else "Grave %d, still loose" % graves if some == 1 else "Graves %d to %d, still loose" % [band.from, band.to]
	Ink.write_middle(self, text, Vector2(size.x / 2.0, y + 56), 24, Ink.BONE)


func _draw_known(band: Dictionary, y: float, i: int) -> void:
	var what: Dictionary = Ledger.layers[str(band.to)]
	var by: String = what.get("by", "")
	var won: bool = what.get("result", "") == "won"
	var words: Array = ["Came back up. The other one stayed."] if won else Epitaphs.KILLERS.get(by, ["Gave up. One boot stayed."])
	var left: bool = int(band.to) / 10 % 2 == 0
	var middle := Vector2(88.0 if left else size.x - 108.0, y + LAYER / 2.0 + 6.0)
	_draw_stuck(by, won, middle, i)
	var wide := size.x - 226.0
	var x := 186.0 if left else 26.0
	Ink.write(self, "Grave %d" % band.to, Vector2(x, y + 54), 32, Ink.BONE, Ink.tall)
	draw_multiline_string(Ink.plain, Vector2(x, y + 82), words[int(band.to) / 10 % words.size()], HORIZONTAL_ALIGNMENT_LEFT, wide, 22, -1, YELLOW)


func picture(by: String) -> Texture2D:
	if THINGS.has(by) and not _things.has(by):
		_things[by] = load("res://art/%s.png" % THINGS[by])
	return _things[by] if THINGS.has(by) else Ink.picture("drift_boot" if by == "" else "killer_" + Ending.ITS_MASTER.get(by, by))


## Up to the hips in the soil, a little crooked. Whoever was beaten there lies on his head.
func _draw_stuck(by: String, won: bool, middle: Vector2, i: int) -> void:
	var texture := picture(by)
	if texture == null:
		return
	var around := PackedVector2Array()
	for k in 40:
		var turn := k * TAU / 40.0
		around.append(middle + Vector2(cos(turn) * 76.0, sin(turn) * 56.0) * (1.0 + 0.05 * sin(turn * 3.0 + i * 2.0) + 0.025 * sin(turn * 7.0 + i)))
	draw_colored_polygon(around, Color("453442"))
	around.append(around[0])
	draw_polyline(around, Ink.INK, 3.0, true)
	var part := texture.get_size()
	part *= minf(140.0 / part.x, 124.0 / part.y)
	draw_set_transform(middle, 0.09 * sin(i * 2.6 + 0.5) + (PI if won else 0.0))
	draw_texture_rect(texture, Rect2(-part / 2.0, part), false, Color(0.92, 0.88, 0.9))
	draw_set_transform(Vector2.ZERO)
	for k in 7:  # earth that will not let go
		var at := middle + Vector2(-66.0 + k * 22.0, 47.0 + 6.0 * absf(k - 3.0) * -0.8 + 3.0 * sin(k * 2.0 + i))
		var clod := PackedVector2Array()
		for step in 12:
			clod.append(at + Vector2.from_angle(step * TAU / 12.0) * Vector2(16, 11) * (1.0 + 0.14 * sin(step * 1.7 + k + i)))
		draw_colored_polygon(clod, _tint(i) * Color("84727a"))
		clod.append(clod[0])
		draw_polyline(clod, Ink.INK, 2.2, true)


func _draw_undated(band: Dictionary, y: float) -> void:
	for k in range(1, int((band.high - LAYER) / THIN) + 1):  # one line for every further ten
		var line := PackedVector2Array()
		for step in 17:
			var x: float = size.x * step / 16.0
			line.append(Vector2(x, y + LAYER - 8.0 + k * THIN - 6.0 + _rim(k + 3, x) * 0.5))
		draw_polyline(line, Color(Ink.INK, 0.45), 2.0, true)
	Ink.write_middle(self, "Undated soil", Vector2(size.x / 2.0, y + 58), 32, Ink.BONE, Ink.tall)
	var text := "Graves %d to %d. Nobody wrote down who did it." % [band.from, band.to]
	Ink.write_middle(self, text, Vector2(size.x / 2.0 - 8.0, y + 88), Ink.fitting(text, size.x - 64.0, 22), YELLOW)


func _draw_last(y: float) -> void:
	Ink.write_middle(self, "Below this, nobody had started yet.", Vector2(size.x / 2.0, y + 56), 24, Ink.BONE)
	Ink.write_middle(self, "It was a very nice lawn.", Vector2(size.x / 2.0, y + 86), 22, YELLOW)
