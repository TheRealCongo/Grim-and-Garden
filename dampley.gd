extends "res://tactics.gd"
## Lord Dampley, a dressing gown with nobody in it. He rings for his tea, and whoever stands on the mat when that door opens is the tea: you, and
## he sits down with it and is wide open, or a servant, and then he throws it at you. Between two bells he has a warming pan and pulls the
## carpet away. Below half he no longer waits for the door.

const Level := preload("res://level.gd")

const REACHES := 1.0  # for the bell rope: it comes down, he has it, he pulls. Door and mat light up at the pull, with the bell
const TUGS := 0.6  # so far into it his arm goes down with the rope, see art_source/dungeon/dampley_model.py
const RINGS := [4.4, 4.0]  # until the door opens, in his first and second half: time to walk to the furthest from any corner
const FIRST_RINGS := 5.6  # until somebody has poured once: time to read what to do, and to walk
const RINGS_EVERY := 9.0
const ON_MAT := 1.1 * Level.TILE
const TEA := 25.0
const TEAS := 3  # in one line
const COATS := 2
const SITS := 4.0
const SHARE := 0.15
const SHARES := 4  # after that he only sits down
const PAUSE := 0.8
const PAN_TIME := 0.9
const PAN_REACH := 92.0
const PAN_AHEAD := 74.0
const PAN_NEAR := 175.0
const LID := 1.8
const EMBERS := 3.0
const EMBER := 24.0
const EMBER_HARM := 12.0  # each second
const EMBER_FAN := 0.6  # radians between two stripes
const EMBERS_LONG := 4  # in each stripe
const FOLD := 0.9
const PULL_TIME := 0.4
const PULL_FAR := 4.0 * Level.TILE
const PULL_HARM := 14.0
const STRIP := 1.0 * Level.TILE  # to each side of its middle
const NOBODY := 1.5

var awake := false
var _out := 0.0  # since he left the bedroom
var broken := false
var mode := "rest"
var clock := PAUSE
var bell := {}  # {mat, left}: rung, and the door not open yet
var shares := 0
var _poured := false  # you have been the tea once, so you know
var _asked := 0.0  # seconds since he first rang, as long as you do not
var strip := -1  # the carpet he has hold of, by the number of its mat
var _since_bell := INF
var _last := -1
var _next_pan := false
var _pulled := false
var _coats: Array = []


func setup(new_kind: String, new_world: Node2D) -> void:
	super(new_kind, new_world)
	title = "Lord Dampley"
	grown = 1.6


func _meet() -> Vector2:
	return world.dungeon.meet()


func _mat(index: int) -> Vector2:
	return Level.middle(world.level.mats[index].tile)


## From the threshold nobody wears him down.
func hurt(amount: float, knock: Vector2, shovel := false) -> void:
	if _out <= 0.0 or not awake:
		super(amount, knock, shovel)


## He has gone: next time his lordship is well again and has not rung.
func settle() -> void:
	awake = false
	broken = false
	mode = "rest"
	clock = PAUSE
	hp = stats.hp
	shares = 0
	strip = -1
	_since_bell = INF
	_last = -1
	_next_pan = false
	dazed = false
	alert = false
	windup_left = 0.0
	clear_away()
	home = world.dungeon.before_bed()
	position = home


## Bells, tea, embers and the coats that brought it.
func clear_away() -> void:
	bell = {}
	for mat: Dictionary in world.level.mats:
		for what: String in ["rings", "lit", "open"]:
			mat.erase(what)
	for list: Array in [world.blasts, world.clouds]:
		for thing: Dictionary in list.duplicate():
			if thing.get("by") == kind:
				list.erase(thing)
	for coat in _coats:
		if is_instance_valid(coat) and coat in world.enemies:
			world.enemies.erase(coat)
			coat.queue_free()
	_coats.clear()


