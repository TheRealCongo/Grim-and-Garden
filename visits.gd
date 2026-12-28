extends RefCounted
## What each time down in a dungeon has cost: how long, how much health, and what came of it. One line of JSON for each, beside the fight diary,
## and one when the boss of the world falls. It never leaves this computer. world.visit is the one that is going on.

const Ledger := preload("res://ledger.gd")
const Fights := preload("res://fights.gd")
const FILE := "user://dungeons.jsonl"

static var book: Array[Dictionary] = []  # of this session, also where nothing is written


static func begin(world: Node2D, kind: String) -> void:
	var player = world.player
	world.visit = {"dungeon": kind, "world": world.progress.strata + 1, "grave": world.progress.runs + 1, "seed": world.seed_text, "difficulty": world.progress.difficulty,
		"key_from": "", "seals_before": world.seals, "run_seconds": world.time_above + world.time, "seconds": 0.0, "big_one_fell_after": -1.0, "health_lost": 0.0,
		"health_before": player.hp, "max_health": player.max_hp(), "growths": player.growths(), "molds": player.mold_used, "prize": "", "_hp": player.hp}
	if not world.cellar.is_empty():
		world.visit.key_from = world.level_outside().places[world.cellar.place].name


static func count(world: Node2D, delta: float) -> void:
	if world.visit.is_empty():
		return
	world.visit.seconds += delta
	world.visit.health_lost += maxf(world.visit._hp - world.player.hp, 0.0)
	world.visit._hp = world.player.hp
	if world.visit.big_one_fell_after < 0.0 and world.dungeon.won:
		world.visit.big_one_fell_after = world.visit.seconds


## "came out", "lost" or "left": given up, or the game was closed.
static func end(world: Node2D, result: String) -> void:
	if world.visit.is_empty():
		return
	var entry: Dictionary = world.visit
	world.visit = {}
	entry.health_lost += maxf(entry._hp - world.player.hp, 0.0)
	entry.erase("_hp")
	entry.merge({"result": result, "won": entry.big_one_fell_after >= 0.0, "health_after": world.player.hp, "molds": world.player.mold_used - entry.molds, "killer": world.player.killer if result == "lost" else ""}, true)
	_write(entry)


## The boss of the world is dead: how long the whole way was, and how much of it was spent down there.
static func beaten(world: Node2D) -> void:
	var grave: int = world.progress.runs + 1
	_write({"boss": world.strata.boss, "world": world.progress.strata + 1, "grave": grave, "seed": world.seed_text, "difficulty": world.progress.difficulty, "world_seconds": world.time,
		"dungeon_seconds": book.filter(func(entry): return entry.get("grave") == grave and entry.world == world.progress.strata + 1).reduce(func(sum, entry): return sum + entry.get("seconds", 0.0), 0.0)})


static func _write(entry: Dictionary) -> void:
	for what: String in entry:
		if entry[what] is float:
			entry[what] = snappedf(entry[what], 0.1)
	entry.merge({"version": Ledger.version(), "date": Time.get_datetime_string_from_system(false, true).left(16)})
	book.append(entry)
	if Fights.path == "":  # the tests
		return
	var file := FileAccess.open(FILE, FileAccess.READ_WRITE if FileAccess.file_exists(FILE) else FileAccess.WRITE)
	if file != null:
		file.seek_end()
		file.store_line(JSON.stringify(entry))
