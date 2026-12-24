extends RefCounted
## The undertaker's books: what has been counted over all graves, the treats that earns, what you wear, and how hard it is.
## Everything is static: preload this file and call add(). Nothing here makes you stronger.

const FILE := "user://grim_and_garden_ledger.json"
const SLOTS := ["hat", "coat", "shovel"]

## Shares of the normal numbers. `hp` and `damage` are the vermin's, `seeds` what you find.
const DIFFICULTIES := {
	"easy": {"name": "Easy", "text": "The vermin were told to go gently.", "hp": 0.9, "damage": 0.85, "seeds": 1.0},
	"medium": {"name": "Medium", "text": "As the undertaker intended.", "hp": 1.0, "damage": 1.0, "seeds": 1.0},
	"hard": {"name": "Hard", "text": "The vermin have been to night school.", "hp": 1.2, "damage": 1.25, "seeds": 1.5},
	"hardcore": {"name": "Hardcore", "text": "One life. Then the shelves are bare.", "hp": 0.8, "damage": 1.0, "seeds": 2.0},
}

## Looks only. A treat is yours once `count` has reached `need`. `minutes`: counted in seconds, shown in minutes.
const TREATS := {
	"turnip_top": {"slot": "hat", "name": "Turnip Top", "hint": "Uproot 250 turnips.", "count": "slain_turnip", "need": 250},
	"bee_bonnet": {"slot": "hat", "name": "Beekeeper's Bonnet", "hint": "Swat 200 wasps.", "count": "slain_wasp", "need": 200},
	"halo": {"slot": "hat", "name": "Second-hand Halo", "hint": "Die 25 times.", "count": "deaths", "need": 25},
	"nightcap": {"slot": "hat", "name": "The Nightcap", "hint": "Play dead 200 times.", "count": "played_dead", "need": 200},
	"nest": {"slot": "hat", "name": "The Tenant", "hint": "Fool 150 vermin by lying still.", "count": "fooled", "need": 150},
	"duke_crown": {"slot": "hat", "name": "The Duke's Crown", "hint": "Beat Duke Rutabaga.", "count": "beat_duke", "need": 1},
	"widow_veil": {"slot": "hat", "name": "The Widow's Veil", "hint": "Beat the Bramble Widow.", "count": "beat_widow", "need": 1},
	"iron_cap": {"slot": "hat", "name": "The Iron Cap", "hint": "Beat General Morell.", "count": "beat_morell", "need": 1},
	"count_topper": {"slot": "hat", "name": "The Count's Topper", "hint": "Beat Count Compost.", "count": "beat_count", "need": 1},
	"gerald_bowler": {"slot": "hat", "name": "Gerald's Bowler", "hint": "Play dead with Gerald in 10 runs.", "count": "gerald", "need": 10},
	"pumpkin_husk": {"slot": "coat", "name": "The Pumpkin Husk", "hint": "Find 40 secrets.", "count": "secrets", "need": 40},
	"merchant": {"slot": "coat", "name": "The Seed Merchant", "hint": "Find 600 heirloom seeds.", "count": "seeds", "need": 600},
	"patchwork": {"slot": "coat", "name": "Patchwork of the Fallen", "hint": "Die 100 times.", "count": "deaths", "need": 100},
	"shroud": {"slot": "coat", "name": "The Shroud", "hint": "Lie dead for 30 minutes in all.", "count": "lain", "need": 1800, "minutes": true},
	"dress_uniform": {"slot": "coat", "name": "The Dress Uniform", "hint": "Beat General Morell on Hard.", "count": "beat_morell_hard", "need": 1},
	"skeleton_suit": {"slot": "coat", "name": "The Skeleton Suit", "hint": "Finish the game on Hardcore.", "count": "beat_count_hardcore", "need": 1},
	"rib_shovel": {"slot": "shovel", "name": "The Rib Shovel", "hint": "Put down 60 bone moles.", "count": "slain_mole", "need": 60},
	"soup_ladle": {"slot": "shovel", "name": "The Soup Ladle", "hint": "Scoop up 5000 mulch.", "count": "scooped", "need": 5000},
	"dinner_fork": {"slot": "shovel", "name": "The Dinner Fork", "hint": "Clear 25 mini dungeons.", "count": "dungeons", "need": 25},
	"gilded_spade": {"slot": "shovel", "name": "The Gilded Spade", "hint": "Beat a boss by shovel alone. No spray, gourd or biting growth.", "count": "shovel_bosses", "need": 1},
	"plain_truth": {"slot": "shovel", "name": "The Plain Truth", "hint": "Beat 5 bosses by shovel alone. No spray, gourd or biting growth.", "count": "shovel_bosses", "need": 5},
	"parasol": {"slot": "shovel", "name": "The Parasol", "hint": "Finish the game 3 times.", "count": "beat_count", "need": 3},
}