func _physics_process(delta: float) -> void:
	if world.over != "" or not _tick(delta):
		return
	delta *= world.tempo()
	_out = 0.0 if world.dungeon.in_bedroom() else _out + delta
	if _out > 0.0:  # he stands and waits
		if awake and _out >= world.dungeon.STAYS_OUT:
			Sound.play("curtains_shut", position)
			settle()
		return
	if not awake:
		awake = true
		clock = PAUSE
		Sound.play("curtains_open", position)
	_watch(delta)
	_since_bell += delta
	_asked += delta if _asked > 0.0 else 0.0
	_run_bell(delta)
	if hp <= 0.0:
		return
	if not broken and hp <= stats.hp * 0.5 and mode == "rest":
		broken = true
		_begin("nobody", NOBODY)
		Sound.play("dampley_nobody", position)
		world.player.tell("He looks down his own collar. \"Perkins! Where am I?\"")
	clock -= delta
	windup_left = maxf(clock, 0.01) if mode in ["reach", "pan", "fold"] else 0.0
	if mode == "reach" and clock <= REACHES - TUGS and clock + delta > REACHES - TUGS:
		Sound.play("rope_pulled", position)
	match mode:
		"rest":
			rush_direction = position.direction_to(last_known)
			if position.distance_to(last_known) > PAN_AHEAD + 20.0:
				_walk(last_known, stats.speed, delta)
		"pull":
			_pull(delta)
	if clock > 0.0:
		return
	match mode:
		"rest":
			_choose()
		"reach":
			_ring()
			_begin("waits" if not broken else "rest", rings_for() if not broken else PAUSE)
		"pan":
			_embers()
			world.shake = maxf(world.shake, 9.0)
			Sound.play("dampley_pan", position)
			Sound.play("dampley_lid", position, 1.0, 0.3)  # now hit him
			act = "attack"
			act_left = ACT_TIME
			_begin("lid", LID)
		"fold":
			_pulled = _on_strip(strip) and world.player.dash_left <= 0.0
			if _pulled:
				world.player.let_go()
				world.player.hurt(PULL_HARM * _harder(), null, kind, "carpet")
			Sound.play("dampley_carpet", position)
			_begin("pull", PULL_TIME)
		"pull":
			strip = -1
			_next_pan = _pulled
			_begin("rest", 0.1 if _pulled else PAUSE)
		_:
			dazed = false
			_begin("rest", PAUSE)


func _begin(what: String, time: float) -> void:
	mode = what
	clock = time
	stats.windup = maxf(time, 0.1)


## First of all he rings, so that one sees the rule. Whoever plays dead is smelt by nobody, so he rings.
func _choose() -> void:
	var may_ring: bool = bell.is_empty() and _since_bell >= RINGS_EVERY
	var gap := position.distance_to(last_known)
	if not alert:
		if may_ring:
			_reach()
		else:
			_begin("rest", PAUSE)
	elif _next_pan and gap < PAN_NEAR * 1.5:
		_pan()
	elif may_ring:
		_reach()
	elif gap < PAN_NEAR and last_move != "pan":
		_pan()
	elif last_move != "carpet" and _strip_under() >= 0:
		last_move = "carpet"
		strip = _strip_under()
		_begin("fold", FOLD)
		Sound.play("dampley_carpet_windup", position)
	elif gap < PAN_NEAR:
		_pan()
	else:
		last_move = ""
		_begin("rest", 0.3)


# ---------------------------------------------------------------- the bell

func _reach() -> void:
	last_move = "bell"
	var others: Array = range(world.level.mats.size()).filter(func(i): return i != _last)
	others.sort_custom(func(a, b): return _mat(a).distance_to(last_known) < _mat(b).distance_to(last_known))
	_last = others[world.rng.randi_range(1, others.size() - 1)]  # never the one you stand on already
	if not _poured:  # and until you know how, one of the two in plain sight, not one behind the wall that is cut low
		var plain := range(world.level.mats.size()).filter(func(i): return world.level.is_seen_at_once(world.level.mats[i].wall))
		plain.sort_custom(func(a, b): return _mat(a).distance_to(last_known) > _mat(b).distance_to(last_known))
		_last = plain[0]
	_since_bell = 0.0
	_begin("reach", REACHES)


func _ring() -> void:
	_asked = maxf(_asked, 0.01)
	bell = {"mat": _last, "left": rings_for()}
	world.level.mats[_last].lit = true
	world.level.mats[_last].rings = true
	Sound.play("bell_calls_%d" % world.dungeon.TONES[world.level.mats[_last].colour], _mat(_last))


func rings_for() -> float:
	return RINGS[int(broken)] if _poured else FIRST_RINGS


func _run_bell(delta: float) -> void:
	if bell.is_empty():
		return
	bell.left -= delta
	if not _poured and _asked >= world.dungeon.WORDS_AFTER and bell.left > 2.0 and world.dungeon.time_to_read():
		_asked = 0.01
		world.player.tell("Quick, stand on the shining mat!")
	if bell.left > 0.0:
		return
	var at := _mat(bell.mat)
	var mat: Dictionary = world.level.mats[bell.mat]
	mat.erase("rings")
	mat.erase("lit")
	bell = {}
	Sound.play("staff_door_opens", at)
	if world.player.position.distance_to(at) < ON_MAT:
		_has_tea()
	else:
		_is_served(at)


