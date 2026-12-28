extends SceneTree
## Rule checks for the mole cave. Headless:
##   godot --headless --fixed-fps 60 --path . -s tests/test_dungeon.gd [-- _straight _rock, for only those groups]

const Bot := preload("res://tests/bot.gd")
const Level := preload("res://level.gd")
const Dungeon := preload("res://dungeon.gd")
const Digger := preload("res://digger.gd")

var world: Node2D
var player: Node2D
var dungeon: RefCounted
var failures := 0
var passed := 0
var ran := 0


func _initialize() -> void:
	_run()


func _run() -> void:
	var errors = load("res://tests/errors.gd").listen()
	world = Bot.open(self, false)
	world.hide()
	await physics_frame
	for group in [_straight, _locked, _rock, _loose, _hand, _water, _edge, _blows, _feeds, _never_silent, _doorstep, _lured, _open_ground, _quiet, _back, _gives_up, _turns, _smell, _corner, _odd_tools, _resident, _bad_prop, _roof, _shelves, _stones, _dead_end, _delve_comes, _delve_stopped, _dome, _moves, _overtime, _behind_rubble, _anew, _over_the_edge, _lies_there, _afterwards, _too_early, _rubble, _prize, _wares, _short_cut, _whole_cave, _many]:
		var asked := OS.get_cmdline_user_args()
		if asked.is_empty() or group.get_method() in asked:
			ran += 1
			await group.call()
	Bot.release_all()
	failures += errors.report()
	if ran == 0:
		failures += 1
		print("FAIL  no such group")
	print("%d passed, %d FAILED" % [passed, failures] if failures else "ALL %d MOLE CHECKS PASSED in %d groups" % [passed, ran])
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


## An empty cave of 25 x 19 tiles with a wall of hard earth, columns 11 to 13, from top to bottom. He stands at the left, the hole
## is at the right. `more`: other tiles to lay on top of it.
func cave(more := {}, stands := Vector2i(5, 9), hole := Vector2i(17, 9), wide := Vector2i.ZERO) -> Dictionary:
	Bot.release_all()
	await frames(2)
	world.start(7, true)
	player = world.player
	if wide != Vector2i.ZERO:
		world.level.make_arena(wide)
		world.view.reset()
	player.position = Level.middle(stands)
	for x in range(11, 14):
		for y in range(1, 18):
			world.level.set_tile(Vector2i(x, y), Level.HARD)
	for tile: Vector2i in more:
		world.level.set_tile(tile, more[tile])
	dungeon = Dungeon.new(world)
	world.dungeon = dungeon
	return dungeon.add_hole(hole)


## Waits until it is so, and says how long that took; -1 if it never came.
func until(what: Callable, most := 20.0) -> float:
	for i in roundi(most * 60.0):
		if what.call():
			return i / 60.0
		player.hp = player.max_hp()
		await physics_frame
	return -1.0


func hard_left() -> int:
	return world.level.tiles.count(Level.HARD)


func can_walk(from: Vector2i, to: Vector2i) -> bool:
	return not world.level.paths.get_id_path(from, to).is_empty()


func _straight() -> void:
	var hole: Dictionary = await cave()
	var before := hard_left()
	check(not can_walk(Vector2i(5, 9), Vector2i(17, 9)), "At first the hard earth is shut")
	check(await until(func(): return hole.state == "stirs") >= 0.0, "The hole notices him")
	check(hole.way.dot(Vector2.LEFT) > 0.99, "and the earth spits towards him")
	check(await until(func(): return hole.state == "out") <= Dungeon.STIR + 0.1, "After that a mole comes")
	var mole: Node2D = hole.mole
	var strays := 0.0
	var time := 0.0
	while mole.windup_left <= 0.0 and time < 15.0:
		strays = maxf(strays, absf(mole.position.y - Level.middle(Vector2i(5, 9)).y))
		time += 1.0 / 60.0
		await physics_frame
	check(time < 6.0, "It is there within six seconds (%.1f)" % time)
	check(strays < 1.0, "in a straight line (%.1f off)" % strays)
	check(mole.position.distance_to(player.position) < mole.stats.reach + player.RADIUS, "and comes up at him")
	check(can_walk(Vector2i(5, 9), Vector2i(17, 9)), "Its tunnel is a way for him")
	check(before - hard_left() in [6, 9], "three long, and no wider than three (%d)" % (before - hard_left()))
	await until(func(): return false, 3.0)
	check(can_walk(Vector2i(5, 9), Vector2i(17, 9)), "and stays")
	Bot.push("", Vector2.RIGHT)
	check(await until(func(): return player.position.x > Level.middle(Vector2i(15, 9)).x, 6.0) >= 0.0, "He walks through it, not only on paper")


## It goes where he stood when it set out, not where he is.
func _locked() -> void:
	var hole: Dictionary = await cave()
	await until(func(): return hole.state == "out" and hole.mole.digging)
	var mole: Node2D = hole.mole
	player.position = Level.middle(Vector2i(6, 3))
	await until(func(): return mole.windup_left > 0.0)
	check(mole.position.distance_to(Level.middle(Vector2i(5, 9))) < 6.0, "It comes up where he stood when it set out")
	check(world.level.tile_at(Vector2i(12, 3)) == Level.HARD, "and nothing opens where he went")
	check(await until(func(): return mole.windup_left <= 0.0 and mole.recover_left <= 0.0) >= 0.0, "It strikes at nothing")
	check(await until(func(): return mole.position.distance_to(player.position) < 90.0) >= 0.0, "and then looks for him again")


func _rock() -> void:
	var hole: Dictionary = await cave({Vector2i(12, 9): Level.WALL, Vector2i(12, 8): Level.WALL, Vector2i(12, 10): Level.WALL})
	await until(func(): return hole.state == "out")
	var mole: Node2D = hole.mole
	check(await until(func(): return mole.stuck) >= 0.0, "A rock stops it")
	check(mole.dazed and not mole.under, "It lies there dazed, above ground")
	check(world.level.tile_at(Vector2i(12, 9)) == Level.WALL and world.level.tile_at(Vector2i(11, 9)) == Level.HARD, "The rock stays, and so does what is behind it")
	mole.hurt(10.0, Vector2.ZERO, true)
	check(mole.hp < mole.stats.hp, "and now it can be hurt")
	check(await until(func(): return hole.state == "quiet") >= 0.0, "It gives up and goes back")
	check(world.enemies.is_empty(), "and is gone")
	check(await until(func(): return hole.state == "stirs") >= Dungeon.REST_STUCK - 0.1, "The hole takes a longer rest, but it comes again")
	player.position = Level.middle(Vector2i(6, 3))
	check(await until(func(): return can_walk(Vector2i(6, 3), Vector2i(17, 9))) >= 0.0, "From another place the line is free")


