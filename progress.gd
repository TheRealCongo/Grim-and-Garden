extends RefCounted
## What survives death: heirloom seeds, the upgrades they bought, and the bosses' keys. Kept in one small file; hardcore
## has another one, and only there does a death take them.

const Content := preload("res://content.gd")
const Ledger := preload("res://ledger.gd")
const Fights := preload("res://fights.gd")
const Tools := preload("res://tools.gd")

const FILE := "user://grim_and_garden.json"
const HARDCORE_FILE := "user://grim_and_garden_hardcore.json"  # the only file died() ever writes

## `prices`: what each level costs. `gives`: what all levels so far add up to, in the unit the bench shows. `steps`: where every level does
## something else, what each one does.
const UPGRADES := {
	"coat": {"name": "Thicker Coat", "text": "+15 health, then +12, then +12", "levels": 3, "prices": [25, 45, 65], "gives": [15, 27, 39]},
	"blade": {"name": "Whetted Shovel", "text": "+15% damage, then +10%, then +10%", "levels": 3, "prices": [25, 45, 65], "gives": [15, 25, 35]},
	"gut": {"name": "Compost Gut", "text": "each level: composting heals 20% more", "levels": 3, "prices": [15, 25, 35], "gives": [20, 40, 60]},
	"satchel": {"name": "Bigger Satchel", "text": "each level: the jar holds 20 more. With both, every grave starts with a quarter of a jar", "levels": 2, "prices": [15, 25], "gives": [20, 40],
		"steps": ["the jar holds 20 more", "20 more, and a quarter of a jar to start with"]},
	"urea": {"name": "Sack of Urea", "text": "each level: composting goes 10% faster", "levels": 10, "prices": [4, 6, 8, 10, 12, 14, 16, 18, 20, 22], "gives": [10, 20, 30, 40, 50, 60, 70, 80, 90, 100]},
	"boots": {"name": "Resoled Boots", "text": "+6% walking speed a level. First gas and scooping slow you half as much, then you step over tripwires", "levels": 2, "prices": [20, 30], "gives": [6, 12],
		"steps": ["+6% speed; gas and scooping slow you half as much", "+6% speed; you step over tripwires"]},
	"map": {"name": "Surveyor's Map", "text": "landmarks start on the map", "levels": 1, "prices": [12], "gives": [1]},
	"keepsake": {"name": "Keepsake Box", "text": "start with a choice of two relics", "levels": 1, "prices": [25], "gives": [1]},
	"crust": {"name": "Crust", "text": "composting at full health sets into a crust of up to 15, then 25, then 35. Blows hit it first and only half as hard", "levels": 3, "prices": [20, 30, 40], "gives": [15, 25, 35],
		"steps": ["mulch at full health: a crust of up to 15 against blows", "a crust of up to 25", "a crust of up to 35"]},
	"flask": {"name": "Hip Flask", "text": "healing jars you do not need yet go into the flask, one a level. Drinking one heals 35", "levels": 3, "prices": [20, 30, 40], "gives": [1, 2, 3],
		"steps": ["keeps a healing jar you do not need yet", "keeps two of them", "keeps three of them"]},
	"fall": {"name": "The Stage Fall", "text": "play dead just before a blow lands: it hurts half as much, and you look dead at once", "levels": 1, "prices": [35], "gives": [1]},
	"fussy": {"name": "Fussy Appetite", "text": "once a grave, then twice, you may send three growths back for three others", "levels": 2, "prices": [15, 35], "gives": [1, 2],
		"steps": ["once a grave, send three growths back for three others", "twice a grave"]},
	"brew": {"name": "Let It Steep", "text": "for the Sprayer: playing dead makes more tea of the same mulch. With all five levels 100 mulch make 4 seconds of it, not 1.6", "levels": 5, "prices": [10, 15, 20, 25, 30], "gives": [52, 64, 76, 88, 100],
		"steps": ["for the Sprayer: 100 mulch make 2.1 seconds of tea", "100 mulch make 2.6 seconds of tea", "100 mulch make 3 seconds of tea", "100 mulch make 3.5 seconds of tea", "100 mulch make 4 seconds of tea"]},
	"tank": {"name": "Bigger Tank", "text": "for the Sprayer: each level, the tank holds 1 second more of tea", "levels": 2, "prices": [15, 25], "gives": [1, 2]},
}

