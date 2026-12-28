extends SceneTree
## The last room of a house from all eight sides, the whole of it in one picture. Needs a real renderer:
##   ... -s tests/room_shots.gd -- <folder> <weigh_house or dampley_hall> <seed, a word>

const Bot := preload("res://tests/bot.gd")
const Level := preload("res://level.gd")


func _initialize() -> void:
	_run()


func _run() -> void:
	var words := OS.get_cmdline_user_args()
	root.borderless = true
	var world: Node2D = Bot.open(self, false)
	await physics_frame
	world.progress.runs = 5
	preload("res://seeds.gd").next = words[2]
	world.start()
	world.open_door(words[1], world.level.beside_the_trail(3.5, true))
	while world.is_digging():
		OS.delay_msec(5)
		await physics_frame
	world.enter(words[1])
	for i in 150:
		await physics_frame
	var room: Rect2i = world.level.spots.filter(func(spot): return spot.role == "last")[0].room
	print("ROOM ", room)
	var middle: Vector2 = Vector2(room.position + room.size / 2) * Level.TILE
	for step in 8:
		world.view.step = step
		world.view._lay(step)
		for i in 40:
			world.player.hp = world.player.max_hp()
			world.player.position = world.level.slide(middle, Vector2(0.1, 0.1), 18.0)
			world.camera.position = world.view.iso(middle)
			world.camera.zoom = Vector2(0.62, 0.62)
			await physics_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_jpg("%s/%s_%d.jpg" % [words[0], words[1], step], 0.9)
	quit()
