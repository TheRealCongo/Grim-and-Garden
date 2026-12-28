extends Node2D
## Every vermin but the bosses. Sighted ones lose you when you look dead; blind ones smell you through anything.

const Content := preload("res://content.gd")
const Ledger := preload("res://ledger.gd")
const Sound := preload("res://sound.gd")

const BRAKE := 1400.0  # how fast a push wears off
const TRIP := 25.0  # whoever is raked in further than this stumbles
const TRIP_TIME := 0.2
const LOCK_TIME := 0.18  # a rush stops tracking you this long before it starts
const NOTICE_TIME := 0.35
const BURN_TIME := 3.0
const FORGET_TIME := 3.0  # keeps looking this long after losing sight of you
const SEARCH_TIME := 2.0
const RECOVER_TIME := 0.7
const STEADY_AGAIN := 2.0  # seconds after The Brass Weight has bowled it over
const DAZE_TIME := 2.2  # after charging into a wall
const IDLE_SPEED := 0.45
const SPRAY_SLOW := 0.5
const LOCKJAW := 0.75  # how fast a bleeding one winds up
const Strength := preload("res://strength.gd")
const OVERGROWN := 0.2  # share of them, from the second step on
const SHELL := 0.3  # damage a beetle takes unless dazed
const COFFIN := 0.12  # damage a pallbearer takes from the front
const COFFIN_TURN := 1.1  # how fast it turns its coffin towards you, radians per second
const MORTAR_NEAR := 150.0  # closer than this a mortar cannot aim, and backs off
const CALL_TIME := 7.0  # a sergeant left alone needs this long to whistle up new men
const CROWD := 200.0  # further apart than this, no two can touch
const SLEEP_DISTANCE := 1100.0
const ACT_TIME := 0.4
const TURN_TIME := 0.42  # an empty coat that missed you turns round this fast

var world: Node2D
var kind := ""
var stats := {}
var hp := 0.0
var home := Vector2.ZERO
var home_place := -1
var sunk := false  # stuck in a plate of the Weigh House, for view.gd
var likes_gas := false  # the gas of a full jar does nothing to it: one of these has to live, see weigh_house.gd
var toppled := 0.0  # The Brass Weight: it lies for so long
var steadied := 0.0  # and then stays up for so long
var alert := false
var last_known := Vector2.ZERO
var unseen := 0.0
var notice_left := NOTICE_TIME
var search_left := 0.0
var windup_left := 0.0
var rush_left := 0.0
var rush_direction := Vector2.RIGHT
var recover_left := 0.0
var sleep_left := 0.0  # the Lullaby Caps have it
var drowsy := 0.0  # seconds it has stood beside a corpse
var rested_left := 0.0  # and it cannot sleep again so soon
var thrown := false  # by a Good Arm, see sprouts.gd: until it lands
var quills := 0  # stuck in it
var lured_left := 0.0  # something else has its whole attention, see lure()
var dazed := false
var flat := false  # plays dead itself while the Count drinks to the dead
var under := false  # a mole on its way through the soil
var guard := Vector2.RIGHT  # where a pallbearer points its coffin
var leader: Node2D = null  # who whistled this one up
var worth := 1.0  # share of its mulch it leaves
var title := ""  # a mini-boss has a name
var seal := false  # and carries a wax seal
var grown := 1.0  # drawn this much larger
var turned := false  # on its second swoop
var call_left := 0.0
var slow_left := 0.0
var soaked := 0.0  # seconds of spray it has had, until it is dry again
var burn_left := 0.0
var dug_left := 0.0  # since a dash last went through it
var bleed_left := 0.0
var bleed := 0.0  # per second
var chill := 0.0  # seconds of cold mulch it has had while winding up
var poison_left := 0.0
var poison := 8.0  # per second
var weak := 1.0  # share of his strength he has left while he is poisoned; it is in stats.damage already
var venom := 0.0  # what blows of the Festering Shovel still have to do
var hard := 0  # how many steps harder it is than its kind
var flash_left := 0.0
var seeping := false  # what hurts it now is no blow but something in the wound: no flash and no sound
var only_shovel := true  # nothing but the Shovel, and what it bats back, has hurt it: no other tool, however alike
var act := "attack"  # the move to show while act_left runs
var act_left := 0.0
var target := Vector2.ZERO
var push := Vector2.ZERO
var _next := Vector2.ZERO
var _think_left := 0.0
var _stroll_left := 0.0


