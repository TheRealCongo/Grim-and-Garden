extends Control
## The ledger: an account book with everything ledger.gd has counted. Two pages at a time, and they turn.

signal leave

const Ink := preload("res://ui/ink.gd")
const Plank := preload("res://ui/plank.gd")
const Ledger := preload("res://ledger.gd")
const Content := preload("res://content.gd")

const LEFT := Vector2(122, 44)  # where the writing area of each page begins
const RIGHT := Vector2(688, 44)
const WIDE := 474.0
const SPINE := 640.0
const TURN := 0.42  # seconds
const RED := Ink.BLOOD
const QUIET := Color("3f2c34")

## Who lives where, what they are called here, and what there is to say about them.
const VERMIN := [
	["turnip", "Turnips", "They started it."], ["wasp", "Wasps", "Not one of them made honey."], ["grub", "Grubs", "Was going to be a moth."], ["puffer", "Puffballs", "Best before last week."], ["beetle", "Bramble Beetles", "Shell kept. Contents not."],
	["briarling", "Briarlings", "Clingy."], ["needler", "Needlers", "Took it personally."], ["mole", "Bone Moles", "Nearly all bone. Hardly any mole."], ["pallbearer", "Pallbearers", "Brought their own box."],
	["private", "Privates", "Fell in. Then fell over."], ["mortar", "Mortars", "Loud, and then not."], ["hog", "Truffle Hogs", "Smelled the truffles. And me."], ["sergeant", "Sergeants", "The last words were very loud."],
	["heapling", "Heaplings", "Leftovers of leftovers."], ["teapot", "Teapots", "Two lumps."], ["tailcoat", "Tailcoats", "Overdressed, as it turned out."], ["butler", "Butlers", "Has been let go."],
]
const HOUSES := [["turnip", 5], ["briarling", 4], ["private", 4], ["heapling", 4]]  # the first in each strata, and how many
const GENTRY := {"duke": "Abdicated.", "widow": "Reunited, in a way.", "morell": "Discharged.", "count": "Composted. He asked for it."}

var spread := 0
var buttons := {}
var _turning := 0.0  # 1 to 0 while a page is on its way
var _from := 0


## Writing on the page that can be pressed.
class Note extends "res://ui/plank.gd":
	func _draw() -> void:
		if disabled:
			return
		draw_set_transform_matrix(pose())
		var wide := Ink.width(label, 23)
		var color := Ink.INK.lerp(RED, lit)
		Ink.write_middle(self, label, Vector2(0, 8), 23, color)
		if lit > 0.0:
			draw_polyline(PackedVector2Array([Vector2(-wide / 2.0 - 2, 17), Vector2(0, 14), Vector2(wide / 2.0 + 3, 18)]), Color(RED, lit), 3.0, true)
			Ink.draw(self, "hand", Vector2(-wide / 2.0 - 82.0 + sin(Time.get_ticks_msec() / 160.0) * 3.0, -18), 0.55, Color(Ink.INK, lit))


func _init() -> void:
	for note in [["before", "‹ page before", Rect2(196, 590, 190, 44)], ["close", "Close the book", Rect2(728, 590, 176, 44)], ["next", "next page ›", Rect2(1000, 590, 160, 44)]]:
		var button := Note.new(note[1], note[2])
		add_child(button)
		buttons[note[0]] = button
	buttons.before.pressed.connect(turn.bind(-1))
	buttons.next.pressed.connect(turn.bind(1))
	buttons.close.pressed.connect(leave.emit)


func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	var list: Array = buttons.values()
	for i in list.size():
		for side in [[SIDE_TOP, i - 1], [SIDE_BOTTOM, (i + 1) % 3], [SIDE_LEFT, i - 1], [SIDE_RIGHT, (i + 1) % 3]]:
			list[i].set_focus_neighbor(side[0], list[i].get_path_to(list[side[1]]))
	buttons.next.grab_focus()
	_mark()


func _exit_tree() -> void:
	Ink.put_away()


func turn(way: int) -> void:
	var to := clampi(spread + way, 0, 3)
	if to == spread:
		return
	_from = spread
	spread = to
	_turning = 1.0
	Ink.sound("page_turn")
	_mark()


## At either end one of the two has nothing to do.
func _mark() -> void:
	buttons.before.disabled = spread == 0
	buttons.next.disabled = spread == 3
	for button: Note in buttons.values():
		button.focus_mode = FOCUS_NONE if button.disabled else FOCUS_ALL
	if get_viewport().gui_get_focus_owner() == null:
		buttons["next" if spread == 0 else "before"].grab_focus()


