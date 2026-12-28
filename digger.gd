extends "res://enemy.gd"
## A mole in the cave of the Night Shift. It never goes round anything: it sniffs, and then it comes straight for the place where
## you stood at that moment, through hard earth and all. Its tunnel stays. Rock and water stop it.

const Level := preload("res://level.gd")

const SNIFF := 0.55  # it stands above ground this long, nose towards you, before it goes
const QUICK := 1.35  # times its usual pace on its way
const TOUGH := 0.6  # and this share of that through hard earth: one should see it burst
const CRUNCH := 0.12  # so long a piece of hard earth slows it
const STUCK_TIME := 1.7  # dazed, with its nose against a rock
const DIVE := 0.6  # and this long it takes to be gone
const PATIENCE := 3  # so many rocks one after the other, then it has had enough
const TURNS_APART := 1.5  # somebody who lies there they still smell, but only one of them strikes, and so long nobody else
const LOST := 4.0  # without any smell of you it goes back so soon; and so long one that lives here has had enough of you

var digging := false
var way := Vector2.RIGHT  # where its nose points
var goal := Vector2.ZERO  # where you stood
var stuck := false
var sniff_left := 0.0
var diving := 0.0
var great := false  # she gets through the shell of the Dome, too
var breaks := true  # whether posts fall when it goes through them
var hole := {}  # the one of `dungeon.holes` it came out of; empty for one that lives here
var _bumped := Vector2.INF  # where a rock stopped it last
var _bumps := 0
var _crunch := 0.0
var _lost := 0.0
var _sulks := 0.0


## Nightshade hides him from eyes and ears, not from a nose: nobody but a mole opens hard earth, so it must always find him.
func _is_fooled() -> bool:
	return false


func _physics_process(delta: float) -> void:
	if world.over != "" or not _tick(delta) or flat or thrown:
		return
	if sleep_left > 0.0:
		sleep_left -= delta
		return
	delta *= world.tempo()
	if unseen > 0.0 and (recover_left > 0.0 or windup_left > 0.0):
		unseen += delta  # _look() is not asked meanwhile, and it would strike the empty place for minutes
	if diving > 0.0:
		under = true
		diving -= delta
		if diving <= 0.0:
			world.dungeon.gone(self)
		return
	if recover_left > 0.0:
		under = false
		recover_left -= delta
		if recover_left <= 0.0:
			dazed = false
			stuck = false
		return
	if windup_left > 0.0:
		under = false
		windup_left -= delta * (LOCKJAW if bleed_left > 0.0 and world.player.can("lockjaw") else 1.0)
		if windup_left <= 0.0:
			_attack()
		return
	if digging:
		under = true
		_dig(delta)
		return
	_sulks = maxf(_sulks - delta, 0.0)
	if _sulks <= 0.0:
		_look(delta)
	if not alert and lured_left <= 0.0:
		under = false
		sniff_left = SNIFF
		_go_home(delta)
		return
	_lost = 0.0
	_come(last_known if alert else target, delta)


func _come(to: Vector2, delta: float) -> void:
	var clear: bool = world.level.clear_line(position, to, _girth() * 0.8)
	if clear and position.distance_to(to) <= stats.reach:
		under = false
		sniff_left = SNIFF
		if alert:
			_wind_up(to)
		return
	if clear:  # nothing in between: under the ground and after you, as every mole
		under = true
		sniff_left = SNIFF
		way = position.direction_to(to)
		_walk(to, stats.speed, delta)
		return
	under = false
	way = position.direction_to(to)
	sniff_left -= delta
	if sniff_left > 0.0:
		return
	to = world.level.helped(position, to)
	way = position.direction_to(to)
	if _bumps >= PATIENCE or position.distance_to(_bumped) < 30.0 and _is_shut():  # the same rock again
		dive()
		return
	set_out(to)


