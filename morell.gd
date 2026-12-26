extends "res://tactics.gd"
## General "Iron-Spore" Morell. He drills his soldiers with a whistle, blows bouncing spores from his trumpet arm and
## calls down pumpkin shells. His iron cap takes a quarter off every blow: bat a shell back to knock it off, or play dead. He bares
## his head for the fallen and plays the last post, but at the end of it he has you buried.

const CAP_HINT := "His iron cap softens your blows: hit a shell back at him just before it lands"
const BARE_TIME := 3.2  # after a shell of his own
const CAUGHT_TIME := 2.0  # after you rise from the dead under his salute
const HONOURS_TIME := 3.6
const HONOURS_WAIT := 9.0  # he is not fooled again at once
const STAMP_TIME := 0.7
const FAN := 5
const SPORE := 0.3  # share of his damage in each spore
const SPIRAL_TIME := 2.2
const FAR := 330.0

var awake := false
var broken := false  # second phase
var mode := "rest"
var clock := 1.8
var turn := 0
var bare_left := 0.0
var honours_wait := 0.0
var order := ""  # what he shouts, for as long as act_left runs
var _shot_left := 0.0
var _close := 0.0  # how long you have stood at his feet
var _spin := 0.0
var _between := false  # the next fan goes through the gaps of the last


func _physics_process(delta: float) -> void:
	if world.over != "" or not awake or not _tick(delta):
		return
	bare_left = maxf(bare_left - delta, 0.0)
	honours_wait = maxf(honours_wait - delta, 0.0)
	if not broken and hp <= stats.hp * 0.5:
		broken = true
		world.shake = 14.0
		world.player.tell("He tears the medals off his chest. \"All of you! Now!\"")
		_fall_in(4)
	_watch(delta)
	delta *= world.tempo()
	var fallen := not alert
	dazed = bare_left > 0.0 and mode != "honours"
	clock -= delta
	match mode:
		"rest":
			if bare_left > 0.0:
				clock = maxf(clock, 0.4)
			elif fallen and honours_wait <= 0.0:
				_switch("honours", HONOURS_TIME)
				world.player.tell("The General bares his head. The last post sounds.")
			else:
				_march(delta)
				if clock <= 0.0:
					_choose()
		"honours":
			_stand_to_attention(fallen)
		"whistle":
			windup_left = maxf(clock, 0.01)
			if clock <= 0.0:
				windup_left = 0.0
				_command()
				_switch("rest", 1.2 if not broken else 0.9)
		"horn":
			_blow(delta)


## Keeps a parade-ground distance, and stamps when you crowd him.
func _march(delta: float) -> void:
	var gap := position.distance_to(last_known)
	_close = _close + delta if gap < 130.0 else 0.0
	if _close > 0.9:
		_close = 0.0
		world.add_blast(position, stats.reach, STAMP_TIME, stats.damage, kind)
		world.blasts[-1].what = "stamp"  # on the march, whatever his last order was
		Sound.play("morell_stamp_windup", position)
		Sound.play("morell_stamp", position, 1.0, STAMP_TIME / world.tempo())
		_shout("slam", "")
		clock = maxf(clock, STAMP_TIME)
		return
	var wanted := last_known + last_known.direction_to(position).rotated(-0.4) * 290.0
	if world.level.blocked(wanted, 24.0):
		wanted = world.level.places[1].pos
	_walk(wanted, stats.speed, delta)


## Everyone stands still for the fallen. Rise, and he is caught without his cap; stay down, and you are buried.
func _stand_to_attention(fallen: bool) -> void:
	for soldier in squad():
		soldier.recover_left = maxf(soldier.recover_left, 0.3)
	if fallen and clock > 0.0:
		bare_left = 0.1
		return
	honours_wait = HONOURS_WAIT
	if not fallen:
		bare_left = maxf(bare_left, CAUGHT_TIME)
		_switch("rest", 0.6)
		return
	bare_left = 0.0
	_shout("throw", "Bury him!")
	Sound.play("morell_bury", position)
	for i in 3:
		world.lob(position, last_known, stats.damage * 0.5, self, kind, 90.0, 1.0 + i * 0.5)
	_switch("rest", 1.6)