func _input(event: InputEvent) -> void:
	Ink.notice(event)
	var way := int(event.is_action_pressed("ui_right")) - int(event.is_action_pressed("ui_left"))
	if event.is_action_pressed("ui_cancel"):
		get_viewport().set_input_as_handled()
		Ink.sound("menu_back")
		leave.emit()
	elif way != 0:
		get_viewport().set_input_as_handled()
		turn(way)
	elif event.is_action_pressed("restart") and not event.is_action_pressed("ui_accept"):
		get_viewport().set_input_as_handled()


func _process(delta: float) -> void:
	_turning = move_toward(_turning, 0.0, delta / TURN)
	queue_redraw()


func _draw() -> void:
	Ink.draw(self, "x_ledger_back", Vector2.ZERO)
	if _turning == 0.0:
		_page(spread * 2, Transform2D(0.0, LEFT))
		_page(spread * 2 + 1, Transform2D(0.0, RIGHT))
	else:
		var on := spread > _from
		var low := mini(spread, _from)  # the leaf between these two spreads is the one that moves
		_page(low * 2, Transform2D(0.0, LEFT))
		_page(low * 2 + 3, Transform2D(0.0, RIGHT))
		var angle := PI * smoothstep(0.0, 1.0, 1.0 - _turning if on else _turning)  # 0: lies on the right, PI: on the left
		var across := cos(angle)
		var lift := sin(angle) * 0.05
		draw_set_transform_matrix(Transform2D(Vector2(across, -lift), Vector2(0, 1), Vector2(SPINE, 36)))
		Ink.draw(self, "x_ledger_leaf", Vector2.ZERO)
		if absf(across) > 0.12:
			var far := absf(across)
			if across > 0.0:
				_page(low * 2 + 1, Transform2D(Vector2(far, -lift), Vector2(0, 1), Vector2(SPINE + (RIGHT.x - SPINE) * far, RIGHT.y)))
			else:
				_page(low * 2 + 2, Transform2D(Vector2(far, lift), Vector2(0, 1), Vector2(SPINE + (LEFT.x - SPINE) * far, LEFT.y - 0.0)))
	draw_set_transform(Vector2.ZERO)


func _page(number: int, base: Transform2D) -> void:
	draw_set_transform_matrix(base)
	match number:
		0: _firm(base)
		1: _takings(base)
		6: _gentry(base)
		7: _gerald(base)
		_: _house(number - 2, base)


func _heading(text: String, base: Transform2D) -> void:
	Ink.poster(self, text, Vector2(0, 46), Ink.fitting(text.to_upper(), WIDE, 38, Ink.tall), RED, false, base)
	for i in 2:
		draw_line(Vector2(0, 58 + i * 5), Vector2(WIDE, 57 + i * 6), Ink.INK, 2.4 - i * 1.2, true)


func _row(what: String, number: String, y: float) -> void:
	Ink.write(self, what, Vector2(0, y), 23)
	var size := Ink.fitting(number, 200, 29, Ink.tall)
	var x := WIDE - Ink.width(number, size, Ink.tall)
	Ink.write(self, number, Vector2(x, y + 1), size, Ink.INK, Ink.tall)
	var dots := Ink.width(what, 23) + 12.0
	while dots < x - 10.0:
		draw_circle(Vector2(dots, y - 2), 1.3, QUIET)
		dots += 11.0


func _remark(text: String, y: float) -> void:
	Ink.write_column(self, text, Vector2(WIDE / 2.0, y), WIDE, 21, RED)


static func thousands(n: int) -> String:
	var text := str(n)
	for at in range(text.length() - 3, 0, -3):
		text = text.insert(at, " ")
	return text


static func hours(seconds: int) -> String:
	return "%d h %02d min" % [seconds / 3600, seconds / 60 % 60] if seconds >= 3600 else "%d min %02d s" % [seconds / 60, seconds % 60]


func _rows(rows: Array) -> void:
	for i in rows.size():
		_row(rows[i][0], rows[i][1] if rows[i][1] is String else thousands(rows[i][1]), 102.0 + i * 44.0)


func _firm(base: Transform2D) -> void:
	_heading("The Firm", base)
	var runs := Ledger.count("runs")
	var deaths := Ledger.count("deaths")
	var wins := Ledger.count("wins")
	_rows([["Graves dug", runs], ["of which for myself", deaths], ["Came back up", wins], ["Left early, no reason given", maxi(runs - deaths - wins, 0)], ["Time below", hours(Ledger.count("time"))],
		["Naps, tactical", Ledger.count("played_dead")], ["Time spent dead", hours(Ledger.count("lain"))], ["Vermin taken in by it", Ledger.count("fooled")], ["Composted, on purpose", Ledger.count("compostings")]])
	_remark("No customers yet. The books are balanced." if runs == 0 else "Our best customer remains the owner." if deaths > wins else "Business is suspiciously good.", 508)


