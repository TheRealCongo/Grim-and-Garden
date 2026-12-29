extends SceneTree
## Through the door of a dungeon and out again: is everything as you left it, to the last value? And how long does the step take?
##   godot --headless --fixed-fps 60 --path . -s tests/test_door.gd
##   godot --path . -s tests/test_door.gd -- pace      (with a picture: the time at the door and the frames round it, also on Low)

const Bot := preload("res://tests/bot.gd")
const Level := preload("res://level.gd")
const Settings := preload("res://ui/settings.gd")

var world: Node2D
var failures := 0
var passed := 0
var _seen := {}  # objects that have been written down already
var _lines := {}


func _initialize() -> void:
	_run()


func _run() -> void:
	var errors = load("res://tests/errors.gd").listen()
	var pace := "pace" in OS.get_cmdline_user_args()
	world = Bot.open(self, false)
	if not pace:
		world.hide()
	await physics_frame
	if pace:
		for graphics: String in ["high", "low"]:
			Settings.change("graphics", graphics)
			Settings.change("vsync", false)
			await _pace(graphics)
	else:
		for run_seed in [3, 4, 5]:
			await _nothing_changes(run_seed)
		await _a_visit()
		await _again_from_inside()
		await _earth_ends()
	Bot.release_all()
	failures += errors.report()
	print("%d passed, %d FAILED" % [passed, failures] if failures else "ALL %d DOOR CHECKS PASSED" % passed)
	quit(1 if failures else 0)


func check(ok: bool, what: String) -> void:
	if ok:
		passed += 1
	else:
		failures += 1
		print("FAIL  " + what)


func _open_world(run_seed: int) -> void:
	world.progress.runs = 5
	world.progress.keys.assign(["duke"])
	world.progress.strata = 1
	world.start(run_seed)
	for i in 30:
		await physics_frame
	world.player.immortal = true
	world.open_door("night", world.player.position + Vector2(20, 0))
	while world.is_digging():
		OS.delay_msec(4)
		await physics_frame
	check(world.things.any(func(thing): return thing.kind == "door"), "seed %d: there is a cave, and a door" % run_seed)


# ---------------------------------------------------------------- every value, before and after

func _write(name: String, value) -> void:
	match typeof(value):
		TYPE_OBJECT:
			if value == null or not is_instance_valid(value):
				_lines[name] = "none"
				return
			_lines[name] = str(value.get_instance_id())
			if _seen.has(value) or value.get_script() == null or value == world.view or value == world.camera:
				return
			_seen[value] = true
			for one in value.get_property_list():
				if one.usage & PROPERTY_USAGE_SCRIPT_VARIABLE:
					_write(name + "." + one.name, value.get(one.name))
			if value is Node2D:
				_lines[name + ".position"] = str(value.position)
				_lines[name + ".in the tree"] = str(value.is_inside_tree())
		TYPE_DICTIONARY:
			_lines[name + ".size"] = str(value.size())
			for key in value:
				_write("%s[%s]" % [name, key if not key is Object else key.get_instance_id()], value[key])
		TYPE_ARRAY:
			_lines[name + ".size"] = str(value.size())
			for i in value.size():
				_write("%s[%d]" % [name, i], value[i])
		TYPE_CALLABLE, TYPE_SIGNAL:
			pass
		_:
			_lines[name] = str(hash(value)) + " " + str(value).left(60)


## The picture has thousands of pieces: it has to be the same ones, in the same order.
func _write_picture() -> void:
	var view = world.view
	for what: String in view.LAND:
		var value = view.get(what)
		if value is Dictionary:
			var sum := 0
			for key in value:
				var one = value[key]
				sum = hash([sum, key, one.get_instance_id() if one is Object and one != null else one.size() if one is Dictionary else one.map(func(part): return part.get_instance_id() if part is Object and part != null else part) if one is Array else one])
			_lines["view." + what] = str([value.size(), sum])
		elif value is Object and value != null:
			_lines["view." + what] = str([value.get_instance_id(), value.visible if value is CanvasItem else true])
		elif value is Array and what != "_ahead_of":
			_lines["view." + what] = str(hash(value.map(func(one): return one.get_instance_id() if one is Object and one != null else one.size() if one is Dictionary else one)))
		else:
			_lines["view." + what] = str(hash(value))
	for what: String in view.GROUND_KNOWS:
		_lines["ground." + what] = str(view.ground.material.get_shader_parameter(what))
	_lines["ground.polygon"] = str(view.ground.polygon)
	_lines["ground.uv"] = str(view.ground.uv)
	_lines["earth"] = str(view.earths.keys().filter(func(id): return id not in ["ground_cave", "ground_trench", "ground_bones", "ground_litter"]).map(func(id): return [id, view.earths[id]]))
	var solid := 0
	for y in world.level.size.y:
		for x in world.level.size.x:
			solid = hash([solid, world.level.paths.is_point_solid(Vector2i(x, y))])
	_lines["the ways"] = str(solid)
	_lines["children"] = str(world.actors.get_child_count())