const SHUT := "Another program had its hands on your shelves. Try again."
const SHELVES := 3  # which shelves a file was written with; 1.0 and 1.1 did not say. 2 still had the Practised Corpse
const CORPSE_PAID := [4, 12, 24, 40]  # what so many levels of that had cost in all. As many of the Urea are at least as fast

## The shelves of 1.0 and 1.1: what so many levels had cost in all, and how many of today's do at least as much.
const OLD_SHELVES := {
	"coat": {"paid": [9, 27, 54, 90, 135], "now": [1, 1, 1, 2, 3]},
	"blade": {"paid": [9, 27, 54, 90, 135], "now": [1, 1, 1, 2, 3]},
	"gut": {"paid": [5, 15, 30, 50, 75], "now": [1, 1, 2, 2, 3]},
	"satchel": {"paid": [4, 12, 24, 40], "now": [1, 1, 2, 2]},
	"boots": {"paid": [5, 15, 30, 50], "now": [1, 1, 2, 2]},
}

var path := FILE  # empty: nothing is read or written (the tests use that)
var seeds := 0
var bought := {}
var keys: Array[String] = []  # bosses beaten; each key opens the next strata
var tools := {}  # tool of the shed -> how many of its steps he has. The two everybody begins with are only in here with steps
var carried := {}  # "hand" and "back" -> the tool for the next grave; missing: the one everybody begins with
var returned := 0  # seeds that came back when old shelves were changed for these; the bench says so once
var runs := 0
var gerald_due := 0  # the run from which on Gerald has a seed for you again
var strata := 0  # the world the next grave is dug in
var difficulty := "medium"  # of Ledger.DIFFICULTIES; change it with choose()
var hardcore_path := HARDCORE_FILE  # the tests point this and `path` elsewhere
var _normal_path := FILE
var _unread := false  # another program had its hands on the file: nothing is written over it before it has been read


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
	returned = 0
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
	_unread = false
	if path != "":
		_write(hardcore_path)


## Everything he has ever dug up, on every difficulty, and the ledger and the fights with it. As on the first day after that. False, and nothing has
## happened, if another program has its hands on any of it.
func wipe() -> bool:
	if path == "":
		return false
	var books := [_normal_path if difficulty == "hardcore" else path, hardcore_path, Ledger.path, Fights.path]
	if not Ledger.put_away(books.filter(func(book): return book != "")):
		return false
	Ledger.open(Ledger.path)
	Fights.forget()
	seeds = 0
	returned = 0
	runs = 0
	gerald_due = 0
	_lose()
	_unread = false
	return true


func _lose() -> void:
	bought = {}
	tools = {}
	carried = {}
	keys.clear()
	strata = 0


func load_file() -> void:
	_unread = false
	if path == "" or not Ledger.is_there(path):
		return
	var saved = Ledger.read(path)
	_unread = Ledger.shut
	if saved is not Dictionary:
		return
	seeds = maxi(_number(saved.get("seeds")), 0)
	runs = _number(saved.get("runs"))
	gerald_due = _number(saved.get("gerald_due"))
	strata = _number(saved.get("strata"))
	keys.clear()
	if saved.get("keys") is Array:
		keys.assign(saved["keys"].filter(func(key): return key is String))
	bought = {}
	var had: Variant = saved.get("bought")
	if had is Dictionary:
		for id: String in had:
			if UPGRADES.has(id) and _number(had[id]) > 0:
				bought[id] = _number(had[id])
	tools = {}
	if saved.get("tools") is Dictionary:
		for id: String in saved.tools:
			if Tools.TOOLS.has(id):
				tools[id] = clampi(_number(saved.tools[id]), 0, Tools.TOOLS[id].steps.size())
	carried = {}
	if saved.get("carried") is Dictionary:
		for place: String in Tools.PLACES:
			var id: Variant = saved.carried.get(place)
			if id is String and Tools.TOOLS.has(id) and Tools.TOOLS[id].place == place and owns(id):
				carried[place] = id
	returned = 0
	if _number(saved.get("shelves")) < 2:
		_change_old_shelves()
	if _number(saved.get("shelves")) < 3 and had is Dictionary and _number(had.get("corpse")) > 0:
		bought.urea = mini(_number(had.corpse), CORPSE_PAID.size())
		_give_back(CORPSE_PAID[bought.urea - 1], "urea")
	seeds += returned
	for id: String in bought:
		bought[id] = mini(bought[id], UPGRADES[id].levels)


