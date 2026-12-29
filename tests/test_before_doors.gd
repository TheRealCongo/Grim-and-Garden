extends SceneTree
## Whoever stands before a door of a house is drawn after it: the way out, every gate, the doors of the bedroom and the ropes, with the
## undertaker close to the wall at the left end, in the middle and at the right end, from all eight sides and half way between two of them.
## And the bright line on top of a wall: each piece of it ends on its own piece of wall, or the next one covers its end and leaves a notch.
##   ... --headless --fixed-fps 60 -s tests/test_before_doors.gd -- <weigh_house or dampley_hall> <first seed> <how many seeds>

const Bot := preload("res://tests/bot.gd")
const Level := preload("res://level.gd")
const Content := preload("res://content.gd")
const HANGS := ["_draw_way_out", "_draw_door_frame", "_draw_leaf", "_draw_mat_door", "_draw_rope", "_draw_front_slice"]

var world: Node2D
var looks := 0
var wrong := {}  # what -> how often it lay over him
var missing := 0
var lines := 0
var beside := 0  # ends of the bright line that lie on another piece of wall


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
		_bright_lines()
		await _house(dice)
	print("%s %s: %d looks at somebody before a door, door over him: %s, %d doors not drawn, %d of %d ends of the bright line beside their piece of wall, %d script errors" % [
		"PASS" if looks > 0 and wrong.is_empty() and missing == 0 and lines > 0 and beside == 0 and errors._many == 0 else "FAIL", words[0], looks, wrong, missing, beside, lines, errors._many])
	quit(0 if looks > 0 and wrong.is_empty() and missing == 0 and lines > 0 and beside == 0 and errors._many == 0 else 1)


func _bright_lines() -> void:
	var view = world.view
	for eighth in 8:
		view.step = eighth
		view.way = 0
		view._lay(float(eighth))
		for bank in view.banks.values():
			view._lay_bank(bank)
			for side: Array in bank.sides:
				if not bank.faces.any(func(face): return [bank.top[face[0]], bank.top[face[1]]].all(func(end): return absf((end - side[0][0]).cross(side[0][1] - side[0][0])) < 1.0)):
					continue  # a step where the wall gets lower
				for k in 2:
					var end: Vector2 = side[0][k] + (side[6 + k] if side.size() > 6 else Vector2(0, -3))
					var inside := Geometry2D.is_point_in_polygon(end, bank.top)
					for i in bank.top.size():
						inside = inside or Geometry2D.get_closest_point_to_segment(end, bank.top[i], bank.top[(i + 1) % bank.top.size()]).distance_to(end) < 0.6
					lines += 1
					beside += int(not inside)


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