## What the moles have dragged in themselves does not stop them. What belongs to a wall does.
func _loose() -> void:
	var hole: Dictionary = await cave({Vector2i(8, 9): Level.TREE})
	world.level.props[Vector2i(8, 9)] = "sacks"
	world.level.loose[Vector2i(8, 9)] = Vector2i(8, 9)
	await until(func(): return hole.state == "out")
	var mole: Node2D = hole.mole
	check(await until(func(): return mole.windup_left > 0.0 or mole.stuck, 8.0) >= 0.0 and not mole.stuck, "Sacks do not stop a mole")
	check(world.level.tile_at(Vector2i(8, 9)) == Level.FLOOR and not world.level.props.has(Vector2i(8, 9)) and world.level.loose.is_empty(), "they are gone")
	check(can_walk(Vector2i(8, 9), Vector2i(17, 9)), "and he can walk where they were")
	hole = await cave({Vector2i(8, 9): Level.TREE})
	await until(func(): return hole.state == "out")
	mole = hole.mole
	check(await until(func(): return mole.stuck or mole.windup_left > 0.0, 8.0) >= 0.0 and mole.stuck, "What is not loose does")
	for number in 6:
		var cave = DomeLevel.new()
		cave.strata = preload("res://content.gd").STRATA[1]
		cave.dig("night", 300 + number)
		var things: Array = cave.props.keys().filter(func(tile): return cave.tile_at(tile) == Level.TREE and not cave.posts.any(func(post): return post.tile == tile))
		check(things.size() > 5 and things.all(func(tile): return cave.loose.has(tile)), "Cave %d: every thing in it breaks, not only some of the rocks" % number)


## If something is in the way, it takes the nearest way beside it that opens the same wall. But it is no mind reader.
func _hand() -> void:
	var from := Level.middle(Vector2i(17, 9))
	var to := Level.middle(Vector2i(5, 9))
	await cave({}, Vector2i(5, 9))
	check(world.level.helped(from, to) == to, "The way is free: it goes where he stands")
	await cave({Vector2i(14, 9): Level.TREE}, Vector2i(5, 9))
	var aimed: Vector2 = world.level.helped(from, to)
	var off: float = rad_to_deg(absf((aimed - from).angle_to(to - from)))
	check(off > 1.0 and off <= 12.1, "A rock in the way: it goes past it (%.0f degrees)" % off)
	check(not world.level.mole_line(from, aimed).stopped and world.level.mole_line(from, aimed).tiles.size() >= 6, "and through the wall he stands behind")
	var hole: Dictionary = dungeon.holes[0]
	check(await until(func(): return can_walk(Vector2i(5, 9), Vector2i(17, 9)), 14.0) >= 0.0 and hole.fallen == 0, "and that is what happens")
	await cave({Vector2i(15, 9): Level.TREE}, Vector2i(5, 9))
	to = Level.middle(Vector2i(14, 9))
	check(world.level.helped(from, to) == to, "He stands before the wall: then nobody helps to open it")
	var shut := {}
	for y in range(5, 14):
		shut[Vector2i(15, y)] = Level.WALL
	await cave(shut, Vector2i(5, 9))
	to = Level.middle(Vector2i(5, 9))
	check(world.level.helped(from, to) == to, "Brown earth on every way: it bumps, as before")


func _water() -> void:
	var hole: Dictionary = await cave({Vector2i(9, 9): Level.POOL, Vector2i(9, 8): Level.POOL, Vector2i(9, 10): Level.POOL})
	await until(func(): return hole.state == "out")
	var mole: Node2D = hole.mole
	check(await until(func(): return mole.stuck) >= 0.0, "Water stops it")
	check(mole.position.x > Level.middle(Vector2i(9, 9)).x, "on its own side")
	check(world.level.tile_at(Vector2i(12, 9)) == Level.FLOOR, "What it has dug up to there stays open")


## He leans against the far side of the vein: the last tile has to open too, or the tunnel is no way.
func _edge() -> void:
	for y in [2, 5, 9, 14, 16]:
		var hole: Dictionary = await cave({}, Vector2i(10, y))
		await until(func(): return hole.state == "out")
		var mole: Node2D = hole.mole
		await until(func(): return mole.windup_left > 0.0)
		check(can_walk(Vector2i(10, y), Vector2i(17, 9)), "Close to the wall, in row %d, the tunnel reaches him" % y)


func _blows() -> void:
	var hole: Dictionary = await cave()
	await until(func(): return hole.state == "out" and hole.mole.digging)
	var mole: Node2D = hole.mole
	mole.hurt(50.0, Vector2.ZERO, true)
	check(mole.hp == mole.stats.hp, "Underground nothing hurts it")
	await until(func(): return mole.windup_left > 0.0)
	mole.hurt(50.0, Vector2.ZERO, true)
	check(mole.hp < mole.stats.hp, "Above ground it does")
	var hole_2: Dictionary = await cave()
	await until(func(): return hole_2.state == "out" and hole_2.mole.digging)
	hole_2.mole.hold(0.5)
	var at: Vector2 = hole_2.mole.position
	await frames(20)
	check(not hole_2.mole.digging and hole_2.mole.position == at, "Held in the middle of it, it stops")
	check(await until(func(): return hole_2.mole.digging) >= 0.0, "and digs on afterwards")


func _feeds() -> void:
	var hole: Dictionary = await cave()
	for i in 4:
		await until(func(): return hole.state == "out")
		var mole: Node2D = hole.mole
		world.piles.clear()
		await until(func(): return not mole.under)
		mole.hurt(9999.0, Vector2.ZERO, true)
		var left := 0.0
		for pile in world.piles:
			left += pile.amount
		check(left > 0.0 if i < Dungeon.FEEDS else left == 0.0, "Mole %d leaves %s mulch (%.1f)" % [i + 1, "some" if i < Dungeon.FEEDS else "no", left])
	check(hole.fallen == 4, "Four of them have fallen")


func _never_silent() -> void:
	var hole: Dictionary = await cave()
	for i in 8:
		if await until(func(): return hole.state == "out") < 0.0:
			check(false, "Mole %d never came" % (i + 1))
			return
		var mole: Node2D = hole.mole
		if i % 2 == 0:
			await until(func(): return not mole.under)
			mole.hurt(9999.0, Vector2.ZERO, true)
		else:  # whatever else may happen to one
			world.enemies.erase(mole)
			mole.queue_free()
			await frames(2)
	check(true, "Eight moles, one after the other")


func _doorstep() -> void:
	var hole: Dictionary = await cave()
	dungeon.entrance = player.position
	check(await until(func(): return hole.state != "quiet", 6.0) < 0.0, "At the way in no hole stirs")
	player.position += Vector2(Dungeon.DOORSTEP + 5.0, 0)
	check(await until(func(): return hole.state == "stirs") >= 0.0, "A few steps further it does")
	player.position = dungeon.entrance
	await frames(3)
	check(hole.state == "quiet", "and he can still step back")


## Whatever draws its attention draws its tunnel.
func _lured() -> void:
	var hole: Dictionary = await cave()
	await until(func(): return hole.state == "out")
	var mole: Node2D = hole.mole
	mole.position = Level.middle(Vector2i(17, 9))
	mole.lure(Level.middle(Vector2i(8, 3)), 6.0)
	await until(func(): return mole.digging)
	await until(func(): return not mole.digging, 6.0)
	await frames(4)
	check(can_walk(Vector2i(8, 3), Vector2i(17, 9)), "It digs to what lures it")
	check(mole.windup_left <= 0.0, "and does not strike there")


