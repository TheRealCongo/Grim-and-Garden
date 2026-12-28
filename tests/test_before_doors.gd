extends SceneTree
## Whoever stands before a door of a house is drawn after it: the way out, every gate, the doors of the bedroom and the ropes, with the
## undertaker close to the wall at the left end, in the middle and at the right end, from all eight sides and half way between two of them.
##   ... --headless --fixed-fps 60 -s tests/test_before_doors.gd -- <weigh_house or dampley_hall> <first seed> <how many seeds>

const Bot := preload("res://tests/bot.gd")
const Level := preload("res://level.gd")
const Content := preload("res://content.gd")
const HANGS := ["_draw_way_out", "_draw_door_frame", "_draw_leaf", "_draw_mat_door", "_draw_rope", "_draw_front_slice"]

var world: Node2D
var looks := 0
var wrong := {}  # what -> how often it lay over him
var missing := 0


func _initialize() -> void:
	_run()


func _run() -> void:
	var errors = load("res://tests/errors.gd").listen()
	var words := OS.get_cmdline_user_args()
	world = Bot.open(self, false)
	await physics_frame
	for dice in range(int(words[1]), int(words[1]) + int(words[2])):
		world.progress.runs = 5
		world.start(dice)
		world.player.immortal = true
		world.player.mutations.assign(Content.MUTATIONS.keys())
		world.open_door(words[0], world.level.beside_the_trail(3.5, true))
		while world.is_digging():
			OS.delay_msec(2)
			await process_frame
		world.enter(words[0])
		for i in 150:
			await physics_frame
		for enemy in world.enemies.duplicate():
			enemy.position = Vector2(-5000, -5000)
			enemy.set_physics_process(false)
		await _house(dice)
	print("%s %s: %d looks at somebody before a door, door over him: %s, %d doors not drawn, %d script errors" % [
		"PASS" if looks > 0 and wrong.is_empty() and missing == 0 and errors._many == 0 else "FAIL", words[0], looks, wrong, missing, errors._many])
	quit(0 if looks > 0 and wrong.is_empty() and missing == 0 and errors._many == 0 else 1)


func _house(dice: int) -> void:
	var level: RefCounted = world.level
	var doors := []  # [name, foot, towards the wall, how wide]
	if not level.way_out.is_empty():
		for open in [false, true]:
			doors.append(["way out, open" if open else "way out", Level.middle(level.way_out.tile) + Vector2(level.way_out.wall) * Level.TILE * 0.5, Vector2(level.way_out.wall), 2.0, open])
	for gate: Dictionary in level.gates:
		for side: Vector2 in [Vector2(gate.along), -Vector2(gate.along)]:
			doors.append(["gate " + gate.name, world.view._door_foot(gate, side), -side, float(gate.wide), false])
	for mat: Dictionary in level.mats:
		doors.append(["door of the bedroom", Level.middle(mat.tile) + Vector2(mat.wall) * Level.TILE * 0.5, Vector2(mat.wall), 2.0, false])
	for rope: Dictionary in level.ropes:
		doors.append(["rope", Level.middle(rope.tile) + Vector2(rope.wall) * Level.TILE * 0.5, Vector2(rope.wall), 1.0, false])
	for door: Array in doors:
		if door[0].begins_with("way out"):
			level.way_out.open = door[4]
		for end: float in [-1.0, 0.0, 1.0]:
			var at: Vector2 = door[1] - door[2] * (world.player.RADIUS + 1.0) + door[2].orthogonal() * end * (door[3] / 2.0 - 0.2) * Level.TILE
			if level.blocked(at, world.player.RADIUS - 1.0):
				continue
			for sixteenth in 16:
				var view = world.view
				view.step = sixteenth / 2
				view.way = sixteenth % 2
				view.glide = 0.5 * view.way
				view._glide_time = view.TURN_TIME * 0.5 * view.way
				view._lay(sixteenth / 2.0)
				world.player.position = at
				world.camera.position = view.iso(at)
				for i in 1 if view.way != 0 else 3:
					await process_frame
					world.player.position = at
				if -door[2].dot(view._nearer) <= 0.02:
					continue
				var his := -1
				var its := -1
				for i in view._order.size():
					var item: Array = view._order[i]
					if item[1].get_method() == "_draw_player":
						his = i
					elif item[1].get_method() in HANGS and item[2].pos.distance_to(door[1]) < 2.0:
						its = maxi(its, i)
				looks += 1
				missing += int(its < 0 or his < 0)
				if its > his:
					var name: String = door[0] if door[0] != "gate relay1" else "gate"
					if not wrong.has(name):
						print("first: %s seed %d at %s view %.1f end %d" % [name, dice, Level.tile_of(at), sixteenth / 2.0, end])
					wrong[name] = wrong.get(name, 0) + 1