static var difficulty := "medium"  # the last one chosen
static var path := ""  # empty: nothing is read or written (the tests start like that; the title opens FILE)
static var wearing := {}  # slot -> treat; a slot that is missing holds the undertaker's own
static var fresh: Array[String] = []  # earned but not yet looked at in the wardrobe
static var news: Array[String] = []  # earned but not yet announced on screen
static var told: Array[String] = []  # gravestone lines already read, the latest last
static var killer := ""  # who it was the last time
static var killer_again := 0  # and how often running
static var _counts := {}


## Starts over with what the file holds.
static func open(file: String) -> void:
	path = file
	_counts = {}
	wearing = {}
	fresh.clear()
	news.clear()
	told.clear()
	killer = ""
	killer_again = 0
	difficulty = "medium"
	if path == "" or not FileAccess.file_exists(path):
		return
	var saved = JSON.parse_string(FileAccess.get_file_as_string(path))
	if not saved is Dictionary:
		return
	for id in saved.get("counts", {}):
		_counts[id] = maxf(float(saved.counts[id]), 0.0)
	fresh.assign(saved.get("fresh", []).filter(func(treat): return has(treat)))
	told.assign(saved.get("told", []))
	killer = str(saved.get("killer", ""))
	killer_again = int(saved.get("killer_again", 0))
	if DIFFICULTIES.has(saved.get("difficulty")):
		difficulty = saved.difficulty
	for slot in saved.get("wearing", {}):
		if has(saved.wearing[slot]) and TREATS[saved.wearing[slot]].slot == slot:
			wearing[slot] = saved.wearing[slot]


static func save_file() -> void:
	if path == "":
		return
	var file := FileAccess.open(path, FileAccess.WRITE)
	if file != null:
		file.store_string(JSON.stringify({"counts": _counts, "wearing": wearing, "fresh": fresh, "told": told, "killer": killer, "killer_again": killer_again, "difficulty": difficulty}, "\t"))


static func add(id: String, n := 1.0) -> void:
	var before := count(id)
	_counts[id] = _counts.get(id, 0.0) + n
	var now := count(id)
	if now == before:
		return
	for treat: String in TREATS:
		var info: Dictionary = TREATS[treat]
		if info.count == id and before < info.need and now >= info.need:
			fresh.append(treat)
			news.append(treat)
			save_file()


static func count(id: String) -> int:
	return int(_counts.get(id, 0.0))


static func has(treat: String) -> bool:
	return TREATS.has(treat) and count(TREATS[treat].count) >= TREATS[treat].need


## A boss fell after so many seconds. Written down the moment it happens, like the key: whoever quits right then has won all the same.
static func won(boss: String, difficulty: String, seconds: float, only_shovel: bool) -> void:
	add("wins")
	add("wins_" + difficulty)
	add("beat_" + boss)
	if difficulty in ["hard", "hardcore"]:
		add("beat_%s_hard" % boss)
	if difficulty == "hardcore":
		add("beat_%s_hardcore" % boss)
	if only_shovel:
		add("shovel_" + boss)
		add("shovel_bosses")
	_counts["best_" + boss] = minf(seconds, _counts.get("best_" + boss, INF))
	save_file()


## What the end of a world adds, won or not. `result` is "won", "lost" or "gave_up" (which is no death), `depth` that world's number from 1.
static func run_over(result: String, depth: int, seconds: float) -> void:
	add("runs")
	add("time", seconds)
	_counts.furthest = maxf(_counts.get("furthest", 0.0), depth)
	if result == "lost":
		add("deaths")
	save_file()


## How many deaths running that makes for the same killer.
static func killed_by(what: String) -> int:
	killer_again = killer_again + 1 if what == killer else 1
	killer = what
	return killer_again


## Puts a treat on; the undertaker's own things with an empty name. False while it is locked.
static func wear(slot: String, treat: String) -> bool:
	if treat != "" and not has(treat):
		return false
	if treat == "":
		wearing.erase(slot)
	else:
		wearing[slot] = treat
	save_file()
	return true


static func looked_at(treat: String) -> void:
	news.erase(treat)
	if treat in fresh:
		fresh.erase(treat)
		save_file()
