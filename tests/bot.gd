extends RefCounted
## Plays whole runs by pressing the real input actions: explores, loots, handles the mini dungeons and fights.

const Level := preload("res://level.gd")
const View := preload("res://view.gd")
const Tools := preload("res://tools.gd")
const FOOTING := 78.0  # how far from a foe he likes to be: the reach of the shovel, and a little less
const ACTIONS := ["left", "right", "up", "down", "aim_left", "aim_right", "aim_up", "aim_down",
	"shovel", "spray", "scoop", "use", "throw", "drink", "dash", "play_dead"]
const DODGE_CHANCE := 0.6  # a person does not dodge everything
const REACTION := 0.25  # seconds until a new circle on the ground is noticed at all

var plays_dead := true
var bats := true  # false: has never understood that thorns and shells can be sent back
var dashes := true
var explores := true  # false: heads for the Duke by the shortest way, skipping side rooms and loot
var judged := {}
var resting := false
var goal_name := ""
var _jet_first := 0.0  # since when he has been waiting for geysers
var _jet_seen := -INF  # and when he last did
var heading := []  # where it is walking to, and by which next point
var _tap := false
var _plan := Callable()  # what to do each tick until the next look round
var _plan_left := 0
var _chosen := {}
var _unseen := Vector2.ZERO
var _foe = null
var _gap := Vector2.ZERO  # where it is stepping to
var _flight := Vector2.ZERO  # away from what digs, and for how many more ticks before it looks again
var _flight_left := 0
var _since := 9.0  # when it last dropped on purpose, and for how much longer it lies
var _dropping := 0.0
var _struck := 9.0  # how long ago its foe struck
var _winds := false
var enters := false  # whether it wants the key of the dungeon, and goes to its door. What to do in there, tests/test_through.gd knows
var taste := Callable()  # whether it wants this relic; without one it takes whatever lies nearest. See tests/runs.gd
var explore_until := 420.0  # seconds; then it is off to the Duke


## The game with blank progress that is never read from or saved to disk.
## `deals`: whether its worlds have dungeons of their own; checks that hang doors themselves want none.
static func open(tree: SceneTree, deals := true) -> Node2D:
	var world: Node2D = load("res://world.tscn").instantiate()
	world.progress.path = ""
	world.deals = deals
	load("res://ui/settings.gd").now.pause_away = false  # another test may take the focus
	tree.root.add_child(world)
	return world


static func release_all() -> void:
	for action in ACTIONS:
		Input.action_release(action)


## Presses the keys or stick for a direction on the flat map: the screen shows it turned.
static func push(prefix: String, direction: Vector2) -> void:
	direction = View.unwalk(direction) if prefix == "" else View.iso(direction).normalized()
	var sides := {"left": -direction.x, "right": direction.x, "up": -direction.y, "down": direction.y}
	for side in sides:
		if sides[side] > 0.0:
			Input.action_press(prefix + side, minf(sides[side], 1.0))
		else:
			Input.action_release(prefix + side)


## Puts tools out of the shed in his hands for the next grave: "rake2" is the Rake with two of its steps.
static func shed(world: Node2D, words: PackedStringArray) -> void:
	for word in words:
		var id := word.rstrip("0123456789")
		if Tools.TOOLS.has(id) and id != word:
			world.progress.tools[id] = int(word.trim_prefix(id))
			world.progress.carry(id)


## Looks into the abyss once it is there, wherever he stands, and after so many seconds of picking things up.
static func look_down(world: Node2D, after := 0.0) -> void:
	if world.abyss != Vector2.INF and not world.peered and world.gape > maxf(after, world.ABYSS_OPEN):
		world.use({"kind": "abyss", "pos": world.abyss})


## Takes any of the growths on offer.
static func pick(world: Node2D) -> void:
	if not world.asking.is_empty():
		world.swap(world.player.relics[world.rng.randi() % world.player.LOOPS])
	if not world.trading.is_empty():
		var gives: Array = world.trading.growths.filter(func(one): return not one.used)
		world.trade(gives[world.rng.randi() % gives.size()].id, world.trading.wares[world.rng.randi() % world.trading.wares.size()].id)
	if not world.player.choices.is_empty():
		world.player.grow(world.player.choices[world.rng.randi() % world.player.choices.size()])