func setup(new_kind: String, new_world: Node2D) -> void:
	kind = new_kind
	world = new_world
	stats = Content.ENEMIES[kind].duplicate()
	stats.hp *= world.toughness() * world.progress.factor("hp") * (1.0 if stats.sense >= 2000.0 or kind == world.strata.elite else Strength.now.vermin_hp[world.descended])
	stats.damage *= Strength.now.fall_damage[world.descended] * Strength.now.boss_damage.get(kind, 1.0)
	hp = stats.hp


## With the Festering Shovel's poison in him he hits less hard. What he has already thrown keeps its force.
func _sicken() -> void:
	var now: float = Strength.now.sick[world.player.tier("festering")] if poison_left > 0.0 or venom > 0.0 else 1.0
	if now != weak:
		stats.damage *= now / weak
		weak = now


## The world's threat has risen, and this one with it. Bosses and mini-bosses only get tougher.
func harden(to: int) -> void:
	if to <= hard or (stats.sense >= 2000.0 and hp < stats.hp):  # not in the middle of a boss fight
		return
	for what: String in ["hp", "damage"]:
		var each: float = Strength.now["angry_" + what]
		stats[what] *= (1.0 + each * to) / (1.0 + each * hard)
	hp *= (1.0 + Strength.now.angry_hp * to) / (1.0 + Strength.now.angry_hp * hard)
	hard = to
	if stats.sense >= 2000.0 or title != "" or kind == world.strata.elite:
		return
	if stats.attack == "lunge":
		stats.again = true
	if hard >= 2 and grown == 1.0 and world.rng.randf() < OVERGROWN:
		grown = 1.35
		stats.merge({"radius": stats.radius * 1.25, "hp": stats.hp * 2.0, "mulch": stats.mulch * 2.5, "steady": stats.steady * 0.3}, true)
		hp *= 2.0


## What a kind has learned besides, once the world has become a threat: slams crack the ground a second time, needles fan out, clouds, shells and
## tea come once more where you are heading.
func _learned() -> void:
	match stats.attack:
		"slam":
			world.add_blast(position, stats.reach * 1.5, 0.6, stats.damage * 0.7, kind)
		"spit", "mortar", "tea":
			world.add_blast(world.level.slide(last_known, position.direction_to(last_known).orthogonal() * (90.0 if world.rng.randf() < 0.5 else -90.0), 8.0), 62.0, 1.15, stats.damage * 0.7, kind)
		"needle":
			for side: float in [-0.25, 0.25]:
				world.shoot(position, rush_direction.rotated(side), stats.damage * 0.7, self, kind)


func _physics_process(delta: float) -> void:
	if world.over != "" or not _tick(delta) or flat or thrown:
		return
	if sleep_left > 0.0:
		sleep_left -= delta
		return
	delta *= world.tempo()
	if unseen > 0.0 and (recover_left > 0.0 or rush_left > 0.0 or windup_left > 0.0):
		unseen += delta  # _look() is not asked meanwhile, and it would strike the empty place for minutes
	under = stats.has("burrows") and alert and windup_left <= 0.0 and recover_left <= 0.0
	if kind == "pallbearer" and not dazed and alert and windup_left <= 0.0 and recover_left <= 0.0:  # it stands still while it swings: go round it
		guard = guard.rotated(clampf(guard.angle_to(position.direction_to(last_known)), -COFFIN_TURN * delta, COFFIN_TURN * delta))
	if kind == "sergeant" and squad().is_empty():
		call_left -= delta
	if recover_left > 0.0:
		recover_left -= delta
		if recover_left <= 0.0:
			dazed = false
		return
	if call_left <= 0.0 and kind == "sergeant" and alert and windup_left <= 0.0 and squad().is_empty():
		_call_squad()
		return
	if rush_left > 0.0:
		_rush(delta)
		return
	if windup_left > 0.0:
		windup_left -= delta * (LOCKJAW if bleed_left > 0.0 and world.player.can("lockjaw") else 1.0)
		if windup_left > LOCK_TIME:
			rush_direction = position.direction_to(last_known)
		if windup_left <= 0.0:
			_attack()
		return
	_look(delta)
	if alert:
		target = last_known
		var gap := position.distance_to(target)
		if stats.attack == "mortar" and gap < MORTAR_NEAR:
			target = position - position.direction_to(last_known) * 160.0
		elif (gap <= stats.reach and not world.apart(position, target)) or (gap <= stats.start and (world.level.in_sight(position, target) if stats.attack in ["spit", "needle", "tea"] else true if stats.attack == "mortar" else world.level.clear_line(position, target, _girth() * 0.8))):
			if stats.has("beat") and fmod(world.time, stats.beat) > 0.08:  # soldiers hold their rank until the drum, then all go at once
				_move(_spread() * delta)
				return
			if world.dungeon != null and world.dungeon.must_wait(self):
				_move(_spread() * delta)
				return
			windup_left = stats.windup
			return
	elif search_left > 0.0:
		search_left -= delta
	elif position.distance_to(target) < 14.0 or _stroll_left <= 0.0:
		_stroll_left = 5.0
		target = home + Vector2(world.rng.randf_range(-130, 130), world.rng.randf_range(-130, 130))
		if world.level.blocked(target, 24.0):
			target = home
	_stroll_left -= delta
	_walk(target, stats.speed * (1.0 if alert or lured_left > 0.0 else IDLE_SPEED), delta)


