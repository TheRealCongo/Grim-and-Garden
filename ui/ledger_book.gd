extends Control
## The ledger: an account book with everything ledger.gd has counted. Two pages at a time, and they turn.

signal leave

const Ink := preload("res://ui/ink.gd")
const Plank := preload("res://ui/plank.gd")
const Ledger := preload("res://ledger.gd")
const Content := preload("res://content.gd")
const Pairs := preload("res://pairs.gd")
const Gerald := preload("res://gerald.gd")
const OwnDig := preload("res://ui/own_dig.gd")
const Fights := preload("res://fights.gd")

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

const BELOW := 4  # spread: the big ones of the dungeons, and what they kept
## The big ones of the dungeons, in the order of their worlds: the dungeon, their name, what there is to say, and the relic each of them keeps.
const STAFF := {"suet": ["The Weigh House", "Alderman Suet", "Weighed. Found wanting nothing.", "brass_weight"], "delve": ["The Night Shift", "Mother Delve", "Clocked off.", "short_cut"],
	"dampley": ["Dampley Hall", "Lord Dampley", "Has been told.", "perkins"]}
const FIGHTS := 7  # spread: his fights with the four at the bottom
const GROWN := 8  # spread: everything that can grow on him or hang on his belt
const LAST := 9  # spread: always his own dig
const ENDED := {"won": "came back up from", "lost": "stayed in", "gave_up": "gave up in", "left": "walked out of"}
## In Gerald's hand: who lay down beside him, one line for each time. From the tenth on he has asked for a name.
const GUESTS := ["A man with a shovel", "The same man?", "Tall turnip, wilted", "Him again", "A wasp. Brief", "Delivery. Refused", "Somebody's uncle", "Shovel man", "Must ask his name"]
## The four as he calls them when there is little room, and whoever else can end a fight with them.
const CALLED := {"duke": "Duke", "widow": "Widow", "morell": "General", "count": "Count"}
const BY := {"turnip": "a turnip", "wasp": "a wasp", "grub": "a grub", "puffer": "a puffball", "beetle": "a beetle", "briarling": "a briarling", "needler": "a needler", "mole": "a bone mole", "delve": "Mother Delve", "suet": "Alderman Suet", "dampley": "Lord Dampley", "roof": "the ceiling", "pallbearer": "a pallbearer", "private": "a private", "mortar": "a mortar",
	"hog": "a truffle hog", "sergeant": "a sergeant", "heapling": "a heapling", "teapot": "a teapot", "tailcoat": "a tailcoat", "butler": "a butler", "geyser": "a geyser", "eye": "the Eye", "wire": "a tripwire", "cocoon": "a cocoon", "gun": "a gun", "pendulum": "a pendulum",
	"host": "a host", "loom": "a loom stone", "horn": "the horn", "beam": "the limelight", "seed": "being a seed"}
const LINES := 12  # fights on one page
const THING := Vector2(59, 50)  # a place in the tables of growths and relics, eight in a row
const FAMILIES := {"rotten": "Rot", "bloom": "Bloom", "burrow": "Burrow"}
const AGAIN := [0.4, 0.09, 0.012]  # seconds until a held key moves on, then between two lines, and after a while
## How people spell who only heard it. The first that fits, but never the first letter.
const HEARD := [["ph", "f"], ["ck", "k"], ["ng", "gn"], ["ee", "ea"], ["ei", "ie"], ["ie", "ei"], ["sh", "sch"], ["k", "ck"], ["c", "k"], ["y", "ie"], ["i", "y"]]

