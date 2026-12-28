extends SceneTree
## A rope of Dampley Hall from all eight views: untouched, then while its door is rung for. Then the Bedroom. Needs a real renderer:
##   ... -s tests/rope_shots.gd -- <folder> <seed, a word> [<name of a door>]

const Bot := preload("res://tests/bot.gd")
const Level := preload("res://level.gd")

var world: Node2D
var folder := ""


func _initialize() -> void:
	_run()


func _run() -> void:
	var words := OS.get_cmdline_user_args()
	folder = words[0]
	root.borderless = true
	world = Bot.open(self, false)
	await physics_frame
	world.progress.runs = 5
	preload("res://seeds.gd").next = words[1]
	world.start()
	world.open_door("dampley_hall", world.level.beside_the_trail(3.5, true))
	while world.is_digging():
		OS.delay_msec(5)
		await physics_frame
	world.player.position = world.things.filter(func(thing): return thing.kind == "door")[0].pos + Vector2(56, 4)
	await _frames(20)
	world.enter("dampley_hall")
	await _frames(130)
	var called: String = words[2] if words.size() > 2 else "front"
	var level = world.level
	var gate: int = level.gates.find_custom(func(one): return one.name == called)
	for rope: Dictionary in level.ropes.filter(func(one): return one.gate == gate).slice(0, 1):
		var at: Vector2 = Level.middle(rope.tile) - Vector2(rope.wall) * 1.2 * Level.TILE
		await _all_round("a_quiet", at)
		await _all_round("b_near", Level.middle(rope.tile))
		await _all_round("c_rung", at, gate)
	var mats: Array = level.mats
	if words.size() > 3 and not mats.is_empty():
		mats[0].lit = true
		await _all_round("d_mat", Level.middle(mats[0].tile) - Vector2(mats[0].wall) * 2.5 * Level.TILE)
	quit()


func _all_round(called: String, at: Vector2, pulled := -1) -> void:
	for step in 8:
		world.view.step = step
		world.view._lay(step)
		world.player.position = at
		world.camera.position = world.view.iso(at)
		if pulled >= 0:
			world.dungeon.shows[pulled] = 2.0
		for i in 40:
			world.player.hp = world.player.max_hp()
			world.player.position = at
			await physics_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_jpg("%s/%s_%d.jpg" % [folder, called, step], 0.9)


func _frames(many: int) -> void:
	for i in many:
		await physics_frame