func step(world: Node2D) -> void:
	release_all()
	pick(world)
	look_down(world, 8.0)
	if world.player.flask > 0 and world.player.max_hp() - world.player.hp >= world.JAR_HEAL:
		Input.action_press("drink")
	_tap = not _tap
	var player = world.player
	if player.seed_left > 0.0:
		goal_name = "find soil"
		_walk(world, world.soil)
		return
	if world.heap != null and (_behave_at_table(world) or _join_the_toast(world)):
		return
	if world.here >= 0 and world.level.places[world.here].type == "vigil" and world.eye_state() != "shut" and world.seen_by_eye():
		goal_name = "hide from the Eye"
		Input.action_press("play_dead")
		return
	var threats: Array = world.enemies.filter(func(enemy): return enemy.position.distance_to(player.position) < 620.0 \
		and (enemy.alert or ((enemy == _foe or world.level.in_sight(player.position, enemy.position)) and _is_near(world.level, player.position, enemy.position))) and not enemy.get("buried") and enemy.get("awake") != false)
	if threats.any(func(enemy): return enemy.alert) or (world.player.growths() < 3 and world.time < 240.0):  # nobody wakes a mini-boss by picking on it in passing
		threats = threats.filter(func(enemy): return enemy.get("asleep") != true)
	if world.level.places.any(func(place): return place.type in ["ambush", "boss"] and place.state == "shut"):  # what is outside the fence can wait, wherever in the yard he stands
		threats = threats.filter(func(enemy): return enemy == world.boss or _way_to(world.level, player.position, enemy.position))
	if _bat_shell(world) or _escape(world) or _leave_the_heap(world):
		return
	if plays_dead and _hide(world):
		return
	if plays_dead and _rest(world, threats):
		return
	if _dodge(world, threats):
		return
	if _mind_the_mouth(world) or _clear_the_court(world):
		return
	if _fight(world, threats):
		return
	_explore(world)


## What a person does who knows what he carries. After step(). `style`: "spray" and "corpse" go for it on purpose.
func play_build(world: Node2D, style := "") -> void:
	var player = world.player
	if not goal_name.begins_with("fight"):
		return
	var foe = _foe if style == "spray" and is_instance_valid(_foe) else world.boss
	if player.tea > 0.0 and is_instance_valid(foe) and (player.grew("sap") or "weeds" in player.relics or "candle" in player.relics) and foe.position.distance_to(player.position) < player.spray_reach():
		Input.action_press("spray")
	if style == "spray" and foe == _foe and is_instance_valid(foe) and player.tea > 0.0 and foe.position.distance_to(player.position) < player.spray_reach():
		Input.action_press("spray")  # from as far as it reaches
	if style == "corpse":
		_drop_dead(world)


## Drops beside whoever has just struck, never in front of a blow, lies until it looks dead and gets up again with a bang.
func _drop_dead(world: Node2D) -> void:
	var player = world.player
	_since += 1.0 / 60.0
	_struck += 1.0 / 60.0
	if is_instance_valid(_foe):
		if _winds and _foe.windup_left <= 0.0:
			_struck = 0.0
		_winds = _foe.windup_left > 0.0
	if _dropping <= 0.0:
		var near: Array = world.enemies.filter(func(enemy): return enemy.alert and enemy.position.distance_to(player.position) < player.WAKE_REACH * 0.9 + enemy.stats.radius)
		if _since < 2.5 or _struck > 0.25 or not player.grew("pumpkin") or near.is_empty() or near.any(func(enemy): return enemy.windup_left > 0.0) or near.size() < 3 and player.tier("pumpkin") < 2:
			return
		_dropping = 1.2
	_dropping -= 1.0 / 60.0
	if _dropping <= 0.0 or player.looks_dead():
		_since = 0.0
		_dropping = 0.0
		return
	release_all()
	Input.action_press("play_dead")


## Waits for a pumpkin shell to come down and bats it at whoever fired it, or at an iron dummy.
func _bat_shell(world: Node2D) -> bool:
	var player = world.player
	for blast in world.blasts if bats else []:
		if not blast.has("from") or blast.pos.distance_to(player.position) > 100.0 or blast.left > 0.7:
			continue
		if not blast.has("noticed"):
			blast.noticed = world.rng.randf() < DODGE_CHANCE
		if not blast.noticed:
			continue
		var goal: Vector2 = blast.owner.position if is_instance_valid(blast.owner) else blast.from
		for target in world.targets:
			if target.distance_to(player.position) < goal.distance_to(player.position):
				goal = target
		push("aim_", player.position.direction_to(goal))
		if blast.left < player.held.late - 0.1:
			Input.action_press("shovel")
		goal_name = "bat a shell back"
		return true
	return false


