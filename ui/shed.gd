extends Control
## The tool shed: the two tools for the next grave are chosen here, new ones and their steps are bought with heirloom seeds. A
## press takes a tool along once it is his, with the mouse the second one; a step is bought on its own card below the tools. What the tools are is in tools.gd.
## The shed is painted by ui/source/shed.py.

signal leave

const Ink := preload("res://ui/ink.gd")
const Tag := preload("res://ui/tag.gd")
const Bench := preload("res://ui/bench.gd")
const Tools := preload("res://tools.gd")
const Ledger := preload("res://ledger.gd")

const PLACES := {"shovel": Vector2(36, 150), "rake": Vector2(226, 150), "scythe": Vector2(416, 150), "trowel": Vector2(606, 150), "sprayer": Vector2(820, 153), "wheezer": Vector2(1020, 153)}  # as in shed.py
const PICTURE := Vector2(200, 240)
const JAR := Vector2(966, 1)
const BUY := Rect2(984, 476, 272, 88)
const WRITING := 1204.0  # how wide the writing on the earth may be
const DAILY := "A Daily Grave always has the Shovel and the Sprayer."


## Pressed once with the mouse it is only picked; the shed knows what else a press does.
class Ware extends "res://ui/plank.gd":
	var stamp := 0.0  # jumps to 1 when bought
	var _only_picked := false

	func _init(text: String, box: Rect2, lean: float) -> void:
		super(text, box, lean)
		mouse_entered.disconnect(grab_focus)  # or the way to the Buy button would change your choice
		focus_entered.connect(func(): _only_picked = Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT))

	## Whether this press was the click that picked it.
	func only_picked() -> bool:
		var was := _only_picked
		_only_picked = false
		return was

	func _pressed() -> void:
		pass  # the shed knows what comes of it

	func _process(delta: float) -> void:
		super(delta)
		stamp = move_toward(stamp, 0.0, delta * 1.8)

	func price(seeds: int, able: bool, right: float, base: float, color: Color) -> void:
		var count := str(seeds)
		var x := right - Ink.width(count, 22)
		Ink.write(self, count, Vector2(x, base), 22, color)
		Ink.draw(self, "seed", Vector2(x - 24, base - 21), 0.8)
		if not able:  # crossed out
			draw_line(Vector2(x - 26, base + 3), Vector2(right + 4, base - 15), Ink.BLOOD.lerp(color, lit), 2.6, true)


## A tool on its hook, with its label.
class Hook extends Ware:
	const FOOT := 276.0  # the middle of the label

	var id := ""
	var progress: RefCounted
	var shown := false  # it is the one the cards below are about

	func _init(tool: String, the_progress: RefCounted, lean: float) -> void:
		super(Tools.TOOLS[tool].name.trim_prefix("the "), Rect2(PLACES[tool], Vector2(190, 312)), lean)
		id = tool
		progress = the_progress

	func is_taken() -> bool:
		return progress.carries(Tools.TOOLS[id].place) == id

	func _draw() -> void:
		var tool: Dictionary = Tools.TOOLS[id]
		var owned: bool = progress.owns(id)
		var middle := PICTURE / 2.0
		var light := maxf(lit, 0.6 if shown else 0.0)
		if light > 0.0:
			Ink.draw(self, "hole", middle - Vector2.ONE * 125.0, 1.14, Color(1, 1, 1, light * 0.75))
		var grown := 1.0 + 0.04 * maxf(lit, 0.4 if is_hovered() else 0.0) + 0.16 * sin(stamp * PI) - 0.05 * kick
		draw_set_transform(middle, shudder * sin(shudder * 40.0) * 0.08, Vector2.ONE * grown)
		Ink.draw(self, "tool_" + id + ("" if owned else "_dear"), -middle, 1.25)
		var base := Transform2D(tilt + shudder * sin(shudder * 40.0) * 0.04, Vector2(middle.x, FOOT))
		draw_set_transform_matrix(base)
		var box := Rect2(-92, -36, 184, 72)
		Ink.strip(self, other("label_plain") if owned else "label_dear", box, 26)
		if lit > 0.0:
			Ink.strip(self, "label_lit", box, 26, Color(1, 1, 1, lit))
		var color := Ink.WRITTEN.lerp(Ink.BONE, lit)
		Ink.write_middle(self, label, Vector2(0, -5), Ink.fitting(label, 158, 23), color)
		var lacks: Dictionary = progress.lacks(id)
		if owned:
			Ink.tally(self, Vector2(-6.5 * tool.steps.size(), 19), progress.steps(id), tool.steps.size(), color)
		elif lacks.is_empty():
			price(tool.seeds, progress.can_buy_tool(id), 22, 21, color)
		else:
			Ink.write_middle(self, "%d of %d" % [lacks.count, lacks.need] if lacks.need > 0 else "to be found", Vector2(0, 20), 20, color)
		if is_taken():
			draw_set_transform(Vector2(middle.x, -26), -0.05)
			Ink.draw(self, "x_treat_new", Vector2(-70, -37), 2.2)
			Ink.write_middle(self, "with you", Vector2(5, 8), 23, Ink.BONE)


