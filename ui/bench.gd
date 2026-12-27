extends Control
## The potting bench: heirloom seeds buy lasting upgrades. After a run you also choose here where to dig next; in the
## Greenhouse there is no way down, and the jar with the seeds stands in its place. Two shelves fit on the screen: the wall with
## all of them slides past behind the paper and the earth, by wheel, by its bar, and to whatever you choose.

signal dig
signal leave

const Ink := preload("res://ui/ink.gd")
const Plank := preload("res://ui/plank.gd")
const Ware := preload("res://ui/ware.gd")
const Dig := preload("res://ui/dig.gd")
const Tag := preload("res://ui/tag.gd")
const Difficulty := preload("res://ui/difficulty.gd")
const LedgerBook := preload("res://ui/ledger_book.gd")
const Wardrobe := preload("res://ui/wardrobe.gd")
const Shed := preload("res://ui/shed.gd")
const Tools := preload("res://tools.gd")
const Ledger := preload("res://ledger.gd")
const Content := preload("res://content.gd")
const Progress := preload("res://progress.gd")
const Strength := preload("res://strength.gd")

const JAR := Vector2(960, 18)
const BIG_JAR := Vector2(992, 14)
const WINDOW := Rect2(0, 76, 936, 506)  # what is seen of the wall. The rest of the picture lies in front of it
const COLUMNS := 4
const COLUMN := 212.0
const ROW := 206.0  # from one shelf to the next, as in the picture of the wall
const TOP := 99.0  # where the uppermost wares begin
const LABEL_ENDS := 226.0  # below the top of a ware
const NOTCH := 84.0  # one turn of the wheel
const RAIL := Rect2(876, 108, 34, 436)
const MORE := Rect2(364, 540, 160, 36)
const BUY := Rect2(878, 604, 364, 88)

var progress: RefCounted
var last := ""  # one line on the run before, or empty
var waiting := false  # a run is still going, so nothing may be bought
var wares := []
var way := 0.0  # how far the wall has slid up
var rail := Control.new()
var more := Control.new()  # says that there is more below
var digger: Dig = null  # only after a run
var back: Plank
var shed: Tag = null  # after a run; in the Greenhouse it stands next to the bench
var ledger := Tag.new("The Ledger", Rect2(944, 512, 150, 46), 0.015)
var wardrobe := Tag.new("The Wardrobe", Rect2(1102, 464, 154, 46), -0.02)
var shelves: Tag = null  # to the hardcore shelves and back; only from the title, and only once there are some
var picked: Control  # what the writing below is about
var _seeds: Array[Dictionary] = []  # on their way from the jar to the shelf
var _shown_seeds := 0.0  # the count runs down instead of jumping
var _word := ""  # what just happened
var _word_left := 0.0
var _no := 0.0  # the Buy button shakes its head
var _over := Control.new()  # drawn above the shelves
var _wall := Control.new()  # moves, with the wares on it
var _to := 0.0  # where it is going
var _held := 0.0  # where the mouse has hold of the bar
var _ways_back := []  # from these, left leads to the shelves


func _init(the_progress: RefCounted, the_last := "", is_waiting := false) -> void:
	progress = the_progress
	last = the_last
	waiting = is_waiting
	_shown_seeds = progress.seeds