func _open_ground() -> void:
	var hole: Dictionary = await cave({}, Vector2i(16, 4))
	var before := hard_left()
	await until(func(): return hole.state == "out")
	var mole: Node2D = hole.mole
	Bot.push("", Vector2.DOWN)
	check(await until(func(): return mole.windup_left > 0.0) >= 0.0, "With nothing in between it follows him as every mole does")
	check(hard_left() == before, "and opens nothing")


func _quiet() -> void:
	var hole: Dictionary = await cave()
	check(dungeon.is_quiet(), "With nobody about it is quiet")
	await until(func(): return hole.state == "out")
	hole.mole.position = player.position + Vector2(200, 0)
	check(not dungeon.is_quiet(), "With a mole after him it is not")


func _back() -> void:
	var hole: Dictionary = await cave()
	var turnip: Node2D = world.spawn("turnip", Level.middle(Vector2i(7, 4)))
	await until(func(): return hole.state == "out")
	turnip.hurt(30.0, Vector2.ZERO)
	turnip.position += Vector2(90, 0)
	dungeon.left()
	dungeon.back()
	check(hole.state == "quiet" and world.enemies == [turnip], "Moles from a hole have gone back into it")
	check(turnip.hp == turnip.stats.hp and turnip.position == turnip.home and not turnip.alert, "Whoever lives here is at home and well again")


## Three holes smell him, two of them near: the third one still gets its turn.
## He has run away while it struck. It does not go on striking the empty place for minutes, or no other hole ever stirs.
func _gives_up() -> void:
	var first: Dictionary = await cave({}, Vector2i(3, 16), Vector2i(8, 12))
	var other: Dictionary = dungeon.add_hole(Vector2i(18, 5))
	check(await until(func(): return first.state == "out" and first.mole.windup_left > 0.0) >= 0.0, "It has come up at him")
	var mole: Node2D = first.mole
	player.position = Level.middle(Vector2i(22, 2))
	var blows := [0, false]
	var took: float = await until(func():
		if not is_instance_valid(mole):
			return true
		blows[0] += int(mole.windup_left > 0.0 and not blows[1])
		blows[1] = mole.windup_left > 0.0
		return not mole.alert, 60.0)
	check(took >= 0.0 and took < 10.0, "He is far away: it gives up within ten seconds (%.1f, %d blows)" % [took, blows[0]])
	check(blows[0] in [2, 3, 4], "but not without another blow at where he was (%d in all, %.1f s)" % [blows[0], took])
	check(await until(func(): return other.state != "quiet", 12.0) >= 0.0, "and the hole that is near him now gets its turn")


func _turns() -> void:
	await cave({}, Vector2i(5, 9), Vector2i(8, 6))
	player.immortal = true
	dungeon.add_hole(Vector2i(8, 12))
	var far: Dictionary = dungeon.add_hole(Vector2i(16, 9))
	var others := 0
	for i in 60 * 40:
		await physics_frame
		for hole in dungeon.holes:
			if hole.state == "out" and is_instance_valid(hole.mole) and hole != far:
				others += 1
				world.kill(hole.mole)
		if far.state == "out":
			break
	check(far.state == "out" and others == 2, "Three holes smell him: the furthest comes third, not never (after %d others)" % others)
	player.immortal = false


func _smell() -> void:
	var hole: Dictionary = await cave({}, Vector2i(3, 9))
	check(await until(func(): return hole.state != "quiet", 3.0) < 0.0, "14 tiles away no hole notices him")
	dungeon.tins = 1
	check(await until(func(): return hole.state == "stirs", 3.0) >= 0.0, "with a lunch tin it does")
	hole = await cave()
	player.mutations.append("nightshade")
	check(player.unnoticed() and hole.pos.distance_to(player.position) > dungeon.SMELL / 2.0, "he wears Nightshade, further off than half as far")
	check(await until(func(): return hole.state == "out", 6.0) >= 0.0 and await until(func(): return hole.mole.alert, 3.0) >= 0.0, "a nose is not fooled by it: the mole comes and is after him")
	var mole: Node2D = hole.mole
	mole.alert = false
	mole.unseen = 0.0
	mole.position = player.position + Vector2(0.75 * mole.stats.sense, 0)
	check(player.unnoticed() and mole._senses(), "and one that had lost him finds him again from where others would not")


## Two rocks that touch at a corner are a wall for him, so they are one for a mole.
func _corner() -> void:
	var more := {}
	for i in range(-8, 9):  # a slanted wall of rocks, corner to corner, right across the line
		var tile := Vector2i(12 + i, 9 - i)
		if tile.y > 0 and tile.y < 18:
			more[tile] = Level.WALL
	for y in [8, 9, 10]:
		var hole: Dictionary = await cave(more, Vector2i(5, y), Vector2i(17, 14 - y / 2))
		await until(func(): return hole.state == "out")
		var mole: Node2D = hole.mole
		await until(func(): return mole.stuck or mole.windup_left > 0.0)
		check(mole.stuck, "It does not slip through between two corners (row %d)" % y)


func _odd_tools() -> void:
	# a mole that leaves nothing leaves nothing at all
	var hole: Dictionary = await cave()
	hole.fallen = Dungeon.FEEDS
	player.relics.append("locket")
	player.mutations.append("spore_burst")
	await until(func(): return hole.state == "out")
	await until(func(): return not hole.mole.under)
	world.piles.clear()
	player.hp = 20.0
	hole.mole.hurt(9999.0, Vector2.ZERO, true)
	check(player.hp == 20.0, "The third mole does not heal him through Mourner's Locket")
	check(world.piles.is_empty() and world.clouds.is_empty(), "and leaves neither a heap nor a cloud")
	# he is taken for dead while it is on its way
	hole = await cave()
	await until(func(): return hole.state == "out" and hole.mole.digging)
	hole.mole.alert = false
	player.mourned_left = 6.0
	await until(func(): return not hole.mole.digging)
	await frames(5)
	check(hole.mole.windup_left <= 0.0, "Whoever is mourned is not struck at the end of the tunnel")
	# asleep, and lured in every step, as a pair of growths does
	hole = await cave()
	await until(func(): return hole.state == "out")
	hole.mole.doze(2.0)
	check(await until(func(): return hole.state != "out" or hole.mole.alert, 12.0) >= 0.0, "After a nap it is about its business again")
	hole = await cave()
	await until(func(): return hole.state == "out")
	var mole: Node2D = hole.mole
	for i in 180:
		mole.lure(Level.middle(Vector2i(8, 9)), 0.2)
		await physics_frame
	check(mole.position.distance_to(Level.middle(Vector2i(8, 9))) < 60.0, "Called in every step, it still sets out")
	# he is a seed
	hole = await cave()
	player.seed_left = 5.0
	await frames(120)
	check(hole.state == "quiet", "No hole stirs for a seed")
	player.seed_left = 0.0
	check(await until(func(): return hole.state == "out") >= 0.0, "but afterwards it does")
	# with the Empty Hourglass all of it is slower
	hole = await cave()
	player.relics.append("hourglass")
	check(await until(func(): return hole.state == "out") > Dungeon.STIR + 0.1, "The Empty Hourglass slows a hole, too")