## When the Count drinks to the dead, a person drops, most of the time.
func _join_the_toast(world: Node2D) -> bool:
	var count = world.boss
	if count == null or count.kind != "count" or not (count.mode == "knives" or (count.mode == "toast" and count.clock < 0.5)):
		judged.erase("toast")
		return false
	if not judged.has("toast"):
		judged["toast"] = world.rng.randf() < 0.8
	if judged["toast"]:
		goal_name = "drink with the dead"
		Input.action_press("play_dead")
	return judged["toast"]


## Where circles overlap, the way out is into the nearest gap, not just away from one of them.
func _find_gap(world: Node2D, areas: Array) -> bool:
	var at: Vector2 = world.player.position
	var danger := func(spot: Vector2) -> float:
		var sum := 0.0
		for area in areas:
			sum += maxf(area.radius + 12.0 - spot.distance_to(area.pos), 0.0)
		return sum
	if danger.call(at) <= 0.0:
		_gap = Vector2.ZERO
		return false
	goal_name = "step into a gap"
	if _gap != Vector2.ZERO and at.distance_to(_gap) > 8.0 and danger.call(_gap) <= 0.0 and world.level.clear_line(at, _gap, 16.0):
		push("", at.direction_to(_gap))  # no dithering
		return true
	var best := Vector2.ZERO
	var least := INF
	for far: float in [30.0, 60.0, 95.0, 140.0]:
		for i in 12:
			var spot := at + Vector2.from_angle(TAU * i / 12.0) * far
			var harm: float = danger.call(spot) + far * 0.12 + (spot.distance_to(_foe.position) * (0.08 if _foe == world.boss else 0.25) if is_instance_valid(_foe) else 0.0)
			if harm < least and world.level.clear_line(at, spot, 16.0):
				least = harm
				best = spot
	push("", at.direction_to(best))
	_gap = best
	return best != Vector2.ZERO


## A guest is dead when the host looks up, most of the time.
func _behave_at_table(world: Node2D) -> bool:
	if world.here < 0 or world.level.places[world.here].type != "banquet" or world.level.places[world.here].state != "" or world.heap.host == "eats":
		judged.erase("host")
		return false
	if not judged.has("host"):
		judged["host"] = world.rng.randf() < 0.85
	if judged["host"] and (world.heap.host == "looks" or world.heap.host_left < 0.45):
		goal_name = "play a dead guest"
		Input.action_press("play_dead")
		return true
	return false


## While he breathes in, a person keeps out of his mouth, most of the time, and hits him from arm's length.
func _mind_the_mouth(world: Node2D) -> bool:
	var count = world.boss
	if count == null or count.kind != "count" or count.mode != "inhale":
		judged.erase("mouth")
		return false
	if not judged.has("mouth"):
		judged["mouth"] = world.rng.randf() < 0.75
	var away: Vector2 = world.player.position - count.position
	if not judged["mouth"] or away.length() > count.stats.radius + 52.0:
		return false
	goal_name = "keep out of his mouth"
	push("", away.normalized())
	push("aim_", -away.normalized())
	Input.action_press("shovel")
	return true


## Before the Count breathes in, what lies about has to go; most of the time that is remembered.
func _clear_the_court(world: Node2D) -> bool:
	var count = world.boss
	var player = world.player
	if count == null or count.kind != "count" or not count.awake or count.dazed:
		return false
	if not judged.has(count.turn):
		judged[count.turn] = world.rng.randf() < 0.75
	if not judged[count.turn] or player.pack_total() > player.pack_max() - 8.0 or count.windup_left > 0.0 and count.mode == "slam":
		return false
	var best = null
	for pile in world.piles:
		if pile.pos.distance_to(player.position) < (best.pos.distance_to(player.position) if best != null else 700.0) and world.level.in_sight(player.position, pile.pos):
			best = pile
	if best == null:
		return false
	goal_name = "clear the court"
	push("aim_", player.position.direction_to(count.position))
	_scoop(world, best)
	if count.position.distance_to(player.position) < player.held.reach - 32.0 + count.stats.radius and not count.buried and not (player.held.has("handle") and best.pos.distance_to(player.position) < player.scoop_reach() + 60.0):
		Input.action_press("shovel")
	return true


## A person drops when the light finds them, most of the time.
func _hide(world: Node2D) -> bool:
	for watcher in world.watchers:
		if watcher.out > 0.0 or world.player.position.distance_to(watcher.pos) > world.BEAM_REACH:
			judged.erase(watcher.pos)
		elif watcher.lit > 0.15 or (world.player.lying and absf(Vector2.from_angle(watcher.turn).angle_to(world.player.position - watcher.pos)) < world.BEAM_ARC / 2.0):
			if not judged.has(watcher.pos):
				judged[watcher.pos] = world.rng.randf() < DODGE_CHANCE
			if judged[watcher.pos]:
				goal_name = "hide from the light"
				Input.action_press("play_dead")
				return true
	return false


