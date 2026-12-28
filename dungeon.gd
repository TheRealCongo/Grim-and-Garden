extends RefCounted
## The rules inside the Night Shift: holes that send moles, the spots, and the lunch tins. The map itself is dungeon_level.gd, and a
## mole is digger.gd. Most spots need no rule of their own: where one can stand decides where the tunnel goes, and that is the puzzle.

const Level := preload("res://level.gd")
const Digger := preload("res://digger.gd")
const Delve := preload("res://delve.gd")
const Content := preload("res://content.gd")
const Sound := preload("res://sound.gd")
const Strength := preload("res://strength.gd")
const Ledger := preload("res://ledger.gd")

const SMELL := 13.0 * Level.TILE  # so far away a hole notices you; the check of the map counts on the same number
const STIR := 1.1  # so long the earth spits at a hole before somebody comes, and it spits towards you
const REST := 4.0  # after one of them has fallen
const REST_STUCK := 7.0  # after one of them found no way: another hole should have its turn
const DOORSTEP := 3.0 * Level.TILE  # so near the way in no hole stirs
const QUIET := 520.0  # the scouts ask for the same
const FEEDS := 2  # so many from each hole leave mulch, or it is a farm
const WORTH := 0.5
const TIN_SMELL := [1.0, 1.5, 2.0]
const TAKES := 1.5 * Level.TILE  # so near he has to come to what a spot holds
const ROOF_WAIT := 0.6  # from the post until the roof is down: its shadow shows where
const ROOF := 2.9 * Level.TILE
const ROOF_DAMAGE := 30.0  # to him; ordinary vermin do not get up again, and one with a name loses a quarter
const WORDS_AFTER := 20.0  # what is new here calls for itself: it has `calls`, the key for it. Only if nobody has used it for so long a line says so
const NEAR_HIM := 10.0 * Level.TILE
const STAYS_OUT := 5.0  # so long he has to be away from Suet or Lord Dampley until they are well again: one step out of the room is no way out
const HELP := 2  # moles she calls once, below half
const MIDDLE := 3.9 * Level.TILE  # so much of the Dome never gets any rubble
const DOME := 7.6 * Level.TILE  # as far as its roof reaches
const CLEAR := 1.6 * Level.TILE  # to either side of her tunnel, and round everybody
const REACH := 62.0  # as in world.gd
const THIEVES := 5  # asleep under the Bad Prop
const NAP := 3600.0
const PACKS := 4  # that roam between the spots
## Who roams in which wing. The Dormitory belongs to the moles, so there are fewer of them.
const ROAMERS := {1: ["briarling", "briarling"], 2: ["briarling", "briarling", "needler"], 3: ["puffer", "puffer", "needler"]}

var world: Node2D
var holes: Array[Dictionary] = []  # {tile, pos, state: "quiet", "stirs" or "out", left, way, mole, fallen}
var _turns := 0  # how often a hole has stirred
var tins := 0
var _tins_of := 0  # so many there are
var entrance := Vector2.INF
var delve: Node2D  # Mother Delve, from the second tin until she falls
var won := false  # she has fallen, and with her the night shift is over: no hole stirs any more
var called := []  # those she has called; they go with her
var heart := Vector2.INF  # the middle of the Dome
var bitten := -INF  # when a mole last set about somebody who lies there
var prizes: Array[Dictionary] = []  # {kind, id, pos, title, text}: he picks one
var wares: Array = []  # what lies ready for the trade
var done := {}  # the spots he has solved, by their number
var falls: Array[Dictionary] = []  # {pos, left, shadow}: where the roof is coming down
var _dome := -1  # the number of that spot
var _tin_at := {}  # spot -> what stands there for the tin
var _nappers := []  # the thieves; some of them may be gone already
## What view.gd draws for us; the ids are pictures in art/dungeon.
var stands: Array[Dictionary] = []  # {id, pos, size, lift, tint}: among everybody
var lies: Array[Dictionary] = []  # {id, pos, size, tint}: flat on the ground
var shadows: Array[Dictionary] = []  # {pos, radius, dark}


