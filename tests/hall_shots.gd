extends SceneTree
## What one sees and reads first in Dampley Hall, and at his lordship's. Needs a real renderer:
##   ... -s tests/hall_shots.gd -- <folder> <seed, a word>

const Bot := preload("res://tests/bot.gd")
const Level := preload("res://level.gd")

var world: Node2D
var player: Node2D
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
	player = world.player
	world.open_door("dampley_hall", world.level.beside_the_trail(3.5, true))
	while world.is_digging():
		OS.delay_msec(5)
		await physics_frame
	player.position = world.things.filter(func(thing): return thing.kind == "door")[0].pos + Vector2(56, 4)
	await _frames(20)
	world.enter("dampley_hall")
	await _frames(130)
	await _shot("1_he_comes_in")
	var rules: RefCounted = world.dungeon
	var front: int = range(world.level.gates.size()).filter(func(i): return world.level.gates[i].name == "front")[0]
	var index: int = world.level.hooks.find_custom(func(hook): return hook.gate == front)
	await _ring(front)
	await _shot("2_he_rings")
	print("first coat opens after ", await _until(func(): return rules.staff[index].mode == "holds" and world.level.gates[front].open))
	await _frames(30)
	await _shot("3_the_coat_holds")
	rules.staff[index].hurt(9999.0, Vector2.ZERO)
	await _frames(20)
	await _shot("4_the_coat_is_dead")
	await _until(func(): return not world.level.gates[front].open)
	await _ring(front)
	print("after his death another one opens after ", await _until(func(): return world.level.gates[front].open))
	await _frames(30)
	await _shot("5_another_one")
	for gate in world.level.gates.size():
		if world.level.gates[gate].name == "bedroom":
			rules._keep(gate)
	player.position = world.level.slide(rules.delve.position, Vector2(170, 0), 18.0)
	for i in 12:
		await _frames(45)
		player.hp = player.max_hp()
		if i in [1, 3, 5, 9]:
			await _shot("6_lord_%.1f" % ((i + 1) * 0.75))
	quit()


func _ring(gate: int) -> void:
	var rope: Dictionary = world.level.ropes.filter(func(one): return one.gate == gate and world.level._steps(Level.tile_of(world.level.start))[world.level._row(one.tile)] >= 0)[0]
	player.position = Level.middle(rope.tile)
	await _frames(3)
	Input.action_press("use")
	for i in 5:
		await _frames(5)
		if world.dungeon.calls.is_empty() or i > 1:
			await _shot("2_pulls_%d" % i)
	Bot.release_all()
	await _frames(4)


func _until(what: Callable) -> float:
	for i in 60 * 20:
		if what.call():
			return i / 60.0
		await physics_frame
	return -1.0


func _frames(many: int) -> void:
	for i in many:
		await physics_frame


func _shot(called: String) -> void:
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_jpg(folder.path_join(called + ".jpg"), 0.9)
