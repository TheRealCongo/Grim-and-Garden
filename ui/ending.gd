extends Control
## You are dead, or have given up: a cut through the ground with you in it, whoever did it on top, the last word on the
## stone and the numbers in the paper. Things arrive one after the other; any key hurries them along.

signal bench
signal dig  # at once
signal again  # after choosing how hard
signal leave

const Ink := preload("res://ui/ink.gd")
const Ledger := preload("res://ledger.gd")
const Outfit := preload("res://ui/outfit.gd")
const Plank := preload("res://ui/plank.gd")

const ALL_THERE := 2.0  # seconds until everything has arrived
const STONE := Transform2D(0.087, Vector2(331, 200))  # where the writing goes; it leans with the stone
const PAGE := Vector2(894, 6)
const LARGE := {"suet": 0.92, "dampley": 0.92, "delve": 0.97, "widow": 0.87, "duke": 0.84, "morell": 0.8, "count": 0.8, "butler": 0.84, "sergeant": 0.94, "pallbearer": 0.98, "tailcoat": 0.92, "beetle": 1.1, "hog": 1.2, "turnip": 1.08}  # some have to stand a little further off, some a little closer
const ITS_MASTER := {"geyser": "puffer", "eye": "crow", "wire": "needler", "cocoon": "briarling", "loom": "needler", "gun": "mortar", "horn": "morell", "beam": "private", "seed": "crow", "roof": "mole", "pendulum": "butler", "host": "tailcoat", "": "crow"}  # a thing cannot be pleased, so somebody else is
const TAKING_ROOT := [[Vector2(402, 608), 0.95, 0.9, 0.0], [Vector2(283, 599), 0.55, 1.35, 0.0], [Vector2(600, 616), 0.8, 1.1, 0.0]]  # place, size, when, turn
const LOOKING_IN := [[Vector2(236, 398), 0.95, 1.1, 2.9], [Vector2(480, 396), 1.25, 0.9, 3.3], [Vector2(650, 397), 0.8, 1.35, 2.95]]  # worms, from the roof
const RAIN := 90

const COLUMN := Vector2(300, 70)  # the room for a headline of more than one line

var run: Dictionary  # what hud.gd knows: gave_up, killer, line, number, difficulty, seeds, headline, facts [[what, how much]], hook, family, spend
var planks: Array[Plank] = []
var clock := 0.0
var _counted := 0
var _landed := false
var _page_size := 1.0


func _init(the_run: Dictionary) -> void:
	run = the_run
	_add_planks()


func _add_planks() -> void:
	if run.get("daily", "") != "":
		_add("Title", Rect2(978, 550, 250, 72), -0.015, leave.emit)
		return
	_add("Potting Bench", Rect2(970, 518, 280, 60), -0.02, bench.emit)
	_add("Dig again", Rect2(978, 582, 250, 60), 0.015, again.emit)
	_add("Title", Rect2(994, 646, 210, 60), -0.015, leave.emit)


func _add(text: String, box: Rect2, lean: float, does: Callable, below := "") -> void:
	var plank := Plank.new(text, box, lean)
	plank.below = below
	plank.pressed.connect(does)
	add_child(plank)
	planks.append(plank)


func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	modulate.a = 0.0
	create_tween().tween_property(self, "modulate:a", 1.0, 0.3)
	planks[0 if run.get("spend", true) or planks.size() == 1 else 1].grab_focus()


func _input(event: InputEvent) -> void:
	Ink.notice(event)
	if event.is_pressed() and not event.is_echo() and not event is InputEventMouseMotion:
		clock = maxf(clock, ALL_THERE)
	if event.is_action_pressed("restart") and not event.is_action_pressed("ui_accept"):
		get_viewport().set_input_as_handled()
		dig.emit()


func _process(delta: float) -> void:
	clock += delta
	if clock > 0.45 and not _landed:
		_landed = true
		Ink.sound("wax_seal", 0.8)
	var counted := int(run.seeds * _part(1.0, 0.8))
	if counted > _counted and clock < ALL_THERE + 0.1:
		Ink.sound("seed_count")
	_counted = counted
	queue_redraw()


## 0 before `from`, 1 when it has arrived.
func _part(from: float, takes := 0.35) -> float:
	return clampf((clock - from) / takes, 0.0, 1.0)


