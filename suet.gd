extends "res://tactics.gd"
## Alderman Suet, on the other pan of the Great Scale. He throws lumps of fat, and they stay where they land. Whoever has three of them on his
## side sinks. The shovel sends one back over the rim: with the third his pan crashes, and he with it. With three on yours you are down, where
## the steam is and where he reaches further. He leans over the rim at whoever is near, and he can be hurt all the time.

const Level := preload("res://level.gd")

const LUMP := 30.0  # so much mulch is in one
const CRASH := 3  # so many on one side, and that pan is down
const WAITS := 6.0  # after his very first one, which comes alone: so long he watches what becomes of it
const LESSONS := 3  # so often he begins again with one alone, as long as nobody has ever sent one back
const LUMPS_FREE := 3  # so many of the whole visit let something grow; the later ones only heal
const SPLASHES := [2, 3]  # small ones beside you, they burst: before and after his diet
const LUMP_REACH := 62.0
const LUMP_TIME := 0.95
const LUMP_HARM := 18.0
const HELPING := 0.6  # he fills his cheeks
const LEAN := 0.75
const LEAN_FAR := [1.1, 1.7]  # tiles from the rim to the middle of the blow, you up or down ...
const LEAN_REACH := [1.6, 2.1]  # ... and how far round it
const NEAR := [3.0, 4.0]  # tiles from the rim: so near he leans
const HANGS := 1.5
const STAMP := 1.0  # both pans tremble, then every lump on yours hops ...
const HOP := 0.3  # ... one after the other ...
const HOP_TIME := 0.8  # ... and is so long in the air
const STAMP_EVERY := 2  # so many blows over the rim, then a stamp, if anything lies there
const CHAIN := 0.9  # for those who keep away from him: the medal flies along a stripe ...
const CHAIN_WIDE := 26.0
const CHAIN_HARM := 14.0
const CHAIN_PULLS := 0.4  # ... and brings them to the rim in so many seconds
const CHAIN_TO := 1.6  # tiles from it
const PAUSE := 0.45
const STUNNED := 3.0
const FALL_SHARE := 0.15
const TURNS := 0.45  # seconds the beam takes
const DIET := 1.4
const BUTTONS := 6
const BUTTON_HARM := 14.0
const BUTTON := 40.0
const QUICKER := 1.2
const FEELS := 4.0  # along the rim, for somebody who looks dead
const SITS := 46.0  # from the middle of the rim to his
const EDGE := 3.2 * Level.TILE  # so far to each side he moves along it

var awake := false
var you_are_down := false
var mode := "rest"
var clock := 0.0
var thin := false
var falls := 0
var made := 0  # lumps, in the whole visit
var shown := false  # the first lump of this fight, all by itself
var _knows := false  # you have sent one back
var _lessons := 0
var _since := 0.0  # the last of them
var _said := false  # in this one: only from the second on, and only once
var _lay := Vector2i.ZERO  # how many lay on both sides a moment ago
var _creaks := 0.0
var _out := 0.0  # since he left the room
var _side := 0.0  # where he is along the rim
var _helped := false  # his last move
var _blows := 0  # since the last stamp
var _hop_left := 0.0
var _hopping: Array[Vector2] = []  # where the lumps lay
var chain := {}  # {from, to}: the stripe
var _caught := false
var _feels := 0.0


func setup(new_kind: String, new_world: Node2D) -> void:
	super(new_kind, new_world)
	title = "Alderman Suet"
	grown = 2.2


func sit_down() -> void:
	_side = 0.0
	position = _seat()
	home = position


## The middle of the rim, the way over it to him, and the way along it.
func _rim() -> Vector2:
	var yours := Rect2(world.level.pans[0])
	return (yours.get_center() + _over() * (yours.size.x + 1.0) * 0.5) * Level.TILE


func _over() -> Vector2:
	return Vector2(world.level.scale.across)


func _seat() -> Vector2:
	return _rim() + _over() * (SITS if mode != "hang" else 4.0) + _over().orthogonal() * _side


