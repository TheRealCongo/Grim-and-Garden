extends SceneTree
## The bot plays whole runs and reports how it went. Headless:
##   godot --headless --fixed-fps 60 --path . -s tests/playtest.gd -- <first seed> <runs> [never] [rush] [strata2] [strata3] [onward] [fallen2] [fallen3] [strata4] [fallen4] [spent<seeds>] [cheap] [grown<mutations>] [<tool><steps>]

const Bot := preload("res://tests/bot.gd")
const Content := preload("res://content.gd")
const TIME_LIMIT := 1200.0


func _initialize() -> void:
	_run()


func _run() -> void:
	var words := OS.get_cmdline_user_args()
	var world = Bot.open(self)
	world.hide()  # nobody is watching: skip the drawing
	world.get_node("HudLayer").hide()
	await physics_frame
	for word in words:
		if world.Ledger.DIFFICULTIES.has(word):
			world.progress.choose(word)
	for run in int(words[1]):
		var run_seed := int(words[0]) + run
		Bot.release_all()
		var fallen := "fallen2" in words or "fallen3" in words or "fallen4" in words
		var later: int = 3 if "strata4" in words or "fallen4" in words else 2 if "strata3" in words or "fallen3" in words else 1 if "strata2" in words or "fallen2" in words else 0
		if "career" not in words and "onward" not in words and later == 0:
			world.progress.bought = {}
		if "maxed" in words:
			for id in world.progress.UPGRADES:
				world.progress.bought[id] = world.progress.UPGRADES[id].levels
		Bot.shed(world, words)
		if later > 0:  # the bosses before are beaten; about as many seeds spent as that takes
			world.progress.keys.assign(Content.STRATA.slice(0, later).map(func(entry): return entry.boss))
			world.progress.strata = later
			if world.progress.runs == 0:
				world.progress.seeds = 20 + 15 * later if fallen else 80 * later
				_spend(world.progress)
		for word in words:
			if word.begins_with("spent"):  # every run with this many seeds spent, however the one before went
				world.progress.bought = {}
				world.progress.seeds = int(word.trim_prefix("spent"))
				_spend(world.progress, "cheap" in words)
		if world.over == "descended" and "onward" in words:
			world.go_down()
		else:
			world.progress.strata = later
			world.start(run_seed)
			if fallen:
				_fall(world, later)
			for word in words:
				if word.begins_with("grown"):  # so many mutations of the last tier from the start; that wakes the threat
					for id: String in Content.MUTATIONS.keys().slice(0, int(word.trim_prefix("grown"))):
						for i in world.player.TIERS:
							world.player.grow(id)
					world.stir()
					world.player.hp = world.player.max_hp()
		var bot := Bot.new()
		bot.plays_dead = "never" not in words
		bot.explores = "rush" not in words
		var lying := 0.0
		var damage := {}
		var fighting := {}
		var hp: float = world.player.hp
		var camp: Vector2 = world.player.position  # where the bot was when it last got somewhere
		var camped := 0.0
		var last_boss_hp := INF
		var boss_time := 0.0
		var walled := {}
		while world.over == "" and world.time < TIME_LIMIT and camped < 45.0:
			bot.step(world)
			await physics_frame
			lying += 1.0 / 60.0 if world.player.lying else 0.0
			camped += 1.0 / 60.0 if not world.player.lying else 0.0  # composting is not being stuck
			boss_time += 1.0 / 60.0 if is_instance_valid(world.boss) and world.boss.awake else 0.0
			var boss_hp: float = world.boss.hp if is_instance_valid(world.boss) else 0.0
			if world.player.position.distance_to(camp) > 260.0 or boss_hp < last_boss_hp:
				last_boss_hp = boss_hp
				camp = world.player.position
				camped = 0.0
			if "trace" in words and Engine.get_physics_frames() % 600 == 0:
				print(roundi(world.time), " s ", bot.goal_name, " in ", world.region if world.here < 0 else world.level.places[world.here].name, " seals ", world.seals, " hp ", roundi(world.player.hp), " enemies ", world.enemies.size(), " piles ", world.piles.size(), " pack ", roundi(world.player.pack_total()), " real ", Time.get_ticks_msec() / 1000)
			for enemy in world.enemies:
				if world.level.blocked(enemy.position, 8.0):
					walled[enemy.kind] = true
			var spot: String = "wilds" if world.here < 0 else world.level.places[world.here].type
			if world.enemies.any(func(enemy): return enemy.alert and enemy.position.distance_to(world.player.position) < 600.0):
				fighting[spot] = fighting.get(spot, 0.0) + 1.0 / 60.0
			if world.player.hp < hp:
				if world.player.lying:
					damage["(lying)"] = damage.get("(lying)", 0.0) + hp - world.player.hp
				damage[spot] = damage.get(spot, 0.0) + hp - world.player.hp
			hp = world.player.hp
		for type in damage:
			damage[type] = roundi(damage[type])
		var where: String = Content.REGIONS[world.level.region_at(Bot.Level.tile_of(world.player.position))].name if world.here < 0 else world.level.places[world.here].name
		var land: int = world.level.tiles.size() - world.level.tiles.count(Bot.Level.WALL)
		var explored := range(world.level.tiles.size()).filter(func(i): return world.level.seen[i] == 1 and world.level.tiles[i] != Bot.Level.WALL).size()
		if world.over == "descended" and "onward" not in words:
			world.go_home()
		var spent := 0
		for id in world.progress.bought:
			for level in world.progress.bought[id]:
				spent += world.progress.UPGRADES[id].prices[level]
		var line := {"seed": run_seed, "result": "won" if world.over == "descended" else world.over if world.over != "" else "STUCK", "strata": world.progress.strata + 1, "spent": spent, "time": roundi(world.time), "where": where,
			"doing": bot.goal_name, "explored": 100.0 * explored / land, "seals": world.seals, "seeds": world.earned, "secrets": world.secrets_found,
			"secrets_total": world.secrets_total, "relics": world.player.relics.size(), "mutations": world.player.growths() if world.player.has_method("growths") else world.player.mutations.size(), "threat": world.get("threat"),
			"lying": roundi(lying), "synergies": world.player.synergies.size(), "reborn": world.player.dandelion_used, "damage": damage, "fighting": fighting, "boss_time": roundi(boss_time), "boss_hp": roundi(world.boss.hp) if is_instance_valid(world.boss) else 0,
			"foes": world.enemies.filter(func(enemy): return enemy.position.distance_to(world.player.position) < 620.0).map(func(enemy): return "%s %s %d%s" % [enemy.kind, enemy.position.round(), enemy.hp, " alert" if enemy.alert else ""]),
			"at": [roundi(world.player.position.x), roundi(world.player.position.y)]}
		if "trace" in words and camped >= 45.0:
			for i in 40:
				bot.step(world)
				await physics_frame
				if i % 3 == 0:
					print(bot.goal_name, world.player.position.round(), " aim ", world.player.aim, " moving to ", bot.heading, " near ",
						world.enemies.filter(func(enemy): return enemy.position.distance_to(world.player.position) < 620.0).map(func(enemy): return [enemy.kind, enemy.position.round(), enemy.alert, enemy.dazed]))
		if not walled.is_empty():
			print("ERROR seed %d: in a wall: %s" % [run_seed, walled.keys()])
		if fallen:
			line.career_runs = 1
			world.progress.runs = 1
		elif "onward" in words:  # a career that ends with the first run to get past the first boss
			line.career_runs = world.progress.runs
			if world.over != "descended":
				_spend(world.progress)
				if world.descended > 0:
					world.progress.bought = {}
					world.progress.seeds = 0
					world.progress.runs = 0
					world.progress.keys.clear()
		elif "career" in words or later > 0:  # a won career starts over
			_spend(world.progress)
			line.career_runs = world.progress.runs
			if world.over in ["won", "descended"]:
				world.progress.bought = {}
				world.progress.seeds = 0
				world.progress.runs = 0
		print("RUN " + JSON.stringify(line))
	Bot.release_all()
	quit()


## As if the strata above had just been beaten, with what a run carries by then.
func _fall(world: Node2D, strata: int) -> void:
	var player = world.player
	for pair in [[Content.MUTATIONS.keys(), player.mutations, 9 if strata == 1 else 12], [Content.RELICS.keys() + Content.CURSED.keys(), player.relics, 7 * strata]]:
		for i in mini(pair[2], pair[0].size()):
			pair[1].append(pair[0].pop_at(world.rng.randi() % pair[0].size()))
	player._match_synergies()
	player.hp = player.max_hp() * 0.6
	world.progress.strata = strata - 1
	world.descended = strata - 1
	world.over = "descended"
	world.go_down()


## Buys the cheapest upgrade while it can, but coat and shovel are worth twice the price of the others, unless `cheap`.
func _spend(progress, cheap := false) -> void:
	while true:
		var options: Array = progress.UPGRADES.keys().filter(func(id): return progress.price(id) > 0)
		var felt := func(id: String) -> float: return progress.price(id) * (0.5 if id in ["coat", "blade"] and not cheap else 1.0)
		options.sort_custom(func(a, b): return felt.call(a) < felt.call(b))
		if options.is_empty() or not progress.buy(options[0]):
			return