## Timers, knockback and poison. False while asleep, dead or interrupted.
func _tick(delta: float) -> bool:
	if world.held():
		return false
	if not alert and position.distance_squared_to(world.player.position) > SLEEP_DISTANCE * SLEEP_DISTANCE:
		return false
	flash_left = maxf(flash_left - delta, 0.0)
	slow_left = maxf(slow_left - delta, 0.0)
	dug_left = maxf(dug_left - delta, 0.0)
	lured_left = maxf(lured_left - delta, 0.0)
	rested_left = maxf(rested_left - delta, 0.0)
	toppled = maxf(toppled - delta, 0.0)
	steadied = maxf(steadied - delta, 0.0)
	soaked = soaked if slow_left > 0.0 else 0.0
	chill = chill if slow_left > 0.0 else 0.0
	act_left = maxf(act_left - delta, 0.0)
	push = push.move_toward(Vector2.ZERO, BRAKE * delta)
	if push != Vector2.ZERO:
		_move(push * delta)
	if poison_left > 0.0:
		poison_left -= delta
		seeping = true
		hurt(poison * _wet_through() * delta, Vector2.ZERO, true)  # it came in with the shovel, or with a spray that was counted itself
		seeping = false
	if venom > 0.0:
		var share := minf(venom, (venom / Strength.now.venom_time + 1.0) * delta)
		venom -= share
		seeping = true
		hurt(share * _wet_through(), Vector2.ZERO, true)
		seeping = false
	_sicken()
	if burn_left > 0.0:
		burn_left -= delta
		seeping = true
		hurt(Strength.now.burn * world.player.power() * delta, Vector2.ZERO)
		seeping = false
	if bleed_left > 0.0:
		bleed_left -= delta
		seeping = true
		hurt(bleed * world.player.power() * delta, Vector2.ZERO)
		seeping = false
	return hp > 0.0


func catch_fire() -> void:
	burn_left = BURN_TIME


## Down for as long as the toast lasts. Whatever it was about to do, it does not.
func lie_flat(down: bool) -> void:
	if flat == down:
		return
	flat = down
	windup_left = 0.0
	rush_left = 0.0
	if not down:
		act = "rise"
		act_left = ACT_TIME
		recover_left = maxf(recover_left, ACT_TIME)


## Bowled over: down for a moment. False if it is too large for that, lies already, or has only just got up from it.
func topple(time: float) -> bool:
	if hp <= 0.0 or stands_firm() or flat or under or steadied > 0.0 or get("asleep"):
		return false
	daze(time)
	toppled = time
	steadied = time + STEADY_AGAIN
	return true


## It stands where it is for so long and does nothing, but it is not dazed: a beetle keeps its shell. Not for bosses and mini-bosses.
func hold(time: float) -> void:
	if is_heavy():
		return
	push = Vector2.ZERO
	windup_left = 0.0
	rush_left = 0.0
	under = false
	recover_left = maxf(recover_left, time)


## Moves it so far, however heavy it is; walls stop it.
func shove(way: Vector2, far: float) -> void:
	hold(0.0)
	push = way * sqrt(2.0 * BRAKE * far)


## In full flight at you, or so close to it that it cannot turn any more.
func is_rushing() -> bool:
	return rush_left > 0.0 or stats.has("rush") and windup_left > 0.0 and windup_left <= LOCK_TIME