var spread := 0
var buttons := {}
var _turning := 0.0  # 1 to 0 while a page is on its way
var _from := 0
var dig := OwnDig.new()
var fights: Array = Fights.last()  # the latest first
var first := 0  # the one on top of the page
var _records := {}  # boss -> won, lost, left, best, usual
var _held := 0.0  # seconds up or down has been held on that page
var _wait := 0.0
var things := {}  # everything on the pages about growths and relics -> its place there
var chosen := ["", ""]  # which one the writing on each of the two is about
var _last_chosen := ""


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
	dig.position = Vector2(RIGHT.x - 14.0, 42)
	dig.size = Vector2(WIDE + 26.0, 532)
	dig.visible = false
	add_child(dig)
	_lay_out_things()
	for boss: String in Ledger.BOSSES:
		_records[boss] = Fights.tally(boss).merged({"best": Fights.best(boss), "usual": Fights.usual(boss)})
		_records[boss].won = maxi(_records[boss].won, Ledger.count("beat_" + boss))  # some were buried before anybody wrote down their fights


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
	var to := clampi(spread + way, 0, LAST)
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
	buttons.next.disabled = spread == LAST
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
	elif spread == FIGHTS and (event.is_action("ui_down") and first < _most() or event.is_action("ui_up") and first > 0):
		get_viewport().set_input_as_handled()  # up and down belong to the list as long as there is more of it that way
	elif spread == GROWN and (event.is_action("ui_down") and things.keys().find(_last_chosen) < things.size() - 1 or event.is_action("ui_up") and things.keys().find(_last_chosen) > 0):
		get_viewport().set_input_as_handled()
	elif spread == GROWN and event is InputEventMouse:
		_point(make_input_local(event).position)
	elif spread == FIGHTS and event is InputEventMouseButton and event.pressed and event.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]:
		_leaf(3 if event.button_index == MOUSE_BUTTON_WHEEL_DOWN else -3)
	elif spread == LAST and dig.takes(event):
		get_viewport().set_input_as_handled()
	elif spread == LAST and event is InputEventMouseButton and event.pressed and event.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]:
		dig.scroll(dig.NOTCH if event.button_index == MOUSE_BUTTON_WHEEL_DOWN else -dig.NOTCH)


func _process(delta: float) -> void:
	_turning = move_toward(_turning, 0.0, delta / TURN)
	dig.visible = spread == LAST and _turning == 0.0
	var way := int(signf(Input.get_axis("ui_up", "ui_down"))) if spread in [FIGHTS, GROWN] and _turning == 0.0 else 0
	if way == 0:
		_held = 0.0
		_wait = 0.0
	else:
		_wait -= delta
		while _wait <= 0.0:  # after a while more than one line a frame
			_leaf(way)
			_wait += AGAIN[0] if _held == 0.0 else AGAIN[1] if _held < 1.6 else AGAIN[2]
		_held += delta
	queue_redraw()


## So many fights down the list, or up.
func _leaf(by: int) -> void:
	if spread == GROWN:
		var all := things.keys()
		_choose(all[clampi(all.find(_last_chosen) + by, 0, all.size() - 1)])
	else:
		first = clampi(first + by, 0, _most())


func _most() -> int:
	return maxi(fights.size() - LINES, 0)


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
		BELOW * 2: _below(base)
		BELOW * 2 + 1: _brought(base)
		10: _guests(base)
		11: _kept(base)
		12: _days(base)
		13: _day_rules(base)
		FIGHTS * 2: _records_page(base)
		FIGHTS * 2 + 1: _last_fights(base)
		GROWN * 2: _growths(base)
		GROWN * 2 + 1: _relics(base)
		LAST * 2: _own_dig(base)
		LAST * 2 + 1: draw_rect(Rect2(dig.position - RIGHT, dig.size), Color("6d5560"))  # until the page lies flat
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


func _rows(rows: Array, step := 44.0) -> void:
	for i in rows.size():
		_row(rows[i][0], rows[i][1] if rows[i][1] is String else thousands(rows[i][1]), 102.0 + i * step)


func _firm(base: Transform2D) -> void:
	_heading("The Firm", base)
	var runs := Ledger.count("runs")
	var deaths := Ledger.count("deaths")
	var wins := Ledger.count("wins")
	_rows([["Proprietor", Ledger.name_or_not()], ["Graves dug", runs], ["of which for myself", deaths], ["Came back up", wins], ["Left early, no reason given", maxi(runs - deaths - wins, 0)], ["Time below", hours(Ledger.count("time"))],
		["Naps, tactical", Ledger.count("played_dead")], ["Time spent dead", hours(Ledger.count("lain"))], ["Vermin taken in by it", Ledger.count("fooled")], ["Composted, on purpose", Ledger.count("compostings")]], 41.0)
	_remark("No customers yet. The books are balanced." if runs == 0 else "Our best customer remains the owner." if deaths > wins else "Business is suspiciously good.", 508)


