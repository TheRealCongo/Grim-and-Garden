extends RefCounted
## Gerald the Turnip. He wants no part in this. Play dead next to him and he joins in, once a run for a small present.

const Ledger := preload("res://ledger.gd")

const NEAR := 135.0  # play dead this close to him
const TOGETHER := 1.0  # and this long, or it was nothing
const OFFENDED_TIME := 1.8
const LEAVE_TIME := 2.6
const PATIENCE := 3  # hits
const MULCH := 10.0
const SEED_RUNS := 4  # so many runs between two presents with a seed in them

var world: Node2D
var pos := Vector2.ZERO
var plaster := false  # you hit him too often the last time
var mode := "idle"  # "idle", "lie", "offended", "leave" or "gone"
var clock := 0.0  # seconds in this mode
var hits := 0


func _init(new_world: Node2D, at: Vector2, hurt_before: bool) -> void:
	world = new_world
	pos = at
	plaster = hurt_before


func run(delta: float) -> void:
	clock += delta
	var beside: bool = world.player.looks_dead() and world.player.position.distance_to(pos) < NEAR
	match mode:
		"idle":
			if beside:
				_switch("lie")
		"lie":
			if not beside:
				if clock > TOGETHER and not world.gerald_gave:
					_give()
				_switch("idle")
		"offended":
			if clock > OFFENDED_TIME:
				_switch("idle")
		"leave":
			if clock > LEAVE_TIME:
				_switch("gone")


## The shovel met him. Nothing happens to him, except that his hat comes off.
func struck() -> void:
	if mode in ["offended", "leave", "gone"]:
		return
	hits += 1
	Ledger.add("gerald_hit")
	_switch("leave" if hits >= PATIENCE else "offended")
	if mode == "leave":
		world.gerald_sulks = true
		world.player.tell("Gerald folds his stool. He is not angry, just disappointed.")


func _give() -> void:
	world.gerald_gave = true
	Ledger.add("gerald")
	world.add_pile(pos + pos.direction_to(world.player.position) * 40.0, MULCH, "bloom")
	var progress = world.progress
	if progress.runs >= progress.gerald_due:
		progress.gerald_due = progress.runs + SEED_RUNS
		progress.seeds += 1
		world.earned += 1
		Ledger.add("seeds")
		progress.save_file()
		world.player.tell("Gerald leaves you a present: some mulch, and an heirloom seed")
	else:
		world.player.tell("Gerald leaves you a present: some mulch")


func _switch(new_mode: String) -> void:
	mode = new_mode
	clock = 0.0
