extends Node2D
## The undertaker: shovel, dash, scoop, spray and play dead, all fed by one compost pack.

const Content := preload("res://content.gd")
const Level := preload("res://level.gd")
const View := preload("res://view.gd")
const Ledger := preload("res://ledger.gd")
const Settings := preload("res://ui/settings.gd")
const Sound := preload("res://sound.gd")

const RADIUS := 16.0
const BASE_HP := 100.0
const SPEED := 250.0
const HIT_GRACE := 0.5

const SHOVEL_DAMAGE := 25.0
const SHOVEL_REACH := 110.0
const SHOVEL_ARC := deg_to_rad(160.0)
const SHOVEL_COOLDOWN := 0.42
const SHOVEL_PUSH := 260.0

const DASH_SPEED := 820.0
const DASH_TIME := 0.18
const DASH_COOLDOWN := 0.8

const PACK := 100.0  # the plain jar
const POCKETS := 40.0
const PACK_CLEARED := 0.7  # an overfull pack keeps smoking until it is down to this share
const SCOOP_REACH := 130.0
const SCOOP_SLOW := 0.6
const MOUTHFUL := 10.0  # an overfull jar takes nothing of a pile until this much of it fits in again
const CRUMB := 0.5  # less than this is not left lying

const SPRAY_COST := 30.0  # mulch per second
const SPRAY_DAMAGE := 45.0  # per second
const SPRAY_REACH := 200.0
const SPRAY_ARC := deg_to_rad(44.0)
const SOAKED := 0.49  # seconds of spray until something is wet enough to turn brittle or catch fire
const FIRE_LEAP := 120.0

const GAS_DAMAGE := 9.0  # per second
const GAS_REACH := 100.0
const GAS_SLOW := 0.6

const SETTLE_TIME := 0.5  # lying still this long makes you look dead
const RISE_TIME := 0.35
const COMPOST_RATE := 16.0  # mulch per second
const CHOICES := 3  # growths to pick from when the root is full
const HEAL_PER_MULCH := 0.5
const FIRST_MUTATION := 45.0  # mulch; each one after costs more
const MUTATION_STEP := 20.0
const DEAREST := 6  # after this many the next one costs no more than the one before
const TIERS := 3  # how often the same thing can grow on you

const THORN_DAMAGE := 22.0
const THORN_REST := 1.0  # between two pricks for whoever lies on a corpse
const THORN_TOUCH := 14.0  # as good as touching
const WORM_REACH := 450.0  # how far the worms go for mulch
const WORM_SPEED := 260.0
const WAKE_DAMAGE := 40.0
const WAKE_REACH := 135.0
const MOLD_HP := 35.0
const GROWTH_POWER := 0.04  # every mutation, whatever it is, adds this share of damage
const GROWTH_HP := 4.0  # and this much health
const AGAIN := 0.5  # share of both for growing a second and a third time
const BRITTLE := 1.6

const SPREE_TIME := 3.0
const SPREE_MOST := 5  # kills in a row that heal more each time
const SPATS_TIME := 1.5
const TWITCH := 0.85  # who gets up again sooner than he could without any relic has not gathered himself: Pumpkin Wake is weaker
const DUG := 0.6  # nor does Tunnel Dash hurt the same one as much again so soon

const SEED_TIME := 10.0
const SEED_SPEED := 340.0
const SEED_HP := 0.25  # share of full health after resprouting

