extends Node2D
## The undertaker: shovel, dash, scoop, spray and play dead. Mulch goes into the jar; playing dead turns it into health, growth and compost tea, and tea is what he sprays. What he holds and what he has on his
## back may be another tool out of the shed: its numbers are in tools.gd.

const Strength := preload("res://strength.gd")
const Content := preload("res://content.gd")
const Level := preload("res://level.gd")
const View := preload("res://view.gd")
const Ledger := preload("res://ledger.gd")
const Settings := preload("res://ui/settings.gd")
const Sound := preload("res://sound.gd")
const Tools := preload("res://tools.gd")
const Pairs := preload("res://pairs.gd")

const RADIUS := 16.0
const BASE_HP := 100.0
const SPEED := 250.0
const HIT_GRACE := 0.5

const AT_ONCE := 0.12  # what readies the next swing at once still lets this one be seen
const ROUND := TAU + 0.01  # or whoever stands exactly behind him is missed
const AT_FEET := 52.0  # whoever is raked in ends up so far from his middle
const RAKED := 34.0  # and mulch so far
const HAUL_SPEED := 700.0  # the rake has hooked into somebody who does not budge
const HAUL_LEAST := 25.0  # for less than this he does not leave the ground
const TRAP_REACH := 16.0  # from the teeth of the rake that lies there

const DASH_SPEED := 820.0
const DASH_TIME := 0.18
const DASH_COOLDOWN := 0.8
const BURROW_TIME := 0.4
const BURROW_SPEED := 600.0  # five tiles; a dash is three

const PACK := 100.0  # the plain jar
const POCKETS := 40.0
const PACK_CLEARED := 0.7  # an overfull pack keeps smoking until it is down to this share
const SCOOP_REACH := 130.0
const SCOOP_SLOW := 0.6
const HEAVY := 50.0  # The Brass Weight: from so much mulch on he bowls them over
const LIGHT := 10.0  # up to so much he flies
const STRIDE := 4.0 / 3.0
const TOPPLED := 0.6  # seconds
const MOUTHFUL := 10.0  # an overfull jar takes nothing of a pile until this much of it fits in again
const FALL_TIME := 0.25  # The Stage Fall: he has to drop this shortly before the blow
const STAGED := 0.5  # what is left of it then
const STAGED_TIME := 0.6
const CRUMB := 0.5  # less than this is not left lying

const COLD := 1.0  # seconds of Cold Tea that interrupt a wind-up
const CHILLED := 0.5  # and how long that lasts
const SWALLOW := 34.0  # from the horn of Old Wheezer
const TWO_MOUTHS := 160.0  # how fast mulch still comes to him while the Count breathes in too
const PUFF_APART := 0.12  # radians between two things that come out together
const COUGH_REACH := 170.0
const COUGH_DAMAGE := 20.0
const COUGH_PUSH := 700.0
const COUGH_COST := 15.0  # mulch
const COUGH_BREATH := 0.4  # seconds of breath it takes
const SOAKED := 0.49  # seconds of spray until something is wet enough to turn brittle or catch fire
const FIRE_LEAP := 120.0

const GAS_DAMAGE := 9.0  # per second
const GAS_REACH := 100.0
const GAS_SLOW := 0.6

const SETTLE_TIME := 0.5  # lying still this long makes you look dead
const RISE_TIME := 0.35
const COMPOST_RATE := 24.0  # mulch per second
const CHOICES := 3  # growths to pick from when the root is full
const HEAL_PER_MULCH := 0.5
const CRUST_PER_MULCH := 0.25  # whatever makes mulch heal better does nothing for the crust
const TIERS := 3  # how often the same thing can grow on you
const JOINS_IN := 2  # from this tier on a growth works together with others
const LOOPS := 6  # on his belt, one for each relic

const THORN_DAMAGE := 22.0
const THORN_REST := 1.0  # between two pricks for whoever lies on a corpse
const THORN_TOUCH := 14.0  # as good as touching
const WORM_REACH := 450.0  # how far the worms go for mulch
const WORM_SPEED := 260.0
const WAKE_REACH := 135.0
const MOLD_HP := 35.0

const SPREE_TIME := 3.0
const SPREE_MOST := 5  # kills in a row that heal more each time
const SPATS_TIME := 1.5
const ROLL_REACH := 40.0  # what the Hearse Wheel runs over
const ROLL_LEAST := 5.0  # so much mulch has to go into the jar for another dash
const ROLL_SPARES := 1.0  # and so much of the jar it leaves free
const TWITCH := 0.85  # who gets up again sooner than he could without any relic has not gathered himself: Pumpkin Wake is weaker
const DUG := 0.6  # nor does Tunnel Dash hurt the same one as much again so soon

const TUG := 0.42  # at a bell rope: he reaches up ...
const TUG_AT := 0.5  # ... and at this share of it he tugs
const QUIET := 3.0  # so long after a swing, a spray or a dash the Nightshade hides him again
const VOLUNTEER := 25.0  # mulch for each
const VOLUNTEER_TIME := 10.0

const SEED_TIME := 10.0
const SEED_SPEED := 340.0
const SEED_HP := 0.25  # share of full health after resprouting