## One that lives here and finds no way goes home, and does not stand before the rock for ever.
func _resident() -> void:
	await cave({Vector2i(12, 8): Level.WALL, Vector2i(12, 9): Level.WALL, Vector2i(12, 10): Level.WALL})
	dungeon.holes.clear()
	var mole := Digger.new()
	mole.setup("mole", world)
	mole.position = Level.middle(Vector2i(17, 9))
	mole.home = mole.position
	world.enemies.append(mole)
	world.actors.add_child(mole)
	mole.alert = true
	mole.last_known = player.position
	check(await until(func(): return mole.stuck) >= 0.0, "It runs into the rock")
	check(await until(func(): return not mole.alert, 12.0) >= 0.0, "gives up")
	check(await until(func(): return mole.position.distance_to(mole.home) < 20.0, 6.0) >= 0.0, "and goes home")


# ---------------------------------------------------------------- the spots, each laid by hand: a mistake first, then the way it goes

func block(from: Vector2i, to: Vector2i, kind: int, onto := {}) -> Dictionary:
	for x in range(from.x, to.x + 1):
		for y in range(from.y, to.y + 1):
			onto[Vector2i(x, y)] = kind
	return onto


func furnish(called: String, at: Vector2i, role := "spot") -> void:
	dungeon._furnish_spot(0, {"name": called, "pos": at, "role": role, "wing": 1, "room": Rect2i(at, Vector2i.ONE)})


func put_post(tile: Vector2i) -> void:
	world.level.set_tile(tile, Level.TREE)
	world.level.props[tile] = "post"
	world.level.posts.append({"tile": tile, "pos": Level.middle(tile), "spot": 0, "whole": true})


## Lets the next mole come to where he stands, and then beats it. Did it get there?
func one_mole(hole: Dictionary) -> bool:
	if await until(func(): return hole.state == "out") < 0.0:
		check(false, "No mole came")
		return false
	var mole: Node2D = hole.mole
	await until(func(): return mole.windup_left > 0.0 or mole.stuck)
	var there: bool = not mole.stuck
	await until(func(): return not mole.under)
	mole.hurt(99999.0, Vector2.ZERO, true)
	await frames(2)
	return there


## He goes there on foot, if there is a way.
func walk(to: Vector2i) -> bool:
	var way: Array = world.level.paths.get_id_path(Level.tile_of(player.position), to)
	for tile: Vector2i in way:
		player.position = Level.middle(tile)
		await frames(3)
	return not way.is_empty()


func thieves() -> Array:
	return world.enemies.filter(func(enemy): return enemy.kind == "briarling")


func _bad_prop() -> void:
	var hole: Dictionary = await cave({}, Vector2i(6, 3))
	put_post(Vector2i(8, 9))
	furnish("The Bad Prop", Vector2i(6, 9))
	check(thieves().size() == Dungeon.THIEVES and thieves().all(func(one): return one.sleep_left > 0.0), "The thieves sleep round their prop")
	await one_mole(hole)
	check(world.level.posts[0].whole and thieves().size() == Dungeon.THIEVES, "From the wrong place nothing happens to it")
	player.position = Level.middle(Vector2i(5, 9))
	check(await until(func(): return not world.level.posts[0].whole) >= 0.0, "From behind the prop the next mole goes through it")
	check(dungeon.shadows.size() == 1 and thieves().size() == Dungeon.THIEVES, "First there is a shadow")
	check(await until(func(): return thieves().is_empty(), 2.0) >= 0.0, "then the roof, and no thieves")
	check(dungeon.shadows.is_empty() and dungeon.done.has(0), "and it is done")
	check(can_walk(Vector2i(5, 9), Vector2i(8, 9)), "The ground there stays open")
	# they wake together, and do not wake because he was away
	await cave()
	put_post(Vector2i(8, 9))
	furnish("The Bad Prop", Vector2i(6, 9))
	dungeon.left()
	dungeon.back()
	await frames(5)
	check(thieves().all(func(one): return one.sleep_left > 0.0), "They sleep on while he is outside")
	thieves()[0].hurt(1.0, Vector2.ZERO, true)
	await frames(3)
	check(thieves().all(func(one): return one.sleep_left <= 0.0), "Hit one, wake all")


## The roof is nobody's friend.
func _roof() -> void:
	var hole: Dictionary = await cave()
	hole.left = 99.0
	put_post(Vector2i(7, 9))
	var beetle: Node2D = world.spawn("beetle", Level.middle(Vector2i(7, 11)))
	var big: Node2D = world.spawn_guard("elite", Level.middle(Vector2i(7, 7)), -1)
	beetle.sleep_left = 9.0
	big.sleep_left = 9.0
	player.hp = player.max_hp()
	dungeon.post_falls(0)
	await frames(20)
	check(player.hp == player.max_hp(), "There is time to get away")
	await frames(30)
	check(player.hp < player.max_hp(), "but not for ever")
	check(not is_instance_valid(beetle) or beetle.hp <= 0.0, "No shell helps")
	check(big in world.enemies and big.hp < big.stats.hp, "Whoever has a name is only hurt")
	put_post(Vector2i(7, 5))
	player.position = Level.middle(Vector2i(3, 14))
	player.hp = player.max_hp()
	dungeon.post_falls(1)
	await frames(50)
	check(player.hp == player.max_hp(), "Nobody is hurt who stands elsewhere")


func _shelves() -> void:
	var more := block(Vector2i(11, 1), Vector2i(13, 17), Level.FLOOR)
	block(Vector2i(6, 6), Vector2i(12, 12), Level.HARD, more)
	block(Vector2i(8, 8), Vector2i(10, 10), Level.FLOOR, more)
	var hole: Dictionary = await cave(more, Vector2i(9, 3), Vector2i(16, 9))
	furnish("The Shelves", Vector2i(9, 9), "token")
	check(await one_mole(hole), "It comes to him past the corner")
	check(not can_walk(Vector2i(4, 9), Vector2i(9, 9)) and dungeon.tins == 0, "but the stores stay shut")
	player.position = Level.middle(Vector2i(4, 9))
	check(await one_mole(hole), "With the stores between them it comes through")
	check(await walk(Vector2i(9, 9)), "and he walks in")
	check(dungeon.tins == 1 and dungeon.done.has(0), "The lunch tin is his")
	check(dungeon.needs() == {"id": "tin", "has": 1, "of": 1} and "two" in player.news, "and it says that there are two (%s)" % player.news)
	check(dungeon.stands.all(func(one): return one.id != "tin"), "and no longer stands there")
	check(dungeon.at_once() == 2, "Now two may come")


func _stones() -> void:
	var hole: Dictionary = await cave(block(Vector2i(12, 8), Vector2i(12, 10), Level.WALL))
	furnish("The Stones", Vector2i(15, 9), "token")
	check(not await one_mole(hole), "Behind the rock he gets nothing but a bump")
	check(not can_walk(Vector2i(5, 9), Vector2i(15, 9)), "and no way")
	player.position = Level.middle(Vector2i(5, 14))
	check(await one_mole(hole), "Between the rocks it comes")
	check(await walk(Vector2i(15, 9)) and dungeon.tins == 1, "and he has the tin")