func _init(new_world: Node2D) -> void:
	world = new_world


## Everything that waits in there. world.gd calls it once, when the map lies.
func furnish() -> void:
	for tile: Vector2i in _of_level("holes"):
		add_hole(tile)
	for spot: Dictionary in _of_level("spots"):
		if spot.role == "start":
			entrance = Level.middle(spot.pos)
	var spots := _of_level("spots")
	for i in spots.size():
		_furnish_spot(i, spots[i])
	_scatter(spots)


func _furnish_spot(index: int, spot: Dictionary) -> void:
	var at := Level.middle(spot.pos)
	match spot.name:
		"The Bad Prop":
			for post in world.level.posts:
				if post.spot == index:
					for i in THIEVES:
						_nap("briarling", world.level.slide(post.pos, Vector2.from_angle(TAU * i / THIEVES + 0.4) * 82.0, 18.0))
		"The Shelves":
			for side: Vector2i in [Vector2i(-1, -1), Vector2i(1, -1)]:
				stands.append({"id": "shelf_turnips", "pos": Level.middle(spot.pos + side), "size": 0.82})
			stands.append({"id": "hat_tuesday", "pos": Level.middle(spot.pos + Vector2i(1, 1))})
			world.add_pile(Level.middle(spot.pos + Vector2i(-1, 1)), 40.0, "bloom")
		"The Dead End":
			stands.append({"id": "shovel_snapped", "pos": at + Vector2(0, -Level.TILE)})
			world.things.append({"kind": "jar", "pos": at})
	if spot.role == "last":
		heart = at
		_dome = index
	if spot.role == "token":
		_tin_at[index] = {"id": "tin", "pos": at}
		_tins_of += 1
		stands.append(_tin_at[index])


## Asleep until something hurts one of them.
func _nap(kind: String, at: Vector2) -> void:
	var sleeper: Node2D = _settle(kind, at)
	sleeper.sleep_left = NAP
	_nappers.append(sleeper)


func _settle(kind: String, at: Vector2) -> Node2D:
	var enemy: Node2D = world.spawn(kind, at)
	enemy.worth = WORTH
	return enemy


## A few that roam between the spots, away from the way in and from each other.
func _scatter(spots: Array) -> void:
	if entrance == Vector2.INF:
		return
	var level: RefCounted = world.level
	var dice := RandomNumberGenerator.new()  # of its own: what the world outside still has to roll stays as it was
	dice.seed = hash([level.size, entrance, _of_level("holes")])
	var taken: Array[Vector2i] = []
	for attempt in 3000:
		if taken.size() >= PACKS:
			return
		var tile := Vector2i(dice.randi_range(4, level.size.x - 5), dice.randi_range(4, level.size.y - 5))
		var wing := _wing_at(spots, tile)
		if not ROAMERS.has(wing) or level.blocked(Level.middle(tile), 60.0) or Level.middle(tile).distance_to(entrance) < 11.0 * Level.TILE:
			continue
		if spots.any(func(spot): return spot.room.grow(2).has_point(tile)) or taken.any(func(other): return Vector2(other).distance_to(tile) < 8.0):
			continue
		taken.append(tile)
		for i in ROAMERS[wing].size():
			_settle(ROAMERS[wing][i], level.slide(Level.middle(tile), Vector2.from_angle(TAU * i / 3.0) * 40.0, 20.0))


## Ordinary vermin in the ordinary rooms of a house, one group for each so many tiles: not where a spot wants to be left alone.
func _fill_rooms(folk: Dictionary, each: float) -> void:
	var level: RefCounted = world.level
	var dice := RandomNumberGenerator.new()
	dice.seed = hash([entrance, heart])
	for room: Dictionary in level.rooms:
		if room.way or not folk.has(room.floor) or level.spots.any(func(spot): return spot.room.intersects(room.area)):
			continue
		for i in roundi(room.area.get_area() / each):
			var group: Array = folk[room.floor][dice.randi() % folk[room.floor].size()]
			for attempt in 30:
				var tile := Vector2i(dice.randi_range(room.area.position.x + 1, room.area.end.x - 2), dice.randi_range(room.area.position.y + 1, room.area.end.y - 2))
				var at := Level.middle(tile)
				if level.blocked(at, 40.0) or at.distance_to(entrance) < 9.0 * Level.TILE:
					continue
				for k in group.size():
					_settle(group[k], level.slide(at, Vector2.from_angle(TAU * k / 3.0) * 40.0, 20.0))
				break