var world: Node2D
var hp := BASE_HP
var aim := Vector2.RIGHT  # where the pointer is: spray and gourds go there
var facing := Vector2.DOWN  # where he looks: the way he last walked, or where he swings. The shovel hits there
var pack := {"rotten": 0.0, "bloom": 0.0, "burrow": 0.0}
var stale := 0.0  # so much of it was mulch once before: it heals, brews and weighs, but nothing grows from it
var choices := []  # what could grow on you now; everything waits until you `grow` one of them
var lent := {}  # wares raised for this run only: id -> levels. Never among what he has bought
var found: Array[String] = []  # the relics of the dungeons, for this run: see Content.FOUND. They take no loop on his belt
var given := 0  # growths he has traded away in this run: what grows next costs as if he still had them
var burrowing := false
var refusals := 0  # Fussy Appetite: how often he may still send all three back in this grave
var _refused: Array[String] = []  # the ones he has sent back from this offer
var _shown := {}  # growth -> how often it has been on offer in this grave
var _tastes := []  # the families of this offer, the one he composted most of first
var crust := 0.0  # what has set on him at full health: blows wear it down before they reach him
var flask := 0  # full jars in the Hip Flask
var staged := 0.0  # runs down after a Stage Fall that worked
var _dropped := INF  # seconds since he pressed to play dead
var _awake_since := -9  # the tick in which a menu was closed
var tea := 0.0  # in the right tank, in seconds of spray
var brewing := false  # some of it is just being made
var composted := {"rotten": 0.0, "bloom": 0.0, "burrow": 0.0}
var used := {"rotten": 0.0, "bloom": 0.0, "burrow": 0.0}  # the same, over the whole run: the Count can taste it
var mutations: Array[String] = []
var relics: Array[String] = []
var tiers := {}  # mutation -> how often it has grown, from the second time on
var mold_used := 0  # killing blows survived
var dandelion_used := false
var seed_left := 0.0  # above 0: a drifting dandelion seed looking for soil
var synergies: Array[String] = []
var offers := 0  # how often something wanted out
var brimful := false  # it was full, and has not been emptied by much since
var bloated := false  # brimful, and suffering from it
var lying := false
var spraying := false
var scooping := false
var held := Tools.made("shovel", 0)  # the tool in his hand, with the steps he has bought: see tools.gd
var worn := Tools.made("sprayer", 0)  # and the one on his back
var tug_left := 0.0
var swung := {"way": Vector2.DOWN, "reach": 0.0, "arc": 0.0, "round": false}  # the last swing as it hit, for the picture
var quills := 0  # Hedgehog's Grudge: on his back
var quiet_left := 0.0  # Nightshade: since he last did something one would notice
var trap := {}  # the rake beside his corpse: {pos, left, sprung, under}
var risen_left := 0.0  # the next cut goes all the way round
var breathing := false  # Old Wheezer
var breath := 0.0  # seconds
var loads: Array[String] = []  # what is stuck in the horn: "thorn", "spore", a family of mulch or a vermin
var hook: Node2D = null  # whom the rake is pulling him to
var _hook_left := 0.0  # how far it still pulls
var _walks := Vector2.ZERO
var _early := false  # the next swing is ready before its time
var _stabs := 0
var mourned_left := 0.0  # Convincing: they take him for dead so long, whatever he does
var _slops := 0  # swings with an overfull jar since he last let go
var _fed := 0.0  # mulch composted since the last Volunteer got up
var still_time := 0.0
var rise_left := 0.0
var dash_left := 0.0
var dash_cooldown := 0.0
var dash_direction := Vector2.RIGHT
var dash_struck := []
var _stride := 1.0  # The Brass Weight: this dash goes so much further
var _ballast := false  # or it bowls small vermin over
var dashed_from := Vector2.INF  # where his last dash in this world began
var _rolled := 0.0  # mulch the Hearse Wheel has run over in this dash
var _rung := false  # the Safety Bell has rung since he lay down
var shovel_cooldown := 0.0
const GOURD_TIME := 7.0
const GOURD_THROW := 230.0
var gourd_cooldown := 0.0
var snared_left := 0.0  # tangled in a tripwire
var grace_left := 0.0  # nothing can hurt him for so long: after a blow, after a door, sprouted anew
var sore_left := 0.0  # so long one sees that something has hit him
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
var _told_stale := false
var _swing := Vector2.ZERO  # where he has turned for the swing he is in; ZERO: he swings the way he looks anyway
var _kept := ""  # what goes on by itself, for those who would rather press once than hold


func _input(event: InputEvent) -> void:
	if event is InputEventMouseMotion:
		_mouse_aim = true
	elif event is InputEventJoypadMotion and absf(event.axis_value) > 0.4:
		_mouse_aim = false


func _notification(what: int) -> void:
	if what == NOTIFICATION_UNPAUSED:
		_awake_since = Engine.get_physics_frames()


func equip(hand: String, back: String) -> void:
	held = Tools.made(hand, world.progress.steps(hand))
	worn = Tools.made(back, world.progress.steps(back))
	trap = {}
	hook = null
	loads.clear()
	breath = 0.0
	risen_left = 0.0


## Whether the tools he carries have learned this step.
func can(step: String) -> bool:
	return step in held.can or step in worn.can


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


## Levels bought at the potting bench, and what a dungeon has put on top for this run.
func perk(id: String) -> int:
	return world.progress.level(id) + lent.get(id, 0)


## What they add up to: a number, or percent. `more`: what it would be with so many levels on top.
func bench(id: String, more := 0) -> float:
	var at := perk(id) + more
	var gives: Array = world.progress.UPGRADES[id].gives
	return 0.0 if at == 0 else float(gives[at - 1] if at <= gives.size() else Content.ABOVE[id])


## How many levels of this ware a dungeon could still give him.
func lift(id: String) -> int:
	if id in Content.NOT_LENT or id in ["brew", "tank"] and worn.cost <= 0.0:
		return 0
	var most: int = world.progress.UPGRADES[id].levels + (1 if Content.ABOVE.has(id) else 0)
	return clampi(most - perk(id), 0, Content.LEVELS_UP)


## They are his until the run ends, and he has the use of them at once.
func lend(id: String) -> void:
	var before := {"health": max_hp(), "jars": flask_max(), "fussy": bench("fussy")}
	lent[id] = lent.get(id, 0) + lift(id)
	hp += max_hp() - before.health
	flask += flask_max() - before.jars
	refusals += int(bench("fussy") - before.fussy)
	_match_synergies()


func power() -> float:
	return 1.0 + Strength.now.power * mutations.size() + Strength.now.power_more * _regrown() + bench("blade") / 100.0


func max_hp() -> float:
	return BASE_HP + Strength.now.health * mutations.size() + Strength.now.health_more * _regrown() + bench("coat") + (30.0 if "jar_lid" in relics else 0.0) - (35.0 if "tooth" in relics else 0.0)


func pack_max() -> float:
	return PACK + (POCKETS if "pack" in relics else 0.0) + bench("satchel")


## What the right tank holds, in seconds of spray.
func tea_max() -> float:
	return Strength.now.tea_tank + bench("tank")


## What so much mulch gives. Old Wheezer has nothing to put it in.
func tea_from(mulch: float) -> float:
	if worn.cost <= 0.0:
		return 0.0
	return mulch / 100.0 * Strength.now.tea_tank * Strength.now.tea_share[perk("brew")] * (0.5 if "glutton" in relics else 1.0)


func pack_total() -> float:
	return pack.rotten + pack.bloom + pack.burrow


func mutation_cost() -> float:
	var many := growths() + given
	return Strength.now.full if growths() == TIERS * Content.places() else Strength.now.first + Strength.now.step * many + Strength.now.dear * maxi(many - Strength.now.dear_from, 0)


## What the crust can take; 0 without one from the bench.
func crust_max() -> float:
	return bench("crust")


## How many jars fit into the flask; 0 without one.
func flask_max() -> int:
	return int(bench("flask"))


## A jar out of the flask. False when it is empty or he is whole.
func drink() -> bool:
	if flask == 0 or hp >= max_hp():
		return false
	flask -= 1
	heal(world.JAR_HEAL)
	Sound.play("jar_drunk")
	return true


## True while sighted enemies take you for a corpse.
func looks_dead() -> bool:
	return lying and still_time >= SETTLE_TIME * worn.settle * (0.5 if "pallor" in relics else 1.0)


## Lying still does not help: something that goes by smell is awake and after him.
func smelled_out() -> bool:
	return "rooted" not in synergies and world.enemies.any(func(enemy): return not enemy.stats.sighted and enemy.hp > 0.0 and enemy.alert and enemy.unseen <= 0.0 and enemy.sleep_left <= 0.0 and enemy.lured_left <= 0.0)


## Vermin see and smell him only from half as far.
func unnoticed() -> bool:
	return grew("nightshade") and quiet_left <= 0.0


## More than the jar wants to hold, whether or not that slows him.
func overfull() -> bool:
	return brimful or bloated


func heal(amount: float) -> void:
	hp = clampf(hp + amount, 0.0, max_hp())


