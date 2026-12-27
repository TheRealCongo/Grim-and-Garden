extends RefCounted
## The fight diary: one entry for each fight against a boss, won, lost or left. It lies beside the ledger in a file of its own, one line of JSON
## for each fight, so that nothing that happens to it can cost anybody the books. It never leaves this computer.
## An object of this is the fight that is going on (world.fight); the static half is the book.

const Ledger := preload("res://ledger.gd")
const FILE := "user://fights.jsonl"
const MOST := 300  # fights that are kept
const SEEPS := 0.5  # seconds; whoever stands in a cloud is hit once, until he has been out of it for so long

## What an entry holds, and what stands there if a line lacks it or has something else in its place.
## `hits`: attack -> {n, lost}. An attack is whoever did it, a boss with what he was doing: "duke:charge", "footman".
## `tools`: what he carried -> how many of its steps. `growths`: id -> tier. `lost`: health. `molds`, `dandelion`: used up in this fight.
## `health`, `max_health`: as it began. `bench`: upgrades. `swings`, `landed`: of whatever he holds, and how many of them hit somebody.
const BLANK := {"boss": "", "difficulty": "", "result": "", "by": "", "seconds": 0.0, "lost": 0.0, "hits": {}, "molds": 0, "dandelion": false, "hand": "", "back": "",
	"tools": {}, "growths": {}, "relics": [], "version": "", "date": "", "grave": 0, "world": 0, "health": 0, "max_health": 0, "bench": {}, "swings": 0, "landed": 0}

static var path := ""  # empty: nothing is read or written (the tests start like that; the title sets FILE)
static var _late: Array[String] = []  # lines that are not in the file yet: there is none, or it could not be written. They go in with the next one
static var _known = null  # the entries, once they have been read

var swings := 0
var landed := 0
var _world: Node2D
var _entry := {}
var _begun := 0.0
var _molds := 0
var _dandelion := false
var _last := {}  # attack -> when it last did something


func _init(world: Node2D) -> void:
	_world = world
	_begun = world.time
	_molds = world.player.mold_used
	_dandelion = world.player.dandelion_used
	_entry = BLANK.duplicate(true)
	_entry.merge({"boss": world.boss.kind, "grave": world.progress.runs + 1, "world": world.progress.strata + 1, "difficulty": world.progress.difficulty,
		"health": roundi(world.player.hp), "max_health": roundi(world.player.max_hp()), "bench": world.progress.bought.duplicate()}, true)


## `seeps`: it goes on for as long as he stands in it, and that is one hit.
func took(attack: String, lost: float, seeps := false) -> void:
	var hit: Dictionary = _entry.hits.get_or_add(attack, {"n": 0, "lost": 0.0})
	if not seeps or _world.time - _last.get(attack, -INF) > SEEPS:
		hit.n += 1
	hit.lost += lost
	_entry.lost += lost
	_last[attack] = _world.time


func end(result: String, by := "") -> void:
	var player = _world.player
	var tools := {}
	for tool in [player.held.id, player.worn.id]:
		tools[tool] = _world.progress.steps(tool)
	var growths := {}
	for id in player.mutations:
		growths[id] = player.tier(id)
	for hit in _entry.hits.values():
		hit.lost = snappedf(hit.lost, 0.1)
	_entry.merge({"result": result, "by": by, "seconds": snappedf(_world.time - _begun, 0.1), "lost": snappedf(_entry.lost, 0.1), "molds": player.mold_used - _molds,
		"dandelion": player.dandelion_used and not _dandelion, "hand": player.held.id, "back": player.worn.id, "tools": tools, "growths": growths, "relics": player.relics.duplicate(),
		"version": Ledger.version(), "date": Time.get_datetime_string_from_system(false, true).left(16), "swings": swings, "landed": landed}, true)
	add(_entry)


# ---------------------------------------------------------------- the book

## The latest first. Of one boss, or of all of them.
static func last(n := MOST, boss := "") -> Array:
	var found := _all().filter(func(entry): return boss in ["", entry.boss])
	found.reverse()
	return found.slice(0, n).map(func(entry): return entry.duplicate(true))