func _all() -> Dictionary:
	_seen = {world: true}
	_lines = {}
	for one in world.get_property_list():
		if one.usage & PROPERTY_USAGE_SCRIPT_VARIABLE and one.name not in ["view", "camera", "progress"]:
			_write(one.name, world.get(one.name))
	_write_picture()
	return _lines.duplicate()


func _compare(before: Dictionary, after: Dictionary, may_differ: Array, what: String) -> void:
	var wrong := []
	for name: String in before.merged(after):
		if before.get(name) != after.get(name) and not may_differ.any(func(part): return name.begins_with(part)):
			wrong.append("%s: %s -> %s" % [name, before.get(name), after.get(name)])
	check(before.size() > 2000, "%s: only %d values were looked at" % [what, before.size()])
	check(wrong.is_empty(), "%s: %d of %d values are not as they were\n      %s" % [what, wrong.size(), before.size(), "\n      ".join(wrong.slice(0, 25))])
	print("%s: %d values compared" % [what, before.size()])


## In and out with no time in between: nothing at all may be different, but what the cave keeps for the next visit.
func _nothing_changes(run_seed: int) -> void:
	await _open_world(run_seed)
	var before := _all()
	var out: Array = world.enemies.duplicate()
	world.enter("night")
	check(world.dungeon != null and world.level.size.x < 100 and not world.enemies.any(func(enemy): return enemy in out) and out.all(func(enemy): return not enemy.is_inside_tree()), "seed %d: inside there is another land, and nobody from outside" % run_seed)
	check(world.level.tile_at(Level.tile_of(world.player.position)) == Level.FLOOR, "seed %d: you stand on open ground" % run_seed)
	world.leave()
	check(world.dungeon == null, "seed %d: outside there is no dungeon" % run_seed)
	var free := ["_inside", "_cave", "caption", "banner", "player.dashed_from", "rng"]
	_compare(before, _all(), free, "seed %d, in and out" % run_seed)
	# A second time, after something was dug in there.
	world.enter("night")
	var hard: int = world.level.tiles.count(Level.HARD)
	var opened: Array[Vector2i] = []
	for hole: Vector2i in world.level.holes:
		if opened.is_empty():
			opened = world.level.dig_tunnel(Level.middle(hole), world.level.start)
	check(opened.size() > 0 and world.level.tiles.count(Level.HARD) == hard - opened.size(), "seed %d: a mole can dig in there" % run_seed)
	world.view.dug(opened)
	world.level.fresh.clear()
	world.leave()
	_compare(before, _all(), free, "seed %d, in, dug and out" % run_seed)
	world.enter("night")
	check(world.level.tiles.count(Level.HARD) == hard - opened.size(), "seed %d: the tunnel is still there" % run_seed)
	_count_ends("in a cave, seed %d, %d tiles dug" % [run_seed, opened.size()], 20)
	_check_cut()
	world.leave()


## After digging, the banks must be the ones that cutting everything afresh would give.
func _check_cut() -> void:
	var view = world.view
	var inner: PackedByteArray = view._inner
	check(inner == view._depths_in_banks(), "how deep the earth is: the same as counted afresh")
	var had := {}
	for tile: Vector2i in view.banks:
		had[tile] = _shape(view.banks[tile])
	var strips := {}
	for eighth in 8:
		var all := {}
		for strip in view._strips[eighth]:
			for bank in strip.banks:
				all[bank] = true
		strips[eighth] = all.size()
		check(all.size() == view.banks.size() and view.banks.values().all(func(bank): return all.has(bank)), "step %d: %d banks lie in strips, and there are %d" % [eighth, all.size(), view.banks.size()])
	view._shape_banks()
	var wrong := []
	for tile: Vector2i in view.banks:
		if had.get(tile) != _shape(view.banks[tile]):
			wrong.append(tile)
	check(wrong.is_empty() and had.size() == view.banks.size(), "%d banks of %d (were %d) are not as cut afresh: %s" % [wrong.size(), view.banks.size(), had.size(), wrong.slice(0, 8)])
	view._strips.clear()
	view._strip_of.clear()
	for eighth in 8:
		view._cut_strips(eighth)


func _shape(bank) -> String:
	return str([bank.flats, bank.shades, bank.hard, bank.torn, _shape(bank.beside) if bank.beside != null else ""])


# ---------------------------------------------------------------- a real visit

func _frames(many: int) -> void:
	for i in many:
		await physics_frame


