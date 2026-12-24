extends RefCounted
## What survives death: heirloom seeds, the upgrades they bought, and the bosses' keys. Kept in one small file; hardcore
## has another one, and only there does a death take them.

const Content := preload("res://content.gd")
const Ledger := preload("res://ledger.gd")

const FILE := "user://grim_and_garden.json"
const HARDCORE_FILE := "user://grim_and_garden_hardcore.json"  # the only file died() ever writes

## Each level costs `price` more than the one before.
const UPGRADES := {
	"coat": {"name": "Thicker Coat", "text": "+5 health, +12 from the fourth on", "levels": 5, "price": 9},
	"blade": {"name": "Whetted Shovel", "text": "+5% damage, +10% from the fourth on", "levels": 5, "price": 9},
	"gut": {"name": "Compost Gut", "text": "composting heals 10% more", "levels": 5, "price": 5},
	"satchel": {"name": "Bigger Satchel", "text": "the pack holds 10 more", "levels": 4, "price": 4},
	"corpse": {"name": "Practised Corpse", "text": "you look dead 12% sooner", "levels": 4, "price": 4},
	"boots": {"name": "Resoled Boots", "text": "+3% walking speed", "levels": 4, "price": 5},
	"map": {"name": "Surveyor's Map", "text": "landmarks start on the map", "levels": 1, "price": 12},
	"keepsake": {"name": "Keepsake Box", "text": "start with a choice of two relics", "levels": 1, "price": 25},
}

var path := FILE  # empty: nothing is read or written (the tests use that)
var seeds := 0
var bought := {}
var keys: Array[String] = []  # bosses beaten; each key opens the next strata
var runs := 0
var gerald_due := 0  # the run from which on Gerald has a seed for you again
var strata := 0  # the world the next grave is dug in
var difficulty := "medium"  # of Ledger.DIFFICULTIES; change it with choose()
var hardcore_path := HARDCORE_FILE  # the tests point this and `path` elsewhere
var _normal_path := FILE


## Changes the difficulty. Hardcore swaps to shelves of its own, and the others back.
func choose(new_difficulty: String) -> void:
	var swap := (new_difficulty == "hardcore") != (difficulty == "hardcore")
	difficulty = new_difficulty
	if not swap or path == "":
		return
	if difficulty == "hardcore":
		_normal_path = path
	path = hardcore_path if difficulty == "hardcore" else _normal_path
	seeds = 0
	runs = 0
	gerald_due = 0
	_lose()
	load_file()


## The share of the usual numbers in this difficulty: "hp", "damage" or "seeds".
func factor(what: String) -> float:
	return Ledger.DIFFICULTIES[difficulty][what]


## You are dead. On hardcore that empties the shelves, and the hardcore file with them; elsewhere it costs nothing.
func died() -> void:
	if difficulty != "hardcore" or path not in ["", hardcore_path]:
		return
	seeds = 0
	_lose()
	if path != "":
		_write(hardcore_path)


func _lose() -> void:
	bought = {}
	keys.clear()
	strata = 0


func load_file() -> void:
	if path == "" or not FileAccess.file_exists(path):
		return
	var saved = JSON.parse_string(FileAccess.get_file_as_string(path))
	if saved is Dictionary:
		seeds = int(saved.get("seeds", 0))
		runs = int(saved.get("runs", 0))
		gerald_due = int(saved.get("gerald_due", 0))
		strata = int(saved.get("strata", 0))
		keys.assign(saved.get("keys", []))
		for id in saved.get("bought", {}):
			if UPGRADES.has(id):
				bought[id] = clampi(int(saved.bought[id]), 0, UPGRADES[id].levels)


func save_file() -> void:
	if path != "":
		_write(path)


func _write(to: String) -> void:
	var file := FileAccess.open(to, FileAccess.WRITE)
	if file != null:
		file.store_string(JSON.stringify({"seeds": seeds, "runs": runs, "gerald_due": gerald_due, "strata": strata, "keys": keys, "bought": bought}, "\t"))


## How many strata you may dig in: the first, and one more for each key.
func open_strata() -> int:
	var count := 1
	for i in range(1, Content.STRATA.size()):
		if Content.STRATA[i - 1].boss not in keys:
			break
		count += 1
	return count


func level(id: String) -> int:
	return bought.get(id, 0)


## What the next level costs, or 0 when there is none.
func price(id: String) -> int:
	return UPGRADES[id].price * (level(id) + 1) if level(id) < UPGRADES[id].levels else 0


func buy(id: String) -> bool:
	var cost := price(id)
	if cost == 0 or cost > seeds:
		return false
	seeds -= cost
	bought[id] = level(id) + 1
	save_file()
	return true
