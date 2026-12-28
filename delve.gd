extends "res://digger.gd"
## Mother Delve, who lives in the Dome. She has never seen anybody; she smells lunch. With both tins on him she comes from her home
## straight to where he stands, through her own shell, strikes once and goes back down: her tunnel is the way in. In the Dome she fights:
## a dig, a move above ground, a dig. Two Hands for whoever is near, Shovelful for whoever is not. Whenever she is up she can be hurt.
## A post on her way brings a quarter of the roof down on her: the clever way to beat her, not the only one.

const WARN := 2.4  # the ground trembles so long before she sets out
const REST := 5.0  # at home, before she tries again
const PAUSE := 0.8  # nose up between two moves
const STUNNED := 3.0  # under the roof
const POST_SHARE := 0.15  # of her health, for each of them
const SMELLS := 22.0 * Level.TILE  # the check of the map counts with the same
const INSIDE := 8.2 * Level.TILE  # from the middle of the Dome: so near he is in there with her
## How long she shows what is coming, how far it reaches, what it does, and how long she is open afterwards.
const MOVES := {
	"blow": {"windup": 0.7, "reach": 100.0, "damage": 1.0, "rest": 1.2, "sound": "delve_blow_windup"},  # at the end of a dig
	"hands": {"windup": 1.1, "reach": 165.0, "damage": 1.25, "rest": 1.9, "sound": "delve_hands_windup"},
	"shovel": {"windup": 0.75, "reach": 0.0, "damage": 0.6, "rest": 0.9, "sound": "delve_shovel_windup"},
}
const NEAR := 170.0  # so near she uses her hands; a little less than they reach
const TURNS := 0.45  # so long before they come down she no longer turns
const TELLS := 2  # so many of her blows in the Dome without a post coming down, and he is told, once
const LUMPS := 3
const LUMP := 66.0
const LUMP_TIME := 0.85  # in the air; each one a little longer than the one before
const START := 70.0  # so near on her way she comes up at once
const PAST := 2.6 * Level.TILE  # below half she first goes to another side of him, so far off

var at_home := true
var ways: Array[PackedVector2Array] = []  # where she has come through: nothing ever falls on that
var mode := ""  # "dig" or one of MOVES; what view.gd shows and warns of
var scent := Vector2.ZERO  # where she takes him to be. Whoever looks dead, or is under the ground himself, leaves none
var overtime := false
var _wait := WARN
var _blows := 0  # in the whole visit, until a post has fallen
var _above := true  # her next move in the Dome is one above ground
var _past := false  # this dig only takes her to another side of him
var _mark := {}  # the shadow where she will come up


func setup(new_kind: String, new_world: Node2D) -> void:
	super(new_kind, new_world)
	title = "Mother Delve"
	grown = 2.0  # her model is as large as any mole
	great = true
	under = true
	scent = world.player.position


## He has been away, by the door or for so long that she sets out for him once more: the fight begins anew, she is well again and alone.
func settle() -> void:
	_well_again()
	_back_down()


func _well_again() -> void:
	hp = stats.hp
	overtime = false
	world.dungeon.dismiss()


## Down again after a blow outside, or because he has stepped over the edge. What he has taken off her stays off.
func _back_down() -> void:
	at_home = true
	_wait = REST
	digging = false
	mode = ""
	_above = true
	_past = false
	_unmark()
	diving = 0.0
	recover_left = 0.0
	windup_left = 0.0
	dazed = false
	stuck = false
	under = true
	alert = false
	position = home


func has_him() -> bool:
	return world.player.position.distance_to(home) < INSIDE


func _physics_process(delta: float) -> void:
	if world.over != "" or not _tick(delta) or flat or thrown:
		return
	delta *= world.tempo()
	alert = not at_home  # nobody talks her out of it
	if not world.player.burrowing and not world.player.looks_dead() and world.player.seed_left <= 0.0:
		scent = world.player.position
	last_known = scent
	if not digging:
		_unmark()
	if diving > 0.0:
		under = true
		diving -= delta
		if diving <= 0.0:
			_back_down()
	elif recover_left > 0.0:
		under = false
		recover_left -= delta
		if recover_left <= 0.0:
			dazed = false
			stuck = false
			mode = ""
			sniff_left = PAUSE
			if not has_him():
				diving = DIVE
			elif hp < stats.hp / 2.0 and not overtime:
				overtime = true
				Sound.play("delve_overtime", position)
				world.dungeon.call_two()
	elif windup_left > 0.0:
		under = false
		windup_left -= delta * (LOCKJAW if bleed_left > 0.0 and world.player.can("lockjaw") else 1.0)
		if mode == "hands" and windup_left > TURNS:
			rush_direction = position.direction_to(scent)
		if windup_left <= 0.0:
			_attack()
	elif digging:
		under = true
		_dig(delta)
		if not _mark.is_empty():
			_mark.dark = clampf(1.0 - position.distance_to(goal) / 400.0, 0.15, 0.5)  # never as black as the roof's
	elif at_home and not has_him():
		_wait_for_him(delta)
	else:
		_nose_up(delta)