func _takings(base: Transform2D) -> void:
	_heading("Takings", base)
	_rows([["Mulch, shovelled in", Ledger.count("scooped")], ["Heirloom seeds", Ledger.count("seeds")], ["Wax seals, broken", Ledger.count("seals")], ["Secrets, no longer", Ledger.count("secrets")],
		["Side jobs", Ledger.count("dungeons")], ["Relics, unpaid", Ledger.count("relics")], ["Pieces in the wardrobe", "%d of %d" % [Ledger.TREATS.keys().filter(Ledger.has).size(), Ledger.TREATS.size()]],
		["Shovels, paid for", 0]])
	_remark("Accounting has asked about the last line.", 508)


## The vermin of one strata, everybody with a portrait.
func _house(number: int, base: Transform2D) -> void:
	_heading(Content.STRATA[number].name, base)
	var many: int = HOUSES[number][1]
	var first := VERMIN.find_custom(func(line): return line[0] == HOUSES[number][0])
	var step := 468.0 / many
	for i in many:
		var line: Array = VERMIN[first + i]
		var y := 76.0 + i * step
		var killed := Ledger.count("slain_" + line[0])
		_portrait(line[0], killed > 0, Rect2(0, y, 116, step - 6.0))
		var middle := y + step / 2.0
		Ink.write(self, line[1] if killed > 0 else "? ? ?", Vector2(130, middle - 5), 27, Ink.INK if killed > 0 else QUIET, Ink.tall)
		Ink.write(self, line[2] if killed > 0 else "Not on the books yet.", Vector2(130, middle + 21), 19, QUIET)
		if killed > 0:
			var text := thousands(killed)
			Ink.write(self, text, Vector2(WIDE - Ink.width(text, 34, Ink.tall), middle + 8), 34, RED, Ink.tall)


func _portrait(kind: String, met: bool, box: Rect2) -> void:
	var texture := Ink.picture("killer_" + kind) if met else Ink.picture("x_ledger_blot")
	if texture == null:
		texture = Ink.picture("x_ledger_blot")
	var size := texture.get_size()
	size *= minf(box.size.x / size.x, box.size.y / size.y) * (1.0 if met else 0.7)
	draw_texture_rect(texture, Rect2(box.get_center() - size / 2.0, size), false)
	if not met:
		Ink.write_middle(self, "?", box.get_center() + Vector2(0, 12), 34, Ink.PAPER, Ink.tall)


func _gentry(base: Transform2D) -> void:
	_heading("Gentry, deceased", base)
	for i in 4:
		var boss: String = Content.STRATA[i].boss
		var beaten := Ledger.count("beat_" + boss)
		var y := 74.0 + i * 117.0
		_portrait(boss, beaten > 0, Rect2(0, y, 124, 116))
		var title: String = Content.STRATA[i].boss_name.get_slice(",", 0) if beaten > 0 else "? ? ?"
		Ink.write(self, title, Vector2(138, y + 38), Ink.fitting(title, WIDE - 138.0, 25, Ink.tall), Ink.INK if beaten > 0 else QUIET, Ink.tall)
		if beaten == 0:
			Ink.write(self, "Still at large.", Vector2(138, y + 66), 20, QUIET)
			continue
		var best := Ledger.count("best_" + boss)
		Ink.write(self, "buried %s, best %d:%02d" % ["once" if beaten == 1 else "%d times" % beaten, best / 60, best % 60], Vector2(138, y + 65), 20, RED)
		var plain := Ledger.count("shovel_" + boss)
		Ink.write(self, GENTRY[boss] if plain == 0 else "With only the shovel: %s" % ("once" if plain == 1 else "%d times" % plain), Vector2(138, y + 91), 20, QUIET)


func _gerald(base: Transform2D) -> void:
	_heading("Gerald", base)
	var naps := Ledger.count("gerald")
	var hits := Ledger.count("gerald_hit")
	var met := naps + hits > 0
	Ink.draw(self, "gerald", Vector2(WIDE / 2.0 - 108, 74), 1.2, Color.WHITE if met else Color(0.24, 0.2, 0.26))
	_row("Naps, shared", str(naps), 386)
	_row("Hit him", "never" if hits == 0 else "once" if hits == 1 else "%d times" % hits, 432)
	_row("Said about it", "nothing", 478)
	_remark("Has not been introduced." if not met else "He has never raised his voice. Or anything." if hits == 0 else "It was not an accident. He knows." if hits > naps else "Good company. Bad pension.", 522)