## One of them is dead. With Mourner's Locket that heals, and more so when they go one after the other.
func mourn() -> void:
	if "locket" not in relics:
		return
	_spree = mini(_spree + 1, SPREE_MOST) if _spree_left > 0.0 else 1
	_spree_left = SPREE_TIME
	heal(2.0 * _spree)


## `instead`: which one goes back into the ground for it.
func take_relic(id: String, instead := "") -> void:
	relics.erase(instead)
	relics.append(id)
	Ledger.add("relics")
	Ledger.add("took_" + id)
	hp = minf(hp + (30.0 if id == "jar_lid" else 0.0), max_hp())
	var info: Dictionary = Content.CURSED.get(id, Content.RELICS.get(id))
	spend(maxf(pack_total() - pack_max(), 0.0))
	tell("%s: %s" % [info.name, info.text])
	_match_synergies()


## Everything on him with its tier.
func grown() -> Dictionary:
	var tier_of := {}
	for id in mutations:
		tier_of[id] = tier(id)
	return tier_of


## What sits where this would grow, or "".
func in_place_of(id: String) -> String:
	for other in mutations:
		if other != id and Content.MUTATIONS[other].place == Content.MUTATIONS[id].place:
			return other
	return ""


## Which pairs work, with these growths and their tiers and these relics.
static func pairs(growing: Dictionary, held: Array) -> Array:
	return Content.SYNERGIES.keys().filter(func(id): return Content.SYNERGIES[id].needs.all(func(need): return Pairs.has_half(need, growing, held, JOINS_IN)))


## The same as a line for a card: what that would wake and what it would end.
func changes(growing: Dictionary, held: Array) -> String:
	var then := pairs(growing, Pairs.halves(self, held))
	var says := []
	for id: String in Content.SYNERGIES:
		if (id in then) != (id in synergies):
			says.append(("Wakes " if id in then else "Ends ") + Content.SYNERGIES[id].name)
	return ". ".join(says)


func _match_synergies() -> void:
	var now := pairs(grown(), Pairs.halves(self, relics))
	for id: String in now:
		if id not in synergies:
			tell("%s! %s" % [Content.SYNERGIES[id].name, Content.SYNERGIES[id].text])
	synergies.assign(now)


func tell(text: String) -> void:
	news = text
	news_left = 4.0 if text.length() <= 50 else 6.0  # nobody reads fifteen words in four seconds, least of all in a fight
	glow = 0.8


func _physics_process(delta: float) -> void:
	brewing = false
	if world.over != "" or world.pulled() > 0.0 or world.held():
		return
	dash_cooldown = maxf(dash_cooldown - delta, 0.0)
	shovel_cooldown = maxf(shovel_cooldown - delta, 0.0)
	grace_left = maxf(grace_left - delta, 0.0)
	sore_left = maxf(sore_left - delta, 0.0)
	snared_left = maxf(snared_left - delta, 0.0)
	gourd_cooldown = maxf(gourd_cooldown - delta, 0.0)
	spats_left = maxf(spats_left - delta, 0.0)
	_spree_left = maxf(_spree_left - delta, 0.0)
	_prick_left = maxf(_prick_left - delta, 0.0)
	_woken += delta
	glow = maxf(glow - delta, 0.0)
	staged = maxf(staged - delta, 0.0)
	_dropped += delta
	news_left = maxf(news_left - delta, 0.0)
	risen_left = maxf(risen_left - delta, 0.0)
	quiet_left = maxf(quiet_left - delta, 0.0)
	mourned_left = maxf(mourned_left - delta, 0.0)
	if not Input.is_action_pressed("shovel"):
		_slops = 0
	spraying = false
	breathing = false
	scooping = false
	if seed_left > 0.0:
		_drift(delta)
		return
	_update_bloat(delta)
	# Turned so that up on the stick is up on the screen, and two keys together follow the tunnels.
	var move := View.walk(Input.get_vector("left", "right", "up", "down"))
	_walks = move
	if lying and "short_cut" in found and looks_dead() and dash_cooldown <= 0.0 and Input.is_action_just_pressed("dash"):
		_get_up()
		_burrow(move)
	elif lying and "salts" in relics and Input.is_action_just_pressed("dash") and (looks_dead() or dash_cooldown <= 0.0):
		_get_up()
		_update_aim(move)
		_dash(move)
	if _kept != "" and (Input.is_action_just_pressed("dash") or Input.is_action_just_pressed("shovel") or _kept == "spray" and worn.cost > 0.0 and tea <= 0.0):
		_kept = ""
	for action in ["play_dead", "scoop", "spray"]:  # noticed here, or a tap in the middle of a dash would be lost
		if Settings.now[action] == "press" and Input.is_action_just_pressed(action) and not (action == "spray" and worn.cost > 0.0 and tea <= 0.0):  # a dry tank ends nothing else
			_kept = "" if _kept == action else action
	if Input.is_action_just_pressed("play_dead") and _holds("play_dead"):  # with "press once" the second press gets him up
		_dropped = 0.0
	if Input.is_action_just_pressed("drink") and not lying and Engine.get_physics_frames() > _awake_since + 1:  # B may only have closed a menu
		drink()

	if hook != null and (Input.is_action_just_pressed("dash") and dash_cooldown <= 0.0 or _holds("play_dead")):
		hook = null
	if hook != null:
		_haul(delta)
		return

	if dash_left > 0.0:
		dash_left -= delta
		if burrowing:  # down there he touches nobody and nothing
			_move(dash_direction * BURROW_SPEED * delta)
			burrowing = dash_left > 0.0
			return
		_move(dash_direction * DASH_SPEED * _stride * delta)
		if _ballast:
			_bowl_over()
		if grew("tunnel"):
			_dash_through()
		if "wheel" in relics:
			_roll_over()
		world.sprouts.pass_by()
		if "carried" in synergies:
			world.pairs.pass_by()
		if dash_left <= 0.0:
			world.sprouts.pull_up()
		return

	if _holds("play_dead"):
		tug_left = 0.0
		var lay := lying
		_rung = _rung and lying
		lying = true
		breath = 0.0
		var dead_before := looks_dead()
		still_time += delta
		if not lay and tier("unmade_bed") == TIERS and world.sprouts.in_bed(position):  # who made it lies in it
			still_time += SETTLE_TIME * worn.settle
		if looks_dead():
			if not dead_before:
				_settle()
			Ledger.add("lain", delta)
			_compost(COMPOST_RATE * (1.0 + bench("urea") / 100.0) * delta)
			if tier("worm") == TIERS:
				_call_worms(delta)
		if grew("thorns") and _prick_left <= 0.0:
			_prick()
		world.sprouts.lie(delta)
		if not trap.is_empty():
			_watch_trap()
		return
	if lying:
		_get_up()
	if rise_left > 0.0:
		rise_left -= delta
		return

	tug_left = maxf(tug_left - delta, 0.0)
	if tug_left <= 0.0:
		_update_aim(move)
	if Input.is_action_just_pressed("dash") and dash_cooldown <= 0.0:
		tug_left = 0.0
		_dash(move)
		return
	if tug_left > 0.0:  # both hands are on the rope
		return
	if Input.is_action_pressed("shovel") and shovel_cooldown <= (maxf(shovel_time() - AT_ONCE, 0.0) if _early else 0.0):
		_swing_shovel()
	if worn.has("pull"):
		if _holds("spray"):
			_breathe(delta)
		elif breath > 0.0:
			_puff()
	elif _holds("spray") and tea > 0.0:
		_spray(delta)
	if Input.is_action_just_pressed("spray") and tea <= 0.0 and worn.cost > 0.0:
		Sound.play("spray_empty")
	if Input.is_action_just_pressed("use") and not world.usable().is_empty():
		world.use(world.usable())
	if Input.is_action_just_pressed("throw") and "gourd" in relics and gourd_cooldown <= 0.0:
		gourd_cooldown = GOURD_TIME
		_look(aim)
		world.throw_gourd(position, position + aim * GOURD_THROW)
	scooping = _holds("scoop") and not (held.has("handle") and shovel_cooldown > 0.0)  # both hands are on the scythe
	if scooping:
		_scoop(delta)
	var speed := SPEED * (1.0 + bench("boots") / 100.0)
	var spared := 0.5 if perk("boots") > 0 else 0.0  # the share of both that good soles take off
	speed *= lerpf(GAS_SLOW, 1.0, spared) if bloated and not grew("comfy_rot") else 1.0
	speed *= lerpf(SCOOP_SLOW, 1.0, spared) if scooping and "gloves" not in relics else 1.0
	speed *= worn.walk if breathing else 1.0
	speed *= 1.5 if spats_left > 0.0 else 1.0
	speed *= 0.9 if "hourglass" in relics else 1.0
	speed *= 0.3 if snared_left > 0.0 else 1.0
	_move(move * speed * delta)