func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	var ids: Array = progress.UPGRADES.keys()
	var window := Control.new()
	window.position = WINDOW.position
	window.size = WINDOW.size
	window.clip_contents = true
	window.show_behind_parent = true
	add_child(window)
	window.add_child(_wall)
	_wall.size = Vector2(0, 70) + Ink.picture("bench_wall").get_size() / 2.0  # without a size of its own it is not drawn once it has moved
	_wall.draw.connect(func(): Ink.draw(_wall, "bench_wall", Vector2(0, 70)))
	for i in ids.size():
		var ware := Ware.new(ids[i], progress, Rect2(20.0 + i % COLUMNS * COLUMN, TOP + i / COLUMNS * ROW, 204, 224), [-0.035, 0.026, -0.017, 0.035][(i + i / COLUMNS) % 4])
		ware.pressed.connect(_ware_pressed.bind(ware))
		_wall.add_child(ware)
		_wall.move_child(ware, 0)  # the labels of a shelf lie over what stands on the next
		ware.twin = (i + i / COLUMNS) % 2 == 1  # nor the ones above each other
		wares.append(ware)
	rail.draw.connect(_draw_rail)
	rail.gui_input.connect(_drag)
	more.draw.connect(_draw_more)
	more.gui_input.connect(func(event: InputEvent):
		if _is_click(event):
			scroll(deepest()))
	for what: Array in [[rail, RAIL], [more, MORE]]:
		what[0].position = what[1].position
		what[0].size = what[1].size
		add_child(what[0])
	if last != "":
		digger = Dig.new(progress, "Dig a new Grave", Rect2(944, 126, 312, 334), -0.012)
		digger.dug.connect(func(): Difficulty.ask(self, progress, dig.emit))
		add_child(digger)
		shed = Tag.new("The Tool Shed", Rect2(944, 464, 150, 46), -0.015)
		shed.pressed.connect(func(): Ink.go_into(self, Shed.new(progress, waiting, true)))
		add_child(shed)
	else:
		for tag: Tag in [ledger, wardrobe]:
			tag.position = Vector2(964, 352 if tag == ledger else 418)
			tag.size = Vector2(272, 54)
	ledger.pressed.connect(func(): Ink.go_into(self, LedgerBook.new()))
	add_child(ledger)
	wardrobe.pressed.connect(func(): Ink.go_into(self, Wardrobe.new()))
	wardrobe.fresh = func(): return Ledger.fresh.size()
	add_child(wardrobe)
	if last == "" and not waiting and (progress.difficulty == "hardcore" or (progress.path != "" and FileAccess.file_exists(progress.hardcore_path))):
		shelves = Tag.new("", Rect2(640, 30, 270, 48), -0.012)
		shelves.pressed.connect(_change_shelves)
		add_child(shelves)
		_name_shelves()
	back = Plank.new("Back", Rect2(1104, 512, 150, 48) if last != "" else Rect2(1034, 492, 202, 62), 0.03)
	back.pressed.connect(leave.emit)
	add_child(back)
	_over.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	_over.mouse_filter = MOUSE_FILTER_IGNORE
	_over.draw.connect(_draw_over)
	add_child(_over)
	var beside: Array = [ledger, wardrobe, back, back] if digger == null else [digger, shed, ledger, ledger]  # each shelf
	for row in ceili(wares.size() / float(COLUMNS)):
		_lead(wares[mini(row * COLUMNS + COLUMNS, wares.size()) - 1], SIDE_RIGHT, beside[row])
	if digger == null:
		_ways_back = [ledger, wardrobe, back]
	else:  # the group below the way down: [left, up, right, down]
		for lead: Array in [[digger, null, null, null, shed], [shed, null, digger, wardrobe, ledger], [wardrobe, shed, digger, wardrobe, back], [ledger, null, shed, back, ledger], [back, ledger, wardrobe, back, back]]:
			for side in 4:
				if lead[side + 1] != null:
					_lead(lead[0], side, lead[side + 1])
		_ways_back = [digger, shed, ledger]
	for i in wares.size():  # most of them are out of sight for the engine
		if i % COLUMNS > 0:
			_lead(wares[i], SIDE_LEFT, wares[i - 1])
			_lead(wares[i - 1], SIDE_RIGHT, wares[i])
		else:
			_lead(wares[i], SIDE_LEFT, wares[i])
		_lead(wares[i], SIDE_TOP, wares[i - COLUMNS] if i >= COLUMNS else shelves if shelves != null else wares[i])
		_lead(wares[i], SIDE_BOTTOM, wares[mini(i + COLUMNS, wares.size() - 1)] if i / COLUMNS < (wares.size() - 1) / COLUMNS else wares[i])  # the lowest shelf may be shorter
	if shelves != null:
		_lead(shelves, SIDE_BOTTOM, wares[3])
	_lead_back_to(wares[3])
	var affordable := wares.filter(func(ware): return can_buy(ware.id))
	picked = affordable[0] if not affordable.is_empty() and not waiting else digger if digger != null else wares[0]
	picked.grab_focus()
	if picked is Ware:
		_show(picked)
		_lead_back_to(picked)
	way = _to
	_place_wall()
	if progress.returned > 0:
		_say("New shelves, new prices: %d seeds came back." % progress.returned)
		_word_left = 8.0
		progress.returned = 0


