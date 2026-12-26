extends "res://player.gd"
## The undertaker as tests/strength.gd wants him: what hits him is counted, and he goes on after every death.

var deaths: Array[float] = []  # when
var harm := 0.0
var nothing := 0  # the tier of a growth that gives what each of them gives, and no more


func power() -> float:
	return super() + (Strength.now.power + Strength.now.power_more * (nothing - 1) if nothing > 0 else 0.0)


func max_hp() -> float:
	return super() + (Strength.now.health + Strength.now.health_more * (nothing - 1) if nothing > 0 else 0.0)


func _lose(amount: float, by: String) -> void:
	if not world.is_safe():
		harm += amount * world.progress.factor("damage")
	super(amount, by)


func _die(by: String) -> void:
	if by == "seed":
		super(by)
		return
	deaths.append(world.time)
	seed_left = 0.0
	hp = max_hp()