## A passage that stops: whoever stands at its end gets a way out, whoever stays at the front does not.
func _dead_end() -> void:
	var more := block(Vector2i(2, 2), Vector2i(16, 16), Level.WALL)
	block(Vector2i(2, 8), Vector2i(14, 10), Level.FLOOR, more)
	block(Vector2i(8, 11), Vector2i(14, 12), Level.HARD, more)
	block(Vector2i(4, 13), Vector2i(16, 16), Level.FLOOR, more)
	var hole: Dictionary = await cave(more, Vector2i(3, 9), Vector2i(8, 15))
	furnish("The Dead End", Vector2i(13, 9))
	check(not await one_mole(hole), "At the front there is rock between them")
	player.position = Level.middle(Vector2i(13, 9))
	player.hp = 40.0
	await frames(5)
	check(player.hp > 40.0, "At the end somebody has left a jar")
	check(await one_mole(hole), "and there it comes through")
	check(can_walk(Vector2i(3, 9), Vector2i(8, 15)), "The dead end is none any more")


# ---------------------------------------------------------------- the end: a dome round (11, 11) with four posts, and land to the right of it

const DomeLevel := preload("res://dungeon_level.gd")
const HEART := Vector2i(11, 11)
const POSTS: Array[Vector2i] = [Vector2i(7, 8), Vector2i(14, 7), Vector2i(15, 14), Vector2i(8, 15)]


func dome(stands: Vector2i, more := {}) -> Node2D:
	var land := {}
	var shell := {}
	for y in range(1, 22):
		for x in range(1, 28):
			var far := Vector2(x, y).distance_to(HEART)
			land[Vector2i(x, y)] = Level.HARD if far >= DomeLevel.DOME and far < DomeLevel.SHELL else Level.FLOOR
			if far >= DomeLevel.DOME and far < DomeLevel.SHELL:
				shell[Vector2i(x, y)] = true
	land.merge(more, true)
	await cave(land, stands, Vector2i(17, 9), Vector2i(30, 24))
	world.level.shell = shell
	dungeon.holes.clear()
	dungeon.entrance = Level.middle(Vector2i(25, 5))
	furnish("The Dome", HEART, "last")
	for tile in POSTS:
		put_post(tile)
	dungeon.tins = 2
	dungeon._wake_her()
	return dungeon.delve


## A place from which she has to come through a post that still stands, or INF.
func behind_a_post(her: Vector2) -> Vector2:
	for post in world.level.posts:
		var at: Vector2 = post.pos + her.direction_to(post.pos) * 58.0
		if post.whole and her.distance_to(post.pos) > 80.0 and not world.level.blocked(at, player.RADIUS) and world.level.mole_line(her, at, true).posts.size() > 0 and not world.level.mole_line(her, at, true).stopped:
			return at
	return Vector2.INF


func can_get_out() -> bool:
	return can_walk(Level.tile_of(player.position), Vector2i(25, 5))


## From outside: she comes to where he stands, strikes once, and goes home.
func _delve_comes() -> void:
	var her := await dome(Vector2i(24, 16))
	await frames(60)
	check(her.at_home and her.under and world.shake > 0.0, "First the ground trembles")
	check(dungeon.is_quiet(), "and that does not keep him from leaving")
	check(await until(func(): return not her.at_home, 4.0) >= 0.0, "Then she sets out")
	check(dungeon.at_once() == 0, "and no other mole does")
	player.position = Level.middle(Vector2i(24, 10))
	check(await until(func(): return her.windup_left > 0.0, 8.0) >= 0.0, "She comes up")
	check(her.position.distance_to(Level.middle(Vector2i(24, 16))) < 8.0, "where he stood")
	check(can_walk(Vector2i(24, 16), HEART), "and her tunnel is the way in")
	check(world.level.posts.all(func(post): return post.whole), "On her way out no post falls")
	check(await until(func(): return her.at_home, 3.5) >= 0.0 and her.position == Level.middle(HEART), "After one blow she goes home")
	var again := await until(func(): return not her.at_home, 12.0)
	check(again > 3.0, "and comes again after a while (%.1f)" % again)
	# she stays away from the doorstep, and from a seed
	her = await dome(Vector2i(25, 6))
	check(await until(func(): return not her.at_home, 5.0) < 0.0, "At the way in he is left alone")
	player.position = Level.middle(Vector2i(24, 11))
	player.seed_left = 4.0
	check(await until(func(): return not her.at_home, 3.0) < 0.0, "She does not smell a seed")


func _delve_stopped() -> void:
	var her := await dome(Vector2i(24, 11), block(Vector2i(20, 9), Vector2i(20, 13), Level.WALL))
	check(await until(func(): return her.stuck, 10.0) >= 0.0, "Rock stops her")
	check(her.dazed and not her.under, "and she has to come up")
	check(not can_walk(Vector2i(24, 11), HEART), "That is no way in")
	check(await until(func(): return her.at_home, 6.0) >= 0.0, "She goes home")
	player.position = Level.middle(Vector2i(23, 17))
	check(await until(func(): return can_walk(Vector2i(23, 17), HEART), 15.0) >= 0.0, "and gets through at the next try")


## The clever way: always a post between them.
func _dome() -> void:
	var her := await dome(Vector2i(24, 11))
	await until(func(): return her.windup_left > 0.0, 12.0)
	await until(func(): return her.at_home, 8.0)
	player.position = behind_a_post(her.position)
	check(player.position != Vector2.INF, "There is a place behind a post")
	var fallen := 0
	for i in 4:
		var health: float = her.hp
		if await until(func(): return not dungeon.falls.is_empty(), 14.0) < 0.0:
			check(false, "Post %d never fell" % (i + 1))
			return
		fallen += 1
		check(her.dazed and not her.under, "Post %d stuns her" % (i + 1))
		player.position = Level.middle(HEART)
		await until(func(): return dungeon.falls.is_empty(), 2.0)
		check(her.hp <= health - her.stats.hp * 0.149, "and the roof takes its share of her")
		check(can_get_out(), "He can still get out")
		var up := await until(func(): return her.recover_left <= 0.0, 5.0)
		check(up > 1.8, "She lies there for a while (%.1f)" % up)
		var next := behind_a_post(her.position)
		if next == Vector2.INF:
			break
		player.position = next
		check(can_get_out(), "from there as well")
	check(fallen >= 3, "At least three posts can be used (%d)" % fallen)
	check(dungeon.delve != null, "but they alone do not beat her")
	check(world.level.tiles.count(Level.TREE) > 4 - fallen, "Part of the roof lies about")


## Two Hands, Shovelful, and what she smells.
func _moves() -> void:
	for behind: bool in [false, true]:
		var her := await dome(Vector2i(11, 9))
		if await until(func(): return her.mode == "hands", 5.0) < 0.0:
			check(false, "She never used her hands")
			return
		check(her.windup_left > 0.9, "Near her: both hands, and one sees them coming")
		await until(func(): return her.windup_left < her.TURNS - 0.05, 3.0)
		if behind:
			player.position = her.position - her.rush_direction * 100.0
		player.hp = player.max_hp()
		while her.windup_left > 0.0:
			await physics_frame
		await frames(1)
		check((player.hp == player.max_hp()) == behind, "Behind her it hits nobody" if behind else "Before her it hurts")
	for moves: bool in [false, true]:
		var her := await dome(Vector2i(11, 15))
		if await until(func(): return world.blasts.size() == 3, 6.0) < 0.0:
			check(false, "She never threw anything")
			return
		check(her.mode == "shovel" and world.blasts[0].pos.distance_to(player.position) < 5.0, "Further off: three lumps, the first where he is")
		if moves:
			player.position = Level.middle(Vector2i(11, 11)) + Vector2(150, -60)
		player.hp = player.max_hp()
		for i in 90:
			if world.blasts.is_empty():
				break
			await physics_frame
		check((player.hp == player.max_hp()) == moves, "Who has moved is not there any more" if moves else "Who stays gets one")
	var nose := await dome(Vector2i(11, 15))
	await frames(5)
	var was: Vector2 = nose.scent
	check(was.distance_to(player.position) < 1.0, "She smells where he is")
	player.burrowing = true
	player.dash_left = 9.0
	player.dash_direction = Vector2.ZERO
	player.position = Level.middle(Vector2i(14, 11))
	await frames(3)
	check(nose.scent == was, "but not under the ground")
	player.let_go()
	await frames(3)
	check(nose.scent.distance_to(player.position) < 1.0, "Up again, she has him again")