## Up on his toes and down again, his face to the rope.
func tug(at: Vector2) -> void:
	tug_left = TUG
	facing = position.direction_to(at)
	aim = facing
	scooping = false


func _dash(move: Vector2) -> void:
	dash_direction = move.normalized() if move != Vector2.ZERO else facing
	dash_left = DASH_TIME
	_weigh_in()
	dash_struck.clear()
	dashed_from = position
	_rolled = 0.0
	dash_cooldown = DASH_COOLDOWN * by_tier("paws", 1.0, 0.6, 0.5, 0.33)
	quiet_left = QUIET
	world.sprouts.set_off()
	if "spats" in relics:
		spats_left = DASH_TIME + SPATS_TIME
	if "truffle" in relics:
		world.truffles.append({"pos": position, "left": 8.0})


## The Brass Weight: what the jar weighs as he sets off is what this dash is like.
func _weigh_in() -> void:
	var weighs := "brass_weight" in found
	_ballast = weighs and pack_total() >= HEAVY
	_stride = STRIDE if weighs and pack_total() <= LIGHT else 1.0


## Small vermin he runs into lie down for a moment. It does them no harm, and the same one stays up for a while afterwards.
func _bowl_over() -> void:
	for enemy in world.enemies:
		if enemy.position.distance_to(position) < RADIUS + enemy.stats.radius + 10.0 and enemy.stats.radius <= world.sprouts.SMALL and enemy.topple(TOPPLED):
			Sound.play("scale_tips", enemy.position)


## The Short Cut. Rock and ponds stop him, as they stop the moles he has it from.
func _burrow(move: Vector2) -> void:
	dash_direction = move.normalized() if move != Vector2.ZERO else facing
	dash_left = BURROW_TIME
	burrowing = true
	rise_left = 0.0
	dash_struck.clear()
	dashed_from = position
	_rolled = 0.0
	dash_cooldown = BURROW_TIME + DASH_COOLDOWN * by_tier("paws", 1.0, 0.6, 0.5, 0.33)
	Sound.play("mole_dig", position)


## Slow Puncture throws him the other way. It is a dash in everything but what it costs.
func blown(way: Vector2) -> void:
	dash_direction = way
	dash_left = DASH_TIME
	_weigh_in()
	dash_struck.clear()
	dashed_from = position
	_rolled = 0.0


## Whether you are at it: the button is down, or with "press once" it was pressed and nothing has ended it since. Only one
## thing at a time goes on by itself.
func _holds(action: String) -> bool:
	return _kept == action if Settings.now[action] == "press" else Input.is_action_pressed(action)


## From now on he looks dead.
func _settle() -> void:
	Ledger.add("played_dead")
	if pack_total() > 0.0:
		Ledger.add("compostings")
	if "pack" in relics:  # what does not fit into the jar itself, all at once
		_compost(maxf(pack_total() - pack_max() + POCKETS, 0.0))
	if held.has("springs") and trap.is_empty():  # once a nap, however often he flinches
		_lay_trap()
	if "bell" in relics and not _rung and dashed_from != Vector2.INF:
		_rung = true
		world.ring_bell(dashed_from)


func _get_up() -> void:
	if looks_dead() and grew("pumpkin"):
		var gathered := pow(clampf(_woken / TWITCH, 0.2, 1.0), 1.7)  # at half the pace not half as strong but less, or twitching would beat the shovel
		_woken = 0.0
		world.shake = maxf(world.shake, 8.0)
		glow = 0.4
		for enemy in world.enemies.duplicate():
			if enemy.position.distance_to(position) <= WAKE_REACH * by_tier("pumpkin", 1.0, 1.0, 1.25, 1.5) + enemy.stats.radius:
				enemy.hurt(Strength.now.wake[tier("pumpkin")] * gathered * power(), position.direction_to(enemy.position) * 400.0)
		if "fungal_cap" in synergies:
			world.clouds.append({"pos": position, "radius": WAKE_REACH, "left": 2.5, "dps": Strength.now.cap_cloud, "hurts": "vermin"})
	if grew("unmade_bed") and looks_dead() and still_time >= world.sprouts.BED_AFTER:
		world.sprouts.make_bed(position)
	if looks_dead() and "spare_coat" in relics:
		world.leave_coat(position)
	if looks_dead() and "wrong_side" in synergies:
		world.pairs.wake_up(position)
	if looks_dead() and "haunting" in synergies:
		world.pairs.haunt(position)
	if held.has("rise") and still_time >= held.rise:
		risen_left = held.rise_time
	lying = false
	trap = {}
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


## A blow. `attacker` is null for traps, hazards and whatever flies; `by` names who it was,
## `what` what a boss was doing when it left his hands, if that was a while ago.
func hurt(amount: float, attacker: Node2D, by := "", what := "") -> void:
	if dash_left > 0.0 or grace_left > 0.0 or world.is_safe():
		return
	if seed_left > 0.0:
		_die(by)
		return
	grace_left = HIT_GRACE
	sore_left = HIT_GRACE
	hook = null
	if perk("fall") > 0 and lying and _dropped <= FALL_TIME:  # he was on his way down anyway
		_dropped = INF
		staged = STAGED_TIME
		amount *= STAGED
		if not looks_dead():
			still_time = SETTLE_TIME * worn.settle
			_settle()
	elif "pallor" in relics and looks_dead() and not _shrugged:
		_shrugged = true
	else:
		still_time = 0.0  # a corpse that flinches is not a corpse
	world.shake = maxf(world.shake, 9.0)
	if attacker != null and grew("thorns"):
		attacker.hurt(THORN_DAMAGE * tier("thorns"), position.direction_to(attacker.position) * 160.0)
	Sound.play("hurt")
	quills = mini(quills + 1, int(by_tier("hedgehog", 0, 5, 8, 8)))
	var whistles := grew("puncture") and overfull()
	_lose(amount * (0.5 if whistles else 1.0), by, what)
	if whistles and hp > 0.0 and world.over == "":
		world.sprouts.whistle(attacker)


