extends SceneTree
## The same spots seen from all eight sides, as contact sheets. Needs a real renderer (run it through run_hidden.py):
##   godot --path . -s tests/turn_shots.gd -- <seed> <folder> <strata> <place type or x,y in tiles; hollow_in is inside> ...

const Bot := preload("res://tests/bot.gd")
const Level := preload("res://level.gd")


func _initialize() -> void:
	_run()


func _run() -> void:
	var words := OS.get_cmdline_user_args()
	var world := Bot.open(self)
	await physics_frame
	world.progress.keys.assign(world.Content.STRATA.slice(0, int(words[2]) - 1).map(func(entry): return entry.boss))
	world.progress.strata = int(words[2]) - 1
	world.start(int(words[0]))
	for stop in words.slice(3):
		if "," in stop:
			world.player.position = Level.middle(Vector2i(int(stop.get_slice(",", 0)), int(stop.get_slice(",", 1))))
		for place in world.level.places:
			if stop in ["hollow", "nook", "evening"] and place.type == stop:  # as you would pass it, some way out from its mouth
				var mouth: Array = world.level.mouths[world.level.places.find(place)]
				world.player.position = world.level.slide(Level.middle(mouth[0]), Vector2(mouth[1]) * 2.6 * Level.TILE, 12.0)
				break
			elif stop == "gerald":
				world.player.position = world.gerald.pos + Vector2(80, 30)
			elif stop == place.type + "_in" or stop == place.type:
				world.player.position = place.pos + Vector2(60, 60)
		await _frames(20)
		for enemy in world.enemies:
			enemy.set_physics_process(false)
		var sheet := Image.create_empty(1280 * 2, 720 * 4, false, Image.FORMAT_RGB8)
		for i in 8:
			await RenderingServer.frame_post_draw
			var picture := root.get_texture().get_image()
			picture.convert(Image.FORMAT_RGB8)
			sheet.blit_rect(picture, Rect2i(0, 0, 1280, 720), Vector2i(i % 2 * 1280, i / 2 * 720))
			await process_frame
			Input.action_press("turn")
			await _frames(2)
			Input.action_release("turn")
			if i == 1:
				await _frames(7)
				await RenderingServer.frame_post_draw
				root.get_texture().get_image().save_png("%s/%s_%s_gliding.png" % [words[1], words[2], stop])
			await _frames(24)
		sheet.save_png("%s/%s_%s.png" % [words[1], words[2], stop])
		print(stop, " step ", world.view.step)
	quit()


func _frames(count: int) -> void:
	for i in count:
		await process_frame
