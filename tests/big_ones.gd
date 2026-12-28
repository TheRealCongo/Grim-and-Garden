extends SceneTree
## How hard one of the large ones hits and how long it lasts, beside the others of its world: the same bot fights each of them for forty
## seconds, twenty while it is well and twenty below its half, and nobody dies. It knows none of their tricks. Compares, and says no more.
##   godot --headless --fixed-fps 60 --path . -s tests/big_ones.gd -- <who> <fights> <first seed> [in which world, if not in its own]
## who: duke widow morell count, loot1 to loot4, elite1 to elite4 (the mini-bosses), suet delve dampley

const Bot := preload("res://tests/bot.gd")
const Content := preload("res://content.gd")
const DOORS := {"suet": ["weigh_house", 1], "delve": ["night", 2], "dampley": ["dampley_hall", 4]}
const GROWN := [4, 6, 7, 8]
const HALF := 20.0



## Whoever sees nobody goes to the one it is here for.
class Fighter extends Bot:
	var foe: Node2D

	func _explore(where: Node2D) -> void:
		_walk(where, foe.position)


var world: Node2D


func _initialize() -> void:
	_run()


func _run() -> void:
	var words := OS.get_cmdline_user_args()
	var who := words[0]
	world = Bot.open(self, false)
	world.hide()
	world.get_node("HudLayer").hide()
	await physics_frame
	var bosses: Array = Content.STRATA.map(func(entry): return entry.boss)
	var strata: int = DOORS[who][1] if DOORS.has(who) else bosses.find(who) + 1 if who in bosses else int(who.right(1))
	if words.size() > 3:
		strata = int(words[3])
	var harm := [0.0, 0.0]
	var dealt := 0.0
	var seconds := 0.0
	var blows := 0
	var hardest := 0.0
	var health := 0.0
	var bar := 0.0
	var fights := 0
	for fight in int(words[1]):
		Bot.release_all()
		world.progress.keys.assign(bosses.slice(0, strata))
		world.progress.bought = {}
		world.progress.seeds = 0
		world.progress.strata = strata - 1
		world.start(int(words[2]) + fight)
		var player = world.player
		var pool: Array = Content.MUTATIONS.keys()
		for i in GROWN[strata - 1]:
			player.mutations.append(pool.pop_at(world.rng.randi() % pool.size()))
		player._match_synergies()
		player.hp = player.max_hp()
		await physics_frame
		var foe = await _meet(who)
		if foe == null:
			continue
		fights += 1
		health = foe.stats.hp
		bar += player.max_hp()
		var bot := Fighter.new()
		bot.foe = foe
		for half in 2:
			var time := 0.0
			var full: float = foe.stats.hp * (0.9 if half == 0 else 0.45)
			foe.hp = full
			while time < HALF and is_instance_valid(foe) and world.over == "":
				player.hp = player.max_hp()
				player.pack.bloom = maxf(player.pack.bloom, 20.0)
				bot.step(world)
				var before: float = player.hp
				await physics_frame
				if not is_instance_valid(foe) or foe not in world.enemies:
					break
				time += 1.0 / 60.0
				dealt += maxf(full - foe.hp, 0.0)
				foe.hp = full
				var lost: float = before - player.hp
				if lost > 0.0:
					harm[half] += lost
					hardest = maxf(hardest, lost)
					blows += int(lost > 5.0)
			seconds += time
	Bot.release_all()
	print("%-8s world %d | %3d fights | health %5d | harm a minute %3d (well %3d, below half %3d) of %d | hardest %2d, blows %.1f a minute | the bot needs %d s" % [who, strata, fights, health,
		(harm[0] + harm[1]) / seconds * 60.0, harm[0] / seconds * 120.0, harm[1] / seconds * 120.0, bar / fights, hardest, blows / seconds * 60.0, health / maxf(dealt / seconds, 0.1)])
	quit()


## Takes him there and wakes it. Nobody else is about.
func _meet(who: String) -> Node2D:
	var player = world.player
	var foe: Node2D
	if DOORS.has(who):
		world.open_door(DOORS[who][0], player.position + Vector2(60, 0))
		while world.is_digging():
			OS.delay_msec(3)
			await physics_frame
		if not world.things.any(func(thing): return thing.kind == "door"):
			return null
		world.enter(DOORS[who][0])
		await physics_frame
		if who == "delve":
			for i in world.level.spots.size():
				if world.level.spots[i].role == "token":
					world.dungeon.call("_take_tin", i)
		foe = world.dungeon.delve
	elif who.begins_with("loot") or who.begins_with("elite"):
		var type := who.left(-1)
		for enemy in world.enemies:
			if enemy.home_place >= 0 and world.level.places[enemy.home_place].type == type and (foe == null or enemy.stats.hp > foe.stats.hp):
				foe = enemy
	else:
		foe = world.boss
		world.seals = 3
		player.position = world.level.places[1].pos + Vector2(0, 300)
		await physics_frame
	if foe == null:
		return null
	for enemy in world.enemies.duplicate():
		if enemy != foe:
			world.enemies.erase(enemy)
			enemy.queue_free()
	if foe != world.boss:
		player.position = world.level.slide(foe.position, Vector2(0, 170), player.RADIUS)
	if who == "suet":  # on his own pan, or he does not even look up
		player.position = Rect2(world.level.pans[0]).get_center() * 48.0
	await physics_frame
	foe.alert = true
	if foe.get("asleep"):
		foe.hurt(1.0, Vector2.ZERO, true)
	return foe