## From here on it is decided: whatever you do, it goes there.
func set_out(to: Vector2) -> void:
	goal = to
	way = position.direction_to(to)
	digging = true
	under = true
	_crunch = 0.0
	_think_left = 0.0  # or it would first walk back to where it was headed before


func _dig(delta: float) -> void:
	var player: Node2D = world.player
	if alert and position.distance_to(player.position) <= stats.start and world.level.clear_line(position, player.position, _girth() * 0.8):
		_wind_up(player.position)  # it has run into you
		return
	_crunch = maxf(_crunch - delta, 0.0)
	var pace: float = stats.speed * QUICK * (TOUGH if _crunch > 0.0 else 1.0) * (SPRAY_SLOW if slow_left > 0.0 else 1.0)
	var left := position.distance_to(goal)
	var next := position + way * minf(pace * delta, left)
	if _is_barred(Level.tile_of(position), Level.tile_of(next)):
		_bump()
		return
	if breaks and not world.level.posts.is_empty():
		for post: int in world.level.mole_line(position, next, great).posts:
			if world.dungeon.is_hers(post) and not great:
				continue  # what holds the Dome gives way to nobody else
			world.dungeon.post_falls(post)
			_through(post)
		if not digging:
			return
	if not world.level.dig_tunnel(position, next, great).is_empty():
		if _crunch <= 0.0:
			Sound.play("wall_bursts", position)
		_crunch = CRUNCH
		world.shake = maxf(world.shake, 4.0)
	position = next
	if left <= pace * delta:
		digging = false
		_bumps = 0
		sniff_left = SNIFF
		if alert:  # not if something has lured it here, or if it takes you for dead by now
			_wind_up(goal)


## It has gone through a post. A mole does not even notice.
func _through(_post: int) -> void:
	pass


## It comes up where it wanted to be and strikes, whether or not you are still there.
func _wind_up(at: Vector2) -> void:
	digging = false
	under = false
	sniff_left = SNIFF
	if world.player.lying and world.dungeon != null:
		if world.time - world.dungeon.bitten < TURNS_APART:
			return
		world.dungeon.bitten = world.time
	rush_direction = position.direction_to(at) if position.distance_to(at) > 1.0 else way
	windup_left = stats.windup


func _bump() -> void:
	digging = false
	sniff_left = SNIFF
	_bumped = position
	_bumps += 1
	daze(STUCK_TIME)
	stuck = true
	Sound.play("mole_bumps", position)
	world.shake = maxf(world.shake, 7.0)


## Rock or water, or two of them that touch at a corner.
func _is_barred(from: Vector2i, to: Vector2i) -> bool:
	if not world.level.digs(to, great):
		return true
	return from.x != to.x and from.y != to.y and not world.level.digs(Vector2i(from.x, to.y), great) and not world.level.digs(Vector2i(to.x, from.y), great)


## Is there a rock or water right before its nose?
func _is_shut() -> bool:
	return world.level.mole_line(position, position + way * Level.TILE * 0.7, great).stopped


## It gives up and goes back down. Its hole will send another.
func dive() -> void:
	_bumps = 0
	if hole.is_empty():
		alert = false
		_sulks = LOST
		return
	digging = false
	under = true
	diving = DIVE


func _go_home(delta: float) -> void:
	if not hole.is_empty():
		_lost += delta
		if _lost > LOST:
			dive()
	elif position.distance_to(home) > 14.0:
		_walk(home, stats.speed * IDLE_SPEED, delta)


func hold(time: float) -> void:
	super(time)
	digging = false
	sniff_left = SNIFF


func daze(time: float) -> void:
	super(time)
	digging = false
	sniff_left = SNIFF


func drag(to: Vector2, far: float) -> void:
	super(to, far)
	if push != Vector2.ZERO:
		digging = false
		sniff_left = SNIFF


func lure(to: Vector2, time: float) -> bool:
	var again := lured_left > 0.0 and target.distance_to(to) < Level.TILE  # some call this in every step
	if not super(to, time):
		return false
	if not again:
		digging = false
		sniff_left = SNIFF
	return true