func _takings(base: Transform2D) -> void:
	_heading("Takings", base)
	_rows([["Mulch, shovelled in", Ledger.count("scooped")], ["Heirloom seeds", Ledger.count("seeds")], ["Wax seals, broken", Ledger.count("seals")], ["Secrets, no longer", Ledger.count("secrets")],
		["Side jobs", Ledger.count("dungeons")], ["Relics, unpaid", Ledger.count("relics")], ["Pieces in the wardrobe", "%d of %d" % [Ledger.TREATS.keys().filter(Ledger.has).size(), Ledger.TREATS.size()]],
		] + ([["First evenings, left as found", 1]] if Ledger.count("evening") > 0 else []) + [["Shovels, paid for", 0]])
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
		Ink.write(self, "buried %s, quickest world %d:%02d" % ["once" if beaten == 1 else "%d times" % beaten, best / 60, best % 60], Vector2(138, y + 65), 20, RED)
		var plain := Ledger.count("shovel_" + boss)
		Ink.write(self, GENTRY[boss] if plain == 0 else "With only the shovel: %s" % ("once" if plain == 1 else "%d times" % plain), Vector2(138, y + 91), 20, QUIET)


## The three big ones, and in which dungeon each of them sits.
func _below(base: Transform2D) -> void:
	_heading("Below stairs, deceased", base)
	for i in STAFF.size():
		var kind: String = STAFF.keys()[i]
		var about: Array = STAFF[kind]
		var beaten := Ledger.count("slain_" + kind)
		var y := 76.0 + i * 156.0
		_portrait(kind, beaten > 0, Rect2(0, y, 150, 150))
		Ink.write(self, about[1] if beaten > 0 else "? ? ?", Vector2(166, y + 56), 30, Ink.INK if beaten > 0 else QUIET, Ink.tall)
		Ink.write(self, "%s, %s" % [about[0], "once" if beaten == 1 else "%d times" % beaten] if beaten > 0 else "Not on the books yet.", Vector2(166, y + 84), 21, RED if beaten > 0 else QUIET)
		if beaten > 0:
			Ink.write(self, about[2], Vector2(166, y + 110), 21, QUIET)


## What lies only at the end of a dungeon, and how often he got that far.
func _brought(base: Transform2D) -> void:
	_heading("Brought up from below", base)
	for i in STAFF.size():
		var id: String = STAFF.values()[i][3]
		var times := Ledger.count("found_" + id)
		var y := 80.0 + i * 118.0
		if times > 0:
			Ink.icon(self, "dungeon/relic_" + id, Vector2(44, y + 50), 78)
		else:
			Ink.write_middle(self, "?", Vector2(44, y + 64), 46, QUIET, Ink.tall)
		Ink.write(self, Content.FOUND[id].name if times > 0 else "? ? ?", Vector2(100, y + 30), 27, Ink.INK if times > 0 else QUIET, Ink.tall)
		var text: String = Content.FOUND[id].text if times > 0 else "Not on the books yet."
		var lines := Ink.broken(text.left(1).to_upper() + text.substr(1), WIDE - 104.0, 20).split("\n")
		for line in lines.size():
			Ink.write(self, lines[line], Vector2(100, y + 54 + line * 23), 20, QUIET)
	_row("Dungeons, seen to the end", str(Ledger.count("dungeons_beaten")), 462)
	_remark("Nobody has been down there. Officially." if Ledger.count("dungeons_beaten") == 0 else "The cellar is not on any plan of ours.", 508)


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


static func misspelt(name: String) -> String:
	for pair: Array in HEARD:
		var at := name.findn(pair[0], 1)
		if at > 0:
			var loud: bool = name.substr(at, pair[0].length()) == pair[0].to_upper()
			return name.left(at) + (pair[1].to_upper() if loud else pair[1]) + name.substr(at + pair[0].length())
	return name + name.right(1)