var world: Node2D
var hp := BASE_HP
var aim := Vector2.RIGHT  # where the pointer is: spray and gourds go there
var facing := Vector2.DOWN  # where he looks: the way he last walked, or where he swings. The shovel hits there
var pack := {"rotten": 0.0, "bloom": 0.0, "burrow": 0.0}
var choices := []  # what could grow on you now; everything waits until you `grow` one of them
var composted := {"rotten": 0.0, "bloom": 0.0, "burrow": 0.0}
var used := {"rotten": 0.0, "bloom": 0.0, "burrow": 0.0}  # the same, over the whole run: the Count can taste it
var mutations: Array[String] = []
var relics: Array[String] = []
var tiers := {}  # mutation -> how often it has grown, from the second time on
var mold_used := 0  # killing blows survived
var dandelion_used := false
var seed_left := 0.0  # above 0: a drifting dandelion seed looking for soil
var synergies: Array[String] = []
var brimful := false  # it was full, and has not been emptied by much since
var bloated := false  # brimful, and suffering from it
var lying := false
var spraying := false
var scooping := false
var still_time := 0.0
var rise_left := 0.0
var dash_left := 0.0
var dash_cooldown := 0.0
var dash_direction := Vector2.RIGHT
var dash_struck := []
var shovel_cooldown := 0.0
const GOURD_TIME := 7.0
const GOURD_THROW := 230.0
var gourd_cooldown := 0.0
var snared_left := 0.0  # tangled in a tripwire
var grace_left := 0.0
var spats_left := 0.0
var _spree := 0  # kills in a row
var _spree_left := 0.0
var _prick_left := 0.0
var _shrugged := false  # Pallor Powder has hidden one blow since he lay down
var _woken := TWITCH  # seconds since Pumpkin Wake last went off
var killer := ""  # what ended the run: a vermin or boss, or a hazard ("" if you gave up)
var glow := 0.0  # flash after sprouting or taking a relic
var news := ""
var news_left := 0.0
var immortal := false  # only the developers' menu sets it
var _mouse_aim := false
var _swing := Vector2.ZERO  # where he has turned for the swing he is in; ZERO: he swings the way he looks anyway
var _kept := ""  # what goes on by itself, for those who would rather press once than hold


func _input(event: InputEvent) -> void:
	if event is InputEventMouseMotion:
		_mouse_aim = true
	elif event is InputEventJoypadMotion and absf(event.axis_value) > 0.4:
		_mouse_aim = false


func grew(id: String) -> bool:
	return id in mutations


## How often it has grown on you: 0 to 3.
func tier(id: String) -> int:
	return tiers.get(id, 1) if id in mutations else 0


## What a growth gives at its tier; `none` without it.
func by_tier(id: String, none: float, first: float, second: float, third: float) -> float:
	return [none, first, second, third][tier(id)]


## Everything that grew, each time counted.
func growths() -> int:
	return mutations.size() + _regrown()


func _regrown() -> int:
	return tiers.values().reduce(func(sum, times): return sum + times - 1, 0)


## Levels bought at the potting bench.
func perk(id: String) -> int:
	return world.progress.level(id)


## What they add up to: a number, or percent.
func bench(id: String) -> float:
	return world.progress.gives(id)


func power() -> float:
	return 1.0 + GROWTH_POWER * (mutations.size() + AGAIN * _regrown()) + bench("blade") / 100.0


func max_hp() -> float:
	return BASE_HP + GROWTH_HP * (mutations.size() + AGAIN * _regrown()) + bench("coat") + (30.0 if "jar_lid" in relics else 0.0) - (35.0 if "tooth" in relics else 0.0)


func pack_max() -> float:
	return PACK + (POCKETS if "pack" in relics else 0.0) + bench("satchel")


func pack_total() -> float:
	return pack.rotten + pack.bloom + pack.burrow


func mutation_cost() -> float:
	return FIRST_MUTATION + MUTATION_STEP * mini(growths(), DEAREST)


## True while sighted enemies take you for a corpse.
func looks_dead() -> bool:
	return lying and still_time >= SETTLE_TIME * (0.5 if "pallor" in relics else 1.0)


func heal(amount: float) -> void:
	hp = clampf(hp + amount, 0.0, max_hp())


## One of them is dead. With Mourner's Locket that heals, and more so when they go one after the other.
func mourn() -> void:
	if "locket" not in relics:
		return
	_spree = mini(_spree + 1, SPREE_MOST) if _spree_left > 0.0 else 1
	_spree_left = SPREE_TIME
	heal(2.0 * _spree)


