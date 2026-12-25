extends SceneTree
## Only the last fight, over and over, so that a boss can be tuned without playing whole runs. Headless:
##   godot --headless --fixed-fps 60 --path . -s tests/duel.gd -- <first seed> <fights> <strata> <seeds spent> <growths> <relics> [fallen] [shovel] [trace] [endless] [half] [walk] [<tool><steps>]
## Growths and relics are drawn at random, health is full, the pack holds 40. shovel: no spraying at all.
## endless: a minute in which nobody dies, to count the blows that land. half: from his second half. walk: no dash, no playing dead.
## rake2, wheezer0: with that tool out of the shed and so many of its steps.

const Bot := preload("res://tests/bot.gd")
const Content := preload("res://content.gd")


func _initialize() -> void:
	_run()


func _run() -> void:
	var words := OS.get_cmdline_user_args()
	var world = Bot.open(self)
	world.hide()
	world.get_node("HudLayer").hide()
	await physics_frame
	var strata := int(words[2]) - 1
	var won: Array[int] = []
	var lost: Array[int] = []  # health the boss had left, in percent
	var harm := {}
	var modes := {}
	var gained := 0.0
	var circles := {}  # those that were drawn round you
	var goals := {}
	var halves := [{"harm": 0.0, "seconds": 0.0}, {"harm": 0.0, "seconds": 0.0}]
	var blows := 0
	var endless := "endless" in words
	var fights := 0.0
	var dealt := 0.0
	var fought := 0.0
	for fight in int(words[1]):
		if Time.get_ticks_msec() > 55000:  # no run is to take much longer than a minute
			break
		fights += 1.0
		Bot.release_all()
		world.progress.keys.assign(Content.STRATA.slice(0, strata).map(func(entry): return entry.boss))
		world.progress.bought = {}
		world.progress.seeds = int(words[3])
		while true:  # the cheapest first, like the bot
			var options: Array = world.progress.UPGRADES.keys().filter(func(id): return world.progress.price(id) > 0)
			options.sort_custom(func(a, b): return world.progress.price(a) < world.progress.price(b))
			if options.is_empty() or not world.progress.buy(options[0]):
				break
		Bot.shed(world, words)
		world.progress.strata = strata
		world.descended = strata if "fallen" in words else 0
		world.start(int(words[0]) + fight)
		if "fallen" in words:  # start() has just forgotten it
			world.descended = strata
			var stats: Dictionary = Content.ENEMIES[world.strata.boss]
			world.boss.stats.damage = stats.damage * world.toughness()
			world.boss.stats.hp = stats.hp * world.toughness()
			world.boss.hp = world.boss.stats.hp
		var player = world.player
		for pair in [[Content.MUTATIONS.keys(), player.mutations, int(words[4])], [Content.RELICS.keys() + Content.CURSED.keys(), player.relics, int(words[5])]]:
			for i in mini(pair[2], pair[0].size()):
				pair[1].append(pair[0].pop_at(world.rng.randi() % pair[0].size()))
		player._match_synergies()
		player.hp = player.max_hp()
		player.pack.bloom = 40.0
		world.seals = 3
		await physics_frame
		await physics_frame
		player.position = world.level.places[1].pos + Vector2(0, 300)
		var bot := Bot.new()
		if "half" in words:
			world.boss.hp = world.boss.stats.hp * 0.5
		bot.plays_dead = "walk" not in words
		bot.dashes = bot.plays_dead
		var hp: float = player.hp
		var boss_hp: float = world.boss.hp
		var time := 0.0
		var said := ""
		while world.over == "" and world.descent == 0.0 and time < (60.0 if endless else 400.0):
			if endless:
				player.hp = player.max_hp()
				hp = player.hp
				world.boss.hp = boss_hp
			bot.step(world)
			if "shovel" in words:
				Input.action_release("spray")
			var before: float = world.boss.hp
			await physics_frame
			time += 1.0 / 60.0
			if not is_instance_valid(world.boss):
				continue
			var mode: String = world.boss.mode
			dealt += maxf(before - world.boss.hp, 0.0)
			fought += 1.0 / 60.0
			halves[int(world.boss.broken)].seconds += 1.0 / 60.0
			goals[bot.goal_name] = goals.get(bot.goal_name, 0.0) + 1.0 / 60.0
			_watch(world, circles)
			modes[mode] = modes.get(mode, 0.0) + 1.0 / 60.0
			if player.hp < hp - 0.01:
				harm[mode] = harm.get(mode, 0.0) + hp - player.hp
				halves[int(world.boss.broken)].harm += hp - player.hp
				blows += int(hp - player.hp > 5.0)
			elif player.hp > hp:
				gained += player.hp - hp
			if "trace" in words and (mode != said or player.hp < hp - 3.0):
				print("%5.1f %-8s bulk %s hp %d (%+d) boss %d piles %d pack %d gap %d foes %d: %s" % [time, mode, world.boss.get("bulk"), player.hp, player.hp - hp, world.boss.hp, world.piles.size(),
					player.pack_total(), player.position.distance_to(world.boss.position), world.enemies.size() - 1, bot.goal_name])
				said = mode
			hp = player.hp
		if endless:
			continue
		if world.over in ["won", "descended"] or world.descent > 0.0:
			won.append(roundi(time))
		else:
			lost.append(roundi(100.0 * world.boss.hp / world.boss.stats.hp))
	won.sort()
	lost.sort()
	for list in [harm, modes, goals]:
		for mode in list:
			list[mode] = roundi(list[mode] / fights)
	print("won %d of %d in %s s | boss left %s %% | healed %d | damage while he does: %s | seconds: %s" % [won.size(), fights, won, lost, gained / fights, harm, modes])
	print("first half: %d harm in %d s, second half: %d harm in %d s | blows that landed: %.1f a fight" % [halves[0].harm / fights, halves[0].seconds / fights, halves[1].harm / fights, halves[1].seconds / fights, blows / fights])
	print("damage to the boss: %d a minute, over %d s" % [dealt / fought * 60.0, fought])
	print("circles round you %s | the bot's seconds: %s" % [circles, goals])
	Bot.release_all()
	quit()


## What became of every warning circle that was drawn round you.
func _watch(world: Node2D, circles: Dictionary) -> void:
	for blast in world.blasts:
		var inside: bool = blast.pos.distance_to(world.player.position) < blast.radius + world.player.RADIUS * 0.5
		if not blast.has("round_you"):
			blast.round_you = inside
			blast.dashed = false
			blast.of = "%s, " % world.boss.get("last_move") if world.boss.get("last_move") != null else ""
		blast.dashed = blast.dashed or world.player.dash_left > 0.0
		if blast.round_you and blast.left <= 1.0 / 60.0 and not blast.has("told"):
			blast.told = true
			var end: String = blast.of + ("dashed through" if inside and world.player.dash_left > 0.0 else "hit" if inside else "dashed out" if blast.dashed else "walked out")
			circles[end] = circles.get(end, 0) + 1
