extends "res://tactics.gd"
## Duke Rutabaga. First he charges in his wheelbarrow and throws turnip bombs; at half health it breaks and he burrows.
## Below ground he comes in chains of up to three bursts, each after its own fashion, and after the last one he is stuck:
## that is the time to hit him. He hunts by sight: play dead and he misses you, but only once in the same spot.

const BOMB_DAMAGE := 23.0
const BOMB_REACH := 66.0
const NEAR := 150.0
const FAR := 330.0
const SPIN_TIME := 0.7
const SPIN_REACH := 155.0
const WHIP_TIME := 0.55  # to turn the barrow round for a second run

const DIVE_SPEED := 280.0  # the heap gathers speed,
const DIVE_SPRINT := 520.0  # up to this
const DIVE_TIME := 1.4
const DIVE_LEAST := 0.5  # between two blows there is always time for a dash
const HOP_TIME := 0.35  # up for a moment, and down again
const HASTE := 0.85  # each burst of a chain comes this much quicker
const RISE_WARNING := 0.65
const RISE_LEAST := 0.48  # however much he hurries
const RISE_REACH := 125.0
const CUT := 0.5  # he comes up where you will be in so many seconds
const SHADOW_SPEED := 215.0  # the circle that follows you
const SHADOW_LOCK := 0.27  # and stops this long before the blow
const HUSH_TIME := 1.15
const HUSH_SPEED := 190.0
const HUSH_FAR := 155.0
const OPEN_TIME := 2.2
const MISSED_TIME := 0.8  # a corpse that was not there makes him look foolish for longer
const DESPERATE := 0.2
const ROOTS := 5  # in one line
const ROOT_LINES := 6
const ROOT_REACH := 36.0
const LITTER := 3  # turnips he has dragged up, at most

var awake := false
var buried := false
var broken := false  # second phase
var mode := "rest"
var clock := 1.4
var spots: Array[Dictionary] = []  # {pos, real}: where the soil trembles while he is quiet
var _runs := 0  # charges still to come
var _lead := 0.0
var _hops := 0  # bursts still to come in this chain
var _haste := 1.0
var _dived := 0.0  # seconds this dive has lasted
var _shadow := {}  # the circle that follows you
var _missed_at := Vector2.INF  # where a corpse has fooled him
var _hushed := false


func _physics_process(delta: float) -> void:
	if world.over != "" or not awake or not _tick(delta):
		return
	if not broken and hp <= stats.hp * 0.5:
		_break_chariot()
	_watch(delta)
	delta *= world.tempo()
	target = last_known
	clock -= delta
	match mode:
		"rest":
			if not broken and not dazed:
				_walk(last_known, stats.speed, delta)
			if clock <= 0.0:
				_choose()
		"wind":
			if clock > LOCK_TIME:
				rush_direction = position.direction_to(_ahead(_lead))
			windup_left = maxf(clock, 0.01)
			if clock <= 0.0:
				windup_left = 0.0
				_switch("charge", stats.rush_time)
		"charge":
			_charge(delta)
		"spin":
			if clock <= 0.0:
				_act("attack")
				_switch("rest", 0.5)
		"dive":
			var quarry := _quarry()
			_dived += delta
			var speed := lerpf(DIVE_SPRINT, DIVE_SPEED, clampf(clock / DIVE_TIME, 0.0, 1.0))
			position = world.level.slide(position, position.move_toward(quarry, speed * delta) - position, _girth())
			if clock <= 0.0 or (_dived >= DIVE_LEAST and position.distance_to(quarry) < 20.0):
				_warn()
		"hush":
			_creep(delta)
			if clock <= 0.0:
				_show_himself()
		"rise":
			if not _shadow.is_empty() and clock > SHADOW_LOCK and alert:
				position = world.level.slide(position, position.move_toward(last_known, SHADOW_SPEED * delta) - position, _girth())
				_shadow.pos = position
			if clock <= 0.0:
				_burst()
		"hop":
			if clock <= 0.0:
				_dive()