## Every other tick, like "use": a key pressed anew on each tick only counts as "just pressed" once that stops.
func _dash() -> void:
	if dashes and _tap:
		Input.action_press("dash")


## Steps out of marked blast circles and spore clouds.
func _escape(world: Node2D) -> bool:
	var player = world.player
	for cocoon in world.cocoons:
		if cocoon.fuse >= 0.0 and cocoon.pos.distance_to(player.position) < world.COCOON_REACH + 20.0:
			push("", cocoon.pos.direction_to(player.position))
			goal_name = "run from a cocoon"
			return true
	if world.heap != null or (world.boss != null and world.boss.awake):
		var soon: Array = world.blasts.filter(func(blast): return blast.left < 1.0 and blast.time - blast.left > REACTION) + world.clouds.filter(func(cloud): return cloud.hurts == "player")
		if soon.any(func(area): return area.has("left") and area.has("time") and area.left < 0.12 and area.pos.distance_to(player.position) < area.radius + 8.0) and player.dash_cooldown <= 0.0 and world.rng.randf() < DODGE_CHANCE:
			_dash()
		return _find_gap(world, soon)
	for area in world.blasts + world.clouds.filter(func(cloud): return cloud.hurts == "player"):
		if area.pos.distance_to(player.position) < area.radius + 18.0:
			if world.blasts.has(area) and area.left < 0.12 and player.dash_cooldown <= 0.0 and world.rng.randf() < DODGE_CHANCE:
				_dash()
			var away: Vector2 = area.pos.direction_to(player.position) if area.pos != player.position else Vector2.RIGHT
			if world.level.blocked(player.position + away * 40.0, 16.0):
				away = away.orthogonal()
			push("", away)
			goal_name = "leave a danger circle"
			return true
	return false


## What digs its way towards him he walks away from, as people do. Of three trembling heaps he knows the right one most
## of the time, and otherwise takes any of them for it.
func _leave_the_heap(world: Node2D) -> bool:
	var boss = world.boss
	if boss != null and boss.get("mode") == "hush" and not boss.spots.is_empty():
		if not judged.has("hush"):
			judged["hush"] = world.rng.randi() % 3 if world.rng.randf() > DODGE_CHANCE else -1
		var feared: Vector2 = boss.position if judged["hush"] < 0 else boss.spots[judged["hush"]].pos
		goal_name = "guess the heap"
		push("", _way_from(world, feared))
		return true
	judged.erase("hush")
	if boss == null or not boss.awake or not boss.get("buried") or boss.mode not in ["dive", "dig", "rise"] or boss.position.distance_to(world.player.position) > 330.0:
		return false
	goal_name = "walk away from the heap"
	_flight_left -= 1
	if _flight_left <= 0:
		_flight_left = roundi(REACTION * 60.0)
		_flight = _way_from(world, boss.position)
	push("", _flight)
	return true


## Away from there, along a wall rather than into it.
func _way_from(world: Node2D, feared: Vector2) -> Vector2:
	var at: Vector2 = world.player.position
	var best := at
	for i in 12:
		var spot := at + Vector2.from_angle(TAU * i / 12.0) * 80.0
		if world.level.clear_line(at, spot, 16.0) and spot.distance_to(feared) > best.distance_to(feared):
			best = spot
	return at.direction_to(best)


func _rest(world: Node2D, threats: Array) -> bool:
	var player = world.player
	var blind_gap := INF
	for enemy in threats:
		if not enemy.stats.sighted:
			blind_gap = minf(blind_gap, enemy.position.distance_to(player.position))
	var full: bool = player.pack_total() >= player.pack_max() * 0.85
	var hurt: bool = player.hp < player.max_hp() * 0.55
	if not resting and player.pack_total() >= 25.0 and (hurt or full or (threats.is_empty() and player.pack_total() >= (45.0 if player.worn.cost <= 0.0 or player.tea > player.tea_max() / 2.0 else 25.0))) and blind_gap > 230.0:
		resting = true
	elif resting and (player.pack_total() < 1.0 or blind_gap < 100.0):
		resting = false
	if resting and world.boss != null and world.boss.get("mode") in ["weep", "honours"] and world.boss.clock < 0.9:
		resting = false  # you are about to be wrapped, or buried
	if resting and world.boss != null and world.boss.kind == "count" and world.boss.awake and ((world.boss.mode == "slam" and world.boss.clock < 0.7) or world.boss.mode in ["breath", "inhale"]):
		resting = false  # or eaten
	if resting:
		goal_name = "play dead"
		Input.action_press("play_dead")
	return resting