## Slow damage from spore clouds. It does not make you flinch.
func sicken(amount: float, by := "", what := "") -> void:
	if dash_left <= 0.0 and seed_left <= 0.0:
		_lose(amount, by, what, true)


func _lose(amount: float, by: String, what := "", seeps := false) -> void:
	if immortal or world.is_safe():  # your thorns may have just beaten the boss
		return
	var harm: float = amount * world.progress.factor("damage")
	if not seeps and crust > 0.0:  # a blow wears the crust down by half of its strength, and only what breaks through reaches him
		var worn_off := floorf(harm / 2.0)
		harm = 0.0 if worn_off <= crust else harm - 2.0 * crust
		crust = maxf(crust - worn_off, 0.0)
	if world.fight != null:
		if what == "":
			what = world.doing(by)
		world.fight.took(by if what == "" else by + ":" + what, minf(harm, hp), seeps)
	hp -= harm
	if hp <= 0.0 and mold_used < tier("mold"):
		mold_used += 1
		hp = MOLD_HP * by_tier("mold", 1.0, 1.0, 1.0, 1.6)
		var more := tier("mold") - mold_used
		Sound.play("mold_holds" if more > 0 else "mold_tears")
		tell("Stubborn Mold keeps you standing: " + ("that was the last time" if more == 0 else "%d left" % more))
		if "convincing" in synergies:
			world.pairs.pass_away()
	if hp <= 0.0:
		hp = 0.0
		if "dandelion" in relics and not dandelion_used:
			dandelion_used = true
			seed_left = SEED_TIME
			if "funeral" in synergies:
				world.pairs.bury(position, SEED_TIME)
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
	world.allies.assign(world.allies.filter(func(ally): return not ally.has("body")))  # he is back in it
	hp = max_hp() * SEED_HP
	grace_left = 1.5
	world.shake = 8.0
	tell("You resprout")


## Drops whatever you were doing: a hand has you, or you land in the next strata.
func let_go() -> void:
	_kept = ""
	lying = false
	trap = {}
	spraying = false
	breathing = false
	brewing = false
	breath = 0.0
	risen_left = 0.0
	_early = false
	scooping = false
	still_time = 0.0
	rise_left = 0.0
	dash_left = 0.0
	burrowing = false
	shovel_cooldown = 0.0
	snared_left = 0.0
	grace_left = 0.0
	sore_left = 0.0


func _move(step: Vector2) -> void:
	position = world.beside_abyss(world.level.slide(position, step, RADIUS))


func _update_aim(move: Vector2) -> void:
	var stick := Input.get_vector("aim_left", "aim_right", "aim_up", "aim_down")
	if move != Vector2.ZERO:
		facing = move.normalized()
	if stick.length() > 0.3:  # the right stick turns him
		aim = View.laid.affine_inverse().basis_xform(stick).normalized()  # a direction, so without the height he stands at
		facing = aim
	elif _mouse_aim:
		aim = position.direction_to(points_at(get_global_mouse_position()))
	elif move != Vector2.ZERO:
		aim = move.normalized()
	_look(facing)


## Where on the map somebody stands whose middle the pointer lies on. In a house a place further up or down the stairs or on another floor may
## lie in the same line: of those one can stand on, the one nearest to his own height is meant.
func points_at(pointer: Vector2) -> Vector2:
	var best: Vector2 = View.flat(pointer + Vector2(0, 25))
	if View.stands.is_empty():
		return best
	var back: Transform2D = View.laid.affine_inverse()
	var least := INF
	var over := 0.0
	var step: float = View.STOREY / 32.0
	for i in 65:  # from the highest floor down to the lowest one
		var height: float = View.STOREY - i * step
		var gap: float = height - View.lift_at(back * (pointer + Vector2(0, 25 + height)))
		if gap == 0.0 or i > 0 and gap * over < 0.0:
			height += step * gap / (gap - over) if gap != 0.0 else 0.0  # the floor lies between two steps
			var there: Vector2 = back * (pointer + Vector2(0, 25 + height))
			# not on the bare side of a floor or of the stairs, where nobody stands
			if absf(height - View.lift_at(there)) < 1.0 and absf(height - View.his_floor) < least and not world.level.blocked(there, 0.0):
				least = absf(height - View.his_floor)
				best = there
		over = gap
	return best


## Turns him, but not out of a swing.
func _look(way: Vector2) -> void:
	facing = _swing if _swing != Vector2.ZERO and shovel_cooldown > maxf(shovel_time() - View.SHOVEL_SWING, 0.0) else way


## The same for the shovel, which does not reach from one floor to another.
func _meets(way: Vector2, at: Vector2, radius: float, reach: float, arc: float) -> bool:
	return _in_cone(way, at, radius, reach, arc) and not world.apart(position, at)


func _in_cone(way: Vector2, at: Vector2, radius: float, reach: float, arc: float) -> bool:
	var offset := at - position
	return offset.length() <= reach + radius and absf(way.angle_to(offset)) <= arc / 2.0 and world.level.in_sight(position, at)


func shovel_damage() -> float:
	return _sharpened(held.damage)


## Whatever makes the shovel hit harder does the same for every other tool in his hand. All of it goes into one sum, and the Good Arm on top.
func _sharpened(harm: float, brittle := false) -> float:
	return harm * Strength.now.arm[tier("good_arm")] * (power() + (Strength.now.nail if "nail" in relics else 0.0) + (Strength.now.tooth if "tooth" in relics else 0.0) + (Strength.now.weeds if brittle else 0.0))


func shovel_time() -> float:
	return held.every * Strength.now.claw[tier("claw")] / (0.9 if "hourglass" in relics else 1.0)


## Where a swing would go now.
func swings_to() -> Vector2:
	return aim if _mouse_aim and Settings.now.swing == "mouse" else facing


func swing_arc() -> float:
	return ROUND if risen_left > 0.0 else deg_to_rad(held.arc)