## A step of the tool above: what it does, and what it costs.
class Step extends Ware:
	var index := 0
	var tool := ""
	var progress: RefCounted

	func _init(which: int, the_progress: RefCounted) -> void:
		super("", Rect2(52 + which * 308, 466, 298, 112), [-0.008, 0.007, -0.005][which])
		index = which
		progress = the_progress

	func info() -> Dictionary:
		return Tools.TOOLS[tool].steps[index]

	func is_his() -> bool:
		return index < progress.steps(tool)

	func is_next() -> bool:
		return progress.owns(tool) and index == progress.steps(tool)

	func _draw() -> void:
		var near := 0.35 if is_hovered() else 0.0
		var bright := lerpf(1.0 if is_his() or is_next() else 0.74, 1.0, lit)
		self_modulate = Color(bright, bright, bright)
		draw_set_transform_matrix(Transform2D(tilt + shudder * sin(shudder * 40.0) * 0.03, Vector2.ONE * (1.0 + 0.03 * maxf(lit, near) + 0.08 * sin(stamp * PI) - 0.03 * kick), 0.0, size / 2.0) * Transform2D(0.0, -size / 2.0))
		Ink.card(self, Rect2(Vector2.ZERO, size).grow_individual(13, 15, 11, 13))  # its paper ends well inside its picture
		if lit > 0.0:
			Ink.draw(self, "hand", Vector2(-54.0 + sin(Time.get_ticks_msec() / 160.0) * 3.0, 14), 0.55, Color(Ink.BONE, lit))
		var step := info()
		Ink.write(self, step.name, Vector2(18, 33), Ink.fitting(step.name, 190, 23), Ink.BLOOD)
		if is_his():
			Ink.write(self, "yours", Vector2(278 - Ink.width("yours", 21), 33), 21, Ink.LEAF)
		else:
			price(step.seeds, step.seeds <= progress.seeds, 276, 33, Ink.WRITTEN)
		Ink.write_lines(self, step.text, Vector2(18, 57), 266, 18, Ink.WRITTEN)


var progress: RefCounted
var waiting := false  # a run is still going, so nothing may be bought or changed
var after_run := false  # opened from the bench after a run: it stays with the shelves of that run
var hooks := {}
var steps := []
var tool := ""  # the one the cards are about
var back := Tag.new("Back", Rect2(24, 20, 112, 46), -0.02)  # where the Greenhouse has it
var shelves: Tag = null  # to the hardcore shed and back, once there is one
var picked: Control  # what the writing below is about
var _seeds: Array[Dictionary] = []  # on their way from the jar
var _shown_seeds := 0.0  # the count runs down instead of jumping
var _word := ""  # what just happened
var _word_left := 0.0
var _no := 0.0  # the button shakes its head
var _over := Control.new()  # drawn above the tools


func _init(the_progress: RefCounted, is_waiting := false, is_after_run := false) -> void:
	progress = the_progress
	waiting = is_waiting
	after_run = is_after_run
	_shown_seeds = progress.seeds