func _wait_for_him(delta: float) -> void:
	under = true
	if not _smells_him():
		_wait = maxf(_wait, WARN)
		return
	_wait -= delta
	if _wait < WARN:
		world.shake = maxf(world.shake, 3.0)
		Sound.every("delve_rumbles", 0.8, position)
	if _wait <= 0.0:
		_well_again()
		set_out(scent)
		at_home = false


func _smells_him() -> bool:
	var player: Node2D = world.player
	return player.seed_left <= 0.0 and not _is_lost() and player.position.distance_to(home) <= SMELLS and player.position.distance_to(world.dungeon.entrance) >= world.dungeon.DOORSTEP


## Rooted Burrow: while he lies there nobody finds him, she no more than others.
func _is_lost() -> bool:
	return world.player.looks_dead() and "rooted" in world.player.synergies


func _nose_up(delta: float) -> void:
	if at_home:
		at_home = false
		sniff_left = PAUSE
	under = false
	if not has_him():  # he has gone out again
		diving = DIVE
		return
	if _is_lost():
		sniff_left = PAUSE
		return
	way = position.direction_to(scent)
	sniff_left -= delta
	if sniff_left > 0.0:
		return
	if _above:
		_above = false
		_begin("hands" if position.distance_to(scent) <= NEAR else "shovel")
		return
	_above = true  # and whoever stands right beside her now gets the blow at once
	_past = false
	if overtime:
		var side := 1.0 if world.rng.randf() < 0.5 else -1.0
		for turned: float in [0.0, 1.6, -1.6, 2.3, -2.3]:  # best right under him and out behind him, but he mostly stands at the edge
			var beyond := scent + way.rotated(turned * side) * PAST
			if beyond.distance_to(home) < world.dungeon.MIDDLE * 1.6 and not world.level.mole_line(position, beyond, true).stopped and not world.level.mole_line(beyond, scent, true).stopped:
				_past = true
				set_out(beyond)
				return
	set_out(scent)


## Shows for a while what is coming.
func _begin(move: String) -> void:
	mode = move
	digging = false
	under = false
	sniff_left = PAUSE
	stats.windup = MOVES[move].windup
	stats.reach = MOVES[move].reach
	windup_left = stats.windup
	rush_direction = position.direction_to(scent) if position.distance_to(scent) > 1.0 else way
	Sound.play(MOVES[move].sound, position)


## The end of a dig: she comes up; or she has only changed sides, and now goes for him.
func _wind_up(_at: Vector2) -> void:
	if _past:
		_past = false
		set_out(scent)
		return
	_begin("blow")


func _attack() -> void:
	act_left = ACT_TIME
	recover_left = MOVES[mode].rest
	var harm: float = stats.damage * MOVES[mode].damage
	var player: Node2D = world.player
	var to: Vector2 = player.position - position
	match mode:
		"blow":
			Sound.play("delve_blow", position)
			_blows += int(has_him())
			if _blows == TELLS and world.level.posts.any(func(post): return post.whole):
				world.player.tell("She digs at your smell. With a post between you, the roof comes down on her.")
			if to.length() <= stats.reach + player.RADIUS:
				player.hurt(harm, self, kind)
		"hands":  # only before her: go round her
			Sound.play("delve_hands", position)
			world.shake = maxf(world.shake, 12.0)
			if to.length() <= stats.reach + player.RADIUS and (to.length() < 1.0 or absf(rush_direction.angle_to(to)) <= PI / 2.0):
				player.hurt(harm, self, kind)
		"shovel":  # where she smells him now, and to both sides of the way there
			Sound.play("delve_shovel", position)
			var across := position.direction_to(scent).orthogonal()
			for i in LUMPS:
				var at: Vector2 = scent + across * [0.0, 105.0, -105.0][i]
				world.lob(position, world.level.slide(scent, at - scent, 8.0), harm, self, kind, LUMP, LUMP_TIME + 0.18 * i)


func _unmark() -> void:
	if not _mark.is_empty():
		world.dungeon.shadows.erase(_mark)
		_mark = {}


func set_out(to: Vector2) -> void:
	breaks = has_him()  # on her way out she goes round under them, or the roof would be down before he has seen it
	if not breaks:
		ways.append(PackedVector2Array([position, to]))
	_unmark()
	mode = "dig"
	stats.start = 0.0 if _past else START
	if not _past:
		_mark = {"pos": to, "radius": MOVES.blow.reach, "dark": 0.15}
		world.dungeon.shadows.append(_mark)
	super(to)


## A post, and what it held.
func _through(_post: int) -> void:
	_blows = TELLS  # he knows
	_stun(STUNNED)


func _bump() -> void:
	_stun(STUCK_TIME)
	stuck = true
	_above = true  # what she cannot get through she throws over
	Sound.play("mole_bumps", position, 0.8)
	world.shake = maxf(world.shake, 9.0)


func _stun(time: float) -> void:
	Sound.play("delve_stunned", position, 1.0, 1.3 if time == STUNNED else 0.5)  # once the noise of what has stopped her is over
	digging = false
	mode = ""
	_past = false
	_above = false  # and then she digs
	_unmark()
	under = false
	dazed = true
	windup_left = 0.0
	recover_left = time


# Neither rake nor truffle nor lullaby moves her.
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