func _choose() -> void:
	dazed = false
	if broken:
		_hops = 3 if hp < stats.hp * DESPERATE else [1, 2, 2, 2, 3][world.rng.randi() % 5]
		_haste = HASTE if hp < stats.hp * DESPERATE else 1.0
		_dive()
		return
	var gap := position.distance_to(last_known)
	var walking := pace.length() > 100.0
	match _pick({"charge": 3.0, "twice": 2.0, "cross": 1.0 if walking else 2.0, "ahead": 2.0 if walking else 0.0, "row": 2.0 if gap > FAR else 1.0 if gap > NEAR else 0.0,
			"ring": 1.0 if gap > NEAR else 0.0, "spin": 4.0 if gap < NEAR else 0.0}):
		"charge": _aim(1, stats.windup)
		"twice": _aim(2, stats.windup)
		"spin":
			world.add_blast(position, SPIN_REACH, SPIN_TIME, stats.damage * 0.8, kind)
			Sound.play("duke_charge_windup", position)
			_switch("spin", SPIN_TIME)
		var throw: _throw(throw)


## A straight run at you, or at where you will be. The second one comes back at you if the first met neither you nor a wall.
func _aim(runs: int, time: float) -> void:
	_runs = runs
	_lead = 0.35 if world.rng.randf() < 0.5 else 0.0
	_switch("wind", time)


func _charge(delta: float) -> void:
	var hit_wall: bool = world.level.blocked(position + rush_direction * stats.rush * delta, _girth())
	_move(rush_direction * stats.rush * delta)
	var hit := _strike()
	if not hit and not hit_wall and clock > 0.0:
		return
	_runs -= 1
	if hit_wall:
		dazed = true
		world.shake = 10.0
		Sound.play("charge_crash", position)
		_switch("rest", 2.0)
	elif _runs > 0 and not hit:
		_aim(_runs, WHIP_TIME)
	else:
		_switch("rest", 0.6)


## Turnip bombs: round you, in a row from him through you, where you are walking, or a ring with a gap and one in its middle.
func _throw(pattern: String) -> void:
	_act("throw")
	Sound.play("duke_throw", position)
	var way := position.direction_to(last_known)
	match pattern:
		"cross":
			for i in 5:
				_bomb(last_known + (Vector2.ZERO if i == 0 else Vector2.from_angle(TAU * i / 4.0) * 130.0), 0.9 + i * 0.12)
		"row":
			for i in 6:
				_bomb(position + way * (120.0 + 105.0 * i), 0.8 + i * 0.12)
		"ahead":
			for i in 5:
				_bomb(last_known + pace.normalized() * 105.0 * i, 0.9 + i * 0.12)
		"ring":
			var gap: float = world.rng.randf() * TAU
			for i in 6:
				_bomb(last_known + Vector2.from_angle(gap + TAU * (i + 1.5) / 8.0) * 160.0, 0.9)
			_bomb(last_known, 1.6)
	_switch("rest", 1.2 if pattern == "ring" else 0.6)


func _bomb(at: Vector2, time: float) -> void:
	if not world.level.blocked(at, 4.0):
		world.add_blast(at, BOMB_REACH, time, BOMB_DAMAGE, kind)


## The next burst of the chain: "cut" is where you will be, "shadow" follows you until just before the blow, "hush" is one
## of three places where the soil trembles, "roots" sends roots out in all directions and is always the last.
func _dive() -> void:
	buried = true
	dazed = false
	_hops -= 1
	_shadow = {}
	_dived = 0.0
	var walking := pace.length() > 100.0
	match _pick({"cut": 3.0 if walking else 1.0, "shadow": 2.0, "hush": 2.0 if _hushed or not walking else 4.0, "roots": 3.0 if _hops == 0 else 0.0}):
		"hush": _hush()
		_: _switch("dive", DIVE_TIME * _haste)


## Where he thinks you are. A corpse he passes by, once in the same spot.
func _quarry() -> Vector2:
	if alert:
		return _ahead({"cut": CUT, "roots": CUT * 0.5}.get(last_move, 0.0))
	if _is_fooled():
		var way := pace if pace.length() > 40.0 else last_known.direction_to(world.level.places[1].pos) + Vector2(0.01, 0)
		way = way.normalized()
		for turned_by: float in [0.0, PI, PI / 2.0, -PI / 2.0]:
			var beside: Vector2 = world.level.slide(last_known, way.rotated(turned_by) * 220.0, _girth())
			if beside.distance_to(last_known) > RISE_REACH + 40.0:
				return beside
	return last_known


