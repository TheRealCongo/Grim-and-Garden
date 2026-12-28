extends SceneTree
## Pictures of a house as somebody walked through it, from a typed seed. Needs a real renderer, like house_shots.gd:
##   ... -s tests/play_shots.gd -- <folder> <weigh_house or dampley_hall> <SEED, or a number> <x,y or x,y,step of the view> ...
## "open1" opens a door, "jar30" fills the jar. Without a place it says where the rooms, the stairs and the doors are. A step of "all" stands for the eight of them.

const Bot := preload("res://tests/bot.gd")
const Level := preload("res://level.gd")
const Seeds := preload("res://seeds.gd")


func _initialize() -> void:
	_run()


func _run() -> void:
	var errors = load("res://tests/errors.gd").listen()
	var words := OS.get_cmdline_user_args()
	root.borderless = true
	root.size = Vector2i(1920, 1080)
	var world: Node2D = Bot.open(self, true)
	await physics_frame
	world.progress.runs = 5
	world.progress.strata = 0 if words[1] == "weigh_house" else 2
	if words[2].is_valid_int():
		world.start(int(words[2]))
	else:
		Seeds.next = words[2]
		world.start()
	world.player.immortal = true
	print("seed %s, the dungeon of this world: %s" % [world.seed_text, world.level.dungeon])
	world.open_door(words[1], world.level.beside_the_trail(3.5, true))
	while world.is_digging():
		OS.delay_msec(5)
		await physics_frame
	world.enter(words[1])
	await _frames(120)
	var level: RefCounted = world.level
	for enemy in world.enemies:
		if enemy.kind not in ["suet", "dampley"]:
			enemy.position = Vector2(-9000, -9000)
	for i in level.rooms.size():
		var room: Dictionary = level.rooms[i]
		print("room %d %s%s floor '%s' level %.0f gate %d" % [i, room.area, " WAY" if room.way else "", room.floor, room.level, room.gate])
	print("stairs ", level.stairs.map(func(flight): return flight.area))
	for i in level.gates.size():
		print("gate %d %s %s" % [i, level.gates[i].name, level.gates[i].tiles])
	if level.straight:
		print("plates ", level.plates.map(func(plate): return plate.tile), " pans ", level.pans)
	var jar := ""
	for word in words.slice(3):
		if word.begins_with("open"):
			level.open_gate(int(word.trim_prefix("open")), true)
			await _frames(90)
			continue
		if word.begins_with("jar"):
			world.player.pack = {"rotten": float(word.trim_prefix("jar")), "bloom": 0.0, "burrow": 0.0}
			jar = "_" + word
			continue
		var numbers := word.split(",")
		var steps: Array = range(8) if numbers.size() > 2 and numbers[2] == "all" else [int(numbers[2]) if numbers.size() > 2 else 0]
		world.player.position = Level.middle(Vector2i(int(numbers[0]), int(numbers[1])))
		for step: int in steps:
			world.view.step = step
			world.view._lay(step)
			await _frames(45)
			await process_frame
			await RenderingServer.frame_post_draw
			var picture := root.get_texture().get_image()
			picture.convert(Image.FORMAT_RGB8)
			picture.save_jpg(words[0].path_join("%s_%s_%d%s.jpg" % [numbers[0], numbers[1], step, jar]), 0.92)
	Bot.release_all()
	print("%d errors" % errors.report())
	quit()


func _frames(many: int) -> void:
	for i in many:
		await physics_frame
