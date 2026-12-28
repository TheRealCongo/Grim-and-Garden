extends SceneTree
## A walk through a house with a picture of every spot. Needs a real renderer, like cave_shots.gd:
##   ... -s tests/house_shots.gd -- <folder> <weigh_house or dampley_hall> [<seed>] [<only spots with this in their name>]

const Bot := preload("res://tests/bot.gd")
const Level := preload("res://level.gd")

var world: Node2D
var folder := ""
var slowest := 0.0
var small: Array[Image] = []


func _initialize() -> void:
	_run()


func _run() -> void:
	var errors = load("res://tests/errors.gd").listen()
	var words := OS.get_cmdline_user_args()
	folder = words[0]
	var kind := words[1]
	var only := words[3] if words.size() > 3 else ""
	root.borderless = true
	root.size = Vector2i(1920, 1080)
	world = Bot.open(self, false)
	await physics_frame
	world.progress.runs = 5
	world.start(int(words[2]) if words.size() > 2 else 4)
	world.player.immortal = true
	world.open_door(kind, world.level.beside_the_trail(3.5, true))
	while world.is_digging():
		OS.delay_msec(5)
		await physics_frame
	var doors: Array = world.things.filter(func(thing): return thing.kind == "door")
	world.player.position = doors[0].pos + Vector2(56, 4)
	await _frames(90)
	if only == "":
		await _shot("01_door_outside")
	world.enter(kind)
	await _frames(300)
	var level: RefCounted = world.level
	print("rooms %d, gates %s" % [level.rooms.size(), level.gates.map(func(gate): return gate.name)])
	for index in level.spots.size():
		var spot: Dictionary = level.spots[index]
		if only != "" and only not in spot.name:
			continue
		world.player.position = level.start if index == 0 else level.slide(Level.middle(spot.room.get_center()), Vector2(spot.inward) * 0.2 * Level.TILE, 18.0)
		await _frames(50)
		await _shot("%02d_%s" % [index + 2, spot.name.to_lower().replace(" ", "_")])
		for step in range(1, 8) if only != "" else []:  # and all the way round
			world.view.step = step
			world.view._lay(step)
			await _frames(30)
			await _shot("%02d_turned%d" % [index + 2, step])
		world.view.step = 0
		world.view._lay(0)
	for index in level.weights.size() if only == "" else 0:  # what opens the end, before and after
		var weight: Dictionary = level.weights[index]
		var beside: Vector2 = Level.middle(weight.tile) + Vector2(1.9, 0.6) * Level.TILE
		for side: Vector2 in [Vector2(1.9, 0.6), Vector2(-1.9, 0.6), Vector2(0.6, 1.9), Vector2(0.6, -1.9)]:
			if level.tile_at(Level.tile_of(Level.middle(weight.tile) + side * Level.TILE)) == Level.FLOOR:
				beside = Level.middle(weight.tile) + side * Level.TILE
		world.player.position = beside
		await _frames(50)
		await _shot("w%d" % index)
		weight.down = true
		await _frames(5)
		await _shot("w%d_down" % index)
		weight.down = false
	for index in level.gates.size():  # one door from its front, shut and open
		var gate: Dictionary = level.gates[index]
		if only != "" and only not in gate.name:
			continue
		world.player.position = level.slide(Level.middle(gate.front) - Vector2(gate.along) * 20.0, Vector2(gate.along).orthogonal() * 110.0, 18.0)
		await _frames(40)
		await _shot("g%02d_%s_shut" % [index, gate.name])
		level.open_gate(index, true)
		var began := Time.get_ticks_usec()
		world.view._light_rooms()
		slowest = maxf(slowest, (Time.get_ticks_usec() - began) / 1000.0)
		await _frames(6)
		await _shot("g%02d_%s_swings" % [index, gate.name])
		await _frames(20)
		await _shot("g%02d_%s_open" % [index, gate.name])
		world.player.position = Level.middle(gate.tiles[0])
		await _frames(12)
		await _shot("g%02d_%s_through" % [index, gate.name])
		if only != "":  # and all the way round, open and shut, from the same place
			for step in range(1, 8):
				world.view.step = step
				world.view._lay(step)
				world.player.position = level.slide(Level.middle(gate.front) - Vector2(gate.along) * 20.0, Vector2(gate.along).orthogonal() * 110.0, 18.0)
				await _frames(30)
				await _shot("g%02d_%s_turned%d_open" % [index, gate.name, step])
				level.open_gate(index, false)
				await _frames(30)
				await _shot("g%02d_%s_turned%d_shut" % [index, gate.name, step])
				level.open_gate(index, true)
				await _frames(30)
			world.view.step = 0
			world.view._lay(0)
		level.open_gate(index, false)
	for index in level.rooms.size():
		var room: Dictionary = level.rooms[index]
		if room.way or room.floor == "" or only != "":
			continue
		world.player.position = level.slide(Level.middle(room.area.get_center()), Vector2.ZERO, 18.0)
		await _frames(40)
		await _shot("r%02d_%s" % [index, room.floor])
	if only == "":  # out and in again: nothing of the one may be left in the other
		world.leave()
		await _frames(30)
		await _shot("x1_out_again")
		world.enter(kind)
		await _frames(30)
		await _shot("x2_in_again")
	print("the slowest door took %.0f ms to light the next room" % slowest)
	_sheet()
	Bot.release_all()
	print("%d pictures, %d errors" % [small.size(), errors.report()])
	quit()


func _frames(many: int) -> void:
	for i in many:
		await physics_frame


func _shot(named: String) -> void:
	await process_frame
	await RenderingServer.frame_post_draw
	var picture := root.get_texture().get_image()
	picture.convert(Image.FORMAT_RGB8)
	picture.save_jpg(folder.path_join(named + ".jpg"), 0.92)
	picture.resize(640, 360, Image.INTERPOLATE_LANCZOS)
	small.append(picture)


func _sheet() -> void:
	if small.is_empty():
		return
	var high := ceili(small.size() / 3.0)
	var sheet := Image.create_empty(1920, 360 * high, false, Image.FORMAT_RGB8)
	for i in small.size():
		sheet.blit_rect(small[i], Rect2i(0, 0, 640, 360), Vector2i(i % 3 * 640, i / 3 * 360))
	sheet.save_jpg(folder.path_join("sheet.jpg"), 0.88)