func _dodge(world: Node2D, threats: Array) -> bool:
	var player = world.player
	for dart in world.darts if bats else []:  # bat thorns back at whoever shot them
		var gap: float = dart.pos.distance_to(player.position)
		if dart.owner == player or gap > 140.0 or dart.way.dot(dart.pos.direction_to(player.position)) < 0.8:
			continue
		if not dart.has("noticed"):
			dart.noticed = world.rng.randf() < DODGE_CHANCE
		if dart.noticed:
			push("aim_", player.position.direction_to(dart.owner.position) if is_instance_valid(dart.owner) else -dart.way)
			if gap < 100.0:
				Input.action_press("shovel")
			goal_name = "bat a thorn back"
			return true
	for enemy in threats:
		if enemy.windup_left <= 0.0:
			judged.erase(enemy)
			continue
		if not judged.has(enemy):
			judged[enemy] = world.rng.randf() < DODGE_CHANCE
		if judged[enemy] and enemy.windup_left < 0.16 and enemy.stats.attack != "spit" and player.dash_cooldown <= 0.0 \
				and enemy.position.distance_to(player.position) < maxf(enemy.stats.start, enemy.stats.reach) + 60.0:
			var away: Vector2 = enemy.position.direction_to(player.position)
			push("", away if enemy.stats.attack == "slam" else away.orthogonal())
			_dash()
			goal_name = "dodge"
			return true
	return false


func _fight(world: Node2D, threats: Array) -> bool:
	var player = world.player
	var nearest = null
	for enemy in threats:
		if nearest == null or enemy.position.distance_to(player.position) < nearest.position.distance_to(player.position):
			nearest = enemy
	if nearest == null:
		return false
	if is_instance_valid(_foe) and _foe in threats and _foe.position.distance_to(player.position) < nearest.position.distance_to(player.position) + 120.0:
		nearest = _foe
	_foe = nearest
	goal_name = "fight " + nearest.kind
	var gap: float = nearest.position.distance_to(player.position)
	var toward: Vector2 = player.position.direction_to(nearest.position)
	push("aim_", toward)
	if nearest.kind == "sergeant" and not nearest.dazed and not nearest.squad().is_empty():  # his men first
		var men: Array = nearest.squad()
		men.sort_custom(func(a, b): return a.position.distance_to(player.position) < b.position.distance_to(player.position))
		nearest = men[0]
		gap = nearest.position.distance_to(player.position)
		toward = player.position.direction_to(nearest.position)
		push("aim_", toward)
	if nearest.kind == "pallbearer" and nearest.shielded(player.position):  # get behind the coffin
		var behind: Vector2 = nearest.position + nearest.guard.rotated(PI * 0.75 * (1.0 if nearest.guard.angle_to(-toward) > 0.0 else -1.0)) * 95.0
		push("", player.position.direction_to(behind))
		if nearest.recover_left <= 0.0:  # wait out of reach until it has swung, unless its back is already near
			push("", player.position.direction_to(behind) if gap > nearest.stats.reach + 25.0 or nearest.windup_left <= 0.0 else -toward)
		elif player.dash_cooldown <= 0.0 and gap < 170.0:
			_dash()
		return true
	if nearest.kind == "butler" and nearest.shielded(player.position):  # let him serve, from just out of reach
		push("", -toward if gap < nearest.stats.reach + 30.0 else toward if gap > nearest.NEAR + 20.0 else toward.orthogonal())
		return true
	var armoured: bool = nearest.kind == "beetle" and not nearest.dazed
	if armoured:
		# Stand with a wall close behind and let it charge.
		if nearest.alert:
			push("", -toward if gap < 300.0 else Vector2.ZERO)
		else:  # with Nightshade it never sees him from there
			_walk(world, nearest.position)
		return true
	var reach: float = player.held.reach - 32.0 + nearest.stats.radius
	var in_sight: bool = world.level.in_sight(player.position, nearest.position)
	if gap < reach and in_sight:
		Input.action_press("shovel")
	if _tap and "gourd" in player.relics and gap > 120.0 and gap < 330.0:
		Input.action_press("throw")
	if player.worn.has("pull"):
		_wheeze(world, nearest)
	elif player.tea > 0.0 and gap < player.spray_reach() and in_sight:
		Input.action_press("spray")
	reach = minf(reach, maxf(FOOTING, player.held.get("handle", 0.0) + 60.0) + nearest.stats.radius)  # with a longer tool he stands no further off, or the duels would measure where he stands
	if gap > reach - 14.0 or not in_sight:
		_walk(world, nearest.position)
	elif gap < reach - 40.0:
		push("", -toward)
	else:
		push("", toward.orthogonal())
	return true


