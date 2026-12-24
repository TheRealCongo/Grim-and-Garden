extends SceneTree
## The same moment on each graphics preset: preset_shots.gd -- <folder> <strata> <seed> [preset ...]

const Bot := preload("res://tests/bot.gd")
const Settings := preload("res://ui/settings.gd")
const Level := preload("res://level.gd")


func _initialize() -> void:
	_run()


func _run() -> void:
	var words := OS.get_cmdline_user_args()
	var world := Bot.open(self)
	await physics_frame
	world.progress.keys.assign(world.Content.STRATA.slice(0, int(words[1]) - 1).map(func(entry): return entry.boss))
	world.progress.strata = int(words[1]) - 1
	world.start(int(words[2]))
	for i in 60:
		await process_frame
	# beside a pond, with somebody near
	var level = world.level
	for tile: Vector2i in level.pools() if level.has_method("pools") else []:
		world.player.position = Level.middle(tile)
		break
	world.shake = 0.0
	world.process_mode = Node.PROCESS_MODE_DISABLED
	for which: String in words.slice(3) if words.size() > 3 else ["high", "medium", "low"]:
		Settings.change("graphics", which)
		for i in 5:
			await process_frame
		await RenderingServer.frame_post_draw
		var picture := root.get_texture().get_image()
		picture.convert(Image.FORMAT_RGB8)
		picture.save_png("%s/preset_%s_%s.png" % [words[0], words[1], which])
		print(which, " window ", root.size, " world ", world.view.get_children().filter(func(child): return "small" in child).map(func(child): return child.small.size if child.small != null else root.size), " textures MB ", int(RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TEXTURE_MEM_USED) / 1048576.0))
	quit()
