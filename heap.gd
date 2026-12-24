extends RefCounted
## What only happens in the Heap: mulch left lying gets up, the Dinner Party, and the Grandfather Clock.

const Sound := preload("res://sound.gd")

const REST := 9.0  # mulch you have seen lies still this long ...
const WRIGGLE := 2.5  # ... then wriggles this long, and then it gets up. Scoop it, or flatten it with the shovel.
const LEAST := 5.0  # less than this never gets up
const LEFT := 0.6  # share of its mulch a heapling leaves, so that it ends some day
const CROWD := 5  # no more get up while so many are about
const SEEN := 700.0

const EAT_REACH := 82.0
const EAT_TIME := 0.8
const HOST_WARN := 1.0
const HOST_LOOK := 1.3
const HOST_DAMAGE := 28.0

const CLOCK_TIME := 18.0  # from the first weight to the last
const SWING_TIME := 2.8  # there and back
const BOB := 34.0  # how wide the blade at the end of a pendulum is, from its middle
const BOB_DAMAGE := 26.0

var world: Node2D
var tables: Array[Dictionary] = []  # {pos, eaten}: eaten runs from 0 to 1
var host := "eats"  # "eats", "warn" or "looks"
var host_left := 3.0
var pendulums: Array[Dictionary] = []  # {a, b, phase, place}: they swing from a to b and back
var weights: Array[Dictionary] = []  # {pos, wound}
var clock_left := 0.0  # above 0 once the first weight is wound
var _caught := false
var _told := false


func _init(new_world: Node2D) -> void:
	world = new_world


func run(delta: float) -> void:
	_run_piles(delta)
	if world.here < 0:
		return
	for pendulum in pendulums:
		if pendulum.place == world.here and world.level.places[world.here].state == "" and world.player.seed_left <= 0.0 \
				and bob(pendulum).distance_to(world.player.position) < BOB + world.player.RADIUS * 0.6:
			world.player.hurt(BOB_DAMAGE, null, "pendulum")
	var place: Dictionary = world.level.places[world.here]
	if place.type == "banquet" and place.state == "":
		_run_dinner(place, delta)
	elif place.type == "pendulum" and place.state == "":
		_run_clock(place, delta)


# ---------------------------------------------------------------- mulch does not lie still

## While the Count is still at his first course, he wants it for himself.
func _run_piles(delta: float) -> void:
	if world.boss != null and world.boss.awake and not world.boss.broken:
		return
	for pile in world.piles.duplicate():
		if pile.amount < LEAST:
			continue
		if not is_wriggling(pile) and (pile.pos.distance_to(world.player.position) > SEEN or not world.level.in_sight(world.player.position, pile.pos)):
			continue
		pile.lain = pile.get("lain", 0.0) + delta
		if is_wriggling(pile) and not _told:
			_told = true
			world.player.tell("That mulch moved. Scoop it up, or hit it until it lies still.")
		if pile.lain >= REST + WRIGGLE:
			if world.enemies.filter(func(enemy): return enemy.kind == "heapling" and enemy.position.distance_to(pile.pos) < SEEN).size() < CROWD:
				get_up(pile)
			else:
				pile.lain = REST


func is_wriggling(pile: Dictionary) -> bool:
	return pile.get("lain", 0.0) >= REST


func get_up(pile: Dictionary) -> void:
	world.piles.erase(pile)
	Sound.play("heapling_rise", pile.pos)
	var at: Vector2 = pile.pos  # the Count may have sucked it halfway through a bank
	if world.level.blocked(at, 10.0):
		at = world.level.middle(world.level.footing(at))
		if world.level.blocked(at, 10.0):  # too deep: gone
			return
	var heapling: Node2D = world.spawn("heapling", at)
	heapling.stats.family = pile.family
	heapling.stats.mulch = pile.amount * LEFT
	heapling.act = "rise"
	heapling.act_left = heapling.ACT_TIME
	heapling.recover_left = 0.6


## What the shovel meets here. `in_swing` tells whether it reaches a spot.
func struck(in_swing: Callable) -> void:
	for pile in world.piles:
		if is_wriggling(pile) and in_swing.call(pile.pos, 16.0):
			pile.lain = 0.0
	for weight in weights:
		if not weight.wound and in_swing.call(weight.pos, 20.0) and world.here >= 0 and world.level.places[world.here].state == "":
			weight.wound = true
			Sound.play("weight_wound", weight.pos)
			world.shake = maxf(world.shake, 5.0)
			if clock_left <= 0.0:
				clock_left = CLOCK_TIME
				world.player.tell("The clock begins to run. Wind the other weights before it strikes!")


# ---------------------------------------------------------------- the Dinner Party

## Clear every plate while the host chews, and be a dead guest when he looks up.
func _run_dinner(place: Dictionary, delta: float) -> void:
	host_left -= delta
	if host_left <= 0.0:
		match host:
			"eats": _host("warn", HOST_WARN)
			"warn":
				_caught = false
				_host("looks", HOST_LOOK)
			"looks": _host("eats", world.rng.randf_range(2.2, 4.6))
	var player: Node2D = world.player
	if player.seed_left > 0.0:
		return
	if host == "looks" and not _caught and not player.lying:
		_caught = true
		Sound.play("host_catches", place.pos)
		player.tell("\"You are not on the list.\"")
		player.hurt(HOST_DAMAGE, null, "host")
		var chair: Dictionary = tables[world.rng.randi() % tables.size()]
		var guest: Node2D = world.spawn("heapling", world.level.slide(chair.pos, chair.pos.direction_to(place.pos) * 50.0, 16.0))
		guest.alert = true
		guest.last_known = player.position
	if player.lying:
		return
	for table in tables:
		if table.eaten < 1.0 and table.pos.distance_to(player.position) < EAT_REACH:
			table.eaten = minf(table.eaten + delta / EAT_TIME, 1.0)
			if table.eaten == 1.0:
				Sound.play("plate_cleared", table.pos)
				var left := tables.filter(func(other): return other.eaten < 1.0).size()
				if left > 0:
					player.tell("You clear the plate. %d to go." % left)
				else:
					place.state = "up"
					host = "eats"
					world.shake = 6.0
					player.tell("Every plate is clean. The host is deeply moved. Take one.")


func _host(what: String, time: float) -> void:
	host = what
	host_left = time


# ---------------------------------------------------------------- the Grandfather Clock

func _run_clock(place: Dictionary, delta: float) -> void:
	if weights.all(func(weight): return weight.wound):
		place.state = "up"
		clock_left = 0.0
		world.shake = 8.0
		Sound.play("clock_strike", place.pos)
		world.player.tell("The clock stops. For once you are on time. Take one.")
	elif clock_left > 0.0:
		clock_left -= delta
		if clock_left <= 0.0:
			world.shake = 10.0
			Sound.play("clock_strike", place.pos)
			world.player.tell("It strikes thirteen. The weights run down. So will you.")
			for weight in weights:
				weight.wound = false
			for side in [-1.0, 1.0]:
				var coat: Node2D = world.spawn("tailcoat", world.level.slide(place.pos, Vector2(side * 200.0, 60.0), 20.0))
				coat.alert = true
				coat.last_known = world.player.position


## Where the end of a pendulum is `later` seconds from now. Beaten, they all hang still at their far end.
func bob(pendulum: Dictionary, later := 0.0) -> Vector2:
	if world.level.places[pendulum.place].state != "":
		return pendulum.b
	return pendulum.a.lerp(pendulum.b, 0.5 - 0.5 * cos(TAU * ((world.time + later) / SWING_TIME + pendulum.phase)))