## He has left, or went out by the door: next time he is well again. What he has thrown is gone, or one could fetch it in peace.
func settle() -> void:
	awake = false
	mode = "rest"
	clock = PAUSE
	hp = stats.hp
	thin = false
	falls = 0
	shown = false
	_lessons = 0
	_since = 0.0
	_lay = Vector2i.ZERO
	_helped = false
	_blows = 0
	_hopping.clear()
	chain = {}
	_caught = false
	_feels = 0.0
	you_are_down = false
	dazed = false
	alert = false
	windup_left = 0.0
	stats.windup = LEAN
	for pile in world.piles.duplicate():
		if pile.has("lump"):
			world.piles.erase(pile)
	for blast in world.blasts.duplicate():
		if blast.by == kind:
			world.blasts.erase(blast)
	world.gourds.clear()
	world.dungeon.tilt = 0.0
	sit_down()


func _physics_process(delta: float) -> void:
	if world.over != "" or not _tick(delta):
		return
	delta *= world.tempo()
	_out = 0.0 if world.dungeon.at_the_scale() else _out + delta
	if awake and _out >= world.dungeon.STAYS_OUT:
		settle()
	if not awake:
		if not world.dungeon.on_your_pan():
			return
		awake = true
		clock = PAUSE
		Sound.play("scale_tips", position)
	_watch(delta)
	_hop(delta)
	if mode == "pull" and _caught:
		var home_to: Vector2 = _rim() - _over() * CHAIN_TO * Level.TILE + _over().orthogonal() * _side
		world.player.position = world.level.slide(world.player.position, (home_to - world.player.position) * minf(delta * 3.0 / CHAIN_PULLS, 1.0), world.player.RADIUS)
	_weigh(delta)
	if hp <= 0.0:
		return
	rush_direction = position.direction_to(last_known)
	if not thin and hp <= stats.hp * 0.5 and mode == "rest":
		_diet()
	if mode in ["rest", "help"]:
		_follow(delta)
	position = position.move_toward(_seat(), 420.0 * delta)
	clock -= delta
	if mode == "waits":
		_teach()
	windup_left = maxf(clock, 0.01) if mode in ["help", "lean", "stamp", "chain"] else 0.0
	if clock > 0.0:
		return
	match mode:
		"rest":
			_choose()
		"help":
			act = "attack"
			act_left = ACT_TIME
			Sound.play("suet_helping", position)
			if not shown:
				shown = true
				alert = true
				_lessons += 1
				_since = 0.0
				_said = _lessons == 1
				if _lumps().is_empty():
					_throw(_before_you())
				_begin("waits", LUMP_TIME + WAITS)
				return
			_throw(last_known if alert else _beside(120.0))
			_throw(_ahead(0.8) if alert else _beside(150.0), thin)
			for i in SPLASHES[int(thin)] if alert else 0:
				_throw(_beside(110.0), false)
			_begin("rest", PAUSE)
		"lean":
			act = "attack"
			act_left = ACT_TIME
			world.shake = maxf(world.shake, 9.0)
			Sound.play("suet_lean", position)
			Sound.play("suet_wriggles", position, 1.0, 0.3)  # now hit him
			_begin("hang", HANGS)
		"stamp":
			world.shake = maxf(world.shake, 10.0)
			Sound.play("suet_stamp", position)
			for pile in _lumps():
				_hopping.append(pile.pos)
				world.piles.erase(pile)
			_hop_left = 0.0
			_begin("rest", PAUSE + HOP * _hopping.size())
		"chain":
			var at: Vector2 = Geometry2D.get_closest_point_to_segment(world.player.position, chain.from, chain.to)
			_caught = at.distance_to(world.player.position) < CHAIN_WIDE + world.player.RADIUS * 0.5 and world.player.dash_left <= 0.0
			chain = {}
			if _caught:
				world.player.let_go()
			Sound.play("suet_chain", position)
			_begin("pull", CHAIN_PULLS)
		"pull":
			if _caught:
				_lean()
			else:
				_begin("rest", PAUSE)
			_caught = false
		_:
			dazed = false
			_begin("rest", PAUSE)