## Old Wheezer: breathes in what flies about, lies about or is half dead, between two swings, and lets go at whoever it fights.
func _wheeze(world: Node2D, foe: Node2D) -> void:
	var player = world.player
	var toward: Vector2 = player.position.direction_to(foe.position)
	if player.loads.size() >= player.worn.shots:
		return
	var prey := Vector2.INF
	for list: Array in [world.darts.filter(func(dart): return dart.owner != player), world.piles]:
		for item: Dictionary in list:
			if item.pos.distance_to(player.position) < minf(player.spray_reach() - 20.0, prey.distance_to(player.position)) and world.level.in_sight(player.position, item.pos):
				prey = item.pos
	if foe.kind in player.worn.eats and foe.title == "" and foe.hp < foe.stats.hp * 0.5:
		prey = foe.position
	if prey == Vector2.INF or player.brimful and foe.position != prey and world.darts.is_empty():
		return
	Input.action_press("spray")
	if player.shovel_cooldown > 0.05 or foe.position.distance_to(player.position) > player.held.reach - 32.0 + foe.stats.radius:
		push("aim_", player.position.direction_to(prey))
	else:
		push("aim_", toward)


## Looks round for something to do four times a second, and acts on it every tick.
func _explore(world: Node2D) -> void:
	_plan_left -= 1
	if _plan_left <= 0 or not _plan.is_valid():
		_plan_left = 15
		_plan = _choose(world)
	if _plan.is_valid():
		_plan.call(world)


func _choose(world: Node2D) -> Callable:
	var player = world.player
	var level = world.level
	var from: Vector2 = player.position
	if world.here >= 0 and level.places[world.here].state == "awake":  # cradles about to hatch
		var rocking = _closest(world, from, world.cocoons.filter(func(cocoon): return cocoon.hatch > 0.0 and cocoon.fuse < 0.0), 700.0, func(cocoon): return cocoon.pos)
		if rocking != null:
			goal_name = "burst a cradle"
			return _strike_at.bind(rocking.pos)
	for place in level.places:  # three seals or not: the gates stay shut until it is over
		if place.type == "ambush" and place.state == "shut":
			goal_name = "back into the ambush"
			return _walk.bind(_heart(level, place))
	var pile = _closest(world, from, world.piles, 900.0 if explores or player.pack_total() < 40.0 else 0.0, func(pile): return pile.pos,
		func(_pile): return player.pack_total() < player.pack_max() * 0.8)
	if pile != null:
		goal_name = "scoop mulch"
		return _scoop.bind(pile)
	var thing = _closest(world, from, world.things, 1100.0 if explores else 450.0, func(thing): return _stand(world, thing), _wants.bind(world))
	if thing != null:
		goal_name = "get " + thing.kind
		return _use.bind(thing, _stand(world, thing))
	if explores:
		var pot = _closest(world, from, world.pots, 620.0, func(pot): return pot)
		if pot != null:
			goal_name = "smash a pot"
			return _strike_at.bind(pot)
		var plant = _closest(world, from, world.plants, 620.0, func(plant): return plant.pos, func(_plant): return player.pack_total() < player.pack_max() * 0.6)
		if plant != null:
			goal_name = "dig up a plant"
			return _strike_at.bind(plant.pos)
		var crack = _closest(world, from, _cracks(world), 620.0, func(crack): return _beside(world, crack))
		if crack != null:
			goal_name = "open a secret"
			return _strike_at.bind(Level.middle(crack))
	if enters and not world.cellar.is_empty() and world.cellar.key and not world.cellar.done and level.door_at != Vector2.INF:
		goal_name = "go to a dungeon"
		return _walk.bind(level.door_at)
	if world.seals < world.SEALS_NEEDED or enters and not world.cellar.is_empty() and not world.cellar.key:
		var landmark = _closest(world, from, level.places, INF, func(place): return _heart(level, place), _unfinished.bind(world))
		if landmark != null:
			goal_name = "go to " + landmark.name
			if landmark.type in ["elite", "loot"]:  # it may have wandered off
				for enemy in world.enemies:
					if enemy.seal and level.places[enemy.home_place] == landmark:
						return _strike_at.bind(enemy.position) if landmark.type == "loot" else _walk.bind(enemy.position)
			if landmark.type == "range" and world.here >= 0 and level.places[world.here] == landmark and not world.targets.is_empty():
				goal_name = "draw fire onto a dummy"
				return _walk.bind(_beside(world, Level.tile_of(world.targets[0])))
			if landmark.type in ["banquet", "pendulum"] and world.here >= 0 and level.places[world.here] == landmark:
				var banquet: bool = landmark.type == "banquet"
				var next = _closest(world, from, world.heap.tables if banquet else world.heap.weights, 1000.0, func(item): return _beside(world, Level.tile_of(item.pos)),
					func(item): return item.eaten < 1.0 if banquet else not item.wound)
				if next != null:
					goal_name = "clear a plate" if banquet else "wind a weight"
					return _walk.bind(_beside(world, Level.tile_of(next.pos))) if banquet else _strike_at.bind(next.pos)
			return _walk.bind(_heart(level, landmark))
	if world.seals < world.SEALS_NEEDED or (explores and world.time < explore_until):
		var frontier := _frontier(world)
		if frontier != Vector2.ZERO:
			goal_name = "explore"
			return _walk.bind(frontier)
	goal_name = "go to the boss"
	return _walk.bind(level.places[1].pos if world.boss == null else world.boss.position)


