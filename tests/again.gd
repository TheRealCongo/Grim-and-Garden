extends SceneTree
## Is the fifth grave of an evening the same as the first? A bot digs five different graves one after the other in one
## process, through the real screens, and after each start and every five seconds everything that counts is written down.
## tests/again.py does the same with a fresh process for each grave and compares.
##   godot --headless --fixed-fps 60 --path . -s tests/again.gd -- row        (or: only <number>)

const Bot := preload("res://tests/bot.gd")
const Content := preload("res://content.gd")
const Ledger := preload("res://ledger.gd")
const Sound := preload("res://sound.gd")
const Difficulty := preload("res://ui/difficulty.gd")

## Where, how hard, which seed, how long the bot plays, and how it ends: then the next one begins the way a player would.
const GRAVES := [
	{"strata": 0, "difficulty": "medium", "seed": 101, "time": 40, "end": "fall into the next world, die there, then dig again harder"},
	{"strata": 1, "difficulty": "hard", "seed": 202, "time": 60, "end": "give up, then through the title to hardcore"},
	{"strata": 0, "difficulty": "hardcore", "seed": 303, "time": 40, "end": "fall into the next world, go home from there, then easy"},
	{"strata": 3, "difficulty": "easy", "seed": 404, "time": 60, "end": "win, credits, title, then medium"},
	{"strata": 2, "difficulty": "medium", "seed": 505, "time": 60, "end": "die, then R at once"},
	{"strata": 0, "difficulty": "medium", "seed": 101, "time": 40, "end": "fall into the next world"},  # the first one once more
]
var world: Node2D
var usual := []  # what lay on the usual shelves before hardcore
var folder := "user://again_%d_" % OS.get_process_id()


func _initialize() -> void:
	_run()


func _run() -> void:
	var words := OS.get_cmdline_user_args()
	Sound.off = false
	world = load("res://world.tscn").instantiate()
	world.progress.path = folder + "normal.json"
	world.progress._normal_path = world.progress.path
	world.progress.hardcore_path = folder + "hardcore.json"
	root.add_child(world)
	current_scene = world
	await physics_frame
	var alone := int(words[1]) if words[0] == "only" else -1
	for number in GRAVES.size():
		if alone >= 0 and number != alone:
			continue
		var grave: Dictionary = GRAVES[number]
		if alone >= 0 or number == 0:
			world.progress.choose(grave.difficulty)
			_fill_shelves(grave)
			world.start()
		await _play(number, grave)
		if alone < 0 and number + 1 < GRAVES.size():
			await _go_on(number, GRAVES[number + 1])
	for file in ["normal.json", "hardcore.json"]:
		if FileAccess.file_exists(folder + file):
			DirAccess.remove_absolute(ProjectSettings.globalize_path(folder + file))
	print("DONE")
	quit()


## What is meant to last from grave to grave is made the same for both, and so is the seed.
func _fill_shelves(grave: Dictionary) -> void:
	var progress = world.progress
	progress.seeds = 30
	progress.runs = 5
	progress.gerald_due = 0
	progress.bought = {"coat": 2, "blade": 1, "satchel": 1, "keepsake": 1}
	progress.keys.assign(["duke", "widow", "morell"])
	progress.strata = grave.strata
	progress.save_file()
	world.rng.seed = grave.seed


func _play(number: int, grave: Dictionary) -> void:
	print("GRAVE\t%d\t%s, %s: %s" % [number + 1, Content.STRATA[grave.strata].name, grave.difficulty, grave.end])
	_write_state(number, "start")
	var bot := Bot.new()
	var ticks := 0
	while world.over == "" and ticks < grave.time * 60:
		bot.step(world)
		await physics_frame
		ticks += 1
		if ticks % 300 == 0:
			_write_play(number, ticks)
	Bot.release_all()
	if grave.end.begins_with("fall") and world.over == "":  # with every relic and growth, so that all of it has to be put away again
		world.player.relics.assign(Content.RELICS.keys() + Content.CURSED.keys())
		world.player.mutations.assign(Content.MUTATIONS.keys())
		await _beat_boss()
		await _wait(2.0)
		var hud := _hud()
		hud.screen.down.emit()
		_write_state(number, "fallen")
		bot = Bot.new()
		for i in 1800:
			if world.over != "":
				break
			bot.step(world)
			await physics_frame
			if i % 300 == 299:
				_write_play(number, ticks + i + 1)
		Bot.release_all()


