extends SceneTree
## One run through all four worlds: down with every boss, to the last win, the credits and the title. The bot plays it with
## every upgrade and is never allowed to die, so this says nothing about difficulty, only whether anything breaks on the way.
## Sounds are really chosen, but a headless Godot has no sound card. Headless, about 25 minutes at idle priority:
##   godot --headless --fixed-fps 60 --path . -s tests/chain.gd -- <seed>
## With "mortal <runs>" the bot can die: from world 1 with 240 seeds spent, down as far as it gets. Then it is killed once in
## worlds 2, 3 and 4 after falling there. Every death must keep seeds, keys and upgrades, on disk too, and leave you the choice of world.

const Bot := preload("res://tests/bot.gd")
const Content := preload("res://content.gd")
const Ledger := preload("res://ledger.gd")
const Sound := preload("res://sound.gd")
const Won := preload("res://ui/won.gd")
const Credits := preload("res://ui/credits.gd")
const Between := preload("res://ui/between.gd")
const Ending := preload("res://ui/ending.gd")
const Progress := preload("res://progress.gd")
const LIMIT := 1500.0  # seconds in one world

var failures := 0
var heard := {}


func _initialize() -> void:
	_run()


func check(ok: bool, what: String) -> void:
	failures += 0 if ok else 1
	print("ok    " if ok else "FAIL  ", what)


func _run() -> void:
	Sound.off = false
	Ledger.path = ""
	var world: Node2D = load("res://world.tscn").instantiate()
	world.progress.path = ""
	for id in world.progress.UPGRADES:
		world.progress.bought[id] = world.progress.UPGRADES[id].levels
	root.add_child(world)
	current_scene = world
	var hud: Control = world.get_node("HudLayer/Hud")
	await physics_frame
	if "mortal" in OS.get_cmdline_user_args():
		await _mortal(world, hud)
		return
	world.progress.strata = 0
	world.start(int(OS.get_cmdline_user_args()[0]))
	var player: Node2D = world.player
	var bosses: Array = Content.STRATA.map(func(entry): return entry.boss)
	for depth in 4:
		var strata: Dictionary = Content.STRATA[depth]
		check(world.strata == strata and world.descended == depth and world.player == player, "%d: %s, with the same undertaker" % [depth + 1, strata.name])
		check(world.seals == 0 and world.over == "" and world.descent == 0.0 and world.time < 1.0, "%d: a fresh start: no seals, no time" % [depth + 1])
		check(world.level.seen.count(1) < world.level.seen.size() * 0.1, "%d: the map is blank" % [depth + 1])
		check(world.boss != null and world.boss.kind == bosses[depth], "%d: %s waits" % [depth + 1, bosses[depth]])
		var bot := Bot.new()
		heard = {}
		var lies := 0.0
		while world.over == "" and world.time < LIMIT:
			if world.descent > 0.0:
				Bot.release_all()
				Bot.look_down(world)
			else:
				bot.step(world)
			player.hp = maxf(player.hp, player.max_hp() * 0.45)
			await physics_frame
			heard[Sound._tracks.music] = heard.get(Sound._tracks.music, 0) + 1
			lies += 1.0 / 60.0 if player.lying else 0.0
		Bot.release_all()
		print("      %d s, %d growths, %d relics, %d seeds, %d secrets, mulch %d, lying %d s, music %s" % [world.time, player.mutations.size(), player.relics.size(), world.progress.seeds, world.secrets_found, player.pack_total(), lies, heard.keys()])
		if world.over == "":
			check(false, "%d: STUCK at %s, seals %d, %s" % [depth + 1, player.position.round(), world.seals, bot.goal_name])
			break
		check(bosses.slice(0, depth + 1).all(func(boss): return boss in world.progress.keys), "%d: the keys so far: %s" % [depth + 1, world.progress.keys])
		check(heard.has("music_world_%d" % (depth + 1)) and heard.has("music_boss_" + bosses[depth]), "%d: its own music, and the boss's" % [depth + 1])
		check(Ledger.count("beat_" + bosses[depth]) >= (1 if depth == 3 else 0), "%d: in the ledger: %d" % [depth + 1, Ledger.count("beat_" + bosses[depth])])
		if depth == 3:
			break
		check(world.over == "descended", "%d: dragged below" % [depth + 1])
		await _wait(3.0)
		check(hud.screen is Between, "%d: the screen between the worlds" % [depth + 1])
		check(Sound._tracks.ambience == "between_worlds" and Sound._tracks.music in ["", "music_between"], "%d: its own sound there: %s" % [depth + 1, Sound._tracks])
		var carried := [player.mutations.duplicate(), player.relics.duplicate(), player.used.duplicate()]
		var seeds: int = world.progress.seeds
		if not hud.screen is Between:
			break
		hud.screen.down.emit()
		await physics_frame
		check(carried == [player.mutations, player.relics, player.used], "%d: growths, relics and habits fall with you" % [depth + 1])
		check(player.hp >= player.max_hp() * world.FALL_HP - 0.1 and world.progress.seeds >= seeds, "%d: half your health at least, and the seeds" % [depth + 1])
		check(hud.screen == null and not paused, "%d: and on it goes" % [depth + 1])
	check(world.over == "won", "the game is won")
	await _wait(7.0)
	check(hud.screen is Won, "the last win has its own screen: %s" % [hud.screen])
	check(Sound._tracks.music == "music_victory", "and its music: %s" % [Sound._tracks])
	check(world.progress.runs == 1 and world.progress.keys.size() == 4, "all of it was one run: %d, keys %s" % [world.progress.runs, world.progress.keys])
	for boss in bosses:
		check(Ledger.count("beat_" + boss) == 1, "the ledger knows %s: %d" % [boss, Ledger.count("beat_" + boss)])
	if hud.screen is Won:
		hud.screen.credits.emit()
		await _wait(1.0)
		check(hud.screen is Credits, "from there to the credits")
		if hud.screen is Credits:
			hud.screen.leave.emit()
			await _wait(1.0)
			check(not is_instance_valid(world) or not world.is_inside_tree() or not world.visible or current_scene != world, "and from the credits to the title")
	print("FAILED: %d" % failures if failures else "THE WHOLE CHAIN HOLDS")
	quit(1 if failures else 0)