## Landmarks that still hold a seal. The exploring bot only knows those it has seen; the rushing one knows the map.
func _unfinished(place: Dictionary, world: Node2D) -> bool:
	if place.type == "loot" and world.player.growths() < 3 and world.time < 240.0:  # let sleeping vermin lie, until you are up to it
		return false
	if not (world.holds_seal(place) or enters and world.holds_key(place)) or (explores and not world.level.is_seen(Level.tile_of(place.pos))):
		return false
	return true


## The nearest open ground that nobody has looked at yet. Kept until it has been seen.
func _frontier(world: Node2D) -> Vector2:
	var level = world.level
	if _unseen != Vector2.ZERO and not level.is_seen(Level.tile_of(_unseen)):
		return _unseen
	var start: Vector2i = level.footing(world.player.position)
	var found := {start: true}
	var queue: Array[Vector2i] = [start]
	var next_index := 0
	while next_index < queue.size():
		var tile: Vector2i = queue[next_index]
		next_index += 1
		if level.hollows.has(tile):
			continue
		if enters and world.boss == null and Level.middle(tile).distance_to(level.places[1].pos) < 14.0 * Level.TILE:
			continue  # behind the boss's gate there is no key, and it falls shut behind him
		if not level.is_seen(tile):
			_unseen = Level.middle(tile)
			return _unseen
		for side in Level.SIDES:
			if not found.has(tile + side) and level.tile_at(tile + side) == Level.FLOOR:
				found[tile + side] = true
				queue.append(tile + side)
	_unseen = Vector2.ZERO
	return _unseen


func _scoop(world: Node2D, pile: Dictionary) -> void:
	_walk(world, pile.pos)
	if pile.pos.distance_to(world.player.position) < world.player.SCOOP_REACH:
		Input.action_press("scoop")


func _use(world: Node2D, thing: Dictionary, from: Vector2) -> void:
	_walk(world, from)
	var near: Dictionary = world.usable()
	if _tap and not near.is_empty() and (near == thing or (near.kind == "relic" and _wants(near, world))):
		Input.action_press("use")


## The open ground nearest the middle of a landmark.
func _heart(level, place: Dictionary) -> Vector2:
	var middle := Level.tile_of(place.pos)
	for ring in 5:
		for tile in level._disc(middle, ring + 0.5):
			if level.tile_at(tile) == Level.FLOOR:
				return Level.middle(tile)
	return place.pos


func _wants(thing: Dictionary, world: Node2D) -> bool:
	match thing.kind:
		"jar": return world.player.hp < world.player.max_hp() - 25.0
		"door": return thing.open and thing.to != "out" and enters and not world.cellar.get("done", true)
		"thorns": return explores and world.player.pack_total() >= 25.0
		"relic": return not world.is_bound(thing) and (not taste.is_valid() or taste.call(world, thing))
	return true


## Where to stand to use a thing: beside it for a thorn gate, on it otherwise.
func _stand(world: Node2D, thing: Dictionary) -> Vector2:
	return thing.pos if thing.kind != "thorns" else _beside(world, Level.tile_of(thing.pos))


## The open ground next to a wall tile, on the side that can be reached.
func _beside(world: Node2D, tile: Vector2i) -> Vector2:
	for side in Level.SIDES:
		if _reachable(world.level, world.player.position, Level.middle(tile + side)):
			return Level.middle(tile + side)
	return Level.middle(tile)


## Cracked walls that have been seen.
func _cracks(world: Node2D) -> Array:
	return world.view.walls.keys().filter(func(tile): return world.level.tile_at(tile) == Level.CRACKED and world.level.is_seen(tile) and tile != world.level.portrait.get("door"))


