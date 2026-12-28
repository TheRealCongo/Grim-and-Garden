extends SceneTree
## How long one picture takes in the garden, and then inside a dungeon: the first room, every spot, the big one. He walks to and fro meanwhile.
## It waits at every spot until all is calm: single slow pictures at a door are for hitches.gd.
## Needs a real renderer and a quiet PC, and NO --fixed-fps:
##   ... --resolution 1920x1080 -s tests/dungeon_times.gd -- <night, weigh_house or dampley_hall> [<seed>] [<seconds a place>]

const Bot := preload("res://tests/bot.gd")
const Level := preload("res://level.gd")
const Settings := preload("res://ui/settings.gd")

var world: Node2D
var seconds := 4.0


func _initialize() -> void:
	_run()


func _run() -> void:
	var errors = load("res://tests/errors.gd").listen()
	var words := OS.get_cmdline_user_args()
	var kind := words[0]
	seconds = float(words[2]) if words.size() > 2 else 4.0
	root.borderless = true
	root.size = Vector2i(1920, 1080)
	world = Bot.open(self, false)
	await physics_frame
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Settings.now.vsync = false
	Settings.now.frames = 0
	RenderingServer.viewport_set_measure_render_time(root.get_viewport_rid(), true)
	world.progress.runs = 5
	world.start(int(words[1]) if words.size() > 1 else 5)
	world.player.immortal = true
	print("card: %s, %s" % [RenderingServer.get_video_adapter_name(), DisplayServer.window_get_size()])
	await _wait(3.0)
	await _place("the garden", world.player.position)
	world.open_door(kind, world.level.beside_the_trail(3.5, true))
	while world.is_digging():
		await physics_frame
	world.player.position = world.things.filter(func(thing): return thing.kind == "door")[0].pos + Vector2(56, 4)
	await _wait(1.0)
	var began := Time.get_ticks_usec()
	world.enter(kind)
	await process_frame
	await RenderingServer.frame_post_draw
	print("through the door: %.0f ms" % ((Time.get_ticks_usec() - began) / 1000.0))
	await _wait(3.0)
	var level: RefCounted = world.level
	for spot: Dictionary in level.spots:
		var at: Vector2 = level.start if spot.role == "start" else Level.middle(spot.room.get_center()) if spot.has("room") else Level.middle(spot.pos)
		await _place(spot.name, level.slide(at, Vector2.ZERO, 18.0))
	print("%d errors" % errors.report())
	Bot.release_all()
	quit()


func _wait(long: float) -> void:
	var until := Time.get_ticks_msec() + long * 1000.0
	while Time.get_ticks_msec() < until:
		await process_frame


func _place(named: String, at: Vector2) -> void:
	for graphics: String in ["low", "medium", "high"]:
		Settings._choose("graphics", graphics)
		Settings.apply()
		DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
		world.player.position = at
		await _wait(1.5)
		var row := PackedFloat32Array()
		var works := PackedFloat32Array()
		var paints := PackedFloat32Array()
		var screen := root.get_viewport_rid()
		var until := Time.get_ticks_msec() + seconds * 1000.0
		var last := Time.get_ticks_usec()
		while Time.get_ticks_msec() < until:
			var way := "right" if (Time.get_ticks_msec() / 500) % 2 == 0 else "left"
			Input.action_press(way)
			Input.action_release("left" if way == "right" else "right")
			await process_frame
			var now := Time.get_ticks_usec()
			row.append((now - last) / 1000.0)
			last = now
			works.append(RenderingServer.viewport_get_measured_render_time_cpu(screen))
			paints.append(RenderingServer.viewport_get_measured_render_time_gpu(screen))
		Input.action_release("left")
		Input.action_release("right")
		for list in [row, works, paints]:
			list.sort()
		print("%-18s %-7s middle %5.1f  worst in a hundred %5.1f  worst %5.1f ms   card %5.1f   (%d pictures)" % [named, graphics, row[row.size() / 2], row[int(row.size() * 0.99)], row[-1], paints[paints.size() / 2], row.size()])
