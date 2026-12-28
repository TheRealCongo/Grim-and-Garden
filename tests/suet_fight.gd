extends SceneTree
## Alderman Suet, from the first step onto the pan until he falls, over and over: how long it takes, what it costs, how often his pan crashes.
## Nobody dies: health is filled up, and what was lost is counted. Compares, and says no more.
##   godot --headless --fixed-fps 60 --path . -s tests/suet_fight.gd -- <same|hits|scoops> <fights> <first seed>
## same: the bot as it is, it bats what comes flying. hits: it also sends back what lies on its pan. scoops: it takes all of that into the jar.

const Bot := preload("res://tests/bot.gd")
const Content := preload("res://content.gd")
const Level := preload("res://level.gd")
const LONGEST := 400.0


class Fighter extends Bot:
	var foe: Node2D
	var way := "same"

	func _explore(where: Node2D) -> void:
		_walk(where, foe.position)

	func _fight(where: Node2D, threats: Array) -> bool:
		var player = where.player
		var lumps: Array = where.dungeon.lies_on(0).filter(func(pile): return pile.has("lump")) if way != "same" else []
		if lumps.is_empty() or foe.dazed:
			return super(where, threats)
		lumps.sort_custom(func(a, b): return a.pos.distance_to(player.position) < b.pos.distance_to(player.position))
		var at: Vector2 = lumps[0].pos
		goal_name = way
		if way == "scoops":
			_scoop(where, lumps[0])
			return true
		var over: Vector2 = foe._over()
		push("aim_", over)
		if player.position.distance_to(at) < 80.0 and absf(over.angle_to(at - player.position)) < 0.7:
			Input.action_press("shovel")
		else:
			_walk(where, at - over * 45.0)
		return true


var world: Node2D


func _initialize() -> void:
	_run()


func _run() -> void:
	var words := OS.get_cmdline_user_args()
	world = Bot.open(self, false)
	world.hide()
	world.get_node("HudLayer").hide()
	await physics_frame
	var all := {"seconds": [], "harm": [], "falls": [], "stuck": 0}
	for fight in int(words[1]):
		Bot.release_all()
		world.progress.keys.clear()
		world.progress.bought = {}
		world.progress.seeds = 0
		world.progress.strata = 0
		world.start(int(words[2]) + fight)
		var player = world.player
		var pool: Array = Content.MUTATIONS.keys()
		for i in 4:
			player.mutations.append(pool.pop_at(world.rng.randi() % pool.size()))
		player._match_synergies()
		await physics_frame
		world.open_door("weigh_house", player.position + Vector2(60, 0))
		while world.is_digging():
			OS.delay_msec(3)
			await physics_frame
		if not world.things.any(func(thing): return thing.kind == "door"):
			continue
		world.enter("weigh_house")
		await physics_frame
		var foe: Node2D = world.dungeon.delve
		for enemy in world.enemies.duplicate():
			if enemy != foe:
				world.enemies.erase(enemy)
				enemy.queue_free()
		player.position = Rect2(world.level.pans[0]).get_center() * Level.TILE
		var bot := Fighter.new()
		bot.foe = foe
		bot.way = words[0]
		await physics_frame
		foe.alert = true
		var time := 0.0
		var harm := 0.0
		var falls := 0
		while not world.dungeon.won and time < LONGEST:
			player.hp = player.max_hp()
			player.pack.bloom = maxf(player.pack.bloom, 20.0)
			bot.step(world)
			var before: float = player.hp
			await physics_frame
			time += 1.0 / 60.0
			harm += maxf(before - player.hp, 0.0)
			if is_instance_valid(foe):
				falls = foe.falls
		if time >= LONGEST:
			all.stuck += 1
			print("seed %d: no end after %d s, he has %d left" % [int(words[2]) + fight, time, foe.hp])
			continue
		all.seconds.append(time)
		all.harm.append(harm)
		all.falls.append(falls)
	Bot.release_all()
	for key: String in ["seconds", "harm", "falls"]:
		all[key].sort()
	var many: int = all.seconds.size()
	print("%s: %d fights | seconds %s | harm %s | crashes %s | no end %d" % [words[0], many, _spread(all.seconds), _spread(all.harm), _spread(all.falls), all.stuck])
	print("ALL seconds %s harm %s falls %s" % [all.seconds.map(func(one): return roundi(one)), all.harm.map(func(one): return roundi(one)), all.falls])
	quit()


func _spread(list: Array) -> String:
	if list.is_empty():
		return "none"
	return "%.1f on average, middle %.1f, from %.1f to %.1f" % [list.reduce(func(sum, one): return sum + one, 0.0) / list.size(), list[list.size() / 2], list[0], list[-1]]
