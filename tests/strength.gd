extends SceneTree
## One boss, over and over, against an undertaker of exactly this strength. He never stays dead: every time he would have lost is counted and he goes on,
## so every fight has a length and nothing is left out. tests/strength.py runs it and does the sums.
##   godot --headless --fixed-fps 60 --path . -s tests/strength.gd -- <file with the job as JSON>
## Job: {"boss": "count", "fallen": 3, "bench": 240, "bats": true, "fights": [{"seed": 1, "growths": {"claw": 3}, "relics": ["nail"]}], "change": {...numbers of strength.gd...}}

const Bot := preload("res://tests/bot.gd")
const Content := preload("res://content.gd")
const Strength := preload("res://strength.gd")
const Undying := preload("res://tests/undying.gd")
const LONGEST := 400.0  # seconds
const BUDGET := 75000  # ms; what is left over is for the next call


func _initialize() -> void:
	_run()


func _run() -> void:
	var job: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(OS.get_cmdline_user_args()[0]))
	Strength.now = Strength.NUMBERS.duplicate(true)
	Strength.now.merge(job.get("change", {}), true)
	var world = Bot.open(self)
	world.hide()
	world.get_node("HudLayer").hide()
	await physics_frame
	var strata: int = Content.STRATA.find_custom(func(entry): return entry.boss == job.boss)
	for fight: Dictionary in job.fights:
		if Time.get_ticks_msec() > BUDGET:
			break
		var line: Dictionary = await (_dig if job.get("whole_world", false) else _fight).call(world, job, strata, fight)
		line.job = job.get("name", "")  # so that nobody takes them for the fights of another job
		print("FIGHT " + JSON.stringify(line))
	Bot.release_all()
	quit()


## Everything as it is when he walks into that world.
func _dress(world: Node2D, job: Dictionary, strata: int, fight: Dictionary) -> void:
	Bot.release_all()
	world.progress.keys.assign(Content.STRATA.slice(0, strata).map(func(entry): return entry.boss))
	world.progress.bought = {}
	world.progress.seeds = int(job.bench)
	while true:  # evenly over the shelves, the cheapest first: he does not carry ten sacks home before he looks at a coat
		var options: Array = world.progress.UPGRADES.keys().filter(func(id): return world.progress.price(id) > 0)
		var spent := func(id: String) -> int: return world.progress.UPGRADES[id].prices.slice(0, world.progress.level(id) + 1).reduce(func(sum, cost): return sum + cost, 0)
		options.sort_custom(func(a, b): return spent.call(a) < spent.call(b))
		if options.is_empty() or not world.progress.buy(options[0]):
			break
	world.progress.strata = strata
	world.start(int(fight.seed))
	var player = Undying.new()
	player.world = world
	Bot.shed(world, job.get("tools", []))
	player.equip(world.progress.carries("hand"), world.progress.carries("back"))
	player.position = world.player.position
	world.player.free()
	world.player = player
	world.actors.add_child(player)
	player.nothing = int(fight.growths.get("nothing", 0))
	fight.growths.erase("nothing")
	for id: String in fight.growths:
		player.mutations.append(id)
		if fight.growths[id] > 1:
			player.tiers[id] = int(fight.growths[id])
	player.relics.assign(fight.relics)
	player._match_synergies()
	player.hp = player.max_hp()
	player.pack.bloom = 40.0
	world.descended = int(job.fallen)  # start() has just forgotten it
	world.threat = Strength.anger(player.tiers.values().count(player.TIERS))
	world.boss.setup(job.boss, world)
	world.boss.hard = 0
	world.boss.harden(world.threat)


func _fight(world: Node2D, job: Dictionary, strata: int, fight: Dictionary) -> Dictionary:
	_dress(world, job, strata, fight)
	var player = world.player
	world.seals = 3
	await physics_frame
	await physics_frame
	player.position = world.level.places[1].pos + Vector2(0, 300)
	var bot := Bot.new()
	var full: float = world.boss.hp
	var blow: float = world.boss.stats.damage
	var health: float = player.max_hp()
	bot.bats = job.get("bats", true)
	var open := 0
	var swings := {"made": 0, "landed": 0, "in_reach": 0, "idle": 0, "left": 0.0}  # of the tool in his hand, on the boss
	var begun := Time.get_ticks_msec()
	var time := 0.0
	while world.over == "" and world.descent == 0.0 and time < LONGEST:
		bot.step(world)
		bot.play_build(world, job.get("style", ""))
		await physics_frame
		time += 1.0 / 60.0
		if is_instance_valid(world.boss):
			var made: bool = player.shovel_cooldown > swings.left
			var near: bool = world.boss.get("buried") != true and player._in_cone(player.position.direction_to(world.boss.position), world.boss.position, world.boss.stats.radius, player.held.reach, 1.0)
			swings.made += int(made)
			swings.landed += int(made and near)
			swings.in_reach += int(near)
			swings.idle += int(near and not made and player.shovel_cooldown <= 0.0)
			swings.left = player.shovel_cooldown
			open += int(world.boss.get("torn_left") != null and world.boss.torn_left > 0.0 or world.boss.get("bare_left") != null and world.boss.bare_left > 0.0)
		if not bot.bats:  # nor does it happen to him by chance
			world.darts.assign(world.darts.filter(func(dart): return dart.owner != player))
			world.gourds.assign(world.gourds.filter(func(gourd): return not gourd.has("shell")))
	return {"swings": swings, "open": snappedf(open / 60.0 / time, 0.01), "seed": fight.seed, "seconds": snappedf(time, 0.1), "deaths": player.deaths.size(), "first_death": snappedf(player.deaths[0], 0.1) if not player.deaths.is_empty() else -1.0,
		"harm": roundi(player.harm), "health": roundi(health), "boss": roundi(full), "blow": snappedf(blow, 0.1), "done": time < LONGEST,
		"power": snappedf(player.power(), 0.01), "threat": world.threat, "second_lives": player.mold_used + int(player.dandelion_used), "ms": Time.get_ticks_msec() - begun}


## A whole world from the shaft to its boss, to count what there is to compost. Growths are taken as they come.
func _dig(world: Node2D, job: Dictionary, strata: int, fight: Dictionary) -> Dictionary:
	_dress(world, job, strata, fight)
	var player = world.player
	var bot := Bot.new()
	var before := 0.0
	var at := 0.0
	var time := 0.0
	var stuck := 0.0
	var camp: Vector2 = player.position
	while world.over == "" and world.descent == 0.0 and time < 1500.0 and stuck < 60.0:
		bot.step(world)
		await physics_frame
		time += 1.0 / 60.0
		stuck += 0.0 if player.lying else 1.0 / 60.0
		if player.position.distance_to(camp) > 260.0 or (is_instance_valid(world.boss) and world.boss.awake):
			camp = player.position
			stuck = 0.0
		if at == 0.0 and is_instance_valid(world.boss) and world.boss.awake:
			at = time
			before = player.used.values().reduce(func(a, b): return a + b, 0.0)
	return {"seed": fight.seed, "seconds": snappedf(time, 0.1), "boss_at": snappedf(at, 0.1), "mulch_before_boss": roundi(before), "mulch": roundi(player.used.values().reduce(func(a, b): return a + b, 0.0)),
		"growths": player.growths(), "relics": player.relics.size(), "seals": world.seals, "deaths": player.deaths.size(), "harm": roundi(player.harm), "health": roundi(player.max_hp()), "done": world.over != "" or world.descent > 0.0}