## The wing whose spot is nearest.
func _wing_at(spots: Array, tile: Vector2i) -> int:
	var nearest: Dictionary = spots[0]
	for spot: Dictionary in spots:
		if Vector2(spot.pos).distance_to(tile) < Vector2(nearest.pos).distance_to(tile):
			nearest = spot
	return nearest.wing


func _of_level(what: String) -> Array:
	var found = world.level.get(what)
	return found if found is Array else []


func add_hole(tile: Vector2i) -> Dictionary:
	holes.append({"tile": tile, "pos": Level.middle(tile), "state": "quiet", "left": 0.0, "way": Vector2.RIGHT, "mole": null, "fallen": 0, "turn": 0})
	lies.append({"id": "mole_hole", "pos": holes[-1].pos, "size": 1.0})
	return holes[-1]


func run(delta: float) -> void:
	delta *= world.tempo()
	for hole in holes:
		hole.left = maxf(hole.left - delta, 0.0)
		match hole.state:
			"stirs":
				_stir(hole)
			"out":
				if not is_instance_valid(hole.mole):
					hole.state = "quiet"  # a hole must never fall silent, whatever became of its mole
					hole.left = REST
					continue
				var mole: Node2D = hole.mole
				if not mole.alert and mole.position.distance_to(world.player.position) > Level.TILE * 20.0:
					gone(mole)  # too far away to be bothered: nobody sees it go
	if holes.filter(func(hole): return hole.state != "quiet").size() < at_once():
		var ready := holes.filter(func(hole): return hole.state == "quiet" and hole.left <= 0.0 and _notices(hole))
		if not ready.is_empty():
			# Whoever has waited longest, and only then the nearest: or two near holes take turns for ever, and the one he needs never comes.
			ready.sort_custom(func(a, b): return a.turn < b.turn if a.turn != b.turn else a.pos.distance_squared_to(world.player.position) < b.pos.distance_squared_to(world.player.position))
			_turns += 1
			ready[0].turn = _turns
			ready[0].state = "stirs"
			ready[0].left = STIR
			ready[0].way = ready[0].pos.direction_to(world.player.position)
	_run_falls(delta)
	_run_nappers()
	_run_spots()
	if holes.all(func(hole): return hole.fallen == 0 and hole.mole == null) and entrance.distance_to(world.player.position) < 6.0 * Level.TILE:
		_snuffle()


## Before the first one has come he hears that there is somebody behind the wall.
func _snuffle() -> void:
	var nearest: Dictionary = {}
	for hole in holes:
		if nearest.is_empty() or hole.pos.distance_to(entrance) < nearest.pos.distance_to(entrance):
			nearest = hole
	if not nearest.is_empty():
		Sound.every("dig_far", 1.6, nearest.pos)


func _run_spots() -> void:
	for index: int in _tin_at.keys():
		if _tin_at[index].pos.distance_to(world.player.position) < TAKES and world.level.in_sight(_tin_at[index].pos, world.player.position):
			_take_tin(index)


## It is his at once and never lies about, or it could end up where he cannot go.
func _take_tin(index: int) -> void:
	stands.erase(_tin_at[index])
	_tin_at.erase(index)
	done[index] = true
	tins += 1
	for enemy in world.enemies:
		if enemy is Digger and enemy != delve:
			enemy.stats.sense = nose()
	Sound.play("tin_taken", world.player.position)
	world.player.tell("The first of two lunches. They smell it through the wall." if tins == 1 else "The second lunch. The ground trembles.")
	if _tin_at.is_empty() and delve == null and heart != Vector2.INF:
		_wake_her()


