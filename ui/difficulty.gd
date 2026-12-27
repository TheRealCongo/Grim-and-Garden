extends Control
## Four ways to be buried, asked before every new grave. Use Difficulty.ask(); it closes itself again.

signal leave

const Ink := preload("res://ui/ink.gd")
const Plank := preload("res://ui/plank.gd")
const Tag := preload("res://ui/tag.gd")
const SeedCard := preload("res://ui/seed_card.gd")
const Seeds := preload("res://seeds.gd")
const Ledger := preload("res://ledger.gd")
const Progress := preload("res://progress.gd")

const FOOT := 470.0  # where the stones stand

var progress: RefCounted
var shelves: RefCounted  # what a hardcore grave would begin with
var stones := {}
var back: Plank
var seed_tag := Tag.new("", Rect2(846, 648, 226, 48), -0.015)  # for whoever may choose the land
var picked := ""


## One of the four, on a stone.
class Stone extends "res://ui/plank.gd":
	const NAMES := {"easy": Vector2(-8, -122), "medium": Vector2(-10, -118), "hard": Vector2(-12, -140), "hardcore": Vector2(-10, -164)}  # from its foot
	var id := ""

	func _init(what: String, box: Rect2) -> void:
		super(Ledger.DIFFICULTIES[what].name, box)
		id = what

	func _draw() -> void:
		var foot := Vector2(size.x / 2.0, size.y)
		var grown := 1.0 + 0.07 * lit - 0.05 * kick
		if lit > 0.0:
			var around := PackedVector2Array()
			for i in 19:
				var turn := i * TAU / 19.0
				var at := Vector2(cos(turn) * 150.0, -150.0 + sin(turn) * 176.0) * (1.0 + 0.05 * sin(i * 2.6))
				around.append(foot + Vector2(at.x, minf(at.y, -18.0)))  # it does not shine into the ground
			draw_colored_polygon(around, Color(1.05, 1.0, 0.84, lit * 0.9), Ink.on_sheet(around), Ink.picture("sheet"))
			around.append(around[0])
			draw_polyline(around, Color(Ink.INK, lit), 3.0, true)
		var base := Transform2D(0.0, Vector2.ONE * grown, 0.0, foot)
		draw_set_transform_matrix(base)
		Ink.draw(self, "x_grave_" + id, Vector2(-130, -312))
		var color := Ink.INK if id != "hardcore" else Ink.BONE
		Ink.poster(self, label, NAMES[id], Ink.fitting(label.to_upper(), 132, 40, Ink.tall), color, true, base)


## Asks over `parent`. `then` is called once it is chosen; going back only closes it.
static func ask(parent: Control, the_progress: RefCounted, then: Callable) -> Control:
	var screen: Control = load("res://ui/difficulty.gd").new(the_progress)
	var before := parent.get_viewport().gui_get_focus_owner()
	parent.add_child(screen)
	for id: String in screen.stones:
		screen.stones[id].pressed.connect(func():
			the_progress.choose(id)
			Ledger.difficulty = id
			Ledger.save_file()
			then.call())
	screen.leave.connect(func():
		Seeds.next = ""
		screen.queue_free()
		if is_instance_valid(before):
			before.grab_focus())
	return screen


func _init(the_progress: RefCounted) -> void:
	progress = the_progress
	shelves = progress
	if progress.difficulty != "hardcore":
		shelves = Progress.new()
		shelves.path = progress.hardcore_path if progress.path != "" else ""
		shelves.load_file()
	for id: String in Ledger.DIFFICULTIES:
		var stone := Stone.new(id, Rect2(66 + stones.size() * 300, FOOT - 300, 250, 300))
		stone.focus_entered.connect(func(): picked = id)
		add_child(stone)
		stones[id] = stone
	back = Plank.new("Back", Rect2(1090, 644, 156, 56), 0.025)
	back.pressed.connect(leave.emit)
	add_child(back)
	seed_tag.pressed.connect(_choose_seed)
	add_child(seed_tag)
	_name_seed()


func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	mouse_filter = MOUSE_FILTER_STOP
	var list: Array = stones.values()
	for i in list.size():
		_lead(list[i], list[i - 1], list[(i + 1) % list.size()], back, seed_tag)
	_lead(seed_tag, seed_tag, seed_tag, list[-1], back)
	_lead(back, back, back, seed_tag, list[-1])
	stones[progress.difficulty].grab_focus()


