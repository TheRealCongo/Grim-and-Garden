extends SceneTree
## The undertaker beside doors, furniture and ropes at a wall, from all eight sides. Needs a real renderer:
##   ... -s tests/cut_shots.gd -- <folder> <weigh_house or dampley_hall> <seed word> [turning]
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
	preload("res://seeds.gd").next = words[2]
	world.start()
	world.player.immortal = true
	world.open_door(words[1], world.level.beside_the_trail(3.5, true))
	while world.is_digging():
		OS.delay_msec(5)
		await physics_frame
	world.enter(words[1])
	for i in 200: await physics_frame
	var level: RefCounted = world.level
	for spot in level.spots:
		world.player.position = level.slide(Level.middle(spot.room.get_center()), Vector2(1, 1), 18.0)
		for i in 40: await physics_frame
	var places := []
	for gate: Dictionary in level.gates.slice(0, 2):
		places.append(Level.middle(gate.front) + Vector2(gate.along).orthogonal() * 70.0 - Vector2(gate.along) * 20.0)
	var kinds := {}
	for tile: Vector2i in world.view.walls:
		var wall: Array = world.view.walls[tile]
		if wall[2] == Level.TREE and not kinds.has(wall[1]) and kinds.size() < 7 and Level.SIDES.any(func(side): return level.tile_at(tile + side * 2) == Level.WALL or level.tile_at(tile + side) == Level.WALL):
			kinds[wall[1]] = true
			places.append(Level.middle(tile) + Vector2(60, 60))
			print(places.size() - 1, " ", wall[1], " ", tile)
	for i in places.size():
		for step in 8:
			world.view.step = step
			world.view._lay(step)
			world.player.position = level.slide(places[i], Vector2(0.1, 0.1), 18.0)
			for k in 14: await physics_frame
			await RenderingServer.frame_post_draw
			root.get_texture().get_image().save_jpg(words[0].path_join("g%d_%d.jpg" % [i, step]), 0.9)
	quit()