func _choose() -> void:
	turn += 1
	var walking := pace.length() > 100.0
	var distant: bool = position.distance_to(last_known) > FAR or world.player.spraying
	match _pick({"horn": 2.0 if turn > 1 else 9.0, "whistle": 3.0 if squad().is_empty() or distant else 2.0, "mortars": 1.0 if walking else 2.0, "barrage": 2.0 if walking else 0.0}):
		"horn":
			_between = false
			_shot_left = 0.45  # a breath before the first note
			_spin = position.angle_to_point(last_known)
			_switch("horn", SPIRAL_TIME if broken else 1.5)
		"whistle": _switch("whistle", stats.windup)
		"mortars":
			_shout("throw", "Mortars!")
			_hint(CAP_HINT)
			Sound.play("morell_mortars", position)
			for i in 5 if broken else 3:
				var spread := Vector2.ZERO if i == 0 else Vector2.from_angle(world.rng.randf() * TAU) * 130.0
				world.lob(position, world.level.slide(last_known, spread, 10.0), stats.damage * 0.5, self, kind, 80.0, world.SHELL_TIME + i * 0.3)
			_switch("rest", 1.8)
		"barrage":  # one where you are, the others on along your way: turn round, or bat the first
			_shout("throw", "Walk on, walk on!")
			_hint(CAP_HINT)
			Sound.play("morell_mortars", position)
			for i in 6 if broken else 4:
				world.lob(position, world.level.slide(last_known, pace.normalized() * 95.0 * i, 10.0), stats.damage * 0.5, self, kind, 80.0, world.SHELL_TIME + i * 0.22)
			_switch("rest", 1.8)


## With men on the field he sends them at you; without, he whistles up more.
func _command() -> void:
	var men := squad()
	if men.size() < 2:
		_shout("whistle", "Fall in!")
		Sound.play("morell_fall_in", position)
		_fall_in(4 if broken else 3)
		return
	_shout("whistle", "Charge!")
	Sound.play("morell_charge_order", position)
	for soldier in men:
		soldier.alert = true
		soldier.last_known = last_known
		soldier.recover_left = 0.0
		soldier.windup_left = soldier.stats.windup


func _fall_in(count: int) -> void:
	fall_in(count, world.level.places[1].pos, 330.0)


## Two fans of bouncing spores; later a whole spiral of them.
func _blow(delta: float) -> void:
	_shot_left -= delta
	act = "throw"
	act_left = ACT_TIME * 0.5
	if not broken:
		_spin = position.angle_to_point(last_known)
	rush_direction = Vector2.from_angle(_spin)
	if _shot_left <= 0.0:
		if broken:
			_shot_left = 0.09
			Sound.play("morell_horn_spiral", position)
			_spin += 0.42
			world.shoot(position, Vector2.from_angle(_spin), stats.damage * SPORE, self, kind, 1)
		else:
			_shot_left = 0.7
			Sound.play("morell_horn", position)
			for i in FAN:
				world.shoot(position, rush_direction.rotated((i - (FAN - 1) / 2.0 + (0.5 if _between else 0.0)) * 0.3), stats.damage * SPORE, self, kind, 2)
			_between = not _between
	if clock <= 0.0:
		_switch("rest", 1.2)


## A shell or a gourd knocks the cap off. Lesser things do not.
func daze(time: float) -> void:
	if time > 1.7 and awake:
		bare_left = BARE_TIME if time >= world.SHELL_DAZE else maxf(bare_left, Strength.now.gourd_bares)
		opened = true
		Sound.play("morell_cap_off", position)
		windup_left = 0.0
		if mode != "rest":
			_switch("rest", 0.4)
		world.shake = 10.0


func hurt(amount: float, knock: Vector2, shovel := false) -> void:
	if awake:
		super.hurt(amount * (1.0 if bare_left > 0.0 else Strength.now.cap), knock, shovel)


func _shout(move: String, words: String) -> void:
	act = move
	act_left = ACT_TIME if words == "" else ACT_TIME * 2.0
	order = words


func _switch(new_mode: String, time: float) -> void:
	mode = new_mode
	clock = time
	Sound.mode(self)
