extends RefCounted
## Gerald the Turnip. He wants no part in this. Play dead next to him and he joins in, once a run for a small present.

const Ledger := preload("res://ledger.gd")
const Words := preload("res://words.gd")

const NEAR := 135.0  # play dead this close to him
const TOGETHER := 1.0  # and this long, or it was nothing
const OFFENDED_TIME := 1.8
const LEAVE_TIME := 2.6
const PATIENCE := 3  # hits
const MULCH := 10.0
const LOOK_TIME := 1.5  # at whoever wears his bowler
const HUM_NEAR := 170.0  # stay this close,
const HUM_AFTER := 5.0  # this long, and he forgets that you are there
const HEARD := 420.0
const GLANCE_EVERY := 11.0  # so often he looks where a picture is missing,
const GLANCE_TIME := 1.6  # for so long
## After three worlds in one run his present comes by post, one after the other.
const POSTCARDS := [
	"\"Weather fine. Nobody has asked after you.\"",
	"\"Your lawn is doing well. Better, in fact.\"",
	"\"Rent is due. They were told you had moved.\"",
	"\"Wish you were here. Wish I was there. Swap?\"",
]
const SEED_RUNS := 4  # so many runs between two presents with a seed in them

var world: Node2D
var pos := Vector2.ZERO
var plaster := false  # you hit him too often the last time
var mode := "idle"  # "idle", "lie", "offended", "leave" or "gone"
var clock := 0.0  # seconds in this mode
var hits := 0
var eyed := -1.0  # seconds since he saw his own bowler on you; he looks once
var humming := false
var _near_for := 0.0


func _init(new_world: Node2D, at: Vector2, hurt_before: bool) -> void:
	world = new_world
	pos = at
	plaster = hurt_before


func run(delta: float) -> void:
	clock += delta
	var beside: bool = world.player.looks_dead() and world.player.position.distance_to(pos) < NEAR
	_notice(world.player.position.distance_to(pos), delta)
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


## His bowler on somebody else is worth one look. And he hums when he thinks that he is as good as alone; whoever hit him
## last time only hears it from afar.
func _notice(gap: float, delta: float) -> void:
	if eyed >= 0.0:
		eyed += delta
	elif gap < HUM_NEAR and mode == "idle" and Ledger.wearing.get("hat") == "gerald_bowler":
		eyed = 0.0
	_near_for = _near_for + delta if gap < HUM_NEAR and mode == "idle" else 0.0
	var hums := _near_for > HUM_AFTER or (humming and gap < HEARD)
	if Ledger.last.get("hit_gerald", false):
		hums = gap < HEARD and gap > HUM_NEAR
	_hum(hums and mode == "idle")


## He would never say anything. But he has seen who took it, and where to.
func glances() -> bool:
	return mode == "idle" and (eyed < 0.0 or eyed > LOOK_TIME) and fmod(clock, GLANCE_EVERY) > GLANCE_EVERY - GLANCE_TIME and world.things.any(func(thing): return thing.kind == "portrait")


func hush() -> void:
	_hum(false)


func _hum(on: bool) -> void:
	if humming != on:
		humming = on
		Words.ask_sound("hum", on)


## The shovel met him. Nothing happens to him, except that his hat comes off.
func struck() -> void:
	if mode in ["offended", "leave", "gone"]:
		return
	hits += 1
	Ledger.add("gerald_hit")
	world.gerald_hit = true
	_switch("leave" if hits >= PATIENCE else "offended")
	if mode == "leave":
		world.gerald_sulks = true
		world.player.tell("Gerald folds his stool. He is not angry, just disappointed.")


func _give() -> void:
	world.gerald_gave = true
	Ledger.add("gerald")
	if world.descended >= 3:
		Ledger.add("postcards")
		Ledger.save_file()
		world.player.tell("A postcard from the world above: " + POSTCARDS[(Ledger.count("postcards") - 1) % POSTCARDS.size()])
		return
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