func _guests(base: Transform2D) -> void:
	_heading("Gerald's guest book", base)
	var naps := Ledger.count("gerald")
	for i in mini(naps, GUESTS.size() + 1):
		var y := 98.0 + i * 38.0
		Ink.write(self, "%d." % (i + 1), Vector2(0, y), 21, QUIET)
		if i < GUESTS.size():
			Ink.write(self, GUESTS[i], Vector2(44, y), 24)
			continue
		var name := misspelt(Ledger.name_or_not())
		name = name.left(1).to_upper() + name.substr(1)
		var more := "" if naps == 10 else ", and %d more times" % (naps - 10) if naps > 11 else ", and once more"
		Ink.write(self, name + more, Vector2(44, y), Ink.fitting(name + more, WIDE - 44.0, 27, Ink.tall), RED, Ink.tall)
	_remark("Nobody has lain down here yet." if naps == 0 else "Comments: none. Tea: his own." if naps < 10 else "That is not how it is spelt. Nobody will tell him.", 508)


## Gerald's postcards, and what the street said about outfits that go together.
func _kept(base: Transform2D) -> void:
	_heading("Post", base)
	var cards := mini(Ledger.count("postcards"), Gerald.POSTCARDS.size())
	for i in cards:
		Ink.write(self, Gerald.POSTCARDS[i], Vector2(8, 98 + i * 34), Ink.fitting(Gerald.POSTCARDS[i], WIDE - 8.0, 22))
	if cards == 0:
		Ink.write(self, "None. Nobody writes from up there.", Vector2(8, 98), 22, QUIET)
	Ink.write(self, "Remarks about my clothes".to_upper(), Vector2(0, 262), 28, RED, Ink.tall)
	draw_line(Vector2(0, 271), Vector2(WIDE, 270), Ink.INK, 2.0, true)
	var y := 302.0
	for id: String in Ledger.SETS:
		var worn: bool = id in Ledger.sets
		Ink.write(self, Ledger.SETS[id].name if worn else "? ? ?", Vector2(8, y), 22, Ink.INK if worn else QUIET, Ink.tall)
		Ink.write(self, Ledger.SETS[id].line if worn else "Hat, coat and shovel from one world, worn to work.", Vector2(8, y + 24), 20, RED if worn else QUIET)
		y += 58.0


## The Daily Graves of the last days, the latest on top.
func _days(base: Transform2D) -> void:
	_heading("The Daily Grave", base)
	var dates: Array = Ledger.daily.keys()
	dates.sort()
	dates.reverse()
	for i in dates.size():
		var day: Dictionary = Ledger.daily[dates[i]]
		var y := 98.0 + i * 40.0
		var words := "%s %s" % [ENDED.get(day.result, "?"), Content.STRATA[clampi(int(day.world), 1, Content.STRATA.size()) - 1].name.replace("The ", "the ")]
		var spent := "%d:%02d" % [int(day.time) / 60, int(day.time) % 60] if day.result != "left" else ""
		Ink.write(self, dates[i].substr(5).replace("-", "/"), Vector2(0, y), 21, QUIET, Ink.tall)
		Ink.write(self, words, Vector2(66, y), Ink.fitting(words, 330, 22), Ink.INK if day.result == "won" else RED)
		Ink.write(self, spent, Vector2(WIDE - Ink.width(spent, 22, Ink.tall), y), 22, Ink.INK, Ink.tall)
	if dates.is_empty():
		Ink.write(self, "None dug yet. There is one every day.", Vector2(0, 98), 22, QUIET)


func _day_rules(base: Transform2D) -> void:
	_heading("House rules", base)
	var rules := ["One grave a day, and everybody gets the same one.", "The same tools for everybody. Yours stay in the shed.", "One chance. It is used up when you jump in,", "and walking out does not give it back.", "Nothing you find in it comes home.", "The next one opens at midnight.", "Dug is dug, whatever your clock says."]
	for i in rules.size():
		Ink.write(self, rules[i], Vector2(0, 102 + i * 40), Ink.fitting(rules[i], WIDE, 23))
	var won := Ledger.daily.values().filter(func(day): return day.result == "won").size()
	if won > 0:
		_remark("Came back up from %s of the last %d." % [["none", "one", "two"][won] if won < 3 else str(won), Ledger.daily.size()], 508)


