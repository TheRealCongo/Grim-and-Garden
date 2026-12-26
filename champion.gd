extends "res://enemy.gd"
## A mini-boss: one of the locals, twice as large as it should be, with a name and a wax seal. From afar it does what its kind does; whoever
## comes close gets stamped on, and after that stamp it needs a moment. At half its health it calls for help, once.

const NEAR := 120.0  # closer than this it stamps
const STAMP := {"attack": "slam", "reach": 105.0, "start": 95.0, "windup": 0.8}
const TIRED := 1.5  # after a stamp: this is when you hit back
const HELPERS := 3
const DIN := 420.0  # while vermin this near are after you, it sleeps through everything

var asleep := false  # until something hurts it
var _far := {}  # what it does from afar
var _called := false


## `who` is an entry of `guards` in the strata.
func crown(who: Dictionary) -> void:
	title = who.name
	seal = true
	grown = who.size
	stats.merge({"radius": stats.radius * grown * 0.85, "speed": clampf(stats.speed, 105.0, 150.0), "steady": 0.08, "sighted": true, "sense": 620.0, "mulch": 45.0}, true)
	stats.erase("beat")  # this one waits for no drum
	stats.erase("burrows")
	stats.hp = who.hp * world.toughness() * world.progress.factor("hp")
	hp = stats.hp
	harden(world.threat)
	stats.merge(who.get("far", {}), true)
	for key: String in STAMP:
		_far[key] = stats[key]


func _physics_process(delta: float) -> void:
	if asleep:
		_tick(delta)
		return
	if windup_left <= 0.0 and rush_left <= 0.0 and recover_left <= 0.0:
		stats.merge(STAMP if position.distance_to(last_known) < NEAR else _far, true)
	super(delta)


func _attack() -> void:
	var stamps: bool = stats.attack == "slam"
	super()
	if stamps:
		world.shake = maxf(world.shake, 6.0)
		recover_left = TIRED
	elif stats.attack == "needle":  # three at once
		for side: float in [-0.3, 0.3]:
			world.shoot(position, rush_direction.rotated(side), stats.damage, self, kind)


func hurt(amount: float, knock: Vector2, shovel := false) -> void:
	if asleep and amount > 0.0 and world.enemies.any(func(enemy): return enemy != self and enemy.alert and enemy.position.distance_to(position) < DIN):
		if shovel:
			world.player.tell("%s snores on. See to the others first." % title)
		return  # a swing meant for somebody else must not start this fight
	if asleep and amount > 0.0:
		asleep = false
		alert = true
		last_known = world.player.position
		recover_left = 0.8  # yawns first
	super(amount, knock, shovel)
	if hp > 0.0 and hp < stats.hp * 0.5 and not _called:
		_called = true
		for i in HELPERS:
			var at := position
			for step in 5:  # in one leap it would clear a fence, and the gates would wait for it for ever
				at = world.level.slide(at, Vector2.from_angle(TAU * i / HELPERS) * 22.0, 20.0)
			var helper: Node2D = world.spawn(world.strata.swarm, at)
			helper.home_place = home_place
			helper.worth = 0.4
			helper.alert = true
			helper.last_known = last_known