func _wake_her() -> void:
	delve = Delve.new()
	delve.setup("delve", world)
	delve.harden(world.threat)
	delve.position = heart
	delve.home = heart
	world.enemies.append(delve)
	world.actors.add_child(delve)


func _run_nappers() -> void:
	if _nappers.is_empty() or _nappers.all(func(sleeper): return is_instance_valid(sleeper) and sleeper.sleep_left > 0.0 and sleeper.hp >= sleeper.stats.hp):
		return
	for sleeper in _nappers:
		if is_instance_valid(sleeper):
			sleeper.sleep_left = 0.0
	_nappers.clear()


func _run_falls(delta: float) -> void:
	for fall in falls.duplicate():
		fall.left -= delta
		fall.shadow.dark = clampf(1.0 - fall.left / ROOF_WAIT, 0.0, 1.0)
		if fall.left <= 0.0:
			falls.erase(fall)
			shadows.erase(fall.shadow)
			_come_down(fall.pos, fall.spot)


## The roof hurts whoever is under it, him as well. Only in the Dome does it leave rubble.
func _come_down(at: Vector2, spot: int) -> void:
	Sound.play("roof_falls", at)
	world.shake = maxf(world.shake, 14.0)
	for i in 4:
		lies.append({"id": "loose_earth%d" % (i % 2), "pos": at + Vector2.from_angle(TAU * i / 4.0 + 0.6) * ROOF * 0.5})
	for enemy in world.enemies.duplicate():
		if enemy.position.distance_to(at) < ROOF and not enemy.under:
			if enemy.is_heavy():
				enemy.hurt(enemy.stats.hp * (Delve.POST_SHARE if enemy == delve else 0.25), Vector2.ZERO)
			else:
				enemy.hurt(enemy.hp / Digger.SHELL * 2.0, Vector2.ZERO)  # through any shell
	if world.player.position.distance_to(at) < ROOF:
		world.player.hurt(ROOF_DAMAGE * Strength.now.fall_damage[world.descended], null, "roof")
	if delve != null and spot == _dome:
		world.level.bury(rubble(at))


## The posts of the Dome.
func is_hers(post: int) -> bool:
	return world.level.posts[post].spot == _dome


## Those she had called are gone again.
func dismiss() -> void:
	for mole in called:
		if is_instance_valid(mole) and mole in world.enemies:
			gone(mole)
	called.clear()


## Two small ones come up at the edge of the Dome, as far from him as it gets. They leave nothing.
func call_two() -> void:
	var spots := []
	for i in 16:
		var at := heart + Vector2.from_angle(TAU * i / 16.0) * 5.6 * Level.TILE
		if not world.level.blocked(at, 26.0):
			spots.append(at)
	spots.sort_custom(func(a, b): return a.distance_squared_to(world.player.position) > b.distance_squared_to(world.player.position))
	for at: Vector2 in spots:
		if called.size() >= HELP:
			return
		if called.any(func(other): return other.home.distance_to(at) < 2.0 * Level.TILE):
			continue
		var mole := Digger.new()
		mole.setup("mole", world)
		mole.stats.sense = nose()
		mole.harden(world.threat)
		mole.position = at
		mole.home = at
		mole.worth = 0.0
		mole.sniff_left = Digger.SNIFF
		mole.alert = true
		mole.last_known = world.player.position
		world.enemies.append(mole)
		world.actors.add_child(mole)
		called.append(mole)