static func _lead(from: Control, side: int, to: Control) -> void:
	from.set_focus_neighbor(side, from.get_path_to(to))


func _lead_back_to(ware: Ware) -> void:
	for beside: Control in _ways_back:
		_lead(beside, SIDE_LEFT, ware)


# ---------------------------------------------------------------- the wall

## So far it can slide: then the lowest shelf stands where the second one stood, and no label is cut in two above.
func deepest() -> float:
	return maxf(wares[-1].position.y + LABEL_ENDS - 491.0, 0.0)


func scroll(to: float) -> void:
	_to = clampf(to, 0.0, deepest())


## Slides no further than it must, but to the very end for the first and the last shelf.
func _show(ware: Ware) -> void:
	var y := ware.position.y
	scroll(0.0 if y == wares[0].position.y else deepest() if y == wares[-1].position.y else clampf(_to, y - 325.0, y - 59.0))


func _place_wall() -> void:
	_wall.position = -WINDOW.position - Vector2(0, way)


static func _is_click(event: InputEvent) -> bool:
	return event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT


func _grip() -> Rect2:
	var high := RAIL.size.y * WINDOW.size.y / (WINDOW.size.y + deepest())
	return Rect2(0, (RAIL.size.y - high) * way / maxf(deepest(), 1.0), RAIL.size.x, high)


## The bar follows the mouse. A click beside its grip brings the grip there first.
func _drag(event: InputEvent) -> void:
	var grip := _grip()
	if _is_click(event):
		_held = event.position.y - grip.position.y if grip.has_point(event.position) else grip.size.y / 2.0
	elif not (event is InputEventMouseMotion and event.button_mask & MOUSE_BUTTON_MASK_LEFT):
		return
	scroll((event.position.y - _held) / (RAIL.size.y - grip.size.y) * deepest())
	way = _to
	rail.accept_event()


## The same line as in the Ledger and in his own dig.
func _draw_rail() -> void:
	var x := RAIL.size.x / 2.0
	var grip := _grip()
	var near := rail.get_rect().has_point(get_local_mouse_position())
	rail.draw_line(Vector2(x, 0), Vector2(x, RAIL.size.y), Color(Ink.INK, 0.55), 5.0, true)
	rail.draw_line(Vector2(x, grip.position.y), Vector2(x, grip.end.y), Ink.INK, 15.0 if near else 12.0, true)
	rail.draw_line(Vector2(x, grip.position.y + 2), Vector2(x, grip.end.y - 2), Ink.BONE, 9.0 if near else 6.0, true)


## How many stand below what is seen. Gone once they are up.
func _draw_more() -> void:
	var below := wares.filter(func(ware): return ware.position.y - way > 380.0).size()
	if below == 0:
		return
	more.draw_set_transform(MORE.size / 2.0, -0.02)
	Ink.strip(more, "label_plain", Rect2(-MORE.size / 2.0, MORE.size), 26)
	Ink.write_middle(more, "%d more below" % below, Vector2(-11, 7), 20, Ink.WRITTEN)
	var dip := 1.5 * sin(Time.get_ticks_msec() / 260.0)
	more.draw_polyline(PackedVector2Array([Vector2(54, -4 + dip), Vector2(61, 4 + dip), Vector2(68, -4 + dip)]), Ink.BLOOD, 3.0, true)