func _is_fooled() -> bool:
	return not alert and _missed_at.distance_to(last_known) > 90.0


## Not a sound. The soil trembles in three places that creep up on you, and one of them is in flower: his.
func _hush() -> void:
	if not _hushed:
		_hushed = true
		world.player.tell("It goes quiet. Only one of these heaps is in flower.")
	spots.clear()
	var turn: float = world.rng.randf() * TAU
	var real: int = world.rng.randi() % 3
	for i in 3:
		spots.append({"pos": world.level.slide(last_known, Vector2.from_angle(turn + TAU * i / 3.0) * HUSH_FAR, _girth()), "real": i == real})
	position = spots[real].pos
	_switch("hush", HUSH_TIME * _haste)


func _creep(delta: float) -> void:
	for spot in spots:
		if not _is_fooled() and (spot.real or spot.pos.distance_to(last_known) > 80.0):
			spot.pos = world.level.slide(spot.pos, spot.pos.move_toward(last_known, HUSH_SPEED * delta) - spot.pos, _girth())
		if spot.real:
			position = spot.pos


## The empty places were only turnips.
func _show_himself() -> void:
	for spot in spots:
		if not spot.real and squad().size() < LITTER:
			var turnip: Node2D = world.spawn("turnip", spot.pos)
			turnip.leader = self
			turnip.worth = 0.3
			turnip.home_place = home_place
			turnip.recover_left = 1.0
			turnip.alert = alert
			turnip.last_known = last_known
	spots.clear()
	_warn()


func _warn() -> void:
	var time := maxf(RISE_WARNING * _haste, RISE_LEAST)
	world.add_blast(position, RISE_REACH, time, stats.damage, kind)
	_shadow = world.blasts[-1] if last_move == "shadow" else {}
	_switch("rise", time)


func _burst() -> void:
	buried = false
	_shadow = {}
	_act("slam")
	Sound.play("duke_rise", position)
	if last_move == "roots":
		_send_roots(0.0, 0.0)
		if hp < stats.hp * DESPERATE:
			_send_roots(0.5, 0.9)
	var missed := not alert and position.distance_to(last_known) > RISE_REACH
	if missed:
		_missed_at = last_known
	if _hops > 0:
		_haste *= HASTE
		_switch("hop", HOP_TIME)
	else:  # stuck up to the waist
		dazed = true
		_switch("rest", OPEN_TIME * (0.75 if hp < stats.hp * DESPERATE else 1.0) + (MISSED_TIME if missed else 0.0))


func _send_roots(shift: float, late: float) -> void:
	var aim := position.angle_to_point(last_known)
	for i in ROOT_LINES:
		var way := Vector2.from_angle(aim + TAU * (i + shift) / ROOT_LINES)
		for k in ROOTS:
			var at := position + way * (RISE_REACH + 30.0 + 74.0 * k)
			if world.level.blocked(at, 4.0):
				break
			world.add_blast(at, ROOT_REACH, 0.7 + late + k * 0.08, BOMB_DAMAGE, kind)
			world.blasts[-1].root = true


func _act(move: String) -> void:
	act = move
	act_left = ACT_TIME


func _switch(new_mode: String, time: float) -> void:
	mode = new_mode
	clock = time
	Sound.mode(self)


func _break_chariot() -> void:
	broken = true
	world.earn_seeds("boss_half")
	windup_left = 0.0
	world.shake = 14.0
	world.player.tell("The wheelbarrow breaks. The Duke goes underground!")
	for side in [-1.0, 1.0]:
		world.spawn("grub", world.level.slide(position, Vector2(side * 60.0, 0), 22.0)).home_place = home_place
	_hops = 1
	_haste = 1.0
	last_move = "hush"  # the first time he comes by a way you can see
	_dive()


## Too big to be stopped by a truffle.
func daze(_time: float) -> void:
	pass


func hurt(amount: float, knock: Vector2, shovel := false) -> void:
	if not buried and awake:
		super.hurt(amount * (1.4 if dazed else 1.0), knock, shovel)