## The tiles of this quarter of the Dome that may be shut for good: not the middle, not where she came through, not round anybody, not
## between the middle and them. And if he could not get out after that, none at all.
func rubble(post: Vector2) -> Array[Vector2i]:
	var level: RefCounted = world.level
	var bodies: Array = [world.player.position]
	for enemy in world.enemies:
		bodies.append(enemy.position)
	var open: Array[PackedVector2Array] = delve.ways.duplicate()
	for body: Vector2 in bodies.filter(func(body): return body.distance_to(heart) < DOME + CLEAR):
		open.append(PackedVector2Array([heart, body]))
	var under: Array[Vector2i] = []
	var middle := Level.tile_of(heart)
	for y in range(middle.y - 8, middle.y + 9):
		for x in range(middle.x - 8, middle.x + 9):
			var tile := Vector2i(x, y)
			var at := Level.middle(tile)
			if level.tile_at(tile) != Level.FLOOR or at.distance_to(heart) < MIDDLE or at.distance_to(heart) > DOME:
				continue
			if absf(angle_difference(heart.angle_to_point(post), heart.angle_to_point(at))) > PI / 4.0:
				continue
			if open.any(func(line): return Geometry2D.get_closest_point_to_segment(at, line[0], line[1]).distance_to(at) < CLEAR):
				continue
			under.append(tile)
	var found := _reach(middle, under)
	if not found.has(Level.tile_of(world.player.position)) or entrance != Vector2.INF and not found.has(Level.tile_of(entrance)):
		return []
	return under


## Every tile somebody could walk to from here if these were shut.
func _reach(from: Vector2i, shut: Array[Vector2i]) -> Dictionary:
	var got := {from: true}
	var todo: Array[Vector2i] = [from]
	for tile in todo:  # it grows while we walk along it
		for side: Vector2i in [Vector2i.LEFT, Vector2i.RIGHT, Vector2i.UP, Vector2i.DOWN]:
			var next := tile + side
			if not got.has(next) and next not in shut and world.level.tile_at(next) == Level.FLOOR:
				got[next] = true
				todo.append(next)
	return got


## She is beaten: daylight, a way out, and one thing he may take along.
func _won() -> void:
	delve = null
	won = true
	for hole in holes:
		if hole.state == "out" and is_instance_valid(hole.mole):
			hole.mole.dive()
		elif hole.state == "stirs":
			hole.state = "quiet"
	for mole in called:
		if is_instance_valid(mole) and mole in world.enemies:
			world.kill(mole)
	called.clear()
	world.blasts.clear()  # what she has thrown falls short
	falls.clear()
	shadows.clear()
	_lay_out("short_cut")


## The way out, and the two things he may choose from: the relic that lies only here, and the trade.
func _lay_out(relic: String) -> void:
	world.big_one_fell()
	var out := heart + Vector2(-1, -1).normalized() * 130.0
	if world.level.straight and not world.level.way_out.is_empty():
		out = world.level.way_out.pos
		world.level.way_out.open = true
		world.view.way_out_opens()
	world.things.append({"kind": "door", "pos": out, "to": "out", "open": true})
	var name: String = Content.FOUND[relic].name
	var has: bool = relic in world.player.found
	wares = _wares(3)
	prizes.assign([
		{"id": "mulch" if has else relic, "title": "Take a jar of mulch" if has else "Take " + name, "text": ("You have %s already. %d mulch instead" % [name, world.SPARE] if has else Content.FOUND[relic].text) + "\nYou may have this or the trade. Not both."},
		{"id": "trade", "title": "Trade a growth", "text": ""}])
	for i in prizes.size():
		prizes[i].merge({"kind": "prize", "pos": heart + Vector2(1, 1).normalized() * 45.0 + Vector2(1, -1).normalized() * 110.0 * (i - 0.5)})  # clear of the door, and of any rubble
		stands.append({"id": "relic_" + relic if prizes[i].id == relic else prizes[i].id, "pos": prizes[i].pos})


## What lies ready for the trade: first whatever can go up all the way and is not at its top yet, then what would go above it, then the rest.
func _wares(many: int) -> Array:
	var shelves: Dictionary = world.progress.UPGRADES
	var player: Node2D = world.player
	var all: Array = shelves.keys().filter(func(id): return player.lift(id) > 0)
	var whole := all.filter(func(id): return player.lift(id) == Content.LEVELS_UP)
	var low := whole.filter(func(id): return player.perk(id) < shelves[id].levels)
	var high := all.filter(func(id): return id not in low)
	var picked := []
	var own: RandomNumberGenerator = world.dice("wares " + str(world.progress.strata))  # a seed has its wares, too
	for list: Array in [low, high]:
		while picked.size() < many and not list.is_empty():
			picked.append(list.pop_at(own.randi() % list.size()))
	return picked