func _mortal(world: Node2D, hud: Control) -> void:
	var words := OS.get_cmdline_user_args()
	var progress = world.progress
	progress.path = "user://test_chain_%s.json" % words[0]
	for run in int(words[2]):
		progress.keys.clear()
		progress.bought = {}
		progress.runs = 0
		progress.strata = 0
		progress.seeds = 240
		while true:  # the cheapest first
			var options: Array = progress.UPGRADES.keys().filter(func(id): return progress.price(id) > 0)
			options.sort_custom(func(a, b): return progress.price(a) < progress.price(b))
			if options.is_empty() or not progress.buy(options[0]):
				break
		world.start(int(words[0]) + run)
		var way := ""
		while true:
			var bot := Bot.new()
			while world.over == "" and world.time < LIMIT:
				if world.descent > 0.0:
					Bot.release_all()
					Bot.look_down(world)
				else:
					bot.step(world)
				await physics_frame
			Bot.release_all()
			way += "%s %s after %d s; " % [world.strata.name, world.over, world.time]
			if world.over != "descended":
				break
			await _wait(3.0)
			hud.screen.down.emit()
			await physics_frame
		print("RUN %d: %s killed by %s" % [int(words[0]) + run, way, world.player.killer])
		if world.over == "lost":
			await _after_death(world, hud, world.descended)
	for depth in [1, 2, 3]:
		progress.keys.assign(Content.STRATA.slice(0, depth - 1).map(func(entry): return entry.boss))
		progress.strata = depth - 1
		world.start(int(words[0]) + 50 + depth)
		await _wait(0.2)
		world.boss.awake = true
		world.boss.set("mode", "rest")
		world.boss.set("buried", false)
		for i in 600:
			if world.descent > 0.0:
				break
			world.boss.hurt(1000000.0, Vector2.ZERO)
			await physics_frame
		while world.over == "":
			Bot.look_down(world)
			await physics_frame
		await _wait(3.0)
		hud.screen.down.emit()
		await _wait(1.0)
		check(world.descended == 1 and world.strata == Content.STRATA[depth], "fell into world %d" % (depth + 1))
		world.player.grace_left = 0.0
		world.player.hurt(1000000.0, null, "tailcoat")
		await _after_death(world, hud, depth)
	DirAccess.remove_absolute(ProjectSettings.globalize_path(progress.path))
	print("FAILED: %d" % failures if failures else "EVERY DEATH LEADS BACK")
	quit(1 if failures else 0)


## The undertaker has just died in this world, counted from 0, having fallen there.
func _after_death(world: Node2D, hud: Control, depth: int) -> void:
	var progress = world.progress
	var number := "died in world %d: " % (depth + 1)
	check(world.over == "lost" and progress.keys == Content.STRATA.slice(0, depth).map(func(entry): return entry.boss), number + "the keys stay: %s" % [progress.keys])
	var kept := [progress.seeds, progress.keys.duplicate(), progress.bought.duplicate(), progress.runs]
	var copy := Progress.new()
	copy.path = progress.path
	copy.load_file()
	check(copy.seeds == kept[0] and copy.keys == kept[1] and copy.bought == kept[2] and copy.runs == kept[3], number + "%d seeds, keys and upgrades are on disk" % kept[0])
	check(world.earned == 0 or progress.seeds >= world.earned, number + "with what this grave brought: %d" % world.earned)
	await _wait(4.0)
	check(hud.screen is Ending, number + "the obituary")
	if hud.screen is Ending:
		hud.screen.dig.emit()
	await _wait(0.5)
	check(world.over == "" and world.strata == Content.STRATA[progress.strata] and world.descended == 0 and world.player.mutations.is_empty() and world.player.relics.size() == 0, number + "dig again: %s, empty-handed" % world.strata.name)
	for chosen in progress.open_strata():
		progress.strata = chosen
		world.start()
		await physics_frame
		check(world.strata == Content.STRATA[chosen] and [progress.seeds, progress.keys, progress.bought] == kept.slice(0, 3), number + "world %d can be chosen, nothing is lost" % (chosen + 1))
	check(progress.open_strata() == depth + 1, number + "%d worlds are open" % progress.open_strata())
	progress.strata = depth


func _wait(seconds: float) -> void:
	for i in int(seconds * 60):
		await physics_frame