## Falls asleep on its feet. A blow wakes it, a whiff of something does not.
func doze(time: float) -> void:
	hold(0.0)
	recover_left = 0.0
	alert = false
	unseen = 0.0
	drowsy = 0.0
	sleep_left = time
	rested_left = time + 4.0
	Sound.play("vermin_dozes", position)


## Something over there is more interesting than you: it goes and looks, and for so long it neither sees nor smells you. A blow brings it to
## its senses. Bosses and whoever is asleep do not care. True if it went.
func lure(to: Vector2, time: float) -> bool:
	if hp <= 0.0 or stats.sense >= 2000.0 or get("asleep"):
		return false
	lured_left = time
	alert = false
	unseen = 0.0
	windup_left = 0.0
	target = to
	last_known = to
	search_left = maxf(search_left, time)
	return true


## Too large, or too important, to be pulled about.
func is_heavy() -> bool:
	return self == world.boss or title != ""


## Not even a rake moves it.
func stands_firm() -> bool:
	return is_heavy() or stats.steady < 0.1


## The rake has it: it comes so far towards `to` and trips over its own feet. What it was about to do, it does not.
func drag(to: Vector2, far: float) -> void:
	push = Vector2.ZERO
	far *= minf(stats.steady * 2.0, 1.0)  # a beetle hardly moves
	if hp <= 0.0 or stands_firm() or far < 1.0:
		return
	push = position.direction_to(to) * sqrt(2.0 * BRAKE * far)
	if far > TRIP:
		windup_left = 0.0
		rush_left = 0.0
		recover_left = maxf(recover_left, TRIP_TIME)


func daze(time: float) -> void:
	dazed = true
	under = false
	windup_left = 0.0
	rush_left = 0.0
	recover_left = maxf(recover_left, time)


func hurt(amount: float, knock: Vector2, shovel := false) -> void:
	if hp <= 0.0 or under:
		return
	if kind == "sergeant" and not dazed and not squad().is_empty():  # his men take the blows for him
		var man: Node2D = squad()[0]
		man.seeping = seeping
		man.hurt(amount, knock, shovel)
		man.seeping = false
		return
	if world.dungeon != null and world.dungeon.spares(self):  # nothing gets through its fat, but it slides
		if knock != Vector2.ZERO:
			flash_left = 0.1
			Sound.hit(self, shovel)
			alert = alert or not world.player.looks_dead()
			last_known = world.player.position
			world.dungeon.bounced(self, knock.normalized())
		return
	only_shovel = only_shovel and (shovel and world.player.held.id == "shovel" or amount == 0.0)  # the puff of a burst is a cloud that does nothing
	if amount >= 1.0 and not seeping:
		sleep_left = 0.0
	hp -= amount * (SHELL if kind == "beetle" and not dazed else COFFIN if shielded(world.player.position) else 1.0)
	if not seeping:
		flash_left = 0.1
		Sound.hit(self, shovel)
	if knock != Vector2.ZERO:
		push = knock * stats.steady
		if not alert and not world.player.looks_dead():
			lured_left = 0.0
			alert = true
			last_known = world.player.position
	if hp <= 0.0:
		world.kill(self)


## Fermented Sap: poison works better on whoever is wet.
func _wet_through() -> float:
	return Strength.now.wet_venom if slow_left > 0.0 and "fermented" in world.player.synergies else 1.0


## The men a sergeant or the General has whistled up.
func squad() -> Array:
	return world.enemies.filter(func(enemy): return enemy.leader == self)


func _call_squad() -> void:
	call_left = CALL_TIME
	act = "whistle"
	act_left = ACT_TIME
	recover_left = RECOVER_TIME
	fall_in(3, position, 95.0)


## Soldiers whistled up leave little mulch.
func fall_in(count: int, around: Vector2, gap: float) -> void:
	var turn: float = world.rng.randf() * TAU
	for i in count:
		var soldier: Node2D = world.spawn("private", world.level.slide(around, Vector2.from_angle(turn + TAU * i / count) * gap, 20.0))
		soldier.leader = self
		soldier.worth = 0.3
		soldier.home_place = home_place
		soldier.alert = true
		soldier.last_known = last_known


## Does the coffin stand between a pallbearer and this point?
func shielded(from: Vector2) -> bool:
	return kind == "pallbearer" and not dazed and guard.dot(position.direction_to(from)) > 0.1