func take_relic(id: String) -> void:
	relics.append(id)
	Ledger.add("relics")
	hp = minf(hp + (30.0 if id == "jar_lid" else 0.0), max_hp())
	var info: Dictionary = Content.CURSED.get(id, Content.RELICS.get(id))
	tell("%s: %s" % [info.name, info.text])
	_match_synergies()


func _match_synergies() -> void:
	for id in Content.SYNERGIES:
		if id not in synergies and Content.SYNERGIES[id].needs.all(func(need): return need in mutations or need in relics):
			synergies.append(id)
			tell("%s! %s" % [Content.SYNERGIES[id].name, Content.SYNERGIES[id].text])


func tell(text: String) -> void:
	news = text
	news_left = 4.0
	glow = 0.8


func _physics_process(delta: float) -> void:
	if world.over != "" or world.pulled() > 0.0 or world.held():
		return
	dash_cooldown = maxf(dash_cooldown - delta, 0.0)
	shovel_cooldown = maxf(shovel_cooldown - delta, 0.0)
	grace_left = maxf(grace_left - delta, 0.0)
	snared_left = maxf(snared_left - delta, 0.0)
	gourd_cooldown = maxf(gourd_cooldown - delta, 0.0)
	spats_left = maxf(spats_left - delta, 0.0)
	_spree_left = maxf(_spree_left - delta, 0.0)
	_prick_left = maxf(_prick_left - delta, 0.0)
	_woken += delta
	glow = maxf(glow - delta, 0.0)
	news_left = maxf(news_left - delta, 0.0)
	spraying = false
	scooping = false
	if seed_left > 0.0:
		_drift(delta)
		return
	_update_bloat(delta)
	# Turned so that up on the stick is up on the screen, and two keys together follow the tunnels.
	var move := View.walk(Input.get_vector("left", "right", "up", "down"))
	if lying and "salts" in relics and Input.is_action_just_pressed("dash") and (looks_dead() or dash_cooldown <= 0.0):
		_get_up()
		_update_aim(move)
		_dash(move)
	if _kept != "" and (Input.is_action_just_pressed("dash") or Input.is_action_just_pressed("shovel") or _kept == "spray" and pack_total() <= 0.0):
		_kept = ""
	for action in ["play_dead", "scoop", "spray"]:  # noticed here, or a tap in the middle of a dash would be lost
		if Settings.now[action] == "press" and Input.is_action_just_pressed(action):
			_kept = "" if _kept == action else action

	if dash_left > 0.0:
		dash_left -= delta
		_move(dash_direction * DASH_SPEED * delta)
		if grew("tunnel"):
			_dash_through()
		return

	if _holds("play_dead"):
		lying = true
		var dead_before := looks_dead()
		still_time += delta
		if looks_dead():
			if not dead_before:
				Ledger.add("played_dead")
				if pack_total() > 0.0:
					Ledger.add("compostings")
				if "pack" in relics:  # what does not fit into the jar itself, all at once
					_compost(maxf(pack_total() - pack_max() + POCKETS, 0.0))
			Ledger.add("lain", delta)
			_compost(COMPOST_RATE * (1.0 + bench("corpse") / 100.0) * delta)
			if tier("worm") == TIERS:
				_call_worms(delta)
		if grew("thorns") and _prick_left <= 0.0:
			_prick()
		return
	if lying:
		_get_up()
	if rise_left > 0.0:
		rise_left -= delta
		return

	_update_aim(move)
	if Input.is_action_just_pressed("dash") and dash_cooldown <= 0.0:
		_dash(move)
		return
	if Input.is_action_pressed("shovel") and shovel_cooldown <= 0.0:
		_swing_shovel()
	if _holds("spray") and pack_total() > 0.0:
		_spray(delta)
	if Input.is_action_just_pressed("spray") and pack_total() <= 0.0:
		Sound.play("spray_empty")
	if Input.is_action_just_pressed("use") and not world.usable().is_empty():
		world.use(world.usable())
	if Input.is_action_just_pressed("throw") and "gourd" in relics and gourd_cooldown <= 0.0:
		gourd_cooldown = GOURD_TIME
		_look(aim)
		world.throw_gourd(position, position + aim * GOURD_THROW)
	scooping = _holds("scoop")
	if scooping:
		_scoop(delta)
	var speed := SPEED * (1.0 + bench("boots") / 100.0)
	var spared := 0.5 if perk("boots") > 0 else 0.0  # the share of both that good soles take off
	speed *= lerpf(GAS_SLOW, 1.0, spared) if bloated and not grew("comfy_rot") else 1.0
	speed *= lerpf(SCOOP_SLOW, 1.0, spared) if scooping and "gloves" not in relics else 1.0
	speed *= 1.5 if spats_left > 0.0 else 1.0
	speed *= 0.9 if "hourglass" in relics else 1.0
	speed *= 0.3 if snared_left > 0.0 else 1.0
	_move(move * speed * delta)