## Seconds of the fastest fight won, 0 if there is none. Of all there ever were; in one difficulty, of those the book still holds.
static func best(boss: String, difficulty := "") -> float:
	var times := _won_in(boss, difficulty)
	if difficulty == "" and Ledger.fastest(boss) > 0.0:
		times.append(Ledger.fastest(boss))
	return 0.0 if times.is_empty() else times.min()


## The one in the middle of all that were won, 0 if there is none: a single endless fight does not move it.
static func usual(boss: String, difficulty := "") -> float:
	var times := _won_in(boss, difficulty)
	return 0.0 if times.is_empty() else (times[times.size() / 2] + times[(times.size() - 1) / 2]) / 2.0


## How often each way, of all there ever were.
static func tally(boss: String) -> Dictionary:
	var sum := {"won": 0, "lost": 0, "left": 0}
	for entry in _all():
		if entry.boss == boss:
			sum[entry.result] += 1
	for result in sum:
		sum[result] = maxi(sum[result], Ledger.count("fights_%s_%s" % [result, boss]))  # the book may be younger than the ledger, or the other way round
	return sum


## Writes it down. A file somebody else has his hands on, or a full disk, does not matter: it is tried again with the next fight.
static func add(entry: Dictionary) -> void:
	Ledger.fought(entry.boss, entry.result, entry.get("seconds", 0.0))
	_late.append(JSON.stringify(entry))
	_late = _late.slice(-MOST)
	_known = null
	if path == "" or not Ledger.is_free(path):
		return
	var lines := _lines()
	var whole := lines.filter(func(line): return line.begins_with("{") and line.ends_with("}"))  # to read every one of them would hold up the game
	if whole.size() < lines.size():  # the others are not written again
		for file: String in [path, path + Ledger.HALF]:
			Ledger.put_aside(file, path)
	if Ledger.write(path, "\n".join((whole + _late).slice(-MOST)) + "\n"):
		_late.clear()


## Nothing is known any more but what the file says.
static func forget() -> void:
	_late.clear()
	_known = null


static func _all() -> Array:
	if _known == null:
		_known = (_lines() + _late).map(_entry_of).filter(func(entry): return not entry.is_empty())
	return _known


static func _won_in(boss: String, difficulty: String) -> Array:
	var times := _all().filter(func(entry): return entry.boss == boss and entry.result == "won" and difficulty in ["", entry.difficulty]).map(func(entry): return entry.seconds)
	times.sort()
	return times


## A new file beside the old one could not take its place (see Ledger.write). The latest fight is its last line, so one that ends with something
## the old file does not know is whole.
static func _lines() -> Array:
	var old := _lines_of(path)
	var new := _lines_of(path + Ledger.HALF)
	return old if new.is_empty() or new[-1] in old or _entry_of(new[-1]).is_empty() and not old.is_empty() else new


static func _lines_of(file: String) -> Array:
	return Array(FileAccess.get_file_as_string(file).split("\n", false)) if path != "" and FileAccess.file_exists(file) else []


## What a line says, with everything in it that belongs there; {} if it is no fight.
static func _entry_of(line: String) -> Dictionary:
	var json := JSON.new()  # unlike parse_string(), it says nothing about a broken one
	if json.parse(line) != OK or not json.data is Dictionary:
		return {}
	var said: Dictionary = json.data
	if said.get("boss") not in Ledger.BOSSES or said.get("result") not in ["won", "lost", "left"]:
		return {}
	var entry := BLANK.duplicate(true)
	for key: String in BLANK:
		if said.get(key) is float and (BLANK[key] is int or BLANK[key] is float):
			entry[key] = type_convert(said[key], typeof(BLANK[key]))
		elif typeof(said.get(key)) == typeof(BLANK[key]):
			entry[key] = said[key]
	for key in ["tools", "growths", "bench"]:
		entry[key] = _numbers(entry[key])
	entry.relics = entry.relics.filter(func(id): return id is String)
	for attack in entry.hits.keys():
		var hit = entry.hits[attack]
		if hit is Dictionary and hit.get("n") is float and hit.get("lost") is float:
			entry.hits[attack] = {"n": int(hit.n), "lost": hit.lost}
		else:
			entry.hits.erase(attack)
	return entry


static func _numbers(said: Dictionary) -> Dictionary:
	var numbers := {}
	for id in said:
		if said[id] is float:
			numbers[id] = int(said[id])
	return numbers