func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	mouse_filter = MOUSE_FILTER_STOP
	for i in Tools.TOOLS.size():
		var id: String = Tools.TOOLS.keys()[i]
		hooks[id] = Hook.new(id, progress, [-0.03, 0.02, -0.015, 0.03, -0.02, 0.025][i])
		hooks[id].pressed.connect(_hook_pressed.bind(hooks[id]))
		add_child(hooks[id])
	for i in 3:
		steps.append(Step.new(i, progress))
		steps[i].pressed.connect(_step_pressed.bind(steps[i]))
		add_child(steps[i])
	if not waiting and not after_run and (progress.difficulty == "hardcore" or (progress.path != "" and FileAccess.file_exists(progress.hardcore_path))):
		shelves = Tag.new("", Rect2(640, 20, 270, 46), -0.012)
		shelves.pressed.connect(_change_shelves)
		add_child(shelves)
		_name_shelves()
	back.pressed.connect(leave.emit)
	add_child(back)
	_over.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	_over.mouse_filter = MOUSE_FILTER_IGNORE
	_over.draw.connect(_draw_over)
	add_child(_over)
	picked = hooks[progress.carries("hand")]
	_show_tool(picked.id)
	picked.grab_focus()


func _exit_tree() -> void:
	Ink.put_away()


## Hangs the cards of a tool below it, and says where the arrows lead: the way back, below it the tools, below them their steps.
func _show_tool(id: String) -> void:
	tool = id
	for hook: Hook in hooks.values():
		hook.shown = hook.id == id
	for step: Step in steps:
		step.visible = step.index < Tools.TOOLS[id].steps.size()
		if step.visible:
			step.tool = id
	var here: Array = steps.filter(func(step): return step.visible)
	var row: Array = hooks.values()
	var next: Control = here[mini(progress.steps(id), here.size() - 1)]
	for i in row.size():
		_lead(row[i], [row[maxi(i - 1, 0)], back, row[mini(i + 1, row.size() - 1)], next])
	for i in here.size():
		_lead(here[i], [here[maxi(i - 1, 0)], hooks[id], here[mini(i + 1, here.size() - 1)], here[i]])
	_lead(back, [back, back, shelves if shelves != null else back, hooks[id]])
	if shelves != null:
		_lead(shelves, [back, shelves, shelves, hooks[id]])


func _lead(from: Control, to: Array) -> void:  # left, up, right, down
	for side in 4:
		from.set_focus_neighbor(side, from.get_path_to(to[side]))
	from.focus_next = from.get_path_to(to[2] if to[2] != from else to[3] if to[3] != from else back)
	from.focus_previous = from.get_path_to(to[0] if to[0] != from else to[1] if to[1] != from else back)


## Hardcore has a shed of its own.
func _change_shelves() -> void:
	progress.choose("medium" if progress.difficulty == "hardcore" else "hardcore")
	Ledger.difficulty = progress.difficulty
	Ledger.save_file()
	_name_shelves()
	_show_tool(progress.carries("hand"))


func _name_shelves() -> void:
	shelves.label = "to the usual shed" if progress.difficulty == "hardcore" else "to the hardcore shed"


func _hook_pressed(hook: Hook) -> void:
	if hook.only_picked():
		return
	if progress.owns(hook.id):
		take(hook)
	else:
		buy(hook)


func _step_pressed(step: Step) -> void:
	if not step.only_picked():
		buy(step)


func take(hook: Hook) -> void:
	if hook.is_taken():
		_say("It goes with you already.")
		Ink.sound("menu_confirm")
	elif waiting:
		_refuse(hook, "Finish the grave you are in first.")
	else:
		progress.carry(hook.id)
		hook.stamp = 0.6
		Ink.sound("menu_confirm")
		_say("Into your hand." if Tools.TOOLS[hook.id].place == "hand" else "Onto your back.")