func _dash(move: Vector2) -> void:
	dash_direction = move.normalized() if move != Vector2.ZERO else facing
	dash_left = DASH_TIME
	dash_struck.clear()
	dash_cooldown = DASH_COOLDOWN * by_tier("paws", 1.0, 0.6, 0.5, 0.33)
	if "spats" in relics:
		spats_left = DASH_TIME + SPATS_TIME
	if "truffle" in relics:
		world.truffles.append({"pos": position, "left": 8.0})


## Whether you are at it: the button is down, or with "press once" it was pressed and nothing has ended it since. Only one
## thing at a time goes on by itself.
func _holds(action: String) -> bool:
	return _kept == action if Settings.now[action] == "press" else Input.is_action_pressed(action)


func _get_up() -> void:
	if looks_dead() and grew("pumpkin"):
		var gathered := clampf(_woken / TWITCH, 0.2, 1.0)
		_woken = 0.0
		world.shake = maxf(world.shake, 8.0)
		glow = 0.4
		for enemy in world.enemies.duplicate():
			if enemy.position.distance_to(position) <= WAKE_REACH * by_tier("pumpkin", 1.0, 1.0, 1.25, 1.5) + enemy.stats.radius:
				enemy.hurt(WAKE_DAMAGE * by_tier("pumpkin", 1.0, 1.0, 1.5, 2.0) * gathered * power(), position.direction_to(enemy.position) * 400.0)
		if "fungal_cap" in synergies:
			world.clouds.append({"pos": position, "radius": WAKE_REACH, "left": 2.5, "dps": 26.0, "hurts": "vermin"})
	lying = false
	still_time = 0.0
	_shrugged = false
	rise_left = 0.0 if "salts" in relics else RISE_TIME


## Whoever lies against the corpse gets stung.
func _prick() -> void:
	for enemy in world.enemies.duplicate():
		if enemy.position.distance_to(position) < RADIUS + enemy.stats.radius + THORN_TOUCH and not enemy.get("asleep"):
			_prick_left = THORN_REST
			enemy.hurt(THORN_DAMAGE * tier("thorns"), position.direction_to(enemy.position) * 160.0)


## Worm Sense at its last tier: they push the mulch in sight up to the corpse, but he has to scoop it himself.
func _call_worms(delta: float) -> void:
	for pile in world.piles:
		var gap: float = pile.pos.distance_to(position)
		if gap < WORM_REACH and gap > RADIUS * 2.0 and world.level.in_sight(position, pile.pos):
			pile.pos = pile.pos.move_toward(position, WORM_SPEED * delta)


## A blow. `attacker` is null for traps, hazards and whatever flies; `by` names what it was.
func hurt(amount: float, attacker: Node2D, by := "") -> void:
	if dash_left > 0.0 or grace_left > 0.0 or world.is_safe():
		return
	if seed_left > 0.0:
		_die(by)
		return
	grace_left = HIT_GRACE
	if "pallor" in relics and looks_dead() and not _shrugged:
		_shrugged = true
	else:
		still_time = 0.0  # a corpse that flinches is not a corpse
	world.shake = maxf(world.shake, 9.0)
	if attacker != null and grew("thorns"):
		attacker.hurt(THORN_DAMAGE * tier("thorns"), position.direction_to(attacker.position) * 160.0)
	Sound.play("hurt")
	_lose(amount, by)