func _ware(id: String) -> Dictionary:
	var player: Node2D = world.player
	var up: int = player.lift(id)
	var more := roundi(player.bench(id, up) - player.bench(id))
	var says: String = Content.LENT_ONE[id] if more == 1 and Content.LENT_ONE.has(id) else Content.LENT[id]
	return {"id": id, "name": world.progress.UPGRADES[id].name, "up": Content.levels_up(up), "text": says % more if "%d" in says else says}


## What the trade says before it is opened: he may have nothing that anybody wants.
func _trade_says() -> String:
	var gives: Array = world.player.to_give()
	if gives.is_empty():
		return "You have nothing to give. Nothing grows on you"
	if gives.all(func(one): return one.used):
		return "You have nothing to give. That mold is used up"
	return "Give one tier of a growth\nGet a ware from the Potting Bench, %s for this run.\nYou see all of it first, and may still say no." % Content.levels_up(Content.LEVELS_UP)


## One at a time, until he carries something they can smell through a wall.
func at_once() -> int:
	if won or delve != null and (not delve.at_home or delve.has_him()):
		return 0  # while she is about, nobody else dares
	return 1 if tins == 0 else 2


## Nobody near him is about to strike, and nothing is about to come down: time to read.
func time_to_read() -> bool:
	return world.blasts.is_empty() and not world.enemies.any(func(enemy): return (enemy.windup_left > 0.0 or enemy.rush_left > 0.0) and enemy.position.distance_to(world.player.position) < NEAR_HIM)


## Whether somebody who is about to strike has to let others go first.
func must_wait(_enemy: Node2D) -> bool:
	return false


## How far a mole smells before it is after him: then it is half as far again, and that is as far as its hole smells.
func nose() -> float:
	return SMELL * smell() / 1.5


func smell() -> float:
	return TIN_SMELL[mini(tins, TIN_SMELL.size() - 1)]


func _notices(hole: Dictionary) -> bool:
	var player: Node2D = world.player
	if player.seed_left > 0.0 or player.mourned_left > 0.0 or player.looks_dead() and "rooted" in player.synergies:
		return false
	if player.position.distance_to(entrance) < DOORSTEP:
		return false
	return hole.pos.distance_to(player.position) <= SMELL * smell()  # Nightshade or not, see digger.gd


func _stir(hole: Dictionary) -> void:
	hole.way = hole.pos.direction_to(world.player.position)
	if not _notices(hole):
		hole.state = "quiet"
		hole.left = 1.0
		return
	Sound.every("dig_far", 0.35, hole.pos)
	if hole.left > 0.0:
		return
	hole.state = "out"
	hole.mole = send(hole)


func send(hole: Dictionary) -> Node2D:
	var mole := Digger.new()
	mole.setup("mole", world)
	mole.stats.sense = nose()
	mole.harden(world.threat)
	mole.position = hole.pos
	mole.home = hole.pos
	mole.hole = hole
	mole.worth = WORTH if hole.fallen < FEEDS else 0.0
	mole.sniff_left = Digger.SNIFF  # one sees it come up and look for you
	mole.way = hole.way
	mole.alert = true
	mole.last_known = world.player.position
	world.enemies.append(mole)
	world.actors.add_child(mole)
	Sound.play("mole_notice", hole.pos)
	return mole


## One went back down, nobody has beaten it.
func gone(mole: Node2D) -> void:
	_free(mole, REST_STUCK)
	world.enemies.erase(mole)
	mole.queue_free()


## Whether blows take nothing from this one, and only move it. What they do instead is up to bounced().
func spares(_enemy: Node2D) -> bool:
	return false


func bounced(_enemy: Node2D, _way: Vector2) -> void:
	pass


