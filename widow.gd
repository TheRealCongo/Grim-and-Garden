extends "res://tactics.gd"
## The Weeping Bramble Widow. She shoots thorns you can bat back, strings wires, leaps, and lays cradles that hatch.
## Only a thorn of her own tears the veil; until then the shovel does little. Lie down and she comes to weep over you.
## Run from her or spray her from afar, and she leaps. Where she lands she bristles, and thorns fly out all round;
## with her thorns spent, her veil hangs open for a moment.

const VEIL := 0.28  # share of damage that gets through the veil
const TORN_TIME := 2.3
const LEAP_TIME := 0.8
const LEAP_REACH := 130.0
const WEEP_TIME := 2.6
const HATCH_TIME := 7.0
const AGAIN_TIME := 0.5  # between the first volley and the second
const CUT := 0.5  # every other leap goes where you will be in so many seconds
const BRISTLE_TIME := 0.55
const BRISTLE := 0.25  # share of her damage in each of those thorns
const SPENT_TIME := 1.9
const VOLLEY := 0.42  # and in each thorn of a volley
const FAR := 330.0

var awake := false
var buried := false  # in the air
var broken := false  # second phase
var mode := "rest"
var clock := 1.6
var turn := 0
var torn_left := 0.0  # the veil is open
var _leaps := 0
var _cuts := false
var _volleys := 0


func _physics_process(delta: float) -> void:
	if world.over != "" or not awake or not _tick(delta):
		return
	torn_left = maxf(torn_left - delta, 0.0)
	dazed = torn_left > 0.0
	if not broken and hp <= stats.hp * 0.5:
		broken = true
		world.shake = 14.0
		world.player.tell("She tears off her ring. The cradles begin to rock!")
		_lay_cradles(3)
	_watch(delta)
	delta *= world.tempo()
	var mourning := not alert
	clock -= delta
	match mode:
		"rest":
			if torn_left > 0.0:
				clock = maxf(clock, 0.3)
			elif mourning:
				_switch("weep", WEEP_TIME)
			else:
				_circle(delta)
				if clock <= 0.0:
					_choose()
		"weep":  # she walks up, cries over the corpse, and then wraps it
			if not mourning:
				_switch("rest", 0.9)
			elif position.distance_to(last_known) > stats.reach * 0.8:
				_walk(last_known, stats.speed * 0.8, delta)
				clock = WEEP_TIME
			else:
				windup_left = maxf(clock, 0.01) if clock < stats.windup else 0.0
				if clock <= 0.0:
					windup_left = 0.0
					_act("slam")
					_strike()
					_switch("rest", 1.2)
		"aim":
			windup_left = maxf(clock, 0.01)
			rush_direction = position.direction_to(_ahead(0.0 if _volleys == 2 or not broken else 0.7 * position.distance_to(last_known) / world.DART_SPEED))
			if clock <= 0.0:
				windup_left = 0.0
				_act("throw")
				_volley()
				_volleys -= 1
				if _volleys > 0:
					_switch("aim", AGAIN_TIME)
				else:
					_switch("rest", 1.1 if not broken else 0.8)
		"leap":
			position = world.level.slide(position, position.move_toward(target, 620.0 * delta) - position, _girth())
			if clock <= 0.0:
				buried = false
				Sound.play("widow_land", position)
				_act("slam")
				_leaps -= 1
				if _leaps > 0:
					_leap()
				else:
					_switch("bristle", BRISTLE_TIME)
		"bristle":
			windup_left = maxf(clock, 0.01)
			if clock <= 0.0:
				windup_left = 0.0
				_act("throw")
				Sound.play("widow_volley", position)
				var count := 11 if broken else 8
				for i in count:
					world.shoot(position, Vector2.from_angle(position.angle_to_point(last_known) + TAU * i / count), stats.damage * BRISTLE, self, kind)
				torn_left = SPENT_TIME
				_switch("rest", SPENT_TIME)


## Keeps her distance and walks round you.
func _circle(delta: float) -> void:
	var away := last_known.direction_to(position)
	var wanted := last_known + away.rotated(0.5) * 260.0
	if world.level.blocked(wanted, 24.0):
		wanted = world.level.places[1].pos
	_walk(wanted, stats.speed, delta)


func _choose() -> void:
	turn += 1
	var distant: bool = position.distance_to(last_known) > FAR or world.player.spraying
	var room: bool = turn > 2 and (world.cocoons.size() < 4 if broken else world.wires.size() < 7)
	match _pick({"aim": 5.0, "leap": 4.0 if distant else 2.0, "lay": 1.0 if room else 0.0}):
		"aim":
			_volleys = 2
			_hint("Her veil swallows your blows: hit her thorns back at her to tear it")
			_switch("aim", stats.windup)
		"leap":
			_leaps = 3 if broken else 1
			_leap()
		"lay":
			if broken:
				_lay_cradles(2)
			else:
				_string_wires()
			_act("throw")
			_switch("rest", 0.7)


func _volley() -> void:
	Sound.play("widow_volley", position)
	var count := 9 if broken else 5
	for i in count:
		world.shoot(position, rush_direction.rotated((i - (count - 1) / 2.0) * 0.2), stats.damage * VOLLEY, self, kind)


func _leap() -> void:
	buried = true
	_cuts = not _cuts
	target = _ahead(CUT) if _cuts and alert else last_known
	world.add_blast(target, LEAP_REACH, LEAP_TIME, stats.damage, kind)
	_switch("leap", LEAP_TIME)


func _string_wires() -> void:
	Sound.play("widow_wires", position)
	for i in 3:
		var middle: Vector2 = last_known + Vector2.from_angle(world.rng.randf() * TAU) * world.rng.randf_range(90, 200)
		var side := Vector2.from_angle(world.rng.randf() * TAU) * 110.0
		if not world.level.blocked(middle, 20.0):
			world.wires.append({"a": middle - side, "b": middle + side})


func _lay_cradles(count: int) -> void:
	Sound.play("widow_cradles", position)
	for i in count:
		var at: Vector2 = world.level.slide(world.level.places[1].pos, Vector2.from_angle(world.rng.randf() * TAU) * world.rng.randf_range(120, 330), 20.0)
		world.cocoons.append({"pos": at, "fuse": -1.0, "hatch": HATCH_TIME + i * 0.8})


## A thorn batted back into her: the veil tears and she reels.
func pierce() -> void:
	Sound.play("widow_veil_torn", position)
	torn_left = TORN_TIME
	opened = true
	windup_left = 0.0
	if mode in ["aim", "weep", "bristle"]:
		_switch("rest", TORN_TIME)
	world.shake = 10.0


func _act(move: String) -> void:
	act = move
	act_left = ACT_TIME


func _switch(new_mode: String, time: float) -> void:
	mode = new_mode
	clock = time
	Sound.mode(self)


func daze(_time: float) -> void:
	pass


func hurt(amount: float, knock: Vector2, shovel := false) -> void:
	if not buried and awake:
		super.hurt(amount * (1.0 if torn_left > 0.0 else VEIL), knock, shovel)
