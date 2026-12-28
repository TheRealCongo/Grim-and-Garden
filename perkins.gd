extends RefCounted
## Perkins, the last servant of Dampley Hall: an empty coat with a broom. He walks with the undertaker and sweeps one heap after the other
## into his jar, until it is nearly full. Nobody sees him, nobody can hurt him, and he hurts nobody. While a boss is awake he waits.
## All there is of him is world.perkins: {pos, way, does, heap, ...}; view.gd draws him from that.

const WIDE := 14.0
const BESIDE := 70.0  # so near him he stands still
const SEES := 420.0  # heaps no further than this from the undertaker
const STEP := 265.0  # a little faster than he is
const HURRIES := 430.0  # when he has fallen behind
const BEHIND := 260.0
const LOST := 760.0  # further away than this he steps out of nowhere beside him
const AT_IT := 24.0  # so near a heap he sweeps
const SWEEPS := 0.6  # seconds for one heap
const FREE := 10.0  # so much of the jar stays free
const LEAST := 3.0  # for less room than this he does not bend down
const THINKS := 0.2  # seconds between two looks at the way
const GIVES_UP := 5.0  # so long after one heap; then it lies there for a while, as far as he is concerned
const LATER := 12.0


static func run(world: Node2D, delta: float) -> void:
	var player: Node2D = world.player
	if "perkins" not in player.found:
		return
	var him: Dictionary = world.perkins
	if him.is_empty() or him.pos.distance_to(player.position) > LOST:
		him = {"pos": world.level.slide(player.position, player.facing * -BESIDE, WIDE), "way": player.facing, "does": "walks", "heap": {}, "left": 0.0, "after": 0.0, "think": 0.0, "step": Vector2.INF}
		world.perkins = him
	if world.boss != null and world.boss.get("awake") == true or world.dungeon != null and world.dungeon.delve != null:
		him.does = "waits"
		him.heap = {}
		return
	him.think -= delta
	var room: float = player.brim() - FREE - player.pack_total()
	if not him.heap.is_empty() and (room < LEAST or not _wants(world, him.heap)):
		him.heap = {}
	if him.heap.is_empty() and him.think <= 0.0 and room >= LEAST:
		him.heap = _next(world, him.pos)
		him.left = SWEEPS
		him.after = 0.0
	if him.heap.is_empty():
		him.does = "walks"
		var gap: float = him.pos.distance_to(player.position)
		if gap > BESIDE:
			_walk(world, him, player.position, (HURRIES if gap > BEHIND else STEP) * delta)
		return
	him.after += delta
	if him.after > GIVES_UP:
		him.heap.unswept = world.time + LATER
		him.heap = {}
	elif him.pos.distance_to(him.heap.pos) > AT_IT:
		him.does = "walks"
		_walk(world, him, him.heap.pos, STEP * delta)
	else:
		him.does = "sweeps"
		him.left -= delta
		if him.left <= 0.0:
			player.take_swept(him.heap, FREE)
			him.heap = {}


## Nothing that lies on somebody else's pan, or that the rake has.
static func _wants(world: Node2D, heap: Dictionary) -> bool:
	return heap in world.piles and not heap.has("kept") and not heap.has("raked") and heap.get("unswept", 0.0) <= world.time and heap.pos.distance_to(world.player.position) < SEES


static func _next(world: Node2D, from: Vector2) -> Dictionary:
	var best := {}
	for heap: Dictionary in world.piles:
		if _wants(world, heap) and (best.is_empty() or heap.pos.distance_to(from) < best.pos.distance_to(from)):
			best = heap
	return best


static func _walk(world: Node2D, him: Dictionary, to: Vector2, far: float) -> void:
	if him.think <= 0.0 or him.step.distance_to(him.pos) < 6.0:
		him.think = THINKS
		him.step = world.level.next_step(him.pos, to, WIDE)
	var way: Vector2 = him.pos.direction_to(him.step)
	if way != Vector2.ZERO:
		him.way = way
		him.pos = world.level.slide(him.pos, way * minf(far, him.pos.distance_to(him.step)), WIDE)
