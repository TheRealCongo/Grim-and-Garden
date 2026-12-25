extends RefCounted
## Once you hold two seals, the boss knows about you: now and then he sends one of his own moves out into the wild. Only while you
## are up and about and nothing else is after you, always announced, and no more than twice in a world.

const Sound := preload("res://sound.gd")

const FROM_SEALS := 2
const FIRST := 14.0  # quiet seconds in the wild before the first one
const NEXT := 75.0  # and before the second
const MOST := 2
const NOTICE := 1.8  # from the announcement to the move
const HARM := 0.5  # share of the boss's damage
const QUIET := 520.0  # no vermin after you within this distance

const MOLE_SPEED := 330.0  # the Duke's heap on its way to you,
const MOLE_FAR := 460.0
const MOLE_TIME := 2.4  # which gives up after this long
const MOLE_REACH := 105.0
const MOLE_WARNS := 0.85  # and warns this long before the blow

const NEWS := {
	"duke": ["The Duke digs ahead", "A heap is coming for you. Step aside when it stops."],
	"widow": ["The Widow has been sewing", "Fresh wires, and a cradle that wants to hatch."],
	"morell": ["With the General's regards", "Shells along your way. Turn round."],
	"count": ["The Count clears his table", "Mind your head, and then the mulch."],
}

var world: Node2D
var sent := 0
var wait := FIRST
var coming := 0.0  # seconds until the announced move
var mole := {}  # {pos, left}: the Duke's heap


func _init(new_world: Node2D) -> void:
	world = new_world


func run(delta: float) -> void:
	if not mole.is_empty():
		_dig(delta)
	if coming > 0.0:
		coming -= delta
		if coming <= 0.0:
			_send()
		return
	if world.seals < FROM_SEALS or sent >= MOST or not _is_quiet():
		return
	wait -= delta
	if wait <= 0.0:
		wait = NEXT
		sent += 1
		coming = NOTICE
		world.shake = maxf(world.shake, 5.0)
		world.announce(NEWS[world.strata.boss][0], NEWS[world.strata.boss][1])


## Out in the wild, on your feet, and with nothing after you.
func _is_quiet() -> bool:
	var player: Node2D = world.player
	return world.here < 0 and not player.lying and player.seed_left <= 0.0 and world.boss != null and not world.boss.awake \
		and world.enemies.all(func(enemy): return not enemy.alert or enemy.position.distance_to(player.position) > QUIET)


func _send() -> void:
	var player: Node2D = world.player
	if world.boss == null or world.boss.awake:
		return
	var at: Vector2 = player.position
	var from: Vector2 = at + at.direction_to(world.boss.position) * MOLE_FAR
	var harm: float = world.boss.stats.damage * HARM
	match world.strata.boss:
		"duke":
			mole = {"pos": from, "left": MOLE_TIME}
			Sound.play("duke_dive", from)
		"widow":
			Sound.play("widow_wires", at)
			for i in 3:
				var middle: Vector2 = at + Vector2.from_angle(TAU * (i + world.rng.randf() * 0.6) / 3.0) * 150.0
				var side := at.direction_to(middle).orthogonal() * 100.0
				if not world.level.blocked(middle, 20.0):
					world.wires.append({"a": middle - side, "b": middle + side})
			world.cocoons.append({"pos": world.level.slide(at, at.direction_to(from) * 230.0, 20.0), "fuse": -1.0, "hatch": 6.0})
		"morell":
			Sound.play("morell_mortars", from)
			for i in 4:
				world.lob(from, world.level.slide(at, player.facing * 95.0 * i, 10.0), harm, null, "morell", 80.0, world.SHELL_TIME + i * 0.22)
		"count":
			for i in 3:
				world.lob(from, world.level.slide(at, Vector2.ZERO if i == 0 else Vector2.from_angle(world.rng.randf() * TAU) * 150.0, 14.0), harm, null, "count", 72.0, world.SHELL_TIME + i * 0.28)
				world.blasts[-1].mulch = 6.0  # enough to get up again


## Under everything, straight at you; where it stops, it breaks out.
func _dig(delta: float) -> void:
	mole.left -= delta
	mole.pos = mole.pos.move_toward(world.player.position, MOLE_SPEED * delta)
	if mole.left <= 0.0 or mole.pos.distance_to(world.player.position) < 24.0:
		world.add_blast(mole.pos, MOLE_REACH, MOLE_WARNS, world.boss.stats.damage * HARM if world.boss != null else 0.0, "duke")
		Sound.play("duke_rise_warning", mole.pos)
		Sound.play("duke_rise", mole.pos, 1.0, MOLE_WARNS / world.tempo())
		mole = {}
