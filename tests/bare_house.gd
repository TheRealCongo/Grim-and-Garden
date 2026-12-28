extends "res://dungeon.gd"
## A house without its rules, so that one can walk through it and take pictures of it.


func furnish() -> void:
	entrance = world.level.start


func run(_delta: float) -> void:
	pass


func back() -> void:
	pass


func usable() -> Dictionary:
	return {}