func _hud() -> Control:
	return world.get_node("HudLayer/Hud")


## From one grave to the next, by the screens a player sees.
func _go_on(number: int, next: Dictionary) -> void:
	var hud := _hud()
	match number:
		0, 4:
			await _die()
			if number == 0:
				await _wait(3.0)
				hud.screen.again.emit()
				await _wait(0.5)
				_fill_shelves(next)
				_choose(hud.screen, next.difficulty)
			else:
				await _wait(0.8)
				_fill_shelves(next)
				Input.action_press("restart")
				var before: Node2D = world.player
				while world.player == before:
					await physics_frame
					if world.player == before:
						world.rng.seed = next.seed
				Input.action_release("restart")
				# R is read in the middle of a tick, so this grave is already one tick old: begin it like the others.
				world.rng.seed = next.seed
				world.start()
		1:
			if world.over == "":
				hud._paused_chose("abandon")
			await _wait(3.0)
			usual = [world.progress.seeds, world.progress.keys.duplicate(), world.progress.bought.duplicate()]
			hud.screen.leave.emit()
			await _through_title(next)
		2:
			if world.over == "":
				await _beat_boss()
			await _wait(3.0)
			if world.over == "descended":
				hud.screen.home.emit()
			else:
				hud.screen.leave.emit()
			await _through_title(next)
		3:
			if world.over == "":
				await _beat_boss()
			await _wait(8.0)
			if world.over == "won":
				hud.screen.credits.emit()
				await _wait(1.0)
			hud.screen.leave.emit()
			await _through_title(next)


func _beat_boss() -> void:
	for i in 1200:  # some only fall in the second half
		if world.boss == null or world.over != "":
			break
		world.player.grace_left = 1.0  # this fight is not what is being tested
		world.boss.awake = true
		world.boss.set("buried", false)
		world.boss.set("mode", "rest")
		world.boss.hurt(1000000.0, Vector2.ZERO)
		await physics_frame
	while world.over == "":
		await physics_frame


func _die() -> void:
	for i in 1200:  # mold, a pumpkin or the dandelion can save him first
		if world.over != "":
			break
		world.player.grace_left = 0.0
		world.player.hurt(1000000.0, null, "turnip")
		await physics_frame


## The title, "Dig a Grave", and how hard. The new world digs one grave by itself; it is dug again with the seed we want.
func _through_title(next: Dictionary) -> void:
	await _wait(1.0)
	var title := current_scene
	title.planks.dig.dug.emit()
	await _wait(0.5)
	_choose(title, next.difficulty)
	for i in 6000:  # he digs until all pictures are loaded, and that takes real time
		if current_scene != title and current_scene != null:
			break
		await physics_frame
	await _wait(1.0)
	world = current_scene
	var progress = world.progress
	var shelves := [progress.seeds, progress.keys.duplicate(), progress.bought.duplicate()]
	if next.difficulty == "hardcore":
		print("SHELVES\t%s\thardcore begins with its own, empty ones: %s" % ["ok" if shelves == [0, [], {}] else "WRONG", shelves])
	elif not usual.is_empty():
		print("SHELVES\t%s\tand after hardcore the usual ones are as they were: %s, were %s" % ["ok" if shelves == usual else "WRONG", shelves, usual])
		usual = []
	_fill_shelves(next)
	world.start()


func _choose(parent: Node, difficulty: String) -> void:
	for child in parent.get_children():
		if child is Difficulty:
			child.stones[difficulty].pressed.emit()


func _wait(seconds: float) -> void:
	for i in int(seconds * 60):
		await physics_frame


# ---------------------------------------------------------------- writing it down