func _draw() -> void:
	Ink.draw(self, "lost_back", Vector2.ZERO)
	_draw_rain()
	Ink.draw(self, "stone", Vector2(130, 8 - 380.0 * (1.0 - ease(_part(0.15, 0.3), 3.0))))
	if _landed:
		_draw_epitaph(_part(0.45, 0.25))
	_draw_killer(_part(0.75, 0.4))
	for i in 2:
		Ink.draw(self, "mist", Vector2(-90 + 120.0 * sin(clock * (0.13 + i * 0.05) + i * 2.0) + i * 420.0, 292 + i * 6), 1.0, Color(1, 1, 1, 0.8))
	Outfit.lying(self, Ledger.wearing, run.gave_up, Vector2(24, 380), 1.15)
	_draw_sprouts()
	_draw_page()


func _draw_rain() -> void:
	for i in RAIN:
		var fall := fmod(clock * (0.8 + 0.4 * fmod(i * 0.37, 1.0)) + i * 0.618, 1.0)
		var at := Vector2(fmod(i * 173.3, 1340.0) - 60.0 * fall, fall * 372.0 - 20.0)
		draw_line(at, at + Vector2(-3, 17), Color(0.78, 0.77, 0.88, 0.45), 1.5, true)


func _draw_epitaph(shown: float) -> void:
	draw_set_transform_matrix(STONE)
	var here := "Here lies " + Ledger.name_or_not()
	Ink.write_middle(self, here, Vector2(-9, -52), Ink.fitting(here, 206, 22), Color(Ink.INK, shown * 0.95))
	var line := in_lines(run.line)
	var size := epitaph_size(line)
	var high := Ink.tall.get_multiline_string_size(line, HORIZONTAL_ALIGNMENT_CENTER, 216, size).y
	var top := 42.0 - high / 2.0 + size * 0.8
	Ink.write_column(self, line, Vector2(-6.5, top + 2.0), 216, size, Color(1, 1, 1, shown * 0.45), Ink.tall)  # cut into the stone
	Ink.write_column(self, line, Vector2(-8, top), 216, size, Color("2c2438", shown), Ink.tall)
	draw_set_transform(Vector2.ZERO)


## Every sentence begins on a line of its own.
static func in_lines(line: String) -> String:
	return line.replace(". ", ".\n").replace("? ", "?\n").replace("! ", "!\n")


## As large as the stone allows.
static func epitaph_size(line: String) -> int:
	var size := 44
	while size > 20 and (Ink.tall.get_multiline_string_size(line, HORIZONTAL_ALIGNMENT_CENTER, 216, size).y > 158.0 or _longest(line, size) > 210.0):
		size -= 1
	return size


static func _longest(line: String, size: int) -> float:
	var wide := 0.0
	for word in line.replace("\n", " ").split(" "):
		wide = maxf(wide, Ink.width(word, size, Ink.tall))
	return wide


## Jumps up behind the stone, and cannot stand still for joy.
func _draw_killer(shown: float) -> void:
	var who: String = ITS_MASTER.get(run.killer, run.killer)
	var texture := Ink.picture("killer_" + who)
	if shown == 0.0 or texture == null:
		return
	var size := texture.get_size() / 2.0
	var hop := absf(sin(clock * 3.2)) * 7.0 * float(who != "crow")  # the crow has been to better funerals
	var squash := 1.0 + 0.025 * cos(clock * 6.4)
	var rise := (1.0 - ease(shown, 0.3)) * 60.0
	draw_set_transform(Vector2(684 if LARGE.has(who) else 660, 358 + rise - hop), sin(clock * 1.6) * 0.025, Vector2(2.0 - squash, squash) * lerpf(0.7, 1.0, shown) * LARGE.get(who, 1.0))
	draw_texture_rect(texture, Rect2(Vector2(-size.x / 2.0, -size.y + 18.0), size), false, Color(1, 1, 1, shown))
	draw_set_transform(Vector2.ZERO)


## What you used most has taken root in you, or has come to look at you.
func _draw_sprouts() -> void:
	for sprout: Array in LOOKING_IN if run.family == "burrow" else TAKING_ROOT:
		var grown := ease(_part(sprout[2], 0.5), 0.35) * float(sprout[1])
		if grown > 0.0:
			draw_set_transform(sprout[0], sprout[3] + sin(clock * 1.3 + sprout[1] * 9.0) * 0.05, Vector2(grown, grown))
			Ink.draw(self, "sprout_" + run.family, Vector2(-45, -104))
	draw_set_transform(Vector2.ZERO)