## Slow damage from spore clouds. It does not make you flinch.
func sicken(amount: float, by := "") -> void:
	if dash_left <= 0.0 and seed_left <= 0.0:
		_lose(amount, by)


func _lose(amount: float, by: String) -> void:
	if immortal or world.is_safe():  # your thorns may have just beaten the boss
		return
	hp -= amount * world.progress.factor("damage")
	if hp <= 0.0 and mold_used < tier("mold"):
		mold_used += 1
		hp = MOLD_HP * by_tier("mold", 1.0, 1.0, 1.0, 1.6)
		tell("Stubborn Mold keeps you standing")
	if hp <= 0.0:
		hp = 0.0
		if "dandelion" in relics and not dandelion_used:
			dandelion_used = true
			seed_left = SEED_TIME
			lying = false
			world.plant_soil()
			tell("You drift off as a seed. Find the glowing soil!")
		else:
			_die(by)


func _die(by: String) -> void:
	killer = by
	seed_left = 0.0
	world.finish("lost")


## The Golden Dandelion: fast, harmless and one touch from the end, until you reach the soil.
func _drift(delta: float) -> void:
	seed_left -= delta
	_move(View.walk(Input.get_vector("left", "right", "up", "down")) * SEED_SPEED * delta)
	if position.distance_to(world.soil) < 40.0:
		resprout()
	elif seed_left <= 0.0:
		_die("seed")


func resprout() -> void:
	seed_left = 0.0
	hp = max_hp() * SEED_HP
	grace_left = 1.5
	world.shake = 8.0
	tell("You resprout")


## Drops whatever you were doing: a hand has you, or you land in the next strata.
func let_go() -> void:
	_kept = ""
	lying = false
	spraying = false
	scooping = false
	still_time = 0.0
	rise_left = 0.0
	dash_left = 0.0
	shovel_cooldown = 0.0
	snared_left = 0.0
	grace_left = 0.0


func _move(step: Vector2) -> void:
	position = world.level.slide(position, step, RADIUS)


func _update_aim(move: Vector2) -> void:
	var stick := Input.get_vector("aim_left", "aim_right", "aim_up", "aim_down")
	if move != Vector2.ZERO:
		facing = move.normalized()
	if stick.length() > 0.3:  # the right stick turns him
		aim = View.flat(stick).normalized()
		facing = aim
	elif _mouse_aim:
		aim = position.direction_to(View.flat(get_global_mouse_position() + Vector2(0, 25)))
	elif move != Vector2.ZERO:
		aim = move.normalized()
	_look(facing)


## Turns him, but not out of a swing.
func _look(way: Vector2) -> void:
	facing = _swing if _swing != Vector2.ZERO and shovel_cooldown > maxf(shovel_time() - View.SHOVEL_SWING, 0.0) else way


func _in_cone(way: Vector2, at: Vector2, radius: float, reach: float, arc: float) -> bool:
	var offset := at - position
	return offset.length() <= reach + radius and absf(way.angle_to(offset)) <= arc / 2.0 and world.level.in_sight(position, at)


func shovel_damage() -> float:
	return SHOVEL_DAMAGE * (1.0 + (0.25 if "nail" in relics else 0.0) + (0.6 if "tooth" in relics else 0.0)) * power()


func shovel_time() -> float:
	return SHOVEL_COOLDOWN * by_tier("claw", 1.0, 0.72, 0.6, 0.5) / (0.9 if "hourglass" in relics else 1.0)


