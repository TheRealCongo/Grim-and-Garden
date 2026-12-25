extends Control
## Where he lives between graves: the potting bench, the tool shed, the wardrobe, the ledger and the gramophone, in one room. On the hooks
## hang the keys of the bosses you have beaten, in the jar are your seeds. Each thing opens the screen it always had, and
## that leads back here. The room is art_source/final/room.py.

signal leave

const Ink := preload("res://ui/ink.gd")
const Tag := preload("res://ui/tag.gd")
const Thing := preload("res://ui/thing.gd")
const Bench := preload("res://ui/bench.gd")
const Shed := preload("res://ui/shed.gd")
const Wardrobe := preload("res://ui/wardrobe.gd")
const LedgerBook := preload("res://ui/ledger_book.gd")
const Gramophone := preload("res://ui/gramophone.gd")
const Ledger := preload("res://ledger.gd")
const Content := preload("res://content.gd")

const KEYS := {"duke": Vector2(336, 202), "widow": Vector2(382, 202), "morell": Vector2(414, 202), "count": Vector2(458, 202)}
const JAR := Vector2(224, 427)  # the middle of the paper on it, on the line of writing
const SEEDS := [Vector2(206, 436), Vector2(206, 414), Vector2(206, 382)]
const HOOKS := Vector2(424, 176)

var progress: RefCounted
var waiting := false  # a paused run
var things := {}
var back := Tag.new("Back", Rect2(24, 20, 112, 46), -0.02)
var calling := false  # there are seeds to spend, and the bench has not been looked at
var _keys := {}
var _seeds := []  # in the jar: a few, half, full
var _wall := Thing.picture("back")
var _over := Control.new()  # what is written on the things, over their light


func _init(the_progress: RefCounted, is_waiting := false) -> void:
	progress = the_progress
	waiting = is_waiting


func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	mouse_filter = MOUSE_FILTER_STOP
	for boss: String in KEYS:
		_keys[boss] = Thing.picture("key_" + boss)
	for i in SEEDS.size():
		_seeds.append(Thing.picture("seeds_%d" % (i + 1)))
	things.bench = Thing.new("Potting Bench", Rect2(83, 354, 284, 332), "bench", Vector2(60, 328), 176, -0.02)
	things.shed = Thing.new("The Tool Shed", Rect2(367, 334, 157, 352), "shed", Vector2(342, 308), 144, 0.02)
	things.wardrobe = Thing.new("The Wardrobe", Rect2(524, 194, 206, 492), "wardrobe", Vector2(500, 168), 172, 0.015)
	things.wardrobe.fresh = func(): return Ledger.fresh.size()
	things.ledger = Thing.new("The Ledger", Rect2(742, 309, 179, 378), "ledger", Vector2(718, 288), 142, -0.015, 14)
	things.gramophone = Gramophone.new(Rect2(922, 303, 242, 384), Vector2(898, 278))
	for thing: Control in things.values():
		add_child(thing)
	things.bench.pressed.connect(func():
		calling = false
		Ink.go_into(self, Bench.new(progress, "", waiting)))
	things.shed.pressed.connect(func(): Ink.go_into(self, Shed.new(progress, waiting)))
	things.wardrobe.pressed.connect(func(): Ink.go_into(self, Wardrobe.new()))
	things.ledger.pressed.connect(func(): Ink.go_into(self, LedgerBook.new()))
	back.pressed.connect(leave.emit)
	add_child(back)
	_over.mouse_filter = MOUSE_FILTER_IGNORE
	_over.draw.connect(_draw_over)
	add_child(_over)
	move_child(_over, things.gramophone.get_index())  # its sleeves lie over everything
	var row: Array = things.values()
	for i in row.size():  # one row, and Back above it
		_lead(row[i], [row[i - 1] if i > 0 else row[i], back, row[mini(i + 1, row.size() - 1)], row[i]])
	_lead(back, [back, back, things.bench, things.bench])
	things.bench.grab_focus()


func _lead(from: Control, to: Array) -> void:  # left, up, right, down
	for side in 4:
		from.set_focus_neighbor(side, from.get_path_to(to[side]))
	from.focus_next = from.get_path_to(to[2] if to[2] != from else back)
	from.focus_previous = from.get_path_to(to[0] if to[0] != from else back)


func _input(event: InputEvent) -> void:
	Ink.notice(event)
	if event.is_action_pressed("ui_cancel"):
		get_viewport().set_input_as_handled()
		Ink.sound("menu_back")
		leave.emit()


func _process(_delta: float) -> void:
	if calling:  # it nods, now and then
		var clock := Time.get_ticks_msec() / 1000.0
		things.bench.tilt = -0.02 + 0.05 * sin(clock * 16.0) * maxf(0.0, 1.0 - fmod(clock, 2.6) / 0.8)
	queue_redraw()  # the hardcore shelves have keys and seeds of their own
	_over.queue_redraw()


func _draw() -> void:
	draw_texture_rect(_wall, Rect2(0, 0, 1280, 720), false)
	var won := KEYS.keys().filter(func(boss): return boss in progress.keys)
	for boss: String in won:
		draw_texture_rect(_keys[boss], Rect2(KEYS[boss], _keys[boss].get_size() / 2.0), false)
	draw_set_transform(HOOKS, -0.02)
	Ink.strip(self, "slip", Rect2(-62, -18, 124, 36), 18)
	Ink.write_middle(self, "%d of %d keys" % [won.size(), Content.STRATA.size()], Vector2(0, 7), 20)
	draw_set_transform(Vector2.ZERO)


func _draw_over() -> void:
	if things.bench.visible:
		var full := Bench.filling(progress.seeds)
		if full > 0:
			var bright: float = 1.0 + 0.2 * things.bench.lit
			_over.draw_texture_rect(_seeds[full - 1], Rect2(SEEDS[full - 1], _seeds[full - 1].get_size() / 2.0), false, Color(bright, bright, bright))
		var seeds := str(progress.seeds)
		Ink.write_middle(_over, seeds, JAR, Ink.fitting(seeds, 34, 24, Ink.tall), Ink.WRITTEN, Ink.tall)