## How full a jar with so many seeds looks: empty, a few, half, full. Half buys some first levels, full buys any.
static func filling(seeds: int) -> int:
	return 0 if seeds <= 0 else 1 if seeds < 15 else 2 if seeds < 50 else 3


## Hardcore has shelves of its own.
func _change_shelves() -> void:
	progress.choose("medium" if progress.difficulty == "hardcore" else "hardcore")
	Ledger.difficulty = progress.difficulty
	Ledger.save_file()
	_name_shelves()


func _name_shelves() -> void:
	shelves.label = "to the usual shelves" if progress.difficulty == "hardcore" else "to the hardcore shelves"


func can_buy(id: String) -> bool:
	return progress.price(id) > 0 and progress.price(id) <= progress.seeds


func _ware_pressed(ware: Ware) -> void:
	if not ware.only_picked():
		buy(ware)


func buy(ware: Ware) -> void:
	_show(ware)
	var shut: bool = progress.is_shut()
	var price: int = progress.price(ware.id)
	if not waiting and not shut and progress.buy(ware.id):
		ware.stamp = 1.0
		Ink.sound("menu_buy")
		for i in mini(price, 24):
			_seeds.append({"wait": i * 0.022, "way": 0.0, "to": ware.global_position - global_position + Vector2(102, 90), "bend": randf_range(-90, 60)})
		_say("Yours for good." if progress.price(ware.id) > 0 else "Yours for good, and there is no more of it.")
		return
	_say("Finish the grave you are in first." if waiting else Progress.SHUT if shut else "You have all there is of it." if price == 0 else "Not enough seeds. Win a wax seal or beat a boss for more.")
	ware.shudder = 1.0
	Ink.sound("menu_refused")
	_no = 1.0


func _say(text: String) -> void:
	_word = text
	_word_left = 2.6


func _input(event: InputEvent) -> void:
	Ink.notice(event)
	if event.is_action_pressed("ui_cancel"):
		get_viewport().set_input_as_handled()
		Ink.sound("menu_back")
		leave.emit()
	elif event.is_action_pressed("restart") and not event.is_action_pressed("ui_accept"):
		get_viewport().set_input_as_handled()
		if digger != null:
			dig.emit()


## The Buy button in the bottom bar is for the mouse; it stays out of the way of the arrow keys.
func _gui_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.pressed and event.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]:
		scroll(_to + (NOTCH if event.button_index == MOUSE_BUTTON_WHEEL_DOWN else -NOTCH) * (event.factor if event.factor > 0.0 else 1.0))
	elif event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT and BUY.has_point(event.position):
		if picked is Ware:
			buy(picked)
		elif picked is Dig:
			digger._pressed()
		elif picked is Tag:
			picked.pressed.emit()
		else:
			leave.emit()


func _process(delta: float) -> void:
	var focus := get_viewport().gui_get_focus_owner()
	if focus != null and focus != picked and (focus in wares or focus.get_parent() == self):
		picked = focus
		_word_left = 0.0
		if picked is Ware:
			_show(picked)
			_lead_back_to(picked)
	way = _to if absf(_to - way) < 0.4 else lerpf(way, _to, 1.0 - exp(-14.0 * delta))
	_place_wall()
	_word_left = maxf(_word_left - delta, 0.0)
	_no = move_toward(_no, 0.0, delta * 2.5)
	_shown_seeds = move_toward(_shown_seeds, progress.seeds, delta * maxf(18.0, absf(_shown_seeds - progress.seeds) * 4.0))
	for flying in _seeds.duplicate():
		flying.wait -= delta
		if flying.wait <= 0.0:
			flying.way += delta * 2.4
			if flying.way >= 1.0:
				_seeds.erase(flying)
	more.mouse_filter = MOUSE_FILTER_STOP if way < deepest() - 1.0 else MOUSE_FILTER_IGNORE
	for what: Control in [self, _over, rail, more]:
		what.queue_redraw()