## What opens the end, for hud.gd: {id: "tin", "weight" or "cord", has, of}. Empty once it is over.
func needs() -> Dictionary:
	return {} if won else {"id": "tin", "has": tins, "of": _tins_of}


## At so much in the jar something changes in here: hud.gd marks it there, with heft() beside it. Empty: his weight means nothing.
func marks() -> Array[float]:
	return []


func heft() -> String:
	return ""


## world.gd tells of everybody who dies in here.
func fell(enemy: Node2D) -> void:
	if delve != null and enemy == delve:
		_won()
	elif enemy is Digger and not enemy.hole.is_empty():
		enemy.hole.fallen += 1
		_free(enemy, REST)


func _free(mole: Node2D, rest: float) -> void:
	if mole.hole.is_empty():
		return
	mole.hole.mole = null
	mole.hole.state = "quiet"
	mole.hole.left = rest


## Somebody went right through it.
func post_falls(index: int) -> void:
	var post: Dictionary = world.level.posts[index]
	world.level.break_post(index)
	world.shake = maxf(world.shake, 9.0)
	Sound.play("post_cracks", post.pos)
	shadows.append({"pos": post.pos, "radius": ROOF, "dark": 0.0})
	falls.append({"pos": post.pos, "left": ROOF_WAIT, "shadow": shadows[-1], "spot": post.spot})
	done[post.spot] = true


## Nobody who is awake is near enough to come through the door after you.
func is_quiet() -> bool:
	return world.enemies.all(func(enemy): return not enemy.alert or enemy.position.distance_to(world.player.position) > QUIET)


## You go out.
func left() -> void:
	for hole in holes:
		if hole.state == "stirs":
			hole.state = "quiet"


## You are back: whoever still lives has gone home meanwhile and is well again.
func back() -> void:
	for enemy in world.enemies.duplicate():
		if enemy is Digger and not enemy.hole.is_empty():
			gone(enemy)
			continue
		for what: String in ["windup_left", "rush_left", "recover_left", "sleep_left", "unseen", "search_left", "lured_left", "slow_left", "burn_left", "bleed_left", "poison_left", "venom"]:
			enemy.set(what, 0.0)
		for what: String in ["alert", "dazed", "under"]:
			enemy.set(what, false)
		enemy.push = Vector2.ZERO
		enemy.hp = enemy.stats.hp
		enemy.position = enemy.home
		if enemy == delve:
			enemy.settle()
	for sleeper in _nappers:
		if is_instance_valid(sleeper):
			sleeper.sleep_left = NAP  # they never noticed that you were away


## The nearest prize within his reach.
func usable() -> Dictionary:
	var best := {}
	for prize in prizes:
		var far: float = prize.pos.distance_to(world.player.position)
		if far < REACH and (best.is_empty() or far < best.pos.distance_to(world.player.position)):
			best = prize
	if best.get("id") == "trade":
		best.text = _trade_says()
	return best


func use(thing: Dictionary) -> void:
	if thing not in prizes:
		return
	var player: Node2D = world.player
	if thing.id == "trade":
		var gives: Array = player.to_give()
		if gives.all(func(one): return one.used):
			Sound.play("menu_refused")
			player.tell("You have nothing to give.")
		else:
			world.trading = {"growths": gives, "wares": wares.map(_ware)}
		return
	if thing.id == "mulch":
		world.add_pile(thing.pos, world.SPARE, "bloom")
		player.tell("A jar of mulch. Somebody has labelled it \"ham\".")
	else:
		player.found.append(thing.id)
		Ledger.add("found_" + thing.id)
		player.tell("%s: %s" % [Content.FOUND[thing.id].name, Content.FOUND[thing.id].text])
	Sound.play("relic_taken", player.position)
	taken(thing.id)


## He has chosen, and the other one crumbles.
func taken(id: String) -> void:
	if not world.visit.is_empty():
		world.visit.prize = id
	if not world.cellar.is_empty():
		world.cellar.done = true
	for prize in prizes:
		for stand in stands.duplicate():
			if stand.pos == prize.pos:
				stands.erase(stand)
	prizes.clear()
