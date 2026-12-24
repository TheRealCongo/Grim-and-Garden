extends SceneTree
## How long frames take standing still, walking, turning and in a boss fight. Needs a real renderer, and no --fixed-fps:
##   godot --disable-vsync --path . -s tests/turn_pace.gd -- <seed> <seconds each> <strata> [<strata>...]
## A word among them (low, medium, high) times that graphics preset.

const Bot := preload("res://tests/bot.gd")
const Settings := preload("res://ui/settings.gd")
const PARTS := ["standing", "walking", "turning", "boss fight"]


func _initialize() -> void:
	_run()


func _run() -> void:
	var words := OS.get_cmdline_user_args()
	for preset in ["low", "medium", "high"]:
		if preset in words:
			words.remove_at(words.find(preset))
			Settings.change("graphics", preset)
			Settings.change("vsync", false)
	var world := Bot.open(self)
	await physics_frame
	var doing := [""]
	var bot := Bot.new()
	physics_frame.connect(func(): if doing[0] not in ["", "standing"]: bot.step(world))
	for strata in words.slice(2):
		world.progress.keys.assign(world.Content.STRATA.slice(0, int(strata) - 1).map(func(entry): return entry.boss))
		world.progress.strata = int(strata) - 1
		for part: String in PARTS:
			doing[0] = ""
			Bot.release_all()
			world.start(int(words[0]))
			if part == "boss fight":
				await _meet_boss(world)
			while world.time < 1.5:
				await process_frame
			doing[0] = part
			await _time(world, strata, part, float(words[1]))
	Bot.release_all()
	quit()


func _meet_boss(world: Node2D) -> void:
	world.seals = 3
	for i in 3:
		await physics_frame
	var room: Dictionary = world.level.places[world.level.places.find_custom(func(place): return place.type == "boss")]
	world.player.position = room.pos + Vector2(0, 150)
	for i in 3:
		await physics_frame
	var locals: Array = world.enemies.filter(func(enemy): return enemy != world.boss).map(func(enemy): return enemy.kind)
	for i in 8:  # company, for the markers
		world.spawn(locals[i * locals.size() / 8], room.pos + Vector2(190, 0).rotated(i * TAU / 8.0)).alert = true
	print("  boss awake: ", world.boss != null and world.boss.awake)


func _time(world: Node2D, strata: String, part: String, seconds: float) -> void:
	var frames := PackedFloat32Array()
	var drawing := PackedFloat32Array()
	var rules := PackedFloat32Array()
	var calls := 0.0
	var marks := 0
	var next: float = world.time
	var began := Time.get_ticks_usec()
	var last := began
	while last - began < seconds * 1000000.0 and world.over == "":
		world.player.hp = world.player.max_hp()
		if world.boss != null and part == "boss fight":
			world.boss.hp = maxf(world.boss.hp, world.boss.stats.hp * 0.6)
		Input.action_release("turn")
		if part == "turning" and world.time >= next:
			next = world.time + 0.4  # hardly any pause between turns
			Input.action_press("turn")
		await process_frame
		var now := Time.get_ticks_usec()
		frames.append((now - last) / 1000.0)
		drawing.append(world.view.draw_time)
		rules.append(Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS) * 1000.0)
		calls += Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)
		marks = maxi(marks, world.blasts.size() + world.enemies.filter(func(enemy): return enemy.windup_left > 0.0).size())
		last = now
	print("world %s %-10s %4d frames: %s | view script %s | rules %s | %4.0f draw calls, most markers %d%s" % [strata, part, frames.size(), _sum(frames), _sum(drawing), _sum(rules), calls / frames.size(), marks, "" if world.over == "" else " (cut short: %s)" % world.over])


func _sum(times: PackedFloat32Array) -> String:
	times.sort()
	return "middle %.1f, 99%% under %.1f ms" % [times[times.size() / 2], times[times.size() * 99 / 100]]