## "At last." He sits down and holds out his cup, and you tip it where his lap would be.
func _has_tea() -> void:
	for blast in world.blasts.duplicate():  # what he was about to do, he does not
		if blast.by == kind:
			world.blasts.erase(blast)
	strip = -1
	_next_pan = false
	dazed = true
	windup_left = 0.0
	_begin("sits", SITS)
	Sound.stop("dampley_pan_windup")
	Sound.stop("dampley_carpet_windup")
	Sound.play("tea_in_lap")  # without a place: you stand at the door, and it says that he can be hit now
	_poured = true
	world.player.tell("\"At last.\" You tip it into his lap. \"You are not Perkins.\"")
	if shares < SHARES:
		shares += 1
		hurt(stats.hp * SHARE, Vector2.ZERO)


## A coat was there first, and his lordship throws what it has brought.
func _is_served(at: Vector2) -> void:
	_coats = _coats.filter(func(coat): return is_instance_valid(coat) and coat in world.enemies)
	if _coats.size() < COATS:
		var coat: Node2D = world.spawn("tailcoat", world.level.slide(at, at.direction_to(_meet()) * 20.0, 19.0))
		coat.worth = 0.0
		coat.recover_left = 0.8
		_coats.append(coat)
	if not alert:
		return
	Sound.play("teapot_attack", position)
	for i in TEAS:
		world.add_blast(world.level.slide(last_known, position.direction_to(last_known) * 100.0 * i, 8.0), 58.0, 0.8 + 0.2 * i, TEA * _harder(), kind)
		world.blasts[-1].tea = true


# ---------------------------------------------------------------- the pan and the carpet

func _pan() -> void:
	last_move = "pan"
	_next_pan = false
	rush_direction = position.direction_to(last_known)
	_begin("pan", PAN_TIME)
	world.add_blast(position + rush_direction * PAN_AHEAD, PAN_REACH, PAN_TIME, stats.damage, kind)
	Sound.play("dampley_pan_windup", position)


## Three stripes of them, and room between.
func _embers() -> void:
	for side in 3:
		var way := rush_direction.rotated((side - 1) * EMBER_FAN)
		for i in EMBERS_LONG:
			var at := position + way * (PAN_AHEAD + PAN_REACH * 0.6 + i * EMBER * 2.0)
			if world.level.blocked(at, 4.0):
				break
			world.clouds.append({"pos": at, "radius": EMBER, "left": EMBERS, "dps": EMBER_HARM * _harder(), "hurts": "player", "by": kind, "what": "pan", "embers": true})


## All his blows are shares of the same number, so that the world and its threat count for each.
func _harder() -> float:
	return stats.damage / 44.0


## Two tiles wide, from where the carpets meet to a mat.
func _on_strip(index: int) -> bool:
	if index < 0:
		return false
	var out := Vector2(world.level.mats[index].wall)
	var from: Vector2 = world.player.position - _meet()
	return from.dot(out) > 0.0 and from.dot(out) < _meet().distance_to(_mat(index)) + Level.TILE * 0.5 and absf(from.dot(out.orthogonal())) < STRIP


## The one under you. As long as he waits for his tea he pulls none.
func _strip_under() -> int:
	if world.player.lying or (not broken and not bell.is_empty()):
		return -1
	for i in world.level.mats.size():
		if _on_strip(i):
			return i
	return -1


## Whoever stood on it slides along with it, to where the carpets meet.
func _pull(delta: float) -> void:
	if _pulled and world.player.dash_left <= 0.0:
		var way := -Vector2(world.level.mats[strip].wall)
		world.player.position = world.level.slide(world.player.position, way * PULL_FAR / PULL_TIME * delta, world.player.RADIUS)


# Neither rake nor gourd nor lullaby moves him.
func hold(_time: float) -> void:
	pass


func daze(_time: float) -> void:
	pass


func doze(_time: float) -> void:
	pass


func shove(_way: Vector2, _far: float) -> void:
	pass


func drag(_to: Vector2, _far: float) -> void:
	pass


func lure(_to: Vector2, _time: float) -> bool:
	return false


func lie_flat(_down: bool) -> void:
	pass