## A tool, or the next step of the one that is his.
func buy(ware: Ware) -> void:
	var why: String = progress.SHUT if progress.is_shut() else _why_not(ware)
	if why != "":
		_refuse(ware, why)
		return
	var price: int = progress.tool_price(tool)
	progress.buy_tool(tool)
	if ware is Hook:
		progress.carry(tool)
	ware.stamp = 1.0
	Ink.sound("menu_buy")
	for i in mini(price, 24):
		_seeds.append({"wait": i * 0.022, "way": 0.0, "to": ware.get_rect().get_center(), "bend": randf_range(-90, 60)})
	_say("Yours for good, and it goes with you." if ware is Hook else "Yours for good.")
	_show_tool(tool)


## Why this cannot be bought, or nothing.
func _why_not(ware: Ware) -> String:
	if ware is Step and ware.is_his():
		return "That is yours already."
	if waiting:
		return "Finish the grave you are in first."
	if ware is Hook:
		var lacks: Dictionary = progress.lacks(ware.id)
		if not lacks.is_empty():
			return "Nobody sells rust. You will have to find it." if lacks.need == 0 else "Not yet: %d of %d." % [lacks.count, lacks.need]
	elif not progress.owns(tool):
		return "First the tool, then its steps."
	elif not ware.is_next():
		return "First comes %s." % Tools.TOOLS[tool].steps[progress.steps(tool)].name
	return "" if progress.can_buy_tool(tool) else "Not enough seeds. Every grave holds a few more."


func _refuse(ware: Ware, why: String) -> void:
	_say(why)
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
		get_viewport().set_input_as_handled()  # the bench below this screen would start digging


## The button on the earth is for the mouse; it stays out of the way of the arrow keys.
func _gui_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT and BUY.has_point(event.position) and button()[1] != "note":
		if picked is Hook and progress.owns(picked.id):
			take(picked)
		elif picked is Ware:
			buy(picked)
		else:
			picked.pressed.emit()


func _process(delta: float) -> void:
	var focus := get_viewport().gui_get_focus_owner()
	if focus != null and focus != picked and focus.get_parent() == self:
		picked = focus
		_word_left = 0.0
		if picked is Hook and picked.id != tool:
			_show_tool(picked.id)
	_word_left = maxf(_word_left - delta, 0.0)
	_no = move_toward(_no, 0.0, delta * 2.5)
	_shown_seeds = move_toward(_shown_seeds, progress.seeds, delta * maxf(18.0, absf(_shown_seeds - progress.seeds) * 4.0))
	for flying in _seeds.duplicate():
		flying.wait -= delta
		if flying.wait <= 0.0:
			flying.way += delta * 2.4
			if flying.way >= 1.0:
				_seeds.erase(flying)
	queue_redraw()
	_over.queue_redraw()


func _draw() -> void:
	Ink.draw(self, "x_shed_back", Vector2.ZERO)
	Ink.poster(self, "The Tool Shed" if progress.difficulty != "hardcore" else "Hardcore shed", Vector2(204, 60), 46)
	Ink.hint(self, "back", Vector2(144, 43), 29)
	Ink.draw(self, "jar_%d" % Bench.filling(roundi(_shown_seeds)), JAR, 0.27)
	var count := str(roundi(_shown_seeds))
	var wide := Ink.poster(self, count, JAR + Vector2(70, 58), 46)
	Ink.write(self, "heirloom", JAR + Vector2(80 + wide, 41), 19)
	Ink.write(self, "seeds", JAR + Vector2(80 + wide, 61), 19)
	_draw_writing()


## Title, a line on how things stand, and the lines below.
func words() -> Dictionary:
	if picked is Hook:
		var info: Dictionary = Tools.TOOLS[picked.id]
		var lacks: Dictionary = progress.lacks(picked.id)
		var state := "%d seeds, and it is yours" % info.seeds
		if progress.owns(picked.id):
			state = "Goes with you into the next grave" if picked.is_taken() else "Yours. Press to take it with you"
		elif not lacks.is_empty():
			state = lacks.text + (": %d of %d. Then it costs %d seeds" % [lacks.count, lacks.need, info.seeds] if lacks.need > 0 else "")
		return {"title": info.name, "state": state, "text": info.text, "good": info.good, "bad": info.bad}
	if picked is Step:
		var info: Dictionary = picked.info()
		var state := "A step for %s" % Tools.TOOLS[tool].name
		return {"title": info.name, "state": state, "text": info.text + "."}
	if picked == shelves:
		return {"title": "Another shed", "state": "", "text": "Hardcore keeps its seeds and tools apart from the rest."}
	return {"title": "Shut the door", "state": "", "text": "%s and %s go with you into the next grave." % [Tools.TOOLS[progress.carries("hand")].name.capitalize(), Tools.TOOLS[progress.carries("back")].name]}