static func _number(value: Variant) -> int:
	return int(value) if value is float or value is int else 0


## Nobody loses by it: never less than he had, and what he paid beyond today's price comes back.
func _change_old_shelves() -> void:
	for id: String in OLD_SHELVES:
		if bought.has(id):
			var had: int = mini(bought[id], OLD_SHELVES[id].paid.size()) - 1
			bought[id] = OLD_SHELVES[id].now[had]
			_give_back(OLD_SHELVES[id].paid[had], id)


func _give_back(paid: int, id: String) -> void:
	var worth: int = UPGRADES[id].prices.slice(0, bought[id]).reduce(func(sum, cost): return sum + cost, 0)
	returned += maxi(paid - worth, 0)


func save_file() -> void:
	if _unread and Ledger.is_free(path):
		_read_late()
	if path != "" and not _unread:
		_write(path)


## Whether another program still had its hands on the shelves. Asking tries once more, and even if that works nothing is for sale this time: what he
## has seen until now were not his own shelves.
func is_shut() -> bool:
	var was := _unread
	if was:
		save_file()
	return was


## Now that it can be opened: what is in it, and what has been found in the meantime on top.
func _read_late() -> void:
	var found := {"seeds": seeds, "runs": runs, "keys": keys.duplicate(), "tools": tools, "strata": strata}
	seeds = 0
	runs = 0
	load_file()
	seeds += found.seeds
	runs += found.runs
	keys.append_array(found.keys.filter(func(key): return key not in keys))
	tools.merge(found.tools)
	strata = found.strata  # he may be down there already


func _write(to: String) -> void:
	Ledger.write(to, JSON.stringify({"shelves": SHELVES, "seeds": seeds, "runs": runs, "gerald_due": gerald_due, "strata": strata, "keys": keys, "bought": bought, "tools": tools, "carried": carried}, "\t"))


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
	return UPGRADES[id].prices[level(id)] if level(id) < UPGRADES[id].levels else 0


## What all levels you have add up to.
func gives(id: String) -> int:
	return UPGRADES[id].gives[level(id) - 1] if level(id) > 0 else 0


func buy(id: String) -> bool:
	if is_shut():
		return false
	var cost := price(id)
	if cost == 0 or cost > seeds:
		return false
	seeds -= cost
	bought[id] = level(id) + 1
	save_file()
	return true


# ---------------------------------------------------------------- the tool shed

func owns(id: String) -> bool:
	return id in Tools.FIRST.values() or tools.has(id)


## How many of its steps he has bought.
func steps(id: String) -> int:
	return tools.get(id, 0)


## The tool for the next grave.
func carries(place: String) -> String:
	return carried.get(place, Tools.FIRST[place])


## What a tool still wants before it is for sale: {text, count, need}, or nothing. `need` is 0 for what has to be found.
func lacks(id: String) -> Dictionary:
	var tool: Dictionary = Tools.TOOLS[id]
	if owns(id):
		return {}
	if tool.has("found"):
		return {"text": tool.found, "count": 0, "need": 0}
	if tool.has("deed") and Ledger.count(tool.deed.count) < tool.deed.need:
		return {"text": tool.deed.text, "count": Ledger.count(tool.deed.count), "need": tool.deed.need}
	return {}


## Seeds for the tool, or for its next step once it is his; 0 when there is nothing left to buy, or not yet.
func tool_price(id: String) -> int:
	var tool: Dictionary = Tools.TOOLS[id]
	if not owns(id):
		return tool.seeds if lacks(id).is_empty() else 0
	return tool.steps[steps(id)].seeds if steps(id) < tool.steps.size() else 0


func can_buy_tool(id: String) -> bool:
	return tool_price(id) > 0 and tool_price(id) <= seeds


## Buys the tool, or its next step.
func buy_tool(id: String) -> bool:
	if is_shut() or not can_buy_tool(id):
		return false
	seeds -= tool_price(id)
	tools[id] = steps(id) + 1 if owns(id) else 0
	save_file()
	return true


## Takes a tool along from the next grave on.
func carry(id: String) -> bool:
	if not owns(id):
		return false
	carried[Tools.TOOLS[id].place] = id
	save_file()
	return true


## It is his without paying: he has dug it up.
func find_tool(id: String) -> void:
	if not owns(id):
		tools[id] = 0
		save_file()