## The four at the bottom: how often, how fast.
func _records_page(base: Transform2D) -> void:
	_heading("Fights with the gentry", base)
	for i in 4:
		var boss: String = Content.STRATA[i].boss
		var sum: Dictionary = _records[boss]
		var fought: bool = sum.won + sum.lost + sum.left > 0
		var y := 74.0 + i * 117.0
		_portrait(boss, fought, Rect2(0, y, 124, 116))
		var title: String = Content.STRATA[i].boss_name.get_slice(",", 0) if fought else "? ? ?"
		Ink.write(self, title, Vector2(138, y + 38), Ink.fitting(title, WIDE - 138.0, 25, Ink.tall), Ink.INK if fought else QUIET, Ink.tall)
		if not fought:
			Ink.write(self, "No fight on the books.", Vector2(138, y + 66), 20, QUIET)
			continue
		var much := "won %d, lost %d" % [sum.won, sum.lost] + (", walked out %d" % sum.left if sum.left > 0 else "")
		Ink.write(self, much, Vector2(138, y + 65), 20, RED)
		Ink.write(self, "best fight %s, usually %s" % [clock(sum.best), clock(sum.usual)] if sum.usual > sum.best else "best fight %s" % clock(sum.best) if sum.best > 0.0 else "Before anybody held a watch." if sum.won > 0 else "Still standing.", Vector2(138, y + 91), 20, QUIET)


static func clock(seconds: float) -> String:
	return "%d:%02d" % [int(seconds) / 60, int(seconds) % 60]


## A line for each, the latest on top.
func _last_fights(base: Transform2D) -> void:
	_heading("The last fights", base)
	if fights.is_empty():
		Ink.write_column(self, "Nothing here yet. Every fight with one of the four is written down from now on, won or not.", Vector2(WIDE / 2.0, 104), WIDE - 30.0, 22, QUIET)
		return
	var more := _most() > 0
	var ends := WIDE - (18.0 if more else 0.0)
	for head in [["time", 226.0], ["hits", 276.0]]:
		Ink.write(self, head[0], Vector2(head[1] - Ink.width(head[0], 17), 84), 17, QUIET)
	for i in mini(LINES, fights.size()):
		var fight: Dictionary = fights[first + i]
		var y := 112.0 + i * 34.0
		var hits := 0
		for blow: Dictionary in fight.hits.values():
			hits += int(blow.n)
		var time := clock(fight.seconds)
		Ink.write(self, CALLED.get(fight.boss, "?"), Vector2(0, y), 23)
		Ink.write(self, Ledger.DIFFICULTIES.get(fight.difficulty, {"name": "?"}).name, Vector2(88, y), 19, QUIET)
		Ink.write(self, time, Vector2(226.0 - Ink.width(time, 21, Ink.tall), y), 21, Ink.INK, Ink.tall)
		Ink.write(self, str(hits), Vector2(276.0 - Ink.width(str(hits), 21, Ink.tall), y), 21, Ink.INK, Ink.tall)
		var ended := how_it_ended(fight)
		Ink.write(self, ended, Vector2(292, y), Ink.fitting(ended, ends - 292.0, 21), Ink.INK if fight.result == "won" else RED if fight.result == "lost" else QUIET)
	if more:
		var low := 112.0 + (LINES - 1) * 34.0 + 6.0
		var high := maxf((low - 92.0) * LINES / fights.size(), 30.0)
		var top := lerpf(92.0, low - high, float(first) / _most())
		draw_line(Vector2(WIDE - 3, 92), Vector2(WIDE - 3, low), Color(Ink.INK, 0.35), 3.0, true)
		draw_line(Vector2(WIDE - 3, top), Vector2(WIDE - 3, top + high), RED, 7.0, true)
	_remark("%d to %d of %s" % [first + 1, first + LINES, thousands(fights.size())] if more else "The first one on the books." if fights.size() == 1 else "All since this book was opened.", 520)