func _strike_at(world: Node2D, at: Vector2) -> void:
	var player = world.player
	push("aim_", player.position.direction_to(at))
	if player.position.distance_to(at) < 62.0 and (world.level.tile_at(Level.tile_of(at)) != Level.FLOOR or world.level.in_sight(player.position, at)):
		Input.action_press("shovel")
		return
	if world.level.tile_at(Level.tile_of(at)) != Level.FLOOR:
		at = _beside(world, Level.tile_of(at))
		if player.position.distance_to(at) < 14.0:
			Input.action_press("shovel")
			return
	_walk(world, at)


func _reachable(level, from: Vector2, to: Vector2) -> bool:
	return level.tile_at(Level.tile_of(to)) == Level.FLOOR and not level.paths.get_id_path(level.footing(from), Level.tile_of(to)).is_empty()


## Shut gates are in the way, a corner of the yard is not. The boss at the rim of his court has no ground of his own to walk to: ask for him by name.
func _way_to(level, from: Vector2, to: Vector2) -> bool:
	return not level.paths.get_id_path(level.footing(from), level.footing(to)).is_empty()


## Close on foot too, not just across a pond.
func _is_near(level, from: Vector2, to: Vector2) -> bool:
	var steps: int = level.paths.get_id_path(level.footing(from), level.footing(to)).size()
	return steps > 0 and steps < 20


func _walk(world: Node2D, to: Vector2) -> void:
	var player = world.player
	var next: Vector2 = world.level.next_step(player.position, to, 17.0)
	heading = [to.round(), next.round()]
	var direction: Vector2 = player.position.direction_to(next)
	var among: bool = world.geysers.any(func(geyser): return geyser.pos.distance_to(player.position) < 44.0)
	for geyser in world.geysers if not among else []:
		# Wait just outside a line of geysers until it has fired, then cross.
		var ahead: Vector2 = player.position + direction * 46.0
		if geyser.pos.distance_to(ahead) < 40.0:
			var clock := fmod(world.time + geyser.phase, world.GEYSER_CYCLE)
			if clock > 0.9:
				goal_name = "wait for a geyser"
				if world.time > _jet_seen + 1.0:
					_jet_first = world.time
				_jet_seen = world.time
				if world.time < _jet_first + 2.0 * world.GEYSER_CYCLE:
					return
				break  # where they fire in a wave one of them is always about to: then it has to be run through
	for pendulum in world.heap.pendulums if world.heap != null and world.here >= 0 and world.level.places[world.here].state == "" else []:
		if pendulum.place != world.here:
			continue
		# Its track shows where it will be: go once it has passed.
		var track := Geometry2D.get_closest_point_to_segment(player.position, pendulum.a, pendulum.b)
		var gap := track.distance_to(player.position)
		if gap > 46.0 and gap < 95.0 and direction.dot(player.position.direction_to(track)) > 0.3:
			var crossing := Geometry2D.get_closest_point_to_segment(player.position + direction * gap, pendulum.a, pendulum.b)
			if [0.1, 0.25, 0.4, 0.55].any(func(later): return world.heap.bob(pendulum, later).distance_to(crossing) < 70.0):
				goal_name = "wait for a pendulum"
				return
	for wire in world.wires:  # cut it before you walk into it
		var knot := Geometry2D.get_closest_point_to_segment(player.position + direction * 40.0, wire.a, wire.b)
		if knot.distance_to(player.position) < 60.0:
			push("aim_", player.position.direction_to(knot))
			Input.action_press("shovel")
			break
	push("", direction)


## The nearest item in reach that passes the filter and can be walked to. Sticks with an earlier choice, to avoid dithering.
func _closest(world: Node2D, from: Vector2, list: Array, reach: float, where: Callable, wanted := Callable()):
	var options := []
	for item in list:
		var at: Vector2 = where.call(item)
		var gap := at.distance_to(from)
		var kept: bool = _chosen.has(typeof(item)) and _chosen[typeof(item)] == item
		if (gap <= reach or kept) and world.level.is_seen(Level.tile_of(at)) or reach == INF:
			if (not wanted.is_valid() or wanted.call(item)) and not world.level.hollows.has(Level.tile_of(at)):  # it knows nothing of hidden places
				options.append([-1.0 if kept else gap, item, at])
	options.sort_custom(func(a, b): return a[0] < b[0])
	for option in options:
		if _reachable(world.level, from, option[2]):
			_chosen[typeof(option[1])] = option[1]
			return option[1]
	return null
