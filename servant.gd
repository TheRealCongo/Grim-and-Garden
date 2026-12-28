extends "res://enemy.gd"
## A coat on the staff of Dampley Hall. He hangs on his hook until a bell rings, walks to its door and holds it, and neither smells nor sees
## anybody meanwhile. After that he is a tailcoat like any other, until he is back on his hook. dampley_hall.gd sends him.

const HANGS_NEAR := 24.0

var mode := "hangs"  # hangs, comes, holds, free, bed: on his hook for good
var hook := Vector2.ZERO
var goal := Vector2.INF
var job := {}  # the bell he answers


func hang(for_good := false) -> void:
	mode = "bed" if for_good else "hangs"
	job = {}
	alert = false
	search_left = 0.0
	windup_left = 0.0
	rush_left = 0.0
	home = hook


func answers() -> bool:
	return mode in ["comes", "holds"]


## In the middle of a blow nobody hears a bell.
func is_free_to_go() -> bool:
	return mode in ["hangs", "free"] and windup_left <= 0.0 and rush_left <= 0.0 and recover_left <= 0.0 and sleep_left <= 0.0


func send(to: Vector2, what: Dictionary) -> void:
	if mode == "hangs":
		Sound.play("coat_gets_up", position)
	mode = "comes"
	goal = to
	job = what
	alert = false


func _physics_process(delta: float) -> void:
	if mode == "free" and world.dungeon.passed:
		if not alert and search_left <= 0.0:
			target = hook
			_stroll_left = 5.0
			if position.distance_to(hook) < HANGS_NEAR:
				hang()
				Sound.play("coat_hangs_up", position)
				return
		super(delta)
		return
	alert = mode != "hangs"  # vermin far from the player stand still, and a bell is often rung from far away
	var runs: bool = world.over == "" and _tick(delta)
	alert = false
	if not runs:
		return
	delta *= world.tempo()
	if sleep_left > 0.0 or recover_left > 0.0:
		sleep_left -= delta
		recover_left -= delta
		return
	if mode == "comes":
		_walk(goal, stats.speed, delta)
		if position.distance_to(goal) < 14.0:
			mode = "holds"
	elif mode == "free":  # back on his hook, whoever stands there
		_walk(hook, stats.speed, delta)
		if position.distance_to(hook) < HANGS_NEAR:
			hang()
			Sound.play("coat_hangs_up", position)
	elif mode == "bed" and position.distance_to(hook) > HANGS_NEAR:  # called off in the middle of his work
		_walk(hook, stats.speed, delta)


func hurt(amount: float, knock: Vector2, shovel := false) -> void:
	if not seeping:
		mode = "free"
		job = {}
	super(amount, knock, shovel)


func lure(to: Vector2, time: float) -> bool:
	return mode == "free" and super(to, time)