## A dig, a move above ground, a dig; and below half she changes her ways.
func _overtime() -> void:
	var her := await dome(Vector2i(11, 15))
	var seen := []
	var told := []  # after how many of her blows he is told what the posts are for
	var blows := 0
	player.news = ""
	for i in 20 * 60:
		if her.mode == "blow" and (seen.is_empty() or seen[-1] != "blow"):
			blows += 1
		if "a post between" in player.news:
			told.append(blows)
			player.news = ""
		if her.mode != "" and (seen.is_empty() or seen[-1] != her.mode):
			seen.append(her.mode)
		player.hp = player.max_hp()
		await physics_frame
	check("dig" in seen and "blow" in seen and ("hands" in seen or "shovel" in seen), "In 20 s she shows what she can do: %s" % [seen])
	check(seen.size() >= 8, "and does not dawdle")
	check(told == [2], "After her second blow he is told, once, what the posts are for (%s)" % [told])
	check(dungeon.called.is_empty(), "So far she fights alone")
	her.hp = her.stats.hp * 0.4
	check(await until(func(): return her.overtime, 12.0) >= 0.0, "Below half she works overtime")
	check(dungeon.called.size() == 2, "and calls two")
	check(dungeon.called.all(func(mole): return mole.worth == 0.0 and not world.level.blocked(mole.position, 20.0)), "who leave nothing and stand in no wall")
	for i in 4:  # they would only stun her here
		if world.level.posts[i].whole:
			world.level.break_post(i)
	for i in 3:
		player.position = Level.middle(HEART + ([Vector2i(0, 4), Vector2i(4, 0), Vector2i(0, 0)] as Array[Vector2i])[i])
		check(await until(func(): return her._past, 15.0) >= 0.0, "She does not come straight for him")
		await until(func(): return not her._past, 4.0)
		check(her.position.distance_to(player.position) > 1.8 * Level.TILE, "but goes to another side first")
		check(await until(func(): return her.mode == "blow", 3.0) >= 0.0 and her.position.distance_to(player.position) < 90.0, "and from there for him")
	await until(func(): return false, 10.0)
	check(world.over == "" and dungeon.called.size() == 2, "Nobody else is called")
	await beat_her()
	check(dungeon.called.is_empty() and world.blasts.is_empty() and world.enemies.is_empty(), "With her everything ends")


## No place is safe from her: what she cannot dig through she throws over.
func _behind_rubble() -> void:
	var her: Node2D
	for near: bool in [true, false]:
		var wall := 13 if near else 12
		her = await dome(Vector2i(11, 15 if near else 16), block(Vector2i(9, wall), Vector2i(13, wall), Level.WALL))
		for i in 2:
			check(await until(func(): return her.stuck, 12.0) >= 0.0, "She runs into it")
			await until(func(): return world.blasts.is_empty() and not her.stuck, 4.0)
			check(await until(func(): return her.mode == ("hands" if near else "shovel"), 3.0) >= 0.0, "and then %s over it" % ("reaches" if near else "throws"))
			var hit := false
			for frame in 180:
				player.hp = player.max_hp()
				await physics_frame
				hit = hit or player.hp < player.max_hp() - 0.01
			check(hit, "and he is not safe there")
	# and with Rooted Burrow nobody finds him while he lies
	her = await dome(Vector2i(11, 15))
	player.synergies.append("rooted")
	Input.action_press("play_dead")
	await until(func(): return player.looks_dead(), 3.0)
	await until(func(): return her.windup_left <= 0.0 and her.recover_left <= 0.0 and not her.digging and world.blasts.is_empty() and player.looks_dead(), 8.0)
	var harm := false
	for i in 300:
		player.hp = player.max_hp()
		await physics_frame
		harm = harm or player.hp < player.max_hp() - 0.01
	check(player.looks_dead() and not harm, "Rooted Burrow keeps its word")
	Bot.release_all()


## Whoever goes out, on foot or by the door, finds a new fight when he comes back.
func _anew() -> void:
	for by_door: bool in [false, true]:
		var her := await dome(Vector2i(11, 15))
		await until(func(): return not her.at_home and not her.under, 4.0)
		her.hp = her.stats.hp * 0.4
		check(await until(func(): return dungeon.called.size() == 2, 12.0) >= 0.0, "Two are called")
		if by_door:
			dungeon.left()
			dungeon.back()
		else:
			player.position = Level.middle(Vector2i(24, 11))
			await until(func(): return her.at_home, 8.0)
			await until(func(): return not her.at_home, 12.0)
		check(her.hp == her.stats.hp and not her.overtime, "Gone out %s: she is well again" % ("by the door" if by_door else "on foot"))
		check(dungeon.called.is_empty() and world.enemies == [her], "and alone")


## Other moles: they leave the posts of the Dome alone, and when she has fallen they stop work.
## Her first blow falls outside, and her tunnel leads him in: that is one fight and not two. (Congo, Dec 28)
func _over_the_edge() -> void:
	var her := await dome(Vector2i(24, 11))
	await until(func(): return her.windup_left > 0.0, 12.0)
	her.hurt(232.0, Vector2.ZERO)
	var left: float = her.hp
	await until(func(): return her.at_home, 4.0)
	check(her.hp == left, "What he takes off her outside is still gone when she is home (%.0f of %.0f)" % [her.hp, left])
	player.position = Level.middle(HEART) + Vector2(150, 0)
	await until(func(): return not her.at_home, 4.0)
	check(her.hp == left, "and when he follows her in")
	player.position = Level.middle(HEART) + Vector2(her.INSIDE + 20.0, 0)
	await until(func(): return her.at_home, 8.0)
	await frames(30)
	player.position = Level.middle(HEART) + Vector2(150, 0)
	await frames(30)
	check(her.hp == left, "A step over the edge and back does not heal her")
	player.position = Level.middle(Vector2i(24, 11))
	await until(func(): return her.at_home, 8.0)
	await until(func(): return not her.at_home, 12.0)
	check(her.hp == her.stats.hp, "Whoever stays out until she sets out again finds her well")