## What the button says, and what it is: one to press, a dull one that would refuse, or only a note. Nothing where the tag says it all.
func button() -> Array:
	if picked is Hook:
		if progress.owns(picked.id):
			return ["", "note"] if picked.is_taken() else ["Take it", "dull" if waiting else "lit"]
		var lacks: Dictionary = progress.lacks(picked.id)
		if not lacks.is_empty():
			return ["Not for sale" if lacks.need == 0 else "%d of %d" % [lacks.count, lacks.need], "note"]
	if picked is Step and picked.is_his():
		return ["Yours", "note"]
	if picked is Ware:
		return ["Buy for %d" % (Tools.TOOLS[tool].seeds if picked is Hook else picked.info().seeds), "lit" if _why_not(picked) == "" else "dull"]
	return ["Change" if picked == shelves else "Back", "lit"]


func _draw_writing() -> void:
	var says := words()
	var wide := Ink.poster(self, says.title, Vector2(36, 628), 36, Ink.OCHRE)
	var state: String = _word if _word_left > 0.0 else says.state
	Ink.write(self, state, Vector2(56 + wide, 626), Ink.fitting(state, WRITING - 24.0 - wide, 20), Ink.BONE if _word_left > 0.0 else Ink.OCHRE)
	Ink.write(self, says.text, Vector2(38, 657), Ink.fitting(says.text, WRITING, 20), Ink.BONE)
	if says.has("good"):
		for line: Array in [["Good for:", says.good, 683, Ink.GROWN.rotten], ["Bad for:", says.bad, 707, Color("d98a63")]]:
			Ink.write(self, line[0], Vector2(38, line[2]), 19, line[3])
			Ink.write(self, line[1], Vector2(128, line[2]), 19, Ink.BONE)
	Ink.write(self, DAILY, Vector2(38 + WRITING - Ink.width(DAILY, 18), 707), 18, Ink.PALE)
	var press := button()
	if press[1] == "note":
		if press[0] != "":
			draw_set_transform(BUY.get_center(), 0.02)
			Ink.strip(self, "slip", Rect2(-88, -26, 176, 52), 18)
			Ink.write_middle(self, press[0], Vector2(0, 8), 24)
			draw_set_transform(Vector2.ZERO)
		return
	var over := BUY.has_point(get_local_mouse_position())
	draw_set_transform(BUY.get_center(), -0.012 + _no * sin(_no * 40.0) * 0.04, Vector2.ONE * (1.03 if over else 1.0))
	Ink.strip(self, "coffin_" + press[1], Rect2(-BUY.size / 2.0, BUY.size), 62)
	var long := Ink.width(press[0], 28, Ink.tall)
	Ink.hint(self, "take", Vector2(-long / 2.0 - 40, 0), 32)
	Ink.write(self, press[0], Vector2(-long / 2.0 + 6, 10), 28, Ink.BONE if press[1] == "lit" else Ink.INK, Ink.tall)
	if press[0].begins_with("Buy"):
		Ink.draw(self, "seed", Vector2(long / 2.0 + 12, -16), 1.0)
	draw_set_transform(Vector2.ZERO)


func _draw_over() -> void:
	for flying in _seeds:
		if flying.wait <= 0.0:
			var way := ease(flying.way, -1.8)
			var at: Vector2 = (JAR + Vector2(32, 50)).lerp(flying.to, way) + Vector2(0, (flying.bend - 40.0) * sin(way * PI))
			_over.draw_set_transform(at, way * 9.0)
			Ink.draw(_over, "seed", Vector2(-13, -16))
	_over.draw_set_transform(Vector2.ZERO)
