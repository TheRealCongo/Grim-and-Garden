extends SceneTree
## A walk through the mole cave with a picture of everything that has to be looked at. Needs a real renderer (run it through run_hidden.py):
##   godot --fixed-fps 60 --audio-driver Dummy --resolution 1920x1080 --path . -s tests/cave_shots.gd -- <folder> [<seed>] [door]
## With "door" it stops after the first picture. sheet.jpg shows all of them small.

const Bot := preload("res://tests/bot.gd")
const Level := preload("res://level.gd")
const SMALL := Vector2i(640, 360)

var world: Node2D
var folder := ""
var small: Array[Image] = []


func _initialize() -> void:
	_run()


func _run() -> void:
	var errors = load("res://tests/errors.gd").listen()
	var words := OS.get_cmdline_user_args()
	folder = words[0]
	root.borderless = true  # or the frame of the window takes its share
	root.size = Vector2i(1920, 1080)
	world = Bot.open(self, false)
	await physics_frame
	world.progress.runs = 5
	world.progress.keys.assign(["duke"])
	world.progress.strata = 1
	world.start(int(words[1]) if words.size() > 1 else 4)
	world.player.immortal = true
	world.open_door("night", world.level.beside_the_trail(3.5, true))
	while world.is_digging():
		OS.delay_msec(5)
		await physics_frame
	var doors: Array = world.things.filter(func(thing): return thing.kind == "door")
	if doors.is_empty():
		print("no cave for this seed, try another one")
	else:
		await _to(doors[0].pos + Vector2(56, 4), 90)  # beside it, not before it
		await _shot("01_door_outside")
		if "door" not in words:
			await _inside()
	_sheet()
	Bot.release_all()
	print("%d pictures, %d errors" % [small.size(), errors.report()])
	quit()


func _inside() -> void:
	var player: Node2D = world.player
	world.enter("night")
	var dungeon: RefCounted = world.dungeon
	var spots: Array = world.level.spots
	await _frames(60)
	await _shot("02_doorstep_name")
	await _frames(300)
	await _shot("03_doorstep")
	var inward := Vector2(spots[0].inward)
	await _to(Level.middle(spots[0].pos) + inward * 3.6 * Level.TILE, 1)
	if await _until(func(): return dungeon.holes.any(func(hole): return hole.state == "stirs" and hole.left < dungeon.STIR * 0.35), 15.0, "a bulge"):
		await _shot("04_bulge")
	if await _until(func(): return _mole() != null and not _mole().under, 8.0, "the mole above ground"):
		await _frames(8)
		await _shot("05_mole")
	if await _until(func(): return _mole() != null and _mole().digging, 8.0, "the mole digging"):
		await _frames(14)
		await _shot("06_mole_digs")
	if await _until(func(): return _mole() != null and _mole().windup_left > 0.0, 8.0, "the mole striking"):
		await _frames(12)
		await _shot("07_mole_strikes")
	for enemy in world.enemies.duplicate():
		if enemy.kind == "mole":
			world.kill(enemy)
	await _frames(90)
	await _shot("08_tunnel")
	for index in spots.size():
		if spots[index].role == "spot":
			await _to(Level.middle(spots[index].pos), 40)
			await _shot("09_" + spots[index].name.to_lower().replace(" ", "_"))
	for index in spots.size():
		if spots[index].role == "token":
			await _to(Level.middle(spots[index].pos) + Vector2(spots[index].inward) * 0.8 * Level.TILE, 40)
			await _shot("10_" + spots[index].name.to_lower().replace(" ", "_"))
			await _to(Level.middle(spots[index].pos), 5)
	var her: Node2D = dungeon.delve
	if her == null:
		print("MISSED  Mother Delve: %d tins" % dungeon.tins)
		return
	for enemy in world.enemies.duplicate():  # only she
		if enemy != her:
			world.kill(enemy)
	var heart: Vector2 = dungeon.heart
	await _to(heart + Vector2(130, 30), 1)
	if await _until(func(): return her.mode == "hands" and her.windup_left < 0.5, 30.0, "Two Hands"):
		await _shot("11_two_hands")
	player.position = _across(heart, her)
	if await _until(func(): return her.mode == "dig" and her.position.distance_to(player.position) > 150.0, 20.0, "her dig"):
		var nearest := -1
		for index in world.level.posts.size():
			var post: Dictionary = world.level.posts[index]
			if post.whole and post.spot == spots.size() - 1 and (nearest < 0 or post.pos.distance_to(player.position) < world.level.posts[nearest].pos.distance_to(player.position)):
				nearest = index
		if nearest >= 0:
			dungeon.post_falls(nearest)
			await _until(func(): return dungeon.falls.is_empty() or dungeon.falls[0].left < 0.2, 3.0, "the roof")
			await _shot("12_both_shadows")
			await _frames(45)
			await _shot("13_roof_down")
	player.position = _across(heart, her)
	if await _until(func(): return world.blasts.any(func(blast): return blast.by == "delve" and blast.left < 0.45), 40.0, "Shovelful"):
		await _shot("14_shovelful")
	world.kill(her)
	await _until(func(): return not dungeon.prizes.is_empty(), 5.0, "the prize")
	await _to(heart + Vector2(0, 40), 90)
	await _shot("15_prizes")
	for prize: Dictionary in dungeon.prizes:
		await _to(prize.pos + Vector2(10, 10), 25)
		await _shot("16_prize_" + prize.id)


## On the other side of the Dome from her. She may be sitting exactly in the middle.
func _across(heart: Vector2, her: Node2D) -> Vector2:
	var away := heart - her.position
	return heart + (Vector2.RIGHT if away.length() < 1.0 else away.normalized()) * 215.0


func _mole() -> Node2D:
	for enemy in world.enemies:
		if enemy.kind == "mole" and not enemy.hole.is_empty():
			return enemy
	return null


func _to(at: Vector2, frames: int) -> void:
	world.player.position = at
	await _frames(frames)


func _frames(many: int) -> void:
	for i in many:
		await physics_frame


func _until(done: Callable, seconds: float, what: String) -> bool:
	for i in int(seconds * 60.0):
		if done.call():
			return true
		await physics_frame
	print("MISSED  " + what)
	return false


func _shot(name: String) -> void:
	await process_frame
	await RenderingServer.frame_post_draw
	var picture := root.get_texture().get_image()
	picture.convert(Image.FORMAT_RGB8)
	picture.save_jpg("%s/%s.jpg" % [folder, name], 0.92)
	print("%s  %s" % [name, picture.get_size()])
	picture.resize(SMALL.x, SMALL.y, Image.INTERPOLATE_LANCZOS)
	small.append(picture)


func _sheet() -> void:
	if small.is_empty():
		return
	var sheet := Image.create_empty(SMALL.x * 3, SMALL.y * ceili(small.size() / 3.0), false, Image.FORMAT_RGB8)
	for i in small.size():
		sheet.blit_rect(small[i], Rect2i(Vector2i.ZERO, SMALL), Vector2i(i % 3 * SMALL.x, i / 3 * SMALL.y))
	sheet.save_jpg(folder + "/sheet.jpg", 0.9)