func _write_play(number: int, ticks: int) -> void:
	var player: Node2D = world.player
	var sum := func(what: Callable) -> float: return world.enemies.map(what).reduce(func(a, b): return a + b, 0.0)
	print("PLAY\t%d\t%d\t%s" % [number, ticks, var_to_str([world.time, world.rng.state, player.position, player.hp, player.pack_total(), player.mutations, player.relics, world.enemies.size(),
		sum.call(func(enemy): return enemy.hp), sum.call(func(enemy): return enemy.stats.damage), sum.call(func(enemy): return enemy.position.x), world.piles.size(), world.earned, world.progress.seeds, world.seals, world.here, world.region, world.over]).replace("\n", " ")])


func _write_state(number: int, when: String) -> void:
	var out := {}
	for pair in [["world", world], ["view", world.view], ["hud", _hud()], ["player", world.player], ["level", world.level], ["heap", world.heap], ["gerald", world.gerald], ["progress", world.progress]]:
		if pair[1] != null:
			for property in pair[1].get_property_list():
				if property.usage & PROPERTY_USAGE_SCRIPT_VARIABLE:
					out["%s.%s" % [pair[0], property.name]] = _text(pair[1].get(property.name))
	for i in world.enemies.size():
		for property in world.enemies[i].get_property_list():
			if property.usage & PROPERTY_USAGE_SCRIPT_VARIABLE:
				out["enemy%d.%s" % [i, property.name]] = _text(world.enemies[i].get(property.name))
	var finder := RegEx.create_from_string("(?m)^static var (\\w+)")
	for place in ["res://", "res://ui/"]:
		for file in DirAccess.get_files_at(place):
			if file.ends_with(".gd"):
				var script: GDScript = load(place + file)
				for found in finder.search_all(FileAccess.get_file_as_string(place + file)):
					out["STATIC %s.%s" % [file, found.get_string(1)]] = _text(script.get(found.get_string(1)))
				var constants := script.get_script_constant_map()
				for id in constants:
					if constants[id] is Dictionary or constants[id] is Array:
						out["CONST %s.%s" % [file, id]] = _text(constants[id])
	out["ENGINE.time_scale"] = Engine.time_scale
	out["ENGINE.ticks"] = Engine.physics_ticks_per_second
	out["ENGINE.paused"] = paused
	out["ENGINE.pressed"] = InputMap.get_actions().filter(func(action): return Input.is_action_pressed(action))
	out["ENGINE.keys"] = _text(InputMap.get_actions().map(func(action): return "%s %d" % [action, InputMap.action_get_events(action).size()]))
	out["ENGINE.buses"] = range(AudioServer.bus_count).map(func(i): return [AudioServer.get_bus_name(i), AudioServer.get_bus_effect_count(i), AudioServer.get_bus_volume_db(i), AudioServer.is_bus_mute(i)])
	out["ENGINE.root"] = root.get_children().map(func(node): return node.get_class())
	out["ENGINE.nodes"] = Performance.get_monitor(Performance.OBJECT_NODE_COUNT)
	out["ENGINE.orphans"] = Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT)
	out["ENGINE.objects"] = Performance.get_monitor(Performance.OBJECT_COUNT)
	for key in out:
		print("STATE\t%d\t%s\t%s\t%s" % [number, when, key, str(out[key]).replace("\n", " ")])


func _text(value) -> String:
	var text := _plain(value)
	return text if text.length() < 160 else "%s... %d signs, %d" % [text.left(60), text.length(), text.hash()]


## Objects by their kind only: no two are the same between two processes.
func _plain(value) -> String:
	if value is Object:
		return "<%s>" % value.get_class() if is_instance_valid(value) else "<gone>"
	if value is Array:
		return "[%s]" % ", ".join(value.map(_plain))
	if value is Dictionary:
		if value.keys().any(func(key): return key is Object):
			return "{%d objects}" % value.size()
		var parts: Array = value.keys().filter(func(key): return not key is String or key != "group").map(func(key): return "%s: %s" % [key, _plain(value[key])])  # `group` only counts up
		parts.sort()
		return "{%s}" % ", ".join(parts)
	return var_to_str(value) if not value is Callable else "<callable>"