## All ways are named, so that the keys never reach the buttons below this screen.
func _lead(from: Control, left: Control, right: Control, over: Control, below: Control) -> void:
	from.focus_neighbor_left = from.get_path_to(left)
	from.focus_neighbor_right = from.get_path_to(right)
	from.focus_previous = from.focus_neighbor_left
	from.focus_next = from.focus_neighbor_right
	from.focus_neighbor_top = from.get_path_to(over)
	from.focus_neighbor_bottom = from.get_path_to(below)


## Beat the Count, and you may say which land it is.
func _choose_seed() -> void:
	if Seeds.is_open():
		Ink.lay_over(self, SeedCard.new(), _name_seed)
	else:
		Ink.sound("menu_refused")
		seed_tag.shudder = 1.0


func _name_seed() -> void:
	seed_tag.label = "Seed " + Seeds.next if Seeds.next != "" else "Enter Seed"


func _exit_tree() -> void:
	Ink.put_away()


func _input(event: InputEvent) -> void:
	Ink.notice(event)
	if get_child(-1).is_in_group("over"):
		return
	if event.is_action_pressed("ui_cancel"):
		get_viewport().set_input_as_handled()
		Ink.sound("menu_back")
		leave.emit()
	elif event.is_action_pressed("restart") and not event.is_action_pressed("ui_accept"):
		get_viewport().set_input_as_handled()


func _process(_delta: float) -> void:
	queue_redraw()


func _draw() -> void:
	Ink.draw(self, "x_graves_back", Vector2.ZERO)
	Ink.poster(self, "How would you like to be buried?", Vector2(640, 72), 44, Ink.INK, true)
	var i := 0
	for id: String in stones:
		Ink.write_column(self, Ledger.DIFFICULTIES[id].text, Vector2(191 + i * 300, 506), 252, 21, Ink.BONE if id == picked else Ink.PALE)
		i += 1
	if seed_tag.has_focus():
		Ink.write(self, _about_seed(), Vector2(66, 604), 23, Ink.BONE)
	if not Seeds.is_open():
		Ink.draw(self, "lock", seed_tag.position + Vector2(-34, 2), 0.7)
	if back.has_focus() or seed_tag.has_focus() or picked == "":
		return
	var info: Dictionary = Ledger.DIFFICULTIES[picked]
	if picked == "hardcore":
		var x := _draw_numbers(info, 580)
		if info.hp < 1.0:  # or it looks like a mistake next to Hard
			Ink.write(self, "Softer vermin. Bare shelves and one life are hard enough.", Vector2(x, 579), 21, Ink.BONE)
		Ink.write(self, "Die, give up or quit in the middle, and its seeds, upgrades and keys are gone.", Vector2(66, 622), 23, Color("f0a183"))
		Ink.write(self, "The ledger and your clothes stay. Your other graves are never touched.", Vector2(66, 652), 21, Ink.BONE)
		Ink.write(self, _kept(), Vector2(66, 684), 21, Ink.OCHRE)
	else:
		_draw_numbers(info, 604)
		Ink.write(self, "Death costs nothing but the walk back. Seeds and upgrades are kept.", Vector2(66, 648), 21, Ink.BONE)


## Returns where it ends.
func _draw_numbers(info: Dictionary, y: float) -> float:
	var x := 66.0
	for pair in [["vermin health", info.hp], ["vermin bite", info.damage], ["seeds", info.seeds]]:
		var number := "%d%%" % roundi(pair[1] * 100.0)
		Ink.write(self, number, Vector2(x, y), 30, Ink.OCHRE, Ink.tall)
		x += Ink.width(number, 30, Ink.tall) + 8.0
		Ink.write(self, pair[0], Vector2(x, y - 1), 21, Ink.BONE)
		x += Ink.width(pair[0], 21) + 40.0
	return x


func _about_seed() -> String:
	if not Seeds.is_open():
		return "Beat Count Compost once, and you may choose the land you dig in."
	return "The same seed is the same land. For this grave only." if Seeds.next != "" else "Type in the seed of a grave, and you dig in the same land again."


func _kept() -> String:
	var levels: int = shelves.bought.values().reduce(func(sum, level): return sum + level, 0)
	if shelves.seeds == 0 and levels == 0 and shelves.keys.is_empty():
		return "It has shelves of its own. They are empty."
	return "On its own shelves: %d %s, %d %s, %d %s" % [shelves.seeds, "seed" if shelves.seeds == 1 else "seeds", levels, "upgrade" if levels == 1 else "upgrades", shelves.keys.size(), "key" if shelves.keys.size() == 1 else "keys"]
