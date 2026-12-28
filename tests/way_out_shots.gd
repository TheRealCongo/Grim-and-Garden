extends SceneTree
## The way out of a house from all eight sides, shut and open. Needs a real renderer:
##   ... -s tests/way_out_shots.gd -- <folder> <weigh_house or dampley_hall> <seed, a number or a word>

const Bot := preload("res://tests/bot.gd")
const Level := preload("res://level.gd")

var world: Node2D


func _initialize() -> void:
	_run()


func _run() -> void:
	var words := OS.get_cmdline_user_args()
	root.borderless = true
	world = Bot.open(self, false)
	await physics_frame
	world.progress.runs = 5
	if words[2].is_valid_int():
		world.start(int(words[2]))
	else:
		preload("res://seeds.gd").next = words[2]
		world.start()
	world.player.immortal = true
	world.open_door(words[1], world.level.beside_the_trail(3.5, true))
	while world.is_digging():
		OS.delay_msec(5)
		await physics_frame
	world.player.position = world.things.filter(func(thing): return thing.kind == "door")[0].pos + Vector2(56, 4)
	await _frames(20)
	world.enter(words[1])
	await _frames(150)
	var level: RefCounted = world.level
	print("way out: ", level.get("way_out"))
	for gate in level.gates.size():
		level.open_gate(gate, true)
	world.view.tiles_changed()
	world.player.position = world.dungeon.heart
	await _frames(60)
	for open: int in 2:
		if open == 1:
			world.dungeon.delve.hurt(999999.0, Vector2.ZERO)
			for i in 6:
				await _frames(8)
				await _shot(words[0], "opens%d" % i)
			await _frames(60)
		for step in 8:
			world.view.step = step
			world.view._lay(step)
			await _frames(30)
			await _shot(words[0], ["shut%d", "open%d"][open] % step)
	quit()


func _frames(many: int) -> void:
	for i in many:
		await physics_frame


func _shot(folder: String, called: String) -> void:
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_jpg(folder.path_join(called + ".jpg"), 0.9)
