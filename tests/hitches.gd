extends SceneTree
## Single slow pictures in a dungeon: he is put into one spot after the other and walks to and fro there, and every picture counts from the
## first one on. dungeon_times.gd waits until all is calm, and so has never seen a jerk at a door. Needs a real renderer, a quiet PC and NO --fixed-fps:
##   ... --resolution 1920x1080 -s tests/hitches.gd -- <night, weigh_house or dampley_hall> [<seed>] [<told from so many ms>]

const Bot := preload("res://tests/bot.gd")
const Level := preload("res://level.gd")

var world: Node2D
var all := PackedFloat32Array()


func _initialize() -> void:
	_run()


func _run() -> void:
	var errors = load("res://tests/errors.gd").listen()
	var words := OS.get_cmdline_user_args()
	var kind := words[0]
	var slow := float(words[2]) if words.size() > 2 else 25.0
	root.borderless = true
	root.size = Vector2i(1920, 1080)
	world = Bot.open(self, false)
	await physics_frame
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Engine.max_fps = 0
	world.progress.runs = 5
	world.start(int(words[1]) if words.size() > 1 else 4)
	world.player.immortal = true
	world.open_door(kind, world.level.beside_the_trail(3.5, true))
	while world.is_digging():
		await physics_frame
	for i in 60:
		await process_frame
	world.enter(kind)
	for i in 90:
		await process_frame
	print("card: %s" % RenderingServer.get_video_adapter_name())
	for spot: Dictionary in world.level.spots:
		var at: Vector2 = world.level.start if spot.role == "start" else Level.middle(spot.room.get_center()) if spot.has("room") else Level.middle(spot.pos)
		world.player.position = world.level.slide(at, Vector2.ZERO, 18.0)
		await _watch(spot.name, 4000, slow, func(ms: int) -> void:
			var way := "right" if (ms / 500) % 2 == 0 else "left"
			Input.action_press(way)
			Input.action_release("left" if way == "right" else "right"))
	Bot.release_all()
	for i in world.level.gates.size() if world.level.straight else 0:  # every door opens before him, and he goes through and back
		var gate: Dictionary = world.level.gates[i]
		var from := Level.middle(gate.front) - Vector2(gate.along) * 40.0
		var to := Level.middle(gate.back) + Vector2(gate.along) * 40.0
		world.player.position = world.level.slide(from, Vector2.ZERO, 18.0)
		for frame in 30:
			await process_frame
		world.level.open_gate(i, true)
		await _watch("door " + gate.name, 3000, slow, func(ms: int) -> void:
			world.player.position = from.lerp(to, pingpong(ms / 1200.0, 1.0)))
	all.sort()
	print("%s: %d pictures, middle %.1f, 99 in 100 under %.1f, worst %.1f ms, %d over %.0f ms; %d errors" % [kind, all.size(), all[all.size() / 2], all[int(all.size() * 0.99)], all[-1], Array(all).filter(func(took): return took > slow).size(), slow, errors.report()])
	Bot.release_all()
	quit()


## So many milliseconds of it, and what took too long. `does` is called for every picture.
func _watch(what: String, long: int, slow: float, does: Callable) -> void:
	var began := Time.get_ticks_msec()
	var last := Time.get_ticks_usec()
	while Time.get_ticks_msec() < began + long:
		does.call(Time.get_ticks_msec() - began)
		await process_frame
		var now := Time.get_ticks_usec()
		var took := (now - last) / 1000.0
		last = now
		all.append(took)
		if took > slow:
			print("%-18s %5d ms after he came: %5.1f ms, of it drawn %.1f" % [what, Time.get_ticks_msec() - began, took, world.view.draw_time])