func _begin(what: String, time: float) -> void:
	mode = what
	clock = time / (QUICKER if thin and what in ["rest", "help"] else 1.0)
	stats.windup = maxf(clock, 0.1)


## Along the rim, to where he smells you.
func _follow(delta: float) -> void:
	var to := clampf((last_known - _rim()).dot(_over().orthogonal()), -EDGE, EDGE)
	_side = move_toward(_side, to, stats.speed * (QUICKER if thin else 1.0) * delta)


func _choose() -> void:
	var down := int(you_are_down)
	if not alert and shown:
		_feels += PAUSE
		if _feels < FEELS:
			_begin("rest", PAUSE)
			return
	_feels = 0.0
	var far: float = -(last_known - _rim()).dot(_over()) / Level.TILE
	if _helped and alert:
		_helped = false
		_blows += 1
		if _blows > STAMP_EVERY and not _lumps().is_empty():
			_blows = 0
			_begin("stamp", STAMP)
			Sound.play("suet_stamp_windup", position)
			return
		if far <= NEAR[down]:
			_lean()
			return
		if world.dungeon.on_your_pan():
			var way: Vector2 = position.direction_to(last_known)
			chain = {"from": position + way * SITS, "to": last_known + way * Level.TILE}
			_begin("chain", CHAIN)
			for k in 18:
				var spot: Vector2 = chain.from + way * k * CHAIN_WIDE * 1.5
				if spot.distance_to(chain.from) > chain.from.distance_to(chain.to):
					break
				world.add_blast(spot, CHAIN_WIDE, CHAIN, CHAIN_HARM * _harder(), kind)
			Sound.play("suet_chain_windup", position)
			return
	_helped = true
	_begin("help", HELPING)
	Sound.play("suet_helping_windup", position, QUICKER if thin else 1.0)


func _lean() -> void:
	var down := int(you_are_down)
	_begin("lean", LEAN)
	var at: Vector2 = _rim() - _over() * LEAN_FAR[down] * Level.TILE + _over().orthogonal() * _side
	world.add_blast(at, LEAN_REACH[down] * Level.TILE, LEAN, stats.damage, kind)
	Sound.play("suet_lean_windup", position)


func _lumps(side := 0) -> Array:
	return world.dungeon.lies_on(side).filter(func(pile): return pile.has("lump"))


## A lump has come down, and it calls. Until it is gone from there, or the time is up, he does nothing else.
func _teach() -> void:
	if world.blasts.any(func(blast): return blast.has("lump")):
		return
	if not _said and world.dungeon.time_to_read():
		_said = true
		world.player.tell("Hit that lump over to his side.")
	if _knows or _lumps().is_empty() and world.gourds.is_empty():
		clock = minf(clock, PAUSE)


## Each comes down where he smells you just then. If he smells nobody, where it lay.
func _hop(delta: float) -> void:
	_hop_left -= delta
	if _hopping.is_empty() or _hop_left > 0.0:
		return
	_hop_left = HOP
	var from: Vector2 = _hopping.pop_front()
	var area := _yours()
	world.lob(from, (last_known if alert else from).clamp(area.position, area.end), LUMP_HARM * _harder(), self, kind, LUMP_REACH, HOP_TIME)
	world.blasts[-1].mulch = LUMP
	world.blasts[-1].lump = true


## Somewhere on your pan, but not where he has lost you.
func _beside(far: float) -> Vector2:
	var area: Rect2 = _yours()
	var turned: float = world.rng.randf() * TAU
	for i in 8:
		var at := (last_known + Vector2.from_angle(turned + TAU * i / 8.0) * far).clamp(area.position, area.end)
		if at.distance_to(last_known) > LUMP_REACH + 20.0:
			return at
	return area.get_center()


## Between you and him, so that the first blow that comes to mind is the right one; never on you.
func _before_you() -> Vector2:
	var area := _yours()
	for turned: float in [0.5, -0.5, 1.1, -1.1, 1.8, -1.8, 2.5, -2.5]:
		var at: Vector2 = (world.player.position + _over().rotated(turned) * 115.0).clamp(area.position, area.end)
		if at.distance_to(world.player.position) > LUMP_REACH + 25.0:
			return at
	return area.get_center()


