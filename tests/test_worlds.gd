extends "res://tests/test_through.gd"
## The same from the real beginning of a world: to its locked door, to the mini-boss who has the key, back to the door, in, out, in again, through
## the whole dungeon to the prize, out, and on to the gate of the boss. All of it on foot. Both the mini-boss and the big one fall at one blow.
##   godot --headless --fixed-fps 60 --path . -s tests/test_worlds.gd -- night|weigh_house|dampley_hall <how many worlds that have it> <first seed>

const Content := preload("res://content.gd")
const Daily := preload("res://daily.gd")
const Seeds := preload("res://seeds.gd")

var holder: Node2D = null  # who has the key
var clears := false
var _ways := {}  # out in the world, where no earth moves: target -> for every tile the next one on the way there


func _run() -> void:
	var errors = load("res://tests/errors.gd").listen()
	var words := OS.get_cmdline_user_args()
	var kind := words[0]
	var strata: int = Content.STRATA.find_custom(func(one): return one.get("dungeon") == kind)
	world = Bot.open(self)
	world.hide()
	await physics_frame
	world.progress.keys.assign(Content.STRATA.map(func(one): return one.boss))
	var good := 0
	var had := 0
	var number := int(words[2])
	var looked := 0
	var holders := {}
	while had < int(words[1]):
		var text := "WHOLE%d" % number
		number += 1
		looked += 1
		var dice := RandomNumberGenerator.new()
		dice.seed = Daily.dice(text, strata)
		var below: Dictionary = world.dungeon_of(Content.STRATA[strata], dice.state)
		if below.is_empty():
			continue
		had += 1
		holders[below.holder] = holders.get(below.holder, 0) + 1
		Bot.release_all()
		await frames(2)
		stuck = ""
		tries = 0
		clears = false
		_ways.clear()
		world.progress.strata = strata
		Seeds.next = text
		world.start()
		player = world.player
		player.immortal = true
		level = world.level
		dungeon = null
		await _world(kind)
		if stuck == "":
			good += 1
		else:
			print("FAIL  %s: %s" % [text, stuck])
	Bot.release_all()
	var faults: int = errors.report()
	print("%s %s: %d of %d whole worlds, in %d looked at; the key was with %s" % ["ALL PASSED" if good == had and faults == 0 else "FAILED", kind, good, had, looked, holders])
	quit()


## Out in the world whatever wants something of him falls: an ambush lets nobody go before that, and nobody goes in with vermin on his heels.
func step() -> void:
	if clears and world.dungeon == null and world.crossing.is_empty():
		for enemy in world.enemies.duplicate():
			if enemy != holder:
				enemy.hurt(99999.0, Vector2.ZERO)
	await super()


func _world(kind: String) -> void:
	if world.cellar.get("kind") != kind or level.door_at == Vector2.INF:
		stuck = "it should have a dungeon, and has %s" % [world.cellar]
		return
	while world.is_digging():
		OS.delay_msec(3)
		await physics_frame
	await frames(3)
	if _door().is_empty() or _door().open:
		stuck = "no locked door"
		return
	var place: Dictionary = level.places[world.cellar.place]
	holder = null
	for enemy in world.enemies.duplicate():
		if enemy.seal and enemy.home_place == world.cellar.place:
			holder = enemy
		else:
			world.enemies.erase(enemy)
			enemy.queue_free()
	clears = true
	if holder == null:
		stuck = "nobody has the key at the %s" % place.type
		return
	if world.door_mark() != {} and not level.is_seen(Level.tile_of(level.door_at)):
		stuck = "the door is on the map before he has seen it"
		return
	if not await _to_door():
		return
	await _press("use")
	await frames(20)
	if world.dungeon != null or not world.crossing.is_empty() or world.door_mark().get("state") != "locked":
		stuck = "the locked door lets him in, or is not on the map: %s" % world.door_mark()
		return
	if not await walk(level.footing(place.pos), 60.0):
		stuck = "no way to whoever has the key" if stuck == "" else stuck
		return
	holder = null  # and falls like the others
	await frames(200)
	if not world.cellar.key or not _door().open or world.door_mark().get("state") != "open" or world.holds_key(place):
		stuck = "no key after the mini-boss: %s, door %s" % [world.cellar, world.door_mark()]
		return
	for turn in 2:  # in, out again, and in
		if not await _to_door() or not await _cross_over(true):
			return
		if turn == 0 and (not await _to_door() or not await _cross_over(false)):
			return
	for enemy in world.enemies.duplicate():
		if enemy != dungeon.delve and enemy not in dungeon.get("staff") if kind == "dampley_hall" else enemy != dungeon.delve and enemy.home_place != -2:
			world.enemies.erase(enemy)
			enemy.queue_free()
	await frames(3)
	match kind:
		"night": await _cave()
		"dampley_hall": await _hall()
		_: await _weigh()
	if stuck == "":
		await _end()
	if stuck != "":
		stuck = "in there, " + stuck
		return
	level = world.level
	dungeon = null
	await frames(30)
	if not world.cellar.won or not world.cellar.done or world.door_mark().get("state") != "done":
		stuck = "it is not done with: %s, %s" % [world.cellar, world.door_mark()]
		return
	if not await walk(level.footing(level.places[0].pos), 60.0):
		stuck = "no way back to the shaft" if stuck == "" else stuck


func _door() -> Dictionary:
	for thing: Dictionary in world.things:
		if thing.kind == "door":
			return thing
	return {}


func _to_door() -> bool:
	if not await walk(level.footing(_door().pos), 40.0):
		stuck = "no way to the door" if stuck == "" else stuck
	return stuck == ""


func _cross_over(goes_in: bool) -> bool:
	await _press("use")
	for i in 60 * 12:
		if (world.dungeon != null) == goes_in and world.crossing.is_empty():
			dungeon = world.dungeon
			level = world.level
			await frames(5)
			return true
		await step()
	stuck = "the door does not let him %s: nearest is %s, somebody on his heels: %s" % ["in" if goes_in else "out", world.usable().get("kind"),
		world.enemies.filter(func(enemy): return enemy.alert).map(func(enemy): return "%s %d tiles off" % [enemy.kind, enemy.position.distance_to(player.position) / Level.TILE])]
	return false


func way(to: Vector2i, boards := true) -> Array[Vector2i]:
	if world.dungeon != null:
		return super(to, boards)
	if not _ways.has(to):
		var next_to := {to: to}
		var todo: Array[Vector2i] = [to]
		var next := 0
		while next < todo.size():
			var tile := todo[next]
			next += 1
			for side: Vector2i in [Vector2i.LEFT, Vector2i.RIGHT, Vector2i.UP, Vector2i.DOWN]:
				if not next_to.has(tile + side) and level.tile_at(tile + side) == Level.FLOOR:
					next_to[tile + side] = tile
					todo.append(tile + side)
		_ways[to] = next_to
	var out: Array[Vector2i] = []
	var at := here()
	if not _ways[to].has(at):
		return out
	while at != to and out.size() < 8:  # walk() asks again in every step
		at = _ways[to][at]
		out.append(at)
	if out.is_empty():
		out.append(to)
	return out