## What so many levels of an upgrade add up to.
static func total(id: String, level: int) -> String:
	var sum: int = Progress.UPGRADES[id].gives[level - 1] if level > 0 else 0
	match id:
		"coat", "satchel": return "+%d" % sum
		"blade", "gut", "urea", "boots": return "+%d%%" % sum
		"map": return "marked" if level > 0 else "blank"
		"crust": return str(sum)
		"flask": return "no jar" if level == 0 else "1 jar" if sum == 1 else "%d jars" % sum
		"fall": return "learned" if level > 0 else "not yet"
		"fussy": return ["never", "once", "twice"][level]
		"brew": return str(snappedf(Strength.now.tea_tank * Strength.now.tea_share[level], 0.1)).trim_suffix(".0") + " s"  # out of 100 mulch
		"tank": return "%d s" % (Strength.now.tea_tank + sum)
	return "2 relics" if level > 0 else "empty"


func _draw() -> void:
	Ink.draw(self, "bench_front", Vector2.ZERO)
	var heading := "The Potting Bench" if progress.difficulty != "hardcore" else "Hardcore shelves"
	Ink.poster(self, heading, Vector2(34, 66), Ink.fitting(heading.to_upper(), 470, 50, Ink.tall))
	if last != "":
		Ink.write(self, last, Vector2(560, 52), Ink.fitting(last, 340, 20))
	if digger == null:
		_draw_jar()
		_draw_bar()
		return
	Ink.draw(self, "seed_jar", JAR)
	Ink.poster(self, str(roundi(_shown_seeds)), JAR + Vector2(94, 72), 60, Ink.BONE)
	var beside := JAR.x + 110.0 + Ink.width(str(roundi(_shown_seeds)), 60, Ink.tall)
	Ink.write(self, "heirloom", Vector2(beside, 66), 21, Ink.BONE)
	Ink.write(self, "seeds", Vector2(beside, 88), 21, Ink.BONE)
	Ink.write(self, "dig", Vector2(968 + Ink.hint(self, "restart", Vector2(960, 580), 27), 587), 20, Ink.BONE)
	Ink.write(self, "back", Vector2(1128 + Ink.hint(self, "back", Vector2(1120, 580), 27), 587), 20, Ink.BONE)
	_draw_bar()


## In the Greenhouse: as full as you are rich, with the number on its label.
func _draw_jar() -> void:
	Ink.draw(self, "jar_%d" % filling(roundi(_shown_seeds)), BIG_JAR)
	var label := Transform2D(-0.03, BIG_JAR + Vector2(108, 180))
	draw_set_transform_matrix(label)
	Ink.strip(self, "label_plain", Rect2(-76, -50, 152, 104), 26)
	var count := str(roundi(_shown_seeds))
	Ink.poster(self, count, Vector2(0, 8), Ink.fitting(count, 116, 52, Ink.tall), Ink.WRITTEN, true, label)
	draw_set_transform_matrix(label)
	Ink.write_middle(self, "heirloom seeds", Vector2(0, 29), 17)
	draw_set_transform(Vector2.ZERO)
	Ink.hint(self, "back", Vector2(976, 524), 29)