func _yours() -> Rect2:
	return world.dungeon.pan(0).grow(-0.6 * Level.TILE)


## If there are enough of them on your side, or it is not meant to stay, it bursts and that is all. What lies on his side stays there.
func _throw(to: Vector2, stays := true) -> void:
	var dungeon: RefCounted = world.dungeon
	var area := _yours()
	if alert and not dungeon.on_your_pan():  # he throws after you, and there it bursts
		world.lob(position, to, LUMP_HARM * _harder(), self, kind, LUMP_REACH, LUMP_TIME)
		return
	stays = stays and _lumps().size() + _hopping.size() + world.blasts.filter(func(blast): return blast.has("lump")).size() < CRASH
	made += int(stays)
	world.lob(position, to.clamp(area.position, area.end), LUMP_HARM * _harder(), self, kind, LUMP_REACH, LUMP_TIME)
	if stays:
		world.blasts[-1].mulch = LUMP
		world.blasts[-1].lump = true


## All his blows are shares of the same number, so that the world and its threat count for each.
func _harder() -> float:
	return stats.damage / 35.0


## One more, and he falls.
func near_fall() -> float:
	return float(mode != "fallen" and _lay.y == CRASH - 1)


## What lies on both pans, and nothing else.
func _weigh(delta: float) -> void:
	var dungeon: RefCounted = world.dungeon
	var lay := Vector2i(_lumps(0).size(), _lumps(1).size())
	if lay != _lay:
		Sound.play("scale_tips", position)
	_knows = _knows or lay.y > _lay.y
	_lay = lay
	_since += delta
	if shown and not _knows and _lessons < LESSONS and _since >= dungeon.WORDS_AFTER:
		shown = false  # he takes his time for it once more
	for side in 2:
		for pile in _lumps(side):
			if side == 0 and not _knows:
				pile.calls = "shovel"
			else:
				pile.erase("calls")
	if lay.y >= CRASH:
		_fall()
	var down := lay.x >= CRASH
	if down and not you_are_down:
		world.shake = maxf(world.shake, 9.0)
	you_are_down = down
	_creaks -= delta
	if near_fall() > 0.0 and _creaks <= 0.0:
		_creaks = 1.0
		Sound.play("boards_creak", position)
	var to := 1.0 if down else -1.0 if mode == "fallen" else clampf(float(lay.x - lay.y) / CRASH, -1.0, 1.0)
	dungeon.tilt = move_toward(dungeon.tilt, to, delta * 2.0 / TURNS)


## His pan goes down, and he with it, hat last. Then nothing lies there any more.
func _fall() -> void:
	falls += 1
	for pile in _lumps(1):
		world.piles.erase(pile)
	_lay.y = 0
	world.shake = 24.0
	Sound.play("pan_falls", position)
	Sound.play("weight_falls")
	if falls == 1:
		world.player.tell("Down he goes. Now hit him!")
	for blast in world.blasts.duplicate():  # what he was about to do, he does not
		if blast.by == kind and not blast.has("from"):
			world.blasts.erase(blast)
	for move in ["helping", "lean", "stamp", "chain"]:
		Sound.stop("suet_%s_windup" % move)
	chain = {}
	_begin("fallen", STUNNED)
	dazed = true
	hurt(stats.hp * FALL_SHARE, Vector2.ZERO)


## Once: his collar bursts, and its buttons fly all over your pan, with gaps between them.
func _diet() -> void:
	thin = true
	_begin("diet", DIET)
	Sound.play("suet_diet", position)
	world.player.tell("His collar bursts. The Alderman is on a diet.")
	var area: Rect2 = world.dungeon.pan(0)
	for i in BUTTONS:
		var at := area.position + area.size * Vector2((i % 3 + 0.5) / 3.0, (i / 3 + 0.5) / 2.0)
		at += Vector2(world.rng.randf_range(-30, 30), world.rng.randf_range(-40, 40))
		world.add_blast(at, BUTTON, 0.9 + 0.08 * i, BUTTON_HARM * _harder(), kind)


# Neither rake nor gourd nor lullaby moves him.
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
