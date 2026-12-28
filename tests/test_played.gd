extends SceneTree
## What the first people to play the houses ran into, for the Weigh House and Dampley Hall alike: where a blow goes on every floor, and that a
## shut door stops him where it is drawn.
##   godot --headless --fixed-fps 60 --path . -s tests/test_played.gd [-- _stick|_mouse|_doors]

const Bot := preload("res://tests/bot.gd")
const Level := preload("res://level.gd")
const View := preload("res://view.gd")

var world: Node2D
var player: Node2D
var level: RefCounted
var passed := 0
var failures := 0


func _initialize() -> void:
	_run()


func _run() -> void:
	var errors = load("res://tests/errors.gd").listen()
	world = Bot.open(self, false)  # and not hidden: only a view that is seen notes how high he stands, and the bots never see any
	await physics_frame
	var asked := OS.get_cmdline_user_args()
	for group in [_stick, _mouse, _doors]:
		if asked.is_empty() or group.get_method() in asked:
			for kind: String in ["weigh_house", "dampley_hall"]:
				for number in [4, 7, 11]:
					await house(kind, number)
					await group.call(kind)
	Bot.release_all()
	failures += errors.report()
	print("%d passed, %d FAILED" % [passed, failures] if failures else "ALL %d CHECKS OF WHAT WAS PLAYED PASSED" % passed)
	quit(1 if failures else 0)


func check(ok: bool, what: String) -> void:
	if ok:
		passed += 1
	else:
		failures += 1
		print("FAIL  " + what)


func frames(count: int) -> void:
	for i in count:
		await physics_frame
		await process_frame


func house(kind: String, number: int) -> void:
	Bot.release_all()
	await frames(2)
	world.progress.strata = 0
	world.start(number)
	player = world.player
	player.immortal = true
	world.open_door(kind, player.position + Vector2(60, 0))
	while world.is_digging():
		OS.delay_msec(3)
		await physics_frame
	world.enter(kind)
	level = world.level
	for enemy in world.enemies.duplicate():
		if enemy == world.dungeon.delve:
			enemy.set_physics_process(false)
			continue
		world.enemies.erase(enemy)
		enemy.queue_free()
	await frames(3)


## Three places on every floor there is and three on stairs, with room around them: floor -> [positions].
func _spots(many := 3) -> Dictionary:
	var found := {}
	var dice := RandomNumberGenerator.new()
	dice.seed = 5
	for i in 2000 * many:
		var tile := Vector2i(dice.randi_range(1, level.size.x - 2), dice.randi_range(1, level.size.y - 2))
		if level.tile_at(tile) != Level.FLOOR or level.blocked(Level.middle(tile), 18.0) or level.boards.has(tile):
			continue
		var floor_of: Variant = "stairs" if View.slopes.has(tile) else roundf(View.lift_at(Level.middle(tile)))
		if found.get_or_add(floor_of, []).size() < many:
			found[floor_of].append(Level.middle(tile))
	return found


func _stick(kind: String) -> void:
	var spots := _spots()
	print("    %s: floors %s" % [kind, spots.keys()])
	check(spots.size() >= 3, "%s has floors at different heights, and stairs" % kind)
	for floor_of in spots:
		var worst := 1.0
		for at: Vector2 in spots[floor_of]:
			for turned: float in [0.0, 1.2]:
				View.set_turn(turned)
				player.position = at
				await frames(2)
				for i in 8:
					var way := Vector2.from_angle(TAU * i / 8.0)
					for side: Array in [["aim_left", -way.x], ["aim_right", way.x], ["aim_up", -way.y], ["aim_down", way.y]]:
						if side[1] > 0.01:
							Input.action_press(side[0], side[1])
						else:
							Input.action_release(side[0])
					await frames(2)
					worst = minf(worst, View.laid.basis_xform(player.aim).normalized().dot(way))
				Bot.release_all()
		View.set_turn(0.0)
		check(worst > 0.99, "%s, floor %s: the blow goes where the stick points (%.2f)" % [kind, floor_of, worst])


## The pointer lies on somebody's middle: then the blow goes at him, whether he stands on the same floor or further up or down the stairs.
func _mouse(kind: String) -> void:
	var spots := _spots(12)
	for floor_of in spots:
		var worst := 1.0
		var where := []
		for at: Vector2 in spots[floor_of]:
			player.position = at
			await frames(2)
			for i in 16:
				for far: float in [70.0, 140.0]:
					var to := at + Vector2.from_angle(TAU * i / 16.0) * far
					if level.blocked(to, 18.0) or not level.clear_line(at, to, 10.0) or world.apart(at, to):
						continue
					var there: Vector2 = player.points_at(View.iso(to) - Vector2(0, 25))
					# two places in one line of sight: the one nearer to his own height is meant, and it must really lie there
					if View.iso(there).distance_to(View.iso(to)) < 3.0 and absf(View.lift_at(there) - View.lift_at(at)) < absf(View.lift_at(to) - View.lift_at(at)) - 1.0:
						continue
					var aimed: float = at.direction_to(there).dot(at.direction_to(to))
					if aimed < worst:
						worst = aimed
						where = [Level.tile_of(at), Level.tile_of(to), View.lift_at(at), View.lift_at(to)]
		check(worst > 0.97, "%s, floor %s: the blow goes at whoever the pointer lies on (%.2f, %s)" % [kind, floor_of, worst, where])
	var motion := InputEventMouseMotion.new()  # and the real pointer
	motion.position = Vector2(20, 20)
	motion.global_position = motion.position
	Input.parse_input_event(motion)
	Input.flush_buffered_events()
	for floor_of in spots:
		player.position = spots[floor_of][0]
		await frames(12)  # the camera comes after him
		check(player.aim.dot(player.position.direction_to(player.points_at(player.get_global_mouse_position()))) > 0.999, "%s, floor %s: he aims by the pointer" % [kind, floor_of])


## Walking, a dash, a throw and the tunnel of the Short Cut, from both sides at every shut door.
func _doors(kind: String) -> void:
	player.found.assign(["short_cut"])
	for gate: Dictionary in level.gates:
		for from_front: bool in [true, false]:
			var before: Vector2i = gate.front if from_front else gate.back
			var way := Vector2(gate.along) * (1.0 if from_front else -1.0)
			var drawn: Vector2 = world.view._door_foot(gate, -way)
			var side := way.orthogonal() * Level.TILE
			for how: String in ["walks", "dashes", "is thrown", "tunnels"]:
				var deepest := -INF
				for beside: float in [-0.7, 0.0, 0.7]:
					var start: Vector2 = Level.middle(before) - way * 0.5 * Level.TILE + side * beside
					if level.blocked(start, player.RADIUS):
						continue
					Bot.release_all()
					player.let_go()
					player.position = start
					await frames(1)
					match how:
						"walks": Bot.push("", way)
						"dashes":
							Bot.push("", way)
							player._dash(way)
						"is thrown": player.blown(way)
						"tunnels": player._burrow(way)
					for i in 50:
						await physics_frame
						deepest = maxf(deepest, (player.position - drawn).dot(way))
				Bot.release_all()
				check(deepest <= -player.RADIUS + 6.0, "%s, %s: he %s at it and stops before it (%.0f past its picture)" % [kind, gate.name, how, deepest + player.RADIUS])