## With the mouse he turns to the pointer first, unless you would rather have him swing the way he walks.
func _swing_shovel() -> void:
	_swing = aim if _mouse_aim and Settings.now.swing == "mouse" else Vector2.ZERO
	if _swing != Vector2.ZERO:
		facing = _swing
	Sound.play("shovel_swing")
	shovel_cooldown = shovel_time()
	_early = false
	var reach: float = held.reach
	var arc := swing_arc()
	var harm: float = held.rise_harm if risen_left > 0.0 else 1.0
	swung = {"way": facing, "reach": reach, "arc": arc, "round": risen_left > 0.0}
	risen_left = 0.0
	var landed := 0
	var felled := 0
	var noticed := tier("nightshade") < TIERS  # somebody saw it who lived to tell
	hook = null
	for enemy in world.enemies.duplicate():
		if _meets(facing, enemy.position, enemy.stats.radius, reach, arc):
			if grew("festering"):
				_poison(enemy)
			var brittle: bool = "weeds" in relics and enemy.soaked >= SOAKED
			var blow := _sharpened(held.damage * harm, brittle)
			if held.has("handle") and enemy.position.distance_to(position) - enemy.stats.radius < held.handle:
				blow = _sharpened(held.handle_damage, brittle)
			if held.has("crumb") and landed == 0:
				_knock_loose(enemy)
			landed += 1
			var saw: bool = enemy.alert or enemy == world.boss
			if grew("good_arm") and world.sprouts.throw(enemy, aim if _mouse_aim else facing, blow):
				noticed = true
				continue
			if tier("nightshade") > 1 and not saw:
				blow *= 2.0
				Sound.play("unseen_blow", enemy.position)
			enemy.venom += blow * Strength.now.venom[tier("festering")]
			enemy.hurt(blow, position.direction_to(enemy.position) * maxf(held.push, 1.0), true)
			felled += int(enemy.hp <= 0.0)
			noticed = noticed or saw or enemy.hp > 0.0
			if held.has("drag") and not enemy.get("asleep"):
				if enemy.stands_firm():
					_hook(enemy)
				enemy.drag(position, clampf(enemy.position.distance_to(position) - AT_FEET - enemy.stats.radius * 0.5, 0.0, held.drag))
			if held.has("bleeds") and not enemy.get("asleep"):
				enemy.bleed = held.bleeds
				enemy.bleed_left = held.bleed_time
			world.shake = maxf(world.shake, 3.0)
	if noticed or landed == 0:
		quiet_left = QUIET
	world.pairs.let_loose(aim if _mouse_aim else facing)
	if grew("boiling") and overfull():
		_slops += 1
		world.sprouts.slop(aim if _mouse_aim else facing, _slops)
	for pot in world.pots.duplicate():
		if _meets(facing, pot, 14.0, reach, arc):
			world.smash_pot(pot)
	for plant in world.plants.duplicate():
		if _meets(facing, plant.pos, 14.0, reach, arc):
			world.dig_up(plant)
	if held.has("drag"):
		for pile in world.piles:
			if pile.pos.distance_to(position) > RAKED and _meets(facing, pile.pos, 10.0, reach, arc):
				pile.raked = position + position.direction_to(pile.pos) * RAKED
	if world.fight != null:
		world.fight.swings += 1
		world.fight.landed += int(landed > 0)
	var batted: int = world.swing_at(facing, reach, arc)
	_early = batted > 0 and can("quick_wrist") or felled >= 3 and can("harvest_home")
	var ahead := Level.tile_of(position + facing * 58.0)
	Sound.clang(world.level, ahead, position + facing * 50.0)
	if world.level.tile_at(ahead) == Level.CRACKED:
		world.break_wall(ahead)


## The rake holds on to whoever is too heavy for it, and if he is walking at them anyway, it takes him there. Only over open ground.
func _hook(enemy: Node2D) -> void:
	var far: float = _short_of(enemy)
	if enemy.hp <= 0.0 or enemy.get("buried") or enemy.get("awake") == false or far < HAUL_LEAST or _walks.dot(position.direction_to(enemy.position)) < 0.5 or hook != null and far > _short_of(hook):
		return
	hook = enemy
	_hook_left = held.drag


## How far he is from standing right in front of them.
func _short_of(enemy: Node2D) -> float:
	return enemy.position.distance_to(position) - enemy.stats.radius - AT_FEET


func _haul(delta: float) -> void:
	if not is_instance_valid(hook) or hook.hp <= 0.0 or hook.get("buried"):
		hook = null
		return
	var step := minf(HAUL_SPEED * delta, minf(_short_of(hook), _hook_left))
	var next: Vector2 = position + position.direction_to(hook.position) * step
	if step <= 0.1 or world.level.blocked(next, RADIUS) or world.wire_at(next):
		hook = null
		return
	position = next
	_hook_left -= step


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


## The Hearse Wheel: what he dashes over is in the jar, but never the last bit that would make it overfull: a dash gets him out of trouble
## and may not slow him. Enough of it, and he may dash again, once for each dash.
func _roll_over() -> void:
	for pile in world.piles.duplicate():
		if pile.pos.distance_to(position) < ROLL_REACH and world.level.in_sight(position, pile.pos):
			var before := pack_total()
			_draw_in(pile, INF, ROLL_SPARES)
			_rolled += pack_total() - before
	if _rolled >= ROLL_LEAST:
		_rolled = -INF
		Sound.play("wheel_rolls", position)
		dash_cooldown = 0.0
		glow = maxf(glow, 0.4)


## Every fifth stab that hits. The crumb is taken from the heap whoever is stabbed would leave, so nobody is worth more for it.
func _knock_loose(enemy: Node2D) -> void:
	_stabs += 1
	if _stabs < held.crumb_every or enemy.get("asleep") or enemy.stats.mulch * enemy.worth < held.crumb * 2.0:
		return
	_stabs = 0
	enemy.worth -= held.crumb / enemy.stats.mulch
	if can("to_the_jar") and pack_max() - pack_total() >= held.crumb:
		pack[enemy.stats.family] += held.crumb
		Ledger.add("scooped", held.crumb)
		Sound.play("scoop_mulch")
	else:
		world.add_pile(world.level.slide(enemy.position, enemy.position.direction_to(position).rotated(0.9) * (enemy.stats.radius + 14.0), 8.0), held.crumb, enemy.stats.family)


## The rake lies beside him with its teeth up. Whoever stands there already has to come again.
func _lay_trap() -> void:
	trap = {"pos": world.level.slide(position, facing * 40.0, 6.0), "left": int(held.springs), "sprung": INF, "under": []}
	trap.under = world.enemies.filter(func(enemy): return _on_trap(enemy))


func _on_trap(enemy: Node2D) -> bool:
	return enemy.position.distance_to(trap.pos) < enemy.stats.radius + TRAP_REACH and not enemy.get("asleep") and not enemy.get("buried") and not enemy.get("under")


func _watch_trap() -> void:
	trap.sprung += get_physics_process_delta_time()
	trap.under = trap.under.filter(func(enemy): return is_instance_valid(enemy) and _on_trap(enemy))
	for enemy in world.enemies.duplicate():
		if trap.left > 0 and enemy not in trap.under and _on_trap(enemy):
			trap.left -= 1
			trap.sprung = 0.0
			trap.under.append(enemy)
			Sound.play("shovel_wood", trap.pos)
			world.shake = maxf(world.shake, 7.0)
			enemy.hurt(held.trap * power(), position.direction_to(enemy.position) * 160.0, true)
			enemy.daze(held.trap_daze)
			tell("It stepped on the rake.")


func spray_arc() -> float:
	return deg_to_rad(worn.arc)


