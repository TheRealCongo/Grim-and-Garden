extends SceneTree
## Alderman Suet or Lord Dampley in every move, for looking at. Needs a real renderer, like house_shots.gd:
##   ... -s tests/boss_shots.gd -- <folder> <weigh_house or dampley_hall> <seed> [<step of the view>]

const Bot := preload("res://tests/bot.gd")
const Level := preload("res://level.gd")
const SECONDS := 40.0

var world: Node2D


func _initialize() -> void:
	_run()


func _run() -> void:
	var errors = load("res://tests/errors.gd").listen()
	var words := OS.get_cmdline_user_args()
	root.borderless = true
	root.size = Vector2i(1920, 1080)
	world = Bot.open(self, false)
	await physics_frame
	world.progress.runs = 5
	world.start(int(words[2]))
	world.player.immortal = true
	world.open_door(words[1], world.level.beside_the_trail(3.5, true))
	while world.is_digging():
		OS.delay_msec(5)
		await physics_frame
	world.enter(words[1])
	for i in 60:
		await physics_frame
	var level: RefCounted = world.level
	var step := int(words[3]) if words.size() > 3 else 0
	world.view.step = step
	world.view._lay(step)
	var room: Dictionary = level.spots.filter(func(spot): return spot.role == "last")[0]
	var stands: Vector2 = Level.middle(level.pans[0].get_center()) if not level.pans.is_empty() else Level.middle(level.mats[0].tile) - Vector2(level.mats[0].wall) * Level.TILE
	world.player.position = level.slide(stands, Vector2.ZERO, 18.0)
	var boss: Node2D = world.dungeon.delve
	var seen := {}
	for i in int(SECONDS * 60.0):
		await physics_frame
		if boss == null or not is_instance_valid(boss):
			boss = world.dungeon.delve
			continue
		if i == int(SECONDS * 30.0):
			boss.hp = boss.stats.hp * 0.49
		world.player.position = world.player.position if world.player.position.distance_to(stands) < 100.0 else level.slide(stands, Vector2.ZERO, 18.0)
		var past: float = 1.0 - boss.clock / maxf(boss.stats.windup, 0.01)
		if not seen.has(boss.mode) and past > 0.6:
			seen[boss.mode] = true
			await process_frame
			await RenderingServer.frame_post_draw
			root.get_texture().get_image().save_jpg("%s/%s_%d.jpg" % [words[0], boss.mode, step], 0.9)
	print("seen %s of %s, room %s, %d errors" % [seen.keys(), boss, room.name, errors.report()])
	Bot.release_all()
	quit()
