extends "res://enemy.gd"
## The Count's butler. His silver tray turns every blow from the front, and he turns with you. He serves plates from afar
## (bat one back) and the main course up close; after that he bows, and good manners are his only weakness.

const TURN := 4.0  # radians per second
const NEAR := 135.0
const SERVE := 95.0
const BOW_TIME := 1.7
const DROP_TIME := 2.4  # after one of his own plates


func _physics_process(delta: float) -> void:
	if not dazed and recover_left <= 0.0 and rush_left <= 0.0:
		if alert:
			guard = guard.rotated(clampf(guard.angle_to(position.direction_to(last_known)), -TURN * delta * world.tempo(), TURN * delta * world.tempo()))
		if windup_left <= 0.0:  # what he serves depends on how close you are
			var near: bool = position.distance_to(last_known) < NEAR
			stats.attack = "slam" if near else "needle"
			stats.reach = SERVE
			stats.start = NEAR if near else 380.0  # he serves too far as well: whoever keeps just out of reach gets his bow
	super(delta)


func _attack() -> void:
	act = "attack" if stats.attack == "slam" else "throw"
	act_left = ACT_TIME
	if stats.attack == "slam":
		_strike()
		daze(BOW_TIME)
		return
	for i in 3:
		world.shoot(position, rush_direction.rotated((i - 1) * 0.28), stats.damage * 0.65, self, kind)
		world.darts[-1].plate = true
	recover_left = RECOVER_TIME * 1.6


## One of his own plates, returned.
func pierce() -> void:
	daze(DROP_TIME)


func shielded(from: Vector2) -> bool:
	return not dazed and guard.dot(position.direction_to(from)) > 0.0