## Growths on the left, a row or more for each family; relics on the right, the cursed ones at the end.
func _lay_out_things() -> void:
	var y := 88.0
	for family: String in FAMILIES:
		var ids := Content.MUTATIONS.keys().filter(func(id): return Content.MUTATIONS[id].family == family)
		for i in ids.size():
			things[ids[i]] = Rect2(Vector2(i % 8, i / 8) * THING + Vector2(0, y), THING)
		y += ceili(ids.size() / 8.0) * THING.y + 22.0
	var found := Content.RELICS.keys()
	for i in found.size():
		things[found[i]] = Rect2(Vector2(i % 8, i / 8) * THING + Vector2(RIGHT.x - LEFT.x, 88), THING)
	var row := ceili(found.size() / 8.0)
	var cursed := Content.CURSED.keys()
	for i in cursed.size():
		things[cursed[i]] = Rect2(Vector2(8 - cursed.size() + i, row - 1) * THING + Vector2(RIGHT.x - LEFT.x, 88), THING)
	chosen = [things.keys()[0], found[0]]
	_last_chosen = chosen[0]


func _choose(id: String) -> void:
	if id == _last_chosen:
		return
	_last_chosen = id
	chosen[0 if Content.MUTATIONS.has(id) else 1] = id
	Ink.sound("menu_move")


func _point(at: Vector2) -> void:
	for id: String in things:
		if things[id].has_point(at - LEFT):
			_choose(id)


## One of them in its table; what the writing is about has a frame round it.
func _thing(id: String, off: float) -> void:
	var box: Rect2 = things[id]
	box.position.x -= off
	if id in chosen:
		var lit := 1.0 if id == _last_chosen else 0.4
		draw_colored_polygon(PackedVector2Array([box.position + Vector2(3, 2), Vector2(box.end.x - 4, box.position.y + 1), box.end - Vector2(2, 2), Vector2(box.position.x + 5, box.end.y - 1)]), Color(Ink.RUST, 0.22 * lit))
		draw_polyline(PackedVector2Array([box.position + Vector2(3, 2), Vector2(box.end.x - 4, box.position.y + 1), box.end - Vector2(2, 2), Vector2(box.position.x + 5, box.end.y - 1), box.position + Vector2(3, 2)]), Color(RED, lit), 2.0, true)
	Ink.icon(self, id, box.get_center(), 43.0)


func _growths(base: Transform2D) -> void:
	_heading("What grows on me", base)
	for id: String in things:
		if Content.MUTATIONS.has(id):
			_thing(id, 0.0)
	for family: String in FAMILIES:
		var head: Rect2 = things[Content.MUTATIONS.keys().filter(func(id): return Content.MUTATIONS[id].family == family)[0]]
		Ink.write(self, FAMILIES[family], head.position + Vector2(4, -5), 19, RED)
	var id: String = chosen[0]
	var info: Dictionary = Content.MUTATIONS[id]
	var y := _about(id, info.name, "%s. %s" % [Content.PLACES[info.place], _times("Grew", Ledger.count("grew_" + id))], 330.0)
	for tier in [1, 2, 3]:
		Ink.write(self, str(tier), Vector2(8, y + 1), 25, RED, Ink.tall)
		y = _told(Content.does(id, tier), 34.0, y, 18) + 6.0


func _relics(base: Transform2D) -> void:
	_heading("What I took along", base)
	Ink.write(self, "Relics", Vector2(4, 83), 19, RED)
	for id: String in things:
		if not Content.MUTATIONS.has(id):
			_thing(id, RIGHT.x - LEFT.x)
	var first_curse: Rect2 = things[Content.CURSED.keys()[0]]
	var id: String = chosen[1]
	var cursed: bool = Content.CURSED.has(id)
	draw_line(first_curse.position - Vector2(RIGHT.x - LEFT.x + 4, -6), Vector2(first_curse.position.x - RIGHT.x + LEFT.x - 4, first_curse.end.y - 6), Color(RED, 0.8), 2.0, true)
	Ink.write(self, "cursed", Vector2(first_curse.position.x - RIGHT.x + LEFT.x + 4, first_curse.end.y + 14), 19, RED)
	var info: Dictionary = Content.CURSED[id] if cursed else Content.RELICS[id]
	var y := _about(id, info.name, _times("Taken", Ledger.count("took_" + id)), 330.0)
	y = _told(info.text, 0.0, y, 21) + 12.0
	for pair: Dictionary in Content.SYNERGIES.values():
		var others: Array = pair.needs.filter(func(need): return id not in _any_of(need))
		if others.size() < pair.needs.size():
			y = _told("Pair with %s: %s" % [" and ".join(others.map(func(need): return _either(_any_of(need).map(Pairs.name_of)))), pair.name], 0.0, y, 19, QUIET) + 6.0