func _is_fooled() -> bool:
	return world.player.unnoticed()


func _senses() -> bool:
	var player: Node2D = world.player
	if lured_left > 0.0 or player.seed_left > 0.0 or (player.mourned_left > 0.0 and not is_heavy()) or (player.looks_dead() and "rooted" in player.synergies):
		return false
	if position.distance_to(player.position) > stats.sense * (1.5 if alert else 0.5 if _is_fooled() else 1.0):
		return false
	return not stats.sighted or (not player.looks_dead() and world.level.in_sight(position, player.position))


func _look(delta: float) -> void:
	if _senses():
		last_known = world.player.position
		unseen = 0.0
		if not alert:
			notice_left -= delta
			alert = notice_left <= 0.0
		return
	notice_left = NOTICE_TIME
	if alert:
		unseen += delta
		if unseen > FORGET_TIME or (stats.sighted and world.player.looks_dead()):
			if world.player.looks_dead():
				Ledger.add("fooled")
			alert = false
			unseen = 0.0
			search_left = SEARCH_TIME
			target = last_known


func _attack() -> void:
	if hard > 0 and title == "":
		_learned()
	if stats.attack in ["slam", "spit", "needle", "mortar", "tea"]:
		act_left = ACT_TIME
	match stats.attack:
		"slam":
			_strike()
			recover_left = RECOVER_TIME * (2.0 if kind in ["pallbearer", "sergeant"] else 1.0)  # a coffin or a halberd is heavy to lift again
		"spit":
			world.add_blast(last_known, stats.reach, 0.75, stats.damage, kind, true)
			recover_left = RECOVER_TIME * 1.6
		"tea":  # where you stand, and on along the same line: step aside, not back
			for i in 2:
				world.add_blast(world.level.slide(last_known, position.direction_to(last_known) * 100.0 * i, 8.0), stats.reach, 0.75 + 0.2 * i, stats.damage, kind, true)
				world.blasts[-1].tea = true
			recover_left = RECOVER_TIME * 1.8
		"needle":
			world.shoot(position, rush_direction, stats.damage, self, kind)
			recover_left = RECOVER_TIME * 1.5
		"mortar":
			world.lob(position, last_known, stats.damage, self, kind)
			recover_left = RECOVER_TIME * 2.0
		_:
			rush_left = stats.rush_time


func _rush(delta: float) -> void:
	rush_left -= delta
	var hit_wall: bool = world.level.blocked(position + rush_direction * stats.rush * delta, _girth())
	_move(rush_direction * stats.rush * delta)
	var hit := _strike()
	if hit or rush_left <= 0.0 or hit_wall:
		rush_left = 0.0
		recover_left = RECOVER_TIME
		if hit_wall and stats.attack == "charge":
			Sound.play("charge_crash", position)
			dazed = true
			recover_left = DAZE_TIME
			world.shake = 10.0
		turned = stats.has("again") and not turned and not hit
		if turned:
			recover_left = 0.0
			windup_left = TURN_TIME
			last_known = world.player.position if _senses() else last_known


## Hits the player if close enough. Returns whether it connected.
func _strike() -> bool:
	if position.distance_to(world.player.position) > stats.reach + world.player.RADIUS or world.apart(position, world.player.position):
		return false
	world.player.hurt(stats.damage, self, kind)
	return true


func _walk(to: Vector2, speed: float, delta: float) -> void:
	_think_left -= delta
	if _think_left <= 0.0 or position.distance_to(_next) < 12.0:
		_think_left = 0.25
		_next = world.level.next_step(position, to, _girth())
	speed *= SPRAY_SLOW if slow_left > 0.0 else 1.0
	var step := position.move_toward(_next, speed * delta) - position
	if kind == "wasp":
		step += step.orthogonal() * sin(world.time * 6.0 + home.x) * 0.9
	_move(step + _spread() * delta)


func _spread() -> Vector2:
	var away := Vector2.ZERO
	var here := position
	for other: Node2D in world.enemies:
		var gap := other.position.distance_squared_to(here)
		if gap < CROWD * CROWD and other != self and gap < pow(stats.radius + other.stats.radius, 2.0):
			away += other.position.direction_to(position) * 90.0
	return away


## Body size against walls: small enough to fit through one-tile gaps.
func _girth() -> float:
	return minf(stats.radius, 22.0)


func _move(step: Vector2) -> void:
	position = world.level.slide(position, step, _girth())