func spray_reach() -> float:
	return worn.reach * by_tier("sap", 1.0, 1.35, 1.5, 1.65)


func _spray(delta: float) -> void:
	spraying = true
	quiet_left = QUIET
	_look(aim)
	tea = maxf(tea - worn.cost * Strength.now.sap_cost[tier("sap")] * delta, 0.0)
	var damage := spray_damage()
	for enemy in world.enemies.duplicate():
		if _in_cone(aim, enemy.position, enemy.stats.radius, spray_reach(), spray_arc()):
			wet(enemy, delta)
			if can("cold_mulch"):
				_chill(enemy, delta)
			enemy.hurt(damage * delta, Vector2.ZERO)


## A second of spray, or one thing out of Old Wheezer.
func spray_damage() -> float:
	return worn.damage * (1.0 + Strength.now.sap[tier("sap")]) * power()


## What so many seconds of spray do besides hurting.
func wet(enemy: Node2D, time: float) -> void:
	enemy.slow_left = 1.0
	enemy.soaked += time
	if "fermented" in synergies:
		_poison(enemy)
	if "candle" in relics and enemy.soaked >= SOAKED:
		_light(enemy)


## Cold Tea: a second of it, and the wind-up is forgotten.
func _chill(enemy: Node2D, delta: float) -> void:
	enemy.chill += delta
	if enemy.chill >= COLD and enemy.windup_left > 0.0 and not enemy.is_heavy():
		enemy.chill = 0.0
		enemy.windup_left = 0.0
		enemy.recover_left = maxf(enemy.recover_left, CHILLED)


## Old Wheezer breathes in: mulch into the jar, thorns, spores and clouds into the horn, and small vermin come closer. Half dead, they
## go in too.
func _breathe(delta: float) -> void:
	breathing = true
	breath += delta
	_look(aim)
	var reach := spray_reach()
	var speed: float = TWO_MOUTHS if world.boss != null and world.boss.get("mode") == "inhale" else worn.pull
	for pile in world.piles.duplicate():
		if _in_cone(aim, pile.pos, 10.0, reach, spray_arc()) or pile.pos.distance_to(position) < SWALLOW:
			var family: String = pile.family
			if _draw_in(pile, speed * delta):
				_swallow(family)
	for enemy in world.enemies.duplicate():
		if enemy.is_heavy() or enemy.stats.radius > worn.small or enemy.get("asleep") or not _in_cone(aim, enemy.position, enemy.stats.radius, reach, spray_arc()):
			continue
		enemy.position = world.level.slide(enemy.position, enemy.position.direction_to(position) * minf(worn.pull_vermin * delta, enemy.position.distance_to(position)), 12.0)
		if enemy.kind in worn.eats and enemy.hp < enemy.stats.hp * 0.5 and enemy.position.distance_to(position) < SWALLOW + enemy.stats.radius:
			_swallow(enemy.kind)
			enemy.hp = 0.0
			world.kill(enemy)
	for what: String in world.breathe_in(func(at: Vector2, room: float) -> bool: return _in_cone(aim, at, room, reach, spray_arc()), delta):
		_swallow(what)


func _swallow(what: String) -> void:
	loads.append(what)
	while loads.size() > worn.shots:
		loads.pop_front()


## He lets go: what is stuck in the horn comes out again.
func _puff() -> void:
	if can("the_cough") and brimful and breath >= COUGH_BREATH:
		spend(COUGH_COST)
		world.shake = maxf(world.shake, 8.0)
		Sound.play("truffle_burst", position)
		for enemy in world.enemies.duplicate():
			if enemy.position.distance_to(position) < COUGH_REACH + enemy.stats.radius and not enemy.get("asleep"):
				enemy.hurt(COUGH_DAMAGE * power(), position.direction_to(enemy.position) * COUGH_PUSH)
	breath = 0.0
	if loads.is_empty():
		return
	_look(aim)
	Sound.play("wheeze_puff", position)
	for i in loads.size():
		world.puff_out(loads[i], aim.rotated((i - (loads.size() - 1) / 2.0) * PUFF_APART))
	loads.clear()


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
	for pile in world.piles.duplicate():
		if pile.pos.distance_to(position) <= reach and world.level.in_sight(position, pile.pos):
			_draw_in(pile, 420.0 * delta)


## Brings a pile so much closer, and into the jar once it is there. True when some of it went in.
## `spare`: so much of the jar stays free.
func _draw_in(pile: Dictionary, step: float, spare := 0.0) -> bool:
	if pile.has("kept"):  # it lies on somebody else's pan
		return false
	var worth := 2.0 if "glutton" in relics else 1.0  # what one mulch from a pile is in the jar
	var room := pack_max() - spare - pack_total()
	if room <= 0.01 or brimful and room < minf(MOUTHFUL, pile.amount * worth):  # or he would nibble at it
		return false
	pile.erase("raked")
	pile.pos = pile.pos.move_toward(position, step)
	if pile.pos.distance_to(position) >= RADIUS + 6.0:
		return false
	var taken := minf(pile.amount * worth, room)
	pack[pile.family] += taken
	if pile.has("stale"):
		stale += taken
		if not _told_stale:
			_told_stale = true
			tell("This mulch has been used before. It heals and brews tea, but nothing grows from it.")
	pile.amount -= taken / worth
	Ledger.add("scooped", taken)
	Sound.play("scoop_mulch")
	if pile.amount < CRUMB:
		world.piles.erase(pile)
		return true
	if pile.has("lain"):  # in the Heap: it does not get up at once
		pile.lain = 0.0
	if not brimful and spare == 0.0:
		tell("The jar is full. The rest stays here.")
	return true


## Perkins has swept this one up: into the jar with it, so far as that fits in and `spare` stays free. The rest lies where it was.
func take_swept(pile: Dictionary, spare: float) -> void:
	var at: Vector2 = pile.pos
	_draw_in(pile, INF, pack_max() - brim() + spare)
	pile.pos = at


## A pile the rake has brought to his feet. With Tidy it does not lie down there.
func take_raked(pile: Dictionary) -> void:
	if can("tidy") and pile.pos.distance_to(position) < SCOOP_REACH:
		_draw_in(pile, INF)


## Takes mulch from every family in proportion and returns what was taken.
func spend(amount: float) -> Dictionary:
	var total := pack_total()
	var share := minf(amount / total, 1.0) if total > 0.0 else 0.0
	var taken := {}
	stale *= 1.0 - share
	for family in pack:
		taken[family] = pack[family] * share
		pack[family] -= taken[family]
	return taken