## As it is played: the button at the door, the dark, some time in there, and back.
func _a_visit() -> void:
	await _open_world(9)
	var player = world.player
	for enemy in world.enemies:
		enemy.alert = false
	var stood: Vector2 = player.position
	var land = world.level
	var many: int = world.enemies.size()
	var first = world.enemies[0]
	var at: Vector2 = first.position
	var clock: float = world.time
	check(world.usable().get("kind") == "door", "the door can be used")
	first.alert = true
	var was: Vector2 = first.position
	first.position = player.position + Vector2(200, 0)
	world.use(world.usable())
	check(world.crossing.is_empty(), "not with somebody on your heels")
	first.position = was
	first.alert = false
	at = first.position
	world.use(world.usable())
	check(not world.crossing.is_empty(), "through the door")
	await _frames(60 + 5)
	check(world.level != land, "after a second you are on the other side")
	check(absf(world.time - clock) < 0.05, "the clock of the run has not moved while you went (%.2f)" % (world.time - clock))
	await _frames(100)
	check(world.crossing.is_empty() and player.can_process(), "and may move again")
	check(player.grace_left > 1.0 and player.sore_left == 0.0, "nothing can hurt you yet, and you do not look as if something had")
	player.grace_left = 0.0
	player.hurt(1.0, null)
	check(player.sore_left > 0.0, "after a blow you do")
	player.hp = player.max_hp()
	check(player.position.distance_to(world.level.start) < 60.0, "you stand at the way in")
	await _frames(180)
	for enemy in world.enemies.duplicate():
		world.kill(enemy)
	world.player.position = world.level.start
	var inside: float = world.time
	check(inside > clock + 2.0, "in there the run goes on")
	world.use(world.usable())
	await _frames(170)
	check(world.level == land and world.enemies.size() == many and world.enemies[0] == first, "outside everybody is still there")
	check(first.position.distance_to(at) < 60.0, "and where he was")
	check(player.position.distance_to(stood) < 60.0, "you stand where you went in")
	check(world.dungeon == null and world.crossing.is_empty(), "and the door is behind you")


## A new run while you are in there, and while something waits outside: nothing is left over.
func _again_from_inside() -> void:
	await _open_world(6)
	var out: Array = world.enemies.duplicate()
	world.enter("night")
	await _frames(5)
	world.start(8)
	await _frames(3)
	check(world.dungeon == null and world._outside.is_empty() and world._inside.is_empty(), "a new run knows nothing of the cave")
	check(out.all(func(enemy): return not is_instance_valid(enemy)), "and those who waited outside are gone")
	check(world.view._other.is_empty() and world.view.banks.size() > 1000, "the picture is that of the new land")
	await _open_world(6)
	world.enter("night")
	world.leave()
	world.start(8)
	await _frames(3)
	check(world._inside.is_empty() and world.view._other.is_empty(), "nor when you had come out")


# ---------------------------------------------------------------- how long it takes

func _pace(graphics: String) -> void:
	await _open_world(4)
	await _frames(60)
	for what: String in ["first time in", "out", "in again", "out again"]:
		var began := Time.get_ticks_usec()
		if world.dungeon == null:
			world.enter("night")
		else:
			world.leave()
		var rules := (Time.get_ticks_usec() - began) / 1000.0
		var frames := []
		for i in 30:
			var last := Time.get_ticks_usec()
			await process_frame
			frames.append((Time.get_ticks_usec() - last) / 1000.0)
		print("%s, %s: %.1f ms, the frames after it %.1f %.1f %.1f ms, longest of 30 %.1f ms" % [graphics, what, rules, frames[0], frames[1], frames[2], frames.max()])


# ---------------------------------------------------------------- where the earth ends in the picture

## A bank of earth has an ink line down each end of it, where it turns away from us, and nowhere else. Before that it looked cut off
## with a knife. What the picture says is held against the corners themselves: an end that no other face shares.
func _earth_ends() -> void:
	for depth in 4:
		world.progress.runs = 5
		world.progress.keys.assign(world.Content.STRATA.slice(0, depth).map(func(entry): return entry.boss))
		world.progress.strata = depth
		world.start(20 + depth)
		await physics_frame
		_count_ends("in world %d, %s" % [depth + 1, world.strata.name], 1000)


func _count_ends(where: String, least: int) -> void:
	var view = world.view
	var lines := 0
	var wrong := 0
	for eighth in 8:
		view.step = eighth
		view.way = 0
		view._lay(float(eighth))
		var shares := {}
		for tile: Vector2i in view.banks:
			var bank = view.banks[tile]
			if bank.drawn != eighth:
				view._lay_bank(bank)
			for side: Array in bank.sides:
				for end in 2:
					var at := Vector2i((side[0][end] * 4.0).round())
					shares[at] = shares.get(at, 0) + 1
		for tile: Vector2i in view.banks:
			for side: Array in view.banks[tile].sides:
				for end in 2:
					var at := Vector2i((side[0][end] * 4.0).round())
					var others := -1
					for y in range(-1, 2):
						for x in range(-1, 2):
							others += shares.get(at + Vector2i(x, y), 0)
					lines += int(side[8][end])
					wrong += int(side[8][end] != (others == 0))
	print("    ends of banks %s: %d lines, %d wrong" % [where, lines, wrong])
	check(lines >= least and wrong == 0, "every bank of earth ends in a line %s, and only there (%d wrong)" % [where, wrong])