## Two moles at somebody who plays dead: they smell him, but he can still get up. (Congo, Dec 28: four blows within two seconds)
func _lies_there() -> void:
	await cave({}, Vector2i(5, 5))
	world.enemies.clear()
	for side: float in [-1.0, 1.0]:
		var mole := Dungeon.Digger.new()
		mole.setup("mole", world)
		mole.position = player.position + Vector2(60.0 * side, 0)
		mole.home = mole.position
		world.enemies.append(mole)
		world.actors.add_child(mole)
		mole.alert = true
		mole.last_known = player.position
		await frames(41)  # so that they strike in turns
	Input.action_press("play_dead")
	var blows: Array[float] = []
	var health: float = player.hp
	for i in 60 * 8:
		await physics_frame
		if player.hp < health - 5.0:
			blows.append(i / 60.0)
		player.hp = player.max_hp()
		health = player.hp
	Input.action_release("play_dead")
	var closest := INF
	for i in range(1, blows.size()):
		closest = minf(closest, blows[i] - blows[i - 1])
	check(blows.size() >= 3, "Moles smell him all the same (%d blows in 8 s)" % blows.size())
	check(closest > 1.4, "but never one right after the other (%.2f s, %s)" % [closest, blows.map(func(at): return snappedf(at, 0.1))])


func _afterwards() -> void:
	await dome(Vector2i(24, 16))
	var hole: Dictionary = dungeon.add_hole(Vector2i(25, 11))
	hole.left = 99.0
	var mole: Node2D = dungeon.send(hole)
	hole.state = "out"
	hole.mole = mole
	mole.position = Level.middle(HEART)
	mole.set_out(Level.middle(Vector2i(15, 14)))
	await until(func(): return not is_instance_valid(mole) or not mole.digging, 4.0)
	check(world.level.posts.all(func(post): return post.whole), "A small mole brings no post of hers down")
	await beat_her()
	player.position = Level.middle(HEART)
	check(await until(func(): return world.enemies.is_empty(), 3.0) >= 0.0, "When she has fallen the others leave")
	hole.left = 0.0
	check(await until(func(): return hole.state != "quiet", 8.0) < 0.0, "and no hole stirs any more")
	check(dungeon.is_quiet(), "The way out is free")


## All posts gone, and the shovel does it, too.
func _too_early() -> void:
	var her := await dome(Vector2i(11, 15))
	for i in 4:
		world.level.break_post(i)
	her.hurt(100.0, Vector2.ZERO, true)
	check(her.hp == her.stats.hp, "At home nothing reaches her")
	var steps: Array[Vector2i] = [Vector2i(4, 0), Vector2i(-4, 0), Vector2i(0, 4), Vector2i(0, -4)]
	for i in 30:
		if await until(func(): return her.recover_left > 0.0, 10.0) < 0.0:
			check(false, "She never struck")
			return
		check(not her.under, "After each move she is up")
		her.hurt(her.stats.hp / 8.0, Vector2.ZERO, true)
		if dungeon.delve == null:
			break
		await until(func(): return her.recover_left <= 0.0, 4.0)
		player.position = Level.middle(HEART + steps[i % 4])
	check(dungeon.delve == null, "She is beaten without a single post")
	check(dungeon.prizes.size() == 2, "Two things to choose from")
	check(world.things.any(func(thing): return thing.kind == "door" and thing.to == "out"), "and a way out")
	await frames(120)
	check(world.over == "", "Nothing goes wrong afterwards")


## Wherever anybody stands and in whatever order the posts fall: nobody is shut in.
func _rubble() -> void:
	var dice := RandomNumberGenerator.new()
	dice.seed = 5
	var laid := 0
	var bad := 0
	for turn in 25:
		var her := await dome(Vector2i(24, dice.randi_range(4, 18)))
		var from: Vector2 = player.position
		her.ways.append(PackedVector2Array([her.position, from]))
		world.level.dig_tunnel(her.position, from, true)
		var order := range(4)
		for i in 4:
			var post: Dictionary = world.level.posts[order.pop_at(dice.randi() % order.size())]
			world.level.break_post(world.level.posts.find(post))
			for who: Node2D in [player, her]:
				for attempt in 200:
					var at := Level.middle(HEART) + Vector2.from_angle(dice.randf() * TAU) * dice.randf() * 6.6 * Level.TILE
					if not world.level.blocked(at, 16.0) and can_walk(Level.tile_of(at), HEART):
						who.position = at
						break
			var under: Array[Vector2i] = dungeon.rubble(post.pos)
			laid += under.size()
			world.level.bury(under)
			if not can_get_out() or not can_walk(Level.tile_of(player.position), HEART) or world.level.blocked(player.position, 15.0) or world.level.blocked(her.position, 15.0):
				bad += 1
	check(bad == 0, "Nobody is shut in or buried (%d of 100)" % bad)
	check(laid > 300, "and there is rubble (%d tiles)" % laid)


func beat_her() -> void:
	var her: Node2D = dungeon.delve
	her.under = false
	her.hurt(99999.0, Vector2.ZERO, true)
	await frames(2)


func _prize() -> void:
	await dome(Vector2i(24, 11))
	await beat_her()
	check(dungeon.prizes.map(func(prize): return prize.id).has("short_cut"), "The Short Cut lies there")
	check(dungeon.prizes.all(func(prize): return not world.level.blocked(prize.pos, player.RADIUS)), "He gets to all of them")
	for prize in dungeon.prizes:
		player.position = prize.pos
		check(world.usable().get("id") == prize.id, "Each one can be reached for by itself (%s)" % prize.id)
		check(prize.title != "" and prize.text != "" and "%" + "d" not in prize.text, "and says what it is: " + prize.text.replace("\n", " / "))
	player.position = dungeon.prizes[0].pos
	world.use(world.usable())
	check(player.found == ["short_cut"] and player.lent.is_empty() and "short_cut" not in player.relics, "It takes no loop on his belt")
	check(dungeon.prizes.is_empty() and dungeon.stands.is_empty() and world.usable().get("kind") != "prize", "and the other one is gone")
	await dome(Vector2i(24, 11))
	player.found.append("short_cut")
	await beat_her()
	check(dungeon.prizes[0].id == "mulch" and "Short Cut already" in dungeon.prizes[0].text, "Whoever has it already finds a jar of mulch instead")
	player.position = dungeon.prizes[0].pos
	var lay: int = world.piles.size()
	world.use(world.usable())
	check(world.piles.size() == lay + 1 and world.piles[-1].amount == world.SPARE and dungeon.prizes.is_empty(), "40 of it")
	var lent := {"coat": 2}
	player.lent = lent.duplicate()
	player.given = 1
	world.start(9, true, player)
	check(world.player == player and player.lent == lent and player.found == ["short_cut"] and player.given == 1, "In the next world he still has it")
	world.start(8, true)
	check(world.player.lent.is_empty() and world.player.found.is_empty() and world.player.given == 0, "and the next run knows nothing of it")


