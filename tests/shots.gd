extends SceneTree
## Saves pictures while the bot plays, to look at. Needs a real renderer (run it through run_hidden.py):
##   godot --path . -s tests/shots.gd -- <folder> <seed> <time> [time ...]

const Bot := preload("res://tests/bot.gd")


func _initialize() -> void:
	_run()


func _run() -> void:
	var words := OS.get_cmdline_user_args()
	var world = Bot.open(self)
	await physics_frame
	if int(words[1]) < 0:  # a negative seed: strata 2
		world.progress.keys = ["duke"] as Array[String]
		world.progress.strata = 1
	world.start(absi(int(words[1])))
	var bot := Bot.new()
	for i in range(2, words.size()):
		while world.time < float(words[i]) and world.over == "":
			bot.step(world)
			await physics_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png("%s/shot_%s.png" % [words[0], words[i]])
		print("%s s: %s in %s, %d fps" % [words[i], bot.goal_name, world.region if world.here < 0 else world.level.places[world.here].name, Engine.get_frames_per_second()], " drawing %.1f ms, process %.1f ms, rules %.1f ms" % [world.view.draw_time, Performance.get_monitor(Performance.TIME_PROCESS) * 1000.0, Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS) * 1000.0])
	Bot.release_all()
	quit()