static func _either(names: Array) -> String:
	return names[0] if names.size() == 1 else ", ".join(names.slice(0, -1)) + " or " + names[-1]


static func _any_of(need: Variant) -> Array:
	return need if need is Array else [need]


## Its picture, its name and a line below. Returns where the text goes on.
func _about(id: String, name: String, below: String, y: float) -> float:
	draw_line(Vector2(0, y - 32), Vector2(WIDE, y - 33), Color(Ink.INK, 0.5), 1.5, true)
	Ink.icon(self, id, Vector2(34, y + 2), 62.0)
	Ink.write(self, name, Vector2(78, y), Ink.fitting(name, WIDE - 78.0, 29, Ink.tall), Ink.INK, Ink.tall)
	Ink.write(self, below, Vector2(78, y + 24), 19, QUIET)
	return y + 60.0


## Writes from the left and returns where the next line would be.
func _told(text: String, x: float, y: float, size: int, color := Ink.INK) -> float:
	text = text.left(1).to_upper() + text.substr(1) + "."
	Ink.write_lines(self, text, Vector2(x, y), WIDE - x, size, color)
	return y + Ink.plain.get_multiline_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, WIDE - x, size).y


static func _times(what: String, n: int) -> String:
	return "%s %s" % [what, "once" if n == 1 else "%s times" % thousands(n)] if n > 0 else "No tally yet"


static func how_it_ended(fight: Dictionary) -> String:
	if fight.result != "lost":
		return "won" if fight.result == "won" else "walked out"
	return "lost" if fight.by == fight.boss else "lost to " + BY.get(fight.by, "somebody")


func _own_dig(base: Transform2D) -> void:
	_heading("My own dig", base)
	var runs := Ledger.count("runs")
	var known: Array = Ledger.layers.values()
	_rows([["Graves dug", runs], ["Layers, settled", runs / 10], ["of which undated", runs / 10 - known.size()], ["Still loose", runs % 10]])
	var most := {}
	for layer: Dictionary in known:
		if layer.result != "won" and layer.by != "":
			most[layer.by] = most.get(layer.by, 0) + 1
	if most.is_empty():
		Ink.draw(self, "stone", Vector2(WIDE / 2.0 - 95.0, 284), 0.5)
	else:
		var by: String = most.keys().reduce(func(a, b): return b if most[b] >= most[a] else a)
		var texture := dig.picture(by)
		var part := texture.get_size() * minf(176.0 / texture.get_width(), 190.0 / texture.get_height())
		draw_texture_rect(texture, Rect2(Vector2(96, 371) - part / 2.0, part), false)
		Ink.write(self, "The usual suspect", Vector2(208, 356), Ink.fitting("The usual suspect", WIDE - 208.0, 30, Ink.tall), RED, Ink.tall)
		var text := "The only one so far." if known.size() == 1 else "Turns up in %s of %s layers." % [_number(most[by]), _number(known.size())]
		Ink.write(self, text, Vector2(208, 388), Ink.fitting(text, WIDE - 208.0, 22), QUIET)
	_remark("The shovel is still clean." if runs == 0 else "Ten graves make a layer." if runs < 10 else "The deeper, the older." + (" Keep going down." if dig.deepest() > 0.0 else ""), 508)


static func _number(n: int) -> String:
	return ["none", "one", "two", "three", "four", "five", "six"][n] if n < 7 else str(n)
