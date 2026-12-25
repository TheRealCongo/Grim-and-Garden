extends "res://enemy.gd"
## What the bosses share: they watch how you walk and reckon with it, and they never do the same thing twice in a row.

const WALK := 260.0  # nobody can foresee a dash

var pace := Vector2.ZERO  # how you were walking when he last saw you
var last_move := ""
var _seen_at := Vector2.ZERO
var opened := false  # you have got through what protects this boss, so you know how
var _offered := 0  # how often you could have


## Says how to get through what protects this boss, at a moment when it can be done, until you have done it.
func _hint(text: String) -> void:
	_offered += 1
	if not opened and _offered in [2, 5, 8]:
		world.player.tell(text)


## Where you are and where you are going, for as long as you do not look dead.
func _watch(delta: float) -> void:
	alert = not world.player.looks_dead()
	if not alert:
		return
	last_known = world.player.position
	if not world.player.lying:
		if _seen_at != Vector2.ZERO:
			pace = pace.lerp(((last_known - _seen_at) / delta).limit_length(WALK), minf(delta * 8.0, 1.0))
		_seen_at = last_known


## Where you will be in so many seconds if you just walk on.
func _ahead(time: float) -> Vector2:
	return world.level.slide(last_known, pace * time, 16.0)


## One of these moves, each as likely as its number says, but never the last one again.
func _pick(chances: Dictionary) -> String:
	chances.erase(last_move)
	var left: float = world.rng.randf() * chances.values().reduce(func(sum, chance): return sum + chance, 0.0)
	for move: String in chances:
		left -= chances[move]
		if left < 0.0:
			last_move = move
			return move
	last_move = chances.keys()[0]
	return last_move
