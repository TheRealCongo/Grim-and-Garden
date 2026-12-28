extends SceneTree
## In and out of all three dungeons, three times each, and all of that over again: how long each way takes, and whether anything stays behind.
## Needs a real renderer and NO --fixed-fps:   ... --resolution 1920x1080 -s tests/visits.gd -- [<how many runs>]

const Bot := preload("res://tests/bot.gd")

var world: Node2D


func _initialize() -> void:
	_run()


func _run() -> void:
	var errors = load("res://tests/errors.gd").listen()
	var words := OS.get_cmdline_user_args()
	root.borderless = true
	root.size = Vector2i(1920, 1080)
	world = Bot.open(self, false)
	await physics_frame
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Engine.max_fps = 0
	world.progress.keys.assign(["duke", "widow", "general", "count"])
	for run in int(words[0]) if words.size() > 0 else 3:
		for one: Array in [["weigh_house", 0], ["night", 1], ["dampley_hall", 3]]:
			world.progress.strata = one[1]
			world.start(4 + run)
			world.player.immortal = true
			world.open_door(one[0], world.level.beside_the_trail(3.5, true))
			while world.is_digging():
				await process_frame
			var ways := []
			for visit in 3:
				ways.append("in %s" % await _way(func(): world.enter(one[0])))
				ways.append("out %s" % await _way(func(): world.leave()))
			print("run %d, %-12s %s ms | %s" % [run + 1, one[0], ", ".join(ways), _holds()])
	print("%d errors" % errors.report())
	quit()


## The two longest pictures while he goes through.
func _way(goes: Callable) -> String:
	var took := []
	var last := Time.get_ticks_usec()
	goes.call()
	for i in 90:
		await process_frame
		var now := Time.get_ticks_usec()
		took.append((now - last) / 1000.0)
		last = now
	took.sort()
	return "%.0f+%.0f" % [took[-1], took[-2]]


func _holds() -> String:
	return "memory %d MB, card %d MB, %d objects, %d nodes, %d left alone" % [Performance.get_monitor(Performance.MEMORY_STATIC) / 1048576.0, Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576.0,
		Performance.get_monitor(Performance.OBJECT_COUNT), Performance.get_monitor(Performance.OBJECT_NODE_COUNT), Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT)]