## With the mouse he turns to the pointer first, unless you would rather have him swing the way he walks.
func _swing_shovel() -> void:
	_swing = aim if _mouse_aim and Settings.now.swing == "mouse" else Vector2.ZERO
	if _swing != Vector2.ZERO:
		facing = _swing
	Sound.play("shovel_swing")
	shovel_cooldown = shovel_time()
	for enemy in world.enemies.duplicate():
		if _in_cone(facing, enemy.position, enemy.stats.radius, SHOVEL_REACH, SHOVEL_ARC):
			if grew("festering"):
				_poison(enemy)
			var brittle: float = BRITTLE if "weeds" in relics and enemy.soaked >= SOAKED else 1.0
			enemy.hurt(shovel_damage() * brittle, position.direction_to(enemy.position) * SHOVEL_PUSH, true)
			world.shake = maxf(world.shake, 3.0)
	for pot in world.pots.duplicate():
		if _in_cone(facing, pot, 14.0, SHOVEL_REACH, SHOVEL_ARC):
			world.smash_pot(pot)
	for plant in world.plants.duplicate():
		if _in_cone(facing, plant.pos, 14.0, SHOVEL_REACH, SHOVEL_ARC):
			world.dig_up(plant)
	world.swing_at(facing, SHOVEL_REACH, SHOVEL_ARC)
	var ahead := Level.tile_of(position + facing * 58.0)
	Sound.clang(world.level, ahead, position + facing * 50.0)
	if world.level.tile_at(ahead) == Level.CRACKED:
		world.break_wall(ahead)


func _poison(enemy: Node2D) -> void:
	enemy.poison_left = maxf(enemy.poison_left, by_tier("festering", 0.0, 3.0, 3.0, 6.0))
	enemy.poison = maxf(enemy.poison, by_tier("festering", 0.0, 8.0, 14.0, 20.0))


func _dash_through() -> void:
	for enemy in world.enemies.duplicate():
		if enemy not in dash_struck and enemy.position.distance_to(position) < RADIUS + enemy.stats.radius + 10.0:
			dash_struck.append(enemy)
			enemy.hurt(28.0 * by_tier("tunnel", 1.0, 1.0, 1.8, 3.0) * clampf(1.0 - enemy.dug_left / DUG, 0.2, 1.0) * power(), dash_direction * 200.0)
			enemy.dug_left = DUG
			if tier("tunnel") == TIERS:
				enemy.slow_left = 2.0
				enemy.windup_left = 0.0 if enemy.title == "" and enemy != world.boss else enemy.windup_left


func spray_reach() -> float:
	return SPRAY_REACH * by_tier("sap", 1.0, 1.35, 1.5, 1.65)


func _spray(delta: float) -> void:
	spraying = true
	_look(aim)
	spend(SPRAY_COST * delta)
	var damage := SPRAY_DAMAGE * (1.0 + by_tier("sap", 0.0, 0.4, 0.7, 1.0)) * power()
	for enemy in world.enemies.duplicate():
		if _in_cone(aim, enemy.position, enemy.stats.radius, spray_reach(), SPRAY_ARC):
			enemy.slow_left = 1.0
			enemy.soaked += delta
			if "fermented" in synergies:
				_poison(enemy)
			if "candle" in relics and enemy.soaked >= SOAKED:
				_light(enemy)
			enemy.hurt(damage * delta, Vector2.ZERO)


## The Black Candle. The first flames leap over to whoever stands next to it, but no further, and wake nobody who sleeps.
func _light(enemy: Node2D) -> void:
	var fresh: bool = enemy.burn_left <= 0.0
	enemy.catch_fire()
	if not fresh:
		return
	var next: Node2D = null
	for other in world.enemies:
		var gap: float = other.position.distance_to(enemy.position)
		if other != enemy and other.burn_left <= 0.0 and other.alert and gap < (next.position.distance_to(enemy.position) if next != null else FIRE_LEAP):
			next = other
	if next != null:
		next.catch_fire()


func scoop_reach() -> float:
	return SCOOP_REACH * (1.8 if "gloves" in relics else 1.0)