## Mulch turns into health, growth and tea. What does not fit into the tank runs off, and the rest goes on as before.
func _compost(mulch: float) -> void:
	var fresh := 1.0 - minf(stale / pack_total(), 1.0) if pack_total() > 0.0 else 1.0  # the share of it that something can grow from
	var taken := spend(mulch)
	var brewed := minf(tea_from(taken.rotten + taken.bloom + taken.burrow), maxf(tea_max() - tea, 0.0))
	tea += brewed
	brewing = brewing or brewed > 0.0
	var health := HEAL_PER_MULCH * by_tier("roots", 1.0, 1.5, 1.8, 2.2) * (0.5 if "glutton" in relics else 1.0) * (1.0 + bench("gut") / 100.0)
	if grew("unmade_bed") and world.sprouts.in_bed(position):
		health *= Strength.now.bed_heals
	for family in taken:
		composted[family] += taken[family] * fresh
		used[family] += taken[family] * fresh
		var good: float = taken[family] * health
		var spare := clampf((hp + good - max_hp()) / good, 0.0, 1.0) if good > 0.0 else 0.0  # the share of it that he has no use for sets into a crust
		crust = maxf(crust, minf(crust + taken[family] * fresh * spare * CRUST_PER_MULCH, crust_max()))
		heal(good)
		_fed += taken[family] * fresh
	if grew("volunteers"):
		_call_volunteers()
	else:
		_fed = 0.0
	if choices.is_empty() and composted.rotten + composted.bloom + composted.burrow >= mutation_cost():
		_sprout()


## A small turnip gets up on your side for every so much mulch. While as many are up as can be, the next one waits.
func _call_volunteers() -> void:
	var up: int = world.allies.filter(func(ally): return ally.has("turnip")).size()
	var most := int(by_tier("volunteers", 0, 1, 3, 3))
	while _fed >= VOLUNTEER and up < most:
		_fed -= VOLUNTEER
		up += 1
		world.allies.append({"pos": world.level.slide(position, Vector2.from_angle(TAU * up / 3.0) * 46.0, 12.0), "left": VOLUNTEER_TIME, "bite": 0.0, "turnip": true})
		Sound.play("turnip_up", world.allies[-1].pos)
	_fed = minf(_fed, VOLUNTEER)


## Offers three growths, new ones or the next tier of what you have: two from the family you composted most of and one from the next.
## As long as something you have can still grow, one of the three is its next tier.
## Where a family is used up, the others fill in. Where something sits already, the new one would take its place.
func _sprout() -> void:
	offers += 1
	_tastes = composted.keys()
	_tastes.sort_custom(func(a, b): return composted[a] > composted[b])
	composted = {"rotten": 0.0, "bloom": 0.0, "burrow": 0.0}
	_refused.clear()
	_offer(world.dice("growth %d" % offers))


## What he has sent back comes last: only where nothing else is left. The next tier of something he has comes first. Of the others in a family
## it is one of those he has been shown least, so that all of them get their turn before one comes again.
func _offer(dice: RandomNumberGenerator) -> void:
	for again: bool in [false, true]:
		var left := _tastes.map(func(family): return Content.MUTATIONS.keys().filter(func(id): return Content.MUTATIONS[id].family == family and tier(id) < TIERS and (id != "mold" or mold_used < next_tier(id)) and (id in _refused) == again))
		var deal := [0, 0, 1, 2, 0, 1, 2, 0, 1, 1, 2, 2]
		for from in left.size() if not again else 0:
			var growing: Array = left[from].filter(grew)
			if not growing.is_empty():
				choices.append(growing[dice.randi() % growing.size()])
				left[from].erase(choices[-1])
				deal.erase(from)  # this card is one of its family's
				break
		for from: int in deal:
			if choices.size() < CHOICES and not left[from].is_empty():
				var least: int = left[from].map(func(id): return _shown.get(id, 0)).min()
				var due: Array = left[from].filter(func(id): return _shown.get(id, 0) == least)
				choices.append(due[dice.randi() % due.size()])
				left[from].erase(choices[-1])
	for id in choices:
		_shown[id] = _shown.get(id, 0) + 1


## Fussy Appetite: none of these, three others please. False when there is nothing to send back, or he has done it often enough.
func refuse() -> bool:
	if refusals <= 0 or choices.is_empty():
		return false
	refusals -= 1
	_refused.append_array(choices)
	choices.clear()
	_offer(world.dice("growth %d refused %d" % [offers, _refused.size() / CHOICES]))
	return true


## A newcomer keeps the tier of what was there.
func next_tier(id: String) -> int:
	var old := in_place_of(id)
	return tier(id) + 1 if old == "" else tier(old)


## "" for none of the three.
func grow(id: String) -> void:
	choices.clear()
	if id == "":
		return
	Ledger.add("grew_" + id)
	var info: Dictionary = Content.MUTATIONS[id]
	var old := in_place_of(id)
	var to := next_tier(id)
	if old != "":
		mutations[mutations.find(old)] = id
		tiers.erase(old)
		tell("%s instead of %s: %s" % [info.name, Content.MUTATIONS[old].name, Content.does(id, to)])
	elif grew(id):
		tell("%s, tier %d: %s" % [info.name, to, Content.does(id, to)])
	else:
		mutations.append(id)
		tell("You sprout %s: %s" % [info.name, info.text])
	if to > 1:
		tiers[id] = to
	world.stir()
	_match_synergies()


## The same growth a tier less; from the first one it is gone altogether.
func _less(id: String) -> Dictionary:
	var growing := grown()
	growing[id] -= 1
	if growing[id] == 0:
		growing.erase(id)
	return growing


## What he could give away: [{id, tier, used: a mold with no tier left that could still save him, ends: the pairs that would go with it}].
func to_give() -> Array:
	return mutations.map(func(id):
		var then := pairs(_less(id), Pairs.halves(self, relics))
		return {"id": id, "tier": tier(id), "used": id == "mold" and mold_used >= tier(id), "ends": synergies.filter(func(pair): return pair not in then).map(func(pair): return Content.SYNERGIES[pair].name)})


## He gives a tier of it away. It may grow again, but not for less.
func wilt(id: String) -> void:
	var left: int = _less(id).get(id, 0)
	tiers.erase(id)
	if left == 0:
		mutations.erase(id)
	elif left > 1:
		tiers[id] = left
	given += 1
	hp = minf(hp, max_hp())
	_match_synergies()


## With Comfortable Rot it is a good thing to be overfull, so that begins at a plain jar's worth however much fits in. Without it, Deep
## Pockets take what the jar cannot hold.
func _update_bloat(delta: float) -> void:
	var mulch := pack_total()
	var share := 0.5 if "small_jar" in synergies else 1.0  # The Small Jar is overfull so soon
	brimful = mulch >= brim() - 0.01 or (brimful and mulch > brim() * PACK_CLEARED)
	if grew("comfy_rot"):
		bloated = mulch >= PACK * share - 0.01 or (bloated and mulch > PACK * share * PACK_CLEARED)
	else:
		bloated = brimful and "pack" not in relics and share == 1.0
	if bloated and not lying:
		for enemy in world.enemies.duplicate():
			if not enemy.likes_gas and enemy.position.distance_to(position) <= gas_reach():
				enemy.hurt(GAS_DAMAGE * by_tier("comfy_rot", 1.0, 1.0, 1.8, 3.0) * delta, Vector2.ZERO)


## From so much mulch on the jar is too full for him.
func brim() -> float:
	return pack_max() * (0.5 if "small_jar" in synergies else 1.0)


func gas_reach() -> float:
	return GAS_REACH * by_tier("comfy_rot", 1.0, 1.4, 1.8, 2.3)