## The size at which a long headline ends above the number of seeds.
static func column_size(headline: String) -> int:
	var size := 28
	while size > 9 and Ink.tall.get_multiline_string_size(headline.to_upper(), HORIZONTAL_ALIGNMENT_CENTER, COLUMN.x, size).y > COLUMN.y:
		size -= 1
	return size


## Which grave it was, and in red how hard it was.
func _draw_grave(which: String, how: String) -> void:
	var small := grave_size(which, how)
	var wide := Ink.width(which, small) + 7.0
	var x := 186.0 - (wide + Ink.width(how, small + 3, Ink.tall)) / 2.0
	Ink.write(self, which, Vector2(x, 89), small)
	Ink.write(self, how, Vector2(x + wide, 90), small + 3, Ink.BLOOD, Ink.tall)


## As large as the column allows, also with a four-digit grave on Hardcore.
static func grave_size(which: String, how: String) -> int:
	var small := 19
	while small > 9 and Ink.width(which, small) + 7.0 + Ink.width(how, small + 3, Ink.tall) > 308.0:
		small -= 1
	return small


## The Daily Compost: a headline, one number, a few facts, and what is within reach.
func _draw_page() -> void:
	var shown := _part(0.6, 0.35)
	if shown == 0.0:
		return
	var base := Transform2D(0.03 * (1.0 - shown) - 0.012, Vector2.ONE * _page_size, 0.0, PAGE + Vector2((1.0 - ease(shown, 0.3)) * 420.0 + 372.0 * (1.0 - _page_size), 0))
	draw_set_transform_matrix(base)
	Ink.draw(self, "page", Vector2.ZERO)
	Ink.poster(self, "The Daily Compost", Vector2(186, 60), Ink.fitting("THE DAILY COMPOST", 296, 33, Ink.tall), Ink.INK, true, base)
	var daily: String = run.get("daily", "")
	_draw_grave("Grave number %d, dug on" % run.number if daily == "" else "Grave of %s, dug on" % daily.substr(5).replace("-", "/"), Ledger.DIFFICULTIES[run.difficulty].name.to_upper())
	var size := Ink.fitting(run.headline.to_upper(), 312, 40, Ink.tall)
	if size >= 26:
		Ink.poster(self, run.headline, Vector2(186, 140), size, Ink.BLOOD, true, base)
	else:
		Ink.write_column(self, run.headline.to_upper(), Vector2(186, 125), COLUMN.x, column_size(run.headline), Ink.BLOOD, Ink.tall)
	if daily != "":
		Ink.write_column(self, "Whatever you found\nstays down there.", Vector2(186, 206), 300, 22)
	elif run.seeds > 0:
		var number := "+%d" % _counted
		var wide := Ink.width(number, 76, Ink.tall)
		Ink.draw(self, "seed", Vector2(186 - wide / 2.0 - 46, 176), 1.9)
		Ink.write_middle(self, number, Vector2(200, 232), 76, Ink.INK, Ink.tall)
		Ink.write_middle(self, "heirloom seeds" if run.seeds != 1 else "heirloom seed", Vector2(186, 256), 20)
	else:
		Ink.write_column(self, "No seeds were found.\nNobody is surprised.", Vector2(186, 206), 300, 22)
	for i in run.facts.size():
		var part := _part(1.2 + i * 0.12, 0.2)
		var y: float = 286.0 + i * 28.5
		Ink.write(self, run.facts[i][0], Vector2(34, y), 21, Color(Ink.INK, part))
		Ink.write(self, run.facts[i][1], Vector2(336 - Ink.width(run.facts[i][1], 24, Ink.tall), y), 24, Color(Ink.INK, part), Ink.tall)
	var small := 20
	while small > 15 and Ink.plain.get_multiline_string_size(run.hook, HORIZONTAL_ALIGNMENT_CENTER, 292, small).y > Ink.plain.get_height(small) * 2.5:
		small -= 1  # a third line would lie on the torn edge
	Ink.write_column(self, run.hook, Vector2(178, 426), 292, small, Color(Ink.BLOOD, _part(1.7, 0.3)))
	draw_set_transform(Vector2.ZERO)
