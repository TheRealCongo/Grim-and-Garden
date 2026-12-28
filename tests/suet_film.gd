extends SceneTree
## Films Alderman Suet as somebody plays him who does what the line says: the first twenty seconds, and on until his pan has crashed.
##   <with real drawing> --fixed-fps 60 -s tests/suet_film.gd -- <folder> <seed> [seconds]
## One picture for each second step; ffmpeg -framerate 30 -i %04d.jpg puts them together.

const Bot := preload("res://tests/bot.gd")
const Level := preload("res://level.gd")

var world: Node2D
var player: Node2D
var suet: Node2D
var steps := 0
var most := 0
var folder := ""


func _initialize() -> void:
	_run()


func _run() -> void:
	var words := OS.get_cmdline_user_args()
	folder = words[0]
	world = Bot.open(self, false)
	await physics_frame
	world.start(int(words[1]))
	player = world.player
	world.open_door("weigh_house", player.position + Vector2(60, 0))
	while world.is_digging():
		OS.delay_msec(3)
		await physics_frame
	world.enter("weigh_house")
	suet = world.dungeon.delve
	for enemy in world.enemies.duplicate():
		if enemy != suet:
			world.enemies.erase(enemy)
			enemy.queue_free()
	for i in world.level.gates.size():
		world.dungeon._open(i)
	player.position = suet._rim() - suet._over() * 9.0 * Level.TILE
	for i in 120:
		await physics_frame
	most = int((float(words[2]) if words.size() > 2 else 40.0) * 60.0)
	await go(suet._rim() - suet._over() * 4.5 * Level.TILE)
	while steps < most and suet.falls == 0 and world.over == "":
		var lumps: Array = suet._lumps()
		if lumps.is_empty():
			await _dodge()
			continue
		lumps.sort_custom(func(a, b): return a.pos.distance_to(player.position) < b.pos.distance_to(player.position))
		var at: Vector2 = lumps[0].pos
		if player.position.distance_to(at - suet._over() * 46.0) > 24.0:
			await go(at - suet._over() * 46.0, 0.4)
			continue
		Bot.release_all()
		Bot.push("aim_", suet._over())
		await wait(0.45)  # so that one sees the dots
		Input.action_press("shovel")
		await wait(0.08)
		Bot.release_all()
		await wait(0.9)
	Bot.release_all()
	print("he falls after %.1f s, %d lumps made" % [steps / 60.0, suet.made])
	await wait(5.0)
	quit()


## Out of the circle that is about to come down on him.
func _dodge() -> void:
	Bot.release_all()
	for blast in world.blasts:
		if blast.pos.distance_to(player.position) < blast.radius + 24.0 and blast.left < 0.7:
			Bot.push("", (player.position - blast.pos).normalized() if player.position.distance_to(blast.pos) > 4.0 else suet._over().orthogonal())
	await step()


func go(to: Vector2, most_time := 6.0) -> void:
	var left := int(most_time * 60.0)
	while player.position.distance_to(to) > 14.0 and left > 0:
		Bot.release_all()
		Bot.push("", player.position.direction_to(to))
		await step()
		left -= 1
	Bot.release_all()


func wait(time: float) -> void:
	for i in int(time * 60.0):
		await step()


func step() -> void:
	Bot.pick(world)
	player.hp = maxf(player.hp, 60.0)
	await physics_frame
	steps += 1
	if steps % 2 == 0:
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_jpg("%s/%04d.jpg" % [folder, steps / 2], 0.88)