## What does not fit in stays where it is, as a smaller pile.
func _scoop(delta: float) -> void:
	var reach := scoop_reach()
	var worth := 2.0 if "glutton" in relics else 1.0  # what one mulch from a pile is in the jar
	for pile in world.piles.duplicate():
		var room := pack_max() - pack_total()
		if room <= 0.01:
			return
		if brimful and room < minf(MOUTHFUL, pile.amount * worth):  # or he would nibble at it while he sprays
			continue
		if pile.pos.distance_to(position) > reach or not world.level.in_sight(position, pile.pos):
			continue
		pile.pos = pile.pos.move_toward(position, 420.0 * delta)
		if pile.pos.distance_to(position) < RADIUS + 6.0:
			var taken := minf(pile.amount * worth, room)
			pack[pile.family] += taken
			pile.amount -= taken / worth
			Ledger.add("scooped", taken)
			Sound.play("scoop_mulch")
			if pile.amount < CRUMB:
				world.piles.erase(pile)
				continue
			if pile.has("lain"):  # in the Heap: it does not get up at once
				pile.lain = 0.0
			if not brimful:
				tell("The jar is full. The rest stays here.")


## Takes mulch from every family in proportion and returns what was taken.
func spend(amount: float) -> Dictionary:
	var total := pack_total()
	var share := minf(amount / total, 1.0) if total > 0.0 else 0.0
	var taken := {}
	for family in pack:
		taken[family] = pack[family] * share
		pack[family] -= taken[family]
	return taken


func _compost(mulch: float) -> void:
	var taken := spend(mulch)
	var health := HEAL_PER_MULCH * by_tier("roots", 1.0, 1.5, 1.8, 2.2) * (0.5 if "glutton" in relics else 1.0) * (1.0 + bench("gut") / 100.0)
	for family in taken:
		composted[family] += taken[family]
		used[family] += taken[family]
		heal(taken[family] * health)
	if choices.is_empty() and composted.rotten + composted.bloom + composted.burrow >= mutation_cost():
		_sprout()


## Offers three growths, new ones or the next tier of what you have: two from the family you composted most of and one from the next.
## Where a family is used up, the others fill in.
func _sprout() -> void:
	var families := composted.keys()
	families.sort_custom(func(a, b): return composted[a] > composted[b])
	composted = {"rotten": 0.0, "bloom": 0.0, "burrow": 0.0}
	var left := families.map(func(family): return Content.MUTATIONS.keys().filter(func(id): return Content.MUTATIONS[id].family == family and tier(id) < TIERS))
	for from: int in [0, 0, 1, 2, 0, 1, 2, 0, 1, 1, 2, 2]:
		if choices.size() < CHOICES and not left[from].is_empty():
			choices.append(left[from].pop_at(world.rng.randi() % left[from].size()))


func grow(id: String) -> void:
	choices.clear()
	var info: Dictionary = Content.MUTATIONS[id]
	if grew(id):
		tiers[id] = tier(id) + 1
		tell("%s, tier %d: %s" % [info.name, tiers[id], info.more[tiers[id] - 2]])
		world.stir()
	else:
		mutations.append(id)
		tell("You sprout %s: %s" % [info.name, info.text])
	_match_synergies()


## With Comfortable Rot it is a good thing to be overfull, so that begins at a plain jar's worth however much fits in. Without it, Deep
## Pockets take what the jar cannot hold.
func _update_bloat(delta: float) -> void:
	var mulch := pack_total()
	brimful = mulch >= pack_max() - 0.01 or (brimful and mulch > pack_max() * PACK_CLEARED)
	if grew("comfy_rot"):
		bloated = mulch >= PACK - 0.01 or (bloated and mulch > PACK * PACK_CLEARED)
	else:
		bloated = brimful and "pack" not in relics
	if bloated and not lying:
		for enemy in world.enemies.duplicate():
			if enemy.position.distance_to(position) <= gas_reach():
				enemy.hurt(GAS_DAMAGE * by_tier("comfy_rot", 1.0, 1.0, 1.8, 3.0) * delta, Vector2.ZERO)


func gas_reach() -> float:
	return GAS_REACH * by_tier("comfy_rot", 1.0, 1.4, 1.8, 2.3)