## The writing in the ink below: what is picked, what it does now, what it would do next, and what that costs.
func _draw_bar() -> void:
	var title := ""
	var text := ""
	var button := ""
	var action := "take"
	var able := true
	if picked is Ware:
		var info: Dictionary = progress.UPGRADES[picked.id]
		var level: int = progress.level(picked.id)
		var price: int = progress.price(picked.id)
		title = info.name
		text = info.steps[mini(level, info.levels - 1)] if info.has("steps") else info.text
		text = text.left(1).to_upper() + text.substr(1)
		able = can_buy(picked.id) and not waiting
		button = "Full" if price == 0 else "Buy for %d" % price
		Ink.tally(self, Vector2(42, 700), level, info.levels, Ink.OCHRE, 15.0)
		Ink.write(self, "level %d of %d" % [level, info.levels], Vector2(56 + info.levels * 15, 702), 19, Ink.PALE)
		var prices: Array = progress.UPGRADES.keys().map(progress.price).filter(func(what): return what > 0)
		if not prices.is_empty() and prices.min() > progress.seeds:
			Ink.write(self, "Wax seals and bosses bring seeds.", Vector2(170 + info.levels * 15, 702), 19, Ink.OCHRE)
		var now := total(picked.id, level)
		if price == 0:
			Ink.poster(self, now, Vector2(664, 666), 60, Ink.BONE, true)
		else:
			var next := total(picked.id, level + 1)
			var small := Ink.fitting(now.to_upper(), 120, 40, Ink.tall)
			Ink.poster(self, now, Vector2(556 - Ink.width(now, small, Ink.tall), 662), small, Ink.PALE)
			Ink.draw(self, "arrow", Vector2(570, 628), 1.0)
			Ink.poster(self, next, Vector2(664, 668), Ink.fitting(next.to_upper(), 200, 62, Ink.tall), Ink.BONE)
	elif picked is Dig:
		var strata: Dictionary = Content.STRATA[digger.shown]
		title = strata.name
		text = strata.boss_name + " is waiting there" if digger.is_open() else digger.need()
		button = "Dig" if digger.is_open() else "Locked"
		able = digger.is_open()
	elif picked is Tag:
		title = "The Ledger" if picked == ledger else "The Wardrobe" if picked == wardrobe else "Other shelves"
		text = "Everything you have ever done down there, in ink" if picked == ledger else "%d of %d pieces are yours" % [Ledger.TREATS.keys().filter(Ledger.has).size(), Ledger.TREATS.size()] if picked == wardrobe else "Hardcore keeps its seeds and upgrades apart from the rest"
		if picked == shed:
			title = "The Tool Shed"
			text = "%s and %s go with you into the next grave" % [Tools.TOOLS[progress.carries("hand")].name.capitalize(), Tools.TOOLS[progress.carries("back")].name]
		button = "Open" if picked != shelves else "Change"
	else:
		title = "Enough for today"
		text = "Your seeds and upgrades are kept"
		button = "Back"
	Ink.poster(self, title, Vector2(36, 634), 38, Ink.OCHRE)
	if _word_left > 0.0:
		text = _word
	Ink.write(self, text, Vector2(38, 670), Ink.fitting(text, 400 if picked is Ware else 800, 20), Ink.BONE)
	var over := BUY.has_point(get_local_mouse_position())
	draw_set_transform(BUY.get_center(), -0.012 + _no * sin(_no * 40.0) * 0.04, Vector2.ONE * (1.03 if over else 1.0))
	var box := Rect2(-BUY.size / 2.0, BUY.size)
	Ink.strip(self, "coffin_lit" if able else "coffin_dull", box, 62)
	var color := Ink.BONE if able else Ink.INK
	var wide := Ink.width(button, 32, Ink.tall)
	Ink.hint(self, action, Vector2(-wide / 2.0 - 54, 0), 34)
	Ink.write(self, button, Vector2(-wide / 2.0 + 2, 11), 32, color, Ink.tall)
	if button.begins_with("Buy"):
		Ink.draw(self, "seed", Vector2(wide / 2.0 + 12, -18), 1.15)
	draw_set_transform(Vector2.ZERO)


func _draw_over() -> void:
	for flying in _seeds:
		if flying.wait <= 0.0:
			var way := ease(flying.way, -1.8)
			var at: Vector2 = (JAR + Vector2(38, 40) if digger != null else BIG_JAR + Vector2(108, 40)).lerp(flying.to, way) + Vector2(0, (flying.bend - 40.0) * sin(way * PI))
			_over.draw_set_transform(at, way * 9.0)
			Ink.draw(_over, "seed", Vector2(-13, -16))
	_over.draw_set_transform(Vector2.ZERO)