## Every ware at every level he may have bought.
func _wares() -> void:
	await cave()
	var kept: Dictionary = world.progress.bought.duplicate()
	var shelves: Dictionary = world.progress.UPGRADES
	for id: String in shelves:
		for level in shelves[id].levels + 1:
			world.progress.bought = {id: level} if level > 0 else {}
			player.lent.clear()
			player.flask = 0
			player.hp = player.max_hp()
			var up: int = player.lift(id)
			var top: int = shelves[id].levels + (1 if load("res://content.gd").ABOVE.has(id) else 0)
			check(up <= 2 and level + up <= top, "%s %d: never more than one above the top" % [id, level])
			if id in ["map", "keepsake"]:
				check(up == 0, id + " is never offered")
			if up == 0:
				continue
			var was: float = player.bench(id)
			player.lend(id)
			check(player.perk(id) == level + up and player.bench(id) > was, "%s %d goes up by %d" % [id, level, up])
			check(player.hp <= player.max_hp() and player.flask <= player.flask_max(), "and nothing is more than full (%s %d: %.0f of %.0f, %d of %d jars)" % [id, level, player.hp, player.max_hp(), player.flask, player.flask_max()])
			check(player.tea_from(50.0) >= 0.0 and player.pack_max() > 0.0, "and everything can be read")
	# with nothing left to buy there is still something to choose
	world.progress.bought = {}
	for id: String in shelves:
		world.progress.bought[id] = shelves[id].levels
	player.lent.clear()
	check(dungeon._wares(2).size() == 2, "Two wares even for somebody who has it all")
	world.progress.bought = kept
	player.lent.clear()


func _short_cut() -> void:
	var hole: Dictionary = await cave({}, Vector2i(3, 5))
	hole.left = 9999.0
	player.found.append("short_cut")
	Input.action_press("play_dead")
	await frames(10)
	Input.action_press("dash")
	await frames(2)
	check(not player.burrowing, "Before he looks dead it does nothing")
	Input.action_release("dash")
	await until(func(): return player.looks_dead(), 3.0)
	var from: Vector2 = player.position
	player.facing = Vector2.RIGHT
	Input.action_press("dash")
	await frames(2)
	Input.action_release("dash")
	check(player.burrowing, "Then he goes under")
	player.hp = 50.0
	player.hurt(20.0, null, "test")
	player.sicken(5.0, "test")
	check(player.hp == 50.0, "and nothing hurts him down there")
	await until(func(): return not player.burrowing, 2.0)
	var far := player.position.distance_to(from) / Level.TILE
	check(far > 4.6 and far < 5.4, "He comes up five tiles on (%.1f)" % far)
	await until(func(): return player.looks_dead(), 3.0)
	check(player.looks_dead(), "and may lie down again at once")
	# hard earth stops him
	player.position = Level.middle(Vector2i(9, 5))
	player.dash_cooldown = 0.0
	player.facing = Vector2.RIGHT
	Input.action_press("dash")
	await until(func(): return player.burrowing, 1.0)
	Input.action_release("dash")
	await until(func(): return not player.burrowing, 2.0)
	check(player.position.x < 11.0 * Level.TILE, "Hard earth is for moles")
	Bot.release_all()


## The caves of the real generator, furnished and lived in for a while.
func _whole_cave() -> void:
	for run_seed in [3, 4, 5]:
		Bot.release_all()
		await frames(2)
		world.progress.runs = 5
		world.progress.strata = 1
		world.start(run_seed)
		await frames(10)
		world.open_door("night", world.player.position + Vector2(20, 0))
		world.enter("night")
		player = world.player
		dungeon = world.dungeon
		var level: RefCounted = world.level
		check(level.found, "Cave %d is a real one" % run_seed)
		if not level.found:
			continue
		check(dungeon._tin_at.size() == 2, "with two tins")
		check(dungeon._nappers.size() == Dungeon.THIEVES, "and the thieves")
		check(world.enemies.size() >= Dungeon.THIEVES + 8, "and some that roam (%d in all)" % world.enemies.size())
		check(world.enemies.all(func(enemy): return not level.blocked(enemy.position, enemy.stats.radius * 0.9)), "Nobody stands in the wall")
		check(world.enemies.all(func(enemy): return enemy.position.distance_to(player.position) > 7.0 * Level.TILE), "nor at the door")
		await until(func(): return false, 3.0)
		check(dungeon.is_quiet(), "He may stand at the way in as long as he likes")
		player.position = Level.middle(level.spots[0].pos) + Vector2(level.spots[0].inward) * 3.6 * Level.TILE
		check(await until(func(): return dungeon.holes.any(func(hole): return hole.state == "out"), 15.0) >= 0.0, "Further in the first mole comes")
		for i in level.spots.size():
			if level.spots[i].role == "token":
				player.position = Level.middle(level.spots[i].pos)
				await frames(3)
		check(dungeon.tins == 2, "Both tins can be taken")
		check(dungeon.delve != null and dungeon.delve.position.distance_to(Level.middle(level.spots[-1].pos)) < 1.0, "and Mother Delve is awake")
		_ground_under_earth("before a tunnel")
		var opened := 0
		for hole: Dictionary in dungeon.holes:
			opened += level.dig_tunnel(hole.pos, player.position, true).size()
		check(opened > 0, "There is something to dig")
		world.view.dug(level.fresh.duplicate())  # a hidden picture does not look by itself
		level.fresh.clear()
		_ground_under_earth("after %d tiles of tunnel" % opened)


## Brown where it is open or could be seen, black under the earth: deep in there nothing is drawn on top of it.
func _ground_under_earth(when: String) -> void:
	var view: Node2D = world.view
	var deep: PackedByteArray = view._depths_in_banks()
	check(range(deep.size()).all(func(row): return view._ground_mix[row * 4 + 3] == (255 if deep[row] > 1 else 0)), "The ground is black under the earth and nowhere else, " + when)


## Any hole, any place, rocks and water at random: it always comes to an end, never walks through a rock, and opens only hard earth.
func _many() -> void:
	var dice := RandomNumberGenerator.new()
	dice.seed = 11
	var ends := {"came": 0, "stuck": 0}
	for turn in 90:
		var more := {}
		for i in 14:
			more[Vector2i(dice.randi_range(3, 21), dice.randi_range(2, 16))] = [Level.WALL, Level.POOL, Level.HARD, Level.HARD][dice.randi() % 4]
		var stands := Vector2i(dice.randi_range(2, 9), dice.randi_range(2, 16))
		var from := Vector2i(dice.randi_range(15, 22), dice.randi_range(2, 16))
		more.erase(stands)
		more.erase(from)
		var hole: Dictionary = await cave(more, stands, from)
		dungeon.tins = 2
		var land: PackedByteArray = world.level.tiles.duplicate()
		if await until(func(): return hole.state == "out") < 0.0:
			check(false, "Turn %d: nobody comes" % turn)
			continue
		var mole: Node2D = hole.mole
		var time := 0.0
		var through := false
		while is_instance_valid(mole) and mole.windup_left <= 0.0 and not mole.stuck and time < 15.0:
			through = through or world.level.tile_at(Level.tile_of(mole.position)) != Level.FLOOR
			time += 1.0 / 60.0
			await physics_frame
		check(time < 15.0, "Turn %d: it comes to an end" % turn)
		check(not through, "Turn %d: it is never inside anything" % turn)
		if is_instance_valid(mole) and mole.stuck:
			ends.stuck += 1
		else:
			ends.came += 1
			check(can_walk(stands, from), "Turn %d: from %s to %s there is a way now" % [turn, from, stands])
		for i in land.size():
			if world.level.tiles[i] != land[i] and not (land[i] == Level.HARD and world.level.tiles[i] == Level.FLOOR):
				check(false, "Turn %d: something other than hard earth has changed" % turn)
				break
	print("of 90: %s" % ends)
	check(ends.came > 5 and ends.stuck > 5, "Both ends were tried")
