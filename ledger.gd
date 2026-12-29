extends RefCounted
## The undertaker's books: what has been counted over all graves, the treats that earns, what you wear, and how hard it is.
## Everything is static: preload this file and call add(). Nothing here makes you stronger.

const FILE := "user://grim_and_garden_ledger.json"
const HALF := ".new"  # behind the name of a book that is still being written
const SLOTS := ["hat", "coat", "shovel"]
const LONGEST_NAME := 16
const DAYS := 10  # of the Daily Grave are kept
const BOSSES := ["duke", "widow", "morell", "count"]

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
	"gardener_smock": {"slot": "coat", "name": "The Gardener's Smock", "hint": "A picture is missing in the Loam Grotto. Look for the nail.", "count": "portrait_duke", "need": 1},
	"groom_tails": {"slot": "coat", "name": "The Groom's Tails", "hint": "A picture is missing in the Catacombs. Look for the nail.", "count": "portrait_widow", "need": 1},
	"cook_apron": {"slot": "coat", "name": "The Cook's Apron", "hint": "A picture is missing in the Barracks. Look for the nail.", "count": "portrait_morell", "need": 1},
	"old_livery": {"slot": "coat", "name": "The Old Livery", "hint": "A picture is missing in the Heap. Look for the nail.", "count": "portrait_count", "need": 1},
	"rib_shovel": {"slot": "shovel", "name": "The Rib Shovel", "hint": "Put down 60 bone moles.", "count": "slain_mole", "need": 60},
	"soup_ladle": {"slot": "shovel", "name": "The Soup Ladle", "hint": "Scoop up 5000 mulch.", "count": "scooped", "need": 5000},
	"dinner_fork": {"slot": "shovel", "name": "The Dinner Fork", "hint": "Clear 25 mini dungeons.", "count": "dungeons", "need": 25},
	"gilded_spade": {"slot": "shovel", "name": "The Gilded Spade", "hint": "Beat a boss by shovel alone. No spray, gourd or biting growth.", "count": "shovel_bosses", "need": 1},
	"plain_truth": {"slot": "shovel", "name": "The Plain Truth", "hint": "Beat 5 bosses by shovel alone. No spray, gourd or biting growth.", "count": "shovel_bosses", "need": 5},
	"parasol": {"slot": "shovel", "name": "The Parasol", "hint": "Finish the game 3 times.", "count": "beat_count", "need": 3},
}

## Hat, coat and shovel from one world, worn together. Any of the pieces named will do. The line is all it earns.
const SETS := {
	"duke": {"name": "Dressed for the Grotto", "line": "Mistaken for the vegetables. Twice.", "hat": ["duke_crown", "turnip_top", "bee_bonnet"], "coat": ["pumpkin_husk", "gardener_smock"], "shovel": ["gilded_spade"]},
	"widow": {"name": "Dressed for the Catacombs", "line": "Overdressed. She said so herself.", "hat": ["widow_veil"], "coat": ["shroud", "skeleton_suit", "groom_tails"], "shovel": ["rib_shovel", "parasol"]},
	"morell": {"name": "Dressed for the Barracks", "line": "Saluted by three men and a mushroom.", "hat": ["iron_cap"], "coat": ["dress_uniform", "cook_apron"], "shovel": ["soup_ladle"]},
	"count": {"name": "Dressed for the Heap", "line": "Somebody handed me their coat.", "hat": ["count_topper"], "coat": ["patchwork", "old_livery"], "shovel": ["dinner_fork"]},
}

static var difficulty := "medium"  # the last one chosen
static var patience := 5  # how often it tries to put a new book in the place of the old one
static var shut := false  # the book that was read last is there, but another program would not let go of it
static var _unread := false  # that was the ledger: nobody knows yet what is in it, so nothing is written over it
static var path := ""  # empty: nothing is read or written (the tests start like that; the title opens FILE)
static var wearing := {}  # slot -> treat; a slot that is missing holds the undertaker's own
static var fresh: Array[String] = []  # earned but not yet looked at in the wardrobe
static var news: Array[String] = []  # earned but not yet announced on screen
static var told: Array[String] = []  # gravestone lines already read, the latest last
static var killer := ""  # who it was the last time
static var killer_again := 0  # and how often running
static var grudges := {}  # boss -> how often running he has beaten you
static var stopped_before := ""  # the boss on the way back to whom vermin got you
static var last := {}  # how the last run ended: {result, by, hit_gerald}
static var sets: Array[String] = []  # outfits of one world that have been worn to work
static var daily := {}  # date -> how its grave went: {result, world, seals, time}
static var layers := {}  # every tenth grave, "40" -> {result, by}; the ones from before this was written down are missing
static var pages: Array[String] = []  # torn ones that have been found (pages.gd)
static var called := ""  # the name on the headstone; empty: "the undertaker"
static var asked := false  # whether somebody has been asked for it, once
static var paper_read := ""  # the version of the last newspaper on the title; empty in books from before there was one
static var record := ""  # the boss whose tune the title plays; empty is its own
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
	grudges = {}
	stopped_before = ""
	last = {}
	daily = {}
	sets.clear()
	record = ""
	layers = {}
	pages.clear()
	difficulty = "medium"
	called = ""
	asked = false
	paper_read = ""
	_unread = false
	if path == "" or not is_there(path):
		paper_read = version()  # nothing is news to somebody who is new
		return
	var saved = read(path)
	_unread = shut
	if not saved is Dictionary:
		return
	for id in saved.get("counts", {}):
		_counts[id] = maxf(float(saved.counts[id]), 0.0)
	fresh.assign(saved.get("fresh", []).filter(func(treat): return has(treat)))
	told.assign(saved.get("told", []))
	killer = str(saved.get("killer", ""))
	killer_again = int(saved.get("killer_again", 0))
	var beaten_by: Dictionary = saved.get("grudges", {killer: killer_again})  # an older file knows only the last one
	for boss in beaten_by:
		if boss in BOSSES:
			grudges[boss] = int(beaten_by[boss])
	stopped_before = str(saved.get("stopped_before", ""))
	last = saved.get("last", {})
	daily = saved.get("daily", {})
	sets.assign(saved.get("sets", []).filter(func(id): return SETS.has(id)))
	record = str(saved.get("record", ""))
	layers = saved.get("layers", {})
	pages.assign(saved.get("pages", []))
	if DIFFICULTIES.has(saved.get("difficulty")):
		difficulty = saved.difficulty
	called = clean_name(str(saved.get("name", "")))
	asked = saved.get("asked", false) == true
	paper_read = str(saved.get("paper", ""))
	for slot in saved.get("wearing", {}):
		if has(saved.wearing[slot]) and TREATS[saved.wearing[slot]].slot == slot:
			wearing[slot] = saved.wearing[slot]


static func save_file() -> void:
	if _unread and is_free(path):
		open(path)
	if path != "" and not _unread:
		write(path, JSON.stringify({"counts": _counts, "wearing": wearing, "fresh": fresh, "told": told, "killer": killer, "killer_again": killer_again, "grudges": grudges, "stopped_before": stopped_before, "last": last, "sets": sets, "daily": daily, "layers": layers, "pages": pages, "difficulty": difficulty, "name": called, "asked": asked, "paper": paper_read, "record": record}, "\t"))


## Every book is written like this, the bench's too: beside the old one first, and only a finished one takes its place. Whatever ends the game
## in the middle of it, one of the two is whole. False if there was no room, or nobody may write there.
static func write(to: String, text: String) -> bool:
	if not FileAccess.file_exists(to) and FileAccess.file_exists(to + HALF) and not _put_in_place(to):  # that one is all there is: not to be written into
		return false
	var file := FileAccess.open(to + HALF, FileAccess.WRITE)
	if file == null:
		return false
	var whole := file.store_string(text)
	file.close()
	if not whole or FileAccess.get_file_as_string(to + HALF) != text:  # a full disk
		return false
	_put_in_place(to)  # if not, read() finds the new one
	return true


## The new book takes the place of the old one. On Windows the old one goes first, and may be gone even if this comes to nothing.
static func _put_in_place(to: String) -> bool:
	return _move(to + HALF, to)


static func _move(from: String, to: String) -> bool:
	for i in patience:  # a virus scanner may have its hands on it. Short, for it is in the middle of the game
		if i > 0:
			OS.delay_msec(10)
		if DirAccess.rename_absolute(from, to) == OK:
			return true
	return false


static func is_there(file: String) -> bool:
	return FileAccess.file_exists(file) or FileAccess.file_exists(file + HALF)


## Whether nobody else has his hands on it. A book that was `shut` when it should have been read is whole, and what the game has in its head instead
## is nothing: whoever wanted it reads it as soon as it is free, and writes nothing before that.
static func is_free(file: String) -> bool:
	return [file, file + HALF].all(func(name): return not FileAccess.file_exists(name) or FileAccess.open(name, FileAccess.READ) != null)


## What is in a book, or null. A whole new one beside it could not take its place the last time and knows more, whatever became of the old one; half
## a new one is nothing, and one from before the old one was last written (by a version that did not know of it) has nothing to say. A book that cannot be read is put aside, because the next save would write over it.
static func read(from: String) -> Variant:
	shut = false
	var books: Array[String] = [from + HALF, from]
	if books.all(FileAccess.file_exists) and FileAccess.get_modified_time(from) > FileAccess.get_modified_time(from + HALF):
		books.reverse()
	for file in books:
		if not FileAccess.file_exists(file):
			continue
		var page := FileAccess.open(file, FileAccess.READ)
		for i in patience * 20:  # a scanner or a backup is done with it in no time, as a rule: up to a second, and only then
			if page != null:
				break
			OS.delay_msec(10)
			page = FileAccess.open(file, FileAccess.READ)
		if page == null:
			shut = true
			return null
		var saved = JSON.parse_string(page.get_as_text())
		if saved is Dictionary:
			return saved
	for file: String in [from, from + HALF]:
		put_aside(file, from)
	return null


## A copy of a damaged book beside the good one, for whoever wants to mend it: .broken, then .broken2 and so on, so none takes the place of another.
## An empty one has nothing to keep, and the same one is not kept twice. Nine are enough: after that the last gives way.
static func put_aside(file: String, book: String) -> void:
	var text := FileAccess.get_file_as_bytes(file) if FileAccess.file_exists(file) else PackedByteArray()
	if text.is_empty():
		return
	var to := ""
	for i in range(1, 10):
		to = book + ".broken" + (str(i) if i > 1 else "")
		if not FileAccess.file_exists(to):
			break
		if FileAccess.get_file_as_bytes(to) == text:
			return
	DirAccess.copy_absolute(file, to)


## Takes these books away, all of them or none: false if another program has its hands on one. They stay beside where they were with .wiped behind
## their names, for whoever is sorry and knows of it. Only the last time is kept.
static func put_away(books: Array) -> bool:
	if not books.all(is_free):
		return false
	var ways := []
	for book: String in books:
		for end: String in ["", HALF]:
			ways.append([book + end, book + ".wiped" + end])
	var moved := []
	for way: Array in ways:
		if not FileAccess.file_exists(way[0]):
			continue
		if not _move(way[0], way[1]):
			for back: Array in moved:
				_move(back[1], back[0])
			return false
		moved.append(way)
	for way: Array in ways:  # what is left of the time before does not belong to these
		if way not in moved and FileAccess.file_exists(way[1]):
			DirAccess.remove_absolute(way[1])
	return true


static func version() -> String:
	return str(ProjectSettings.get_setting("application/config/version"))


## What he is called in a sentence: the player's name, or "the undertaker".
static func name_or_not() -> String:
	return called if called != "" else "the undertaker"


## The answer to "Name on the headstone?". Empty is an answer too.
static func name_him(text: String) -> void:
	called = clean_name(text)
	asked = true
	save_file()


## One line, no blanks around it, not too long.
static func clean_name(text: String) -> String:
	var kept := ""
	for letter in text.strip_edges():
		if letter.unicode_at(0) >= 32 and letter.unicode_at(0) != 127:
			kept += letter
	return kept.left(LONGEST_NAME).strip_edges()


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
	grudges.erase(boss)
	if difficulty in ["hard", "hardcore"]:
		add("beat_%s_hard" % boss)
	if difficulty == "hardcore":
		add("beat_%s_hardcore" % boss)
	if only_shovel:
		add("shovel_" + boss)
		add("shovel_bosses")
	_counts["best_" + boss] = minf(seconds, _counts.get("best_" + boss, INF))
	save_file()


## A fight against a boss is over: how often each way, and the fastest one won. The diary (fights.gd) forgets the oldest, these do not.
static func fought(boss: String, result: String, seconds: float) -> void:
	add("fights_%s_%s" % [result, boss])
	if result == "won":
		_counts["fastest_" + boss] = minf(seconds, _counts.get("fastest_" + boss, INF))


## 0 if there is none. Not whole seconds, as count() has them.
static func fastest(boss: String) -> float:
	return _counts.get("fastest_" + boss, 0.0)


## What the end of a world adds, won or not. `result` is "won", "lost" or "gave_up" (which is no death), `depth` that world's number from 1.
## `by`: who beat you, or whom you beat. `above`: the seconds this grave took in the worlds before.
static func run_over(result: String, depth: int, seconds: float, by := "", hit_gerald := false, above := 0.0) -> void:
	last = {"result": result, "by": by, "hit_gerald": hit_gerald}
	add("runs")
	if count("runs") % 10 == 0:
		layers[str(count("runs"))] = {"result": result, "by": by}
	add("time", seconds)
	_counts.furthest = maxf(_counts.get("furthest", 0.0), depth)
	if result == "lost":
		add("deaths")
		if by != "":  # giving up on Hardcore is a death too, but nobody did it
			_died(by, depth, above + seconds)
	save_file()


## For the headstones, see stones(). All of it is in the counts, killer and world in the name: a game from before this keeps counts it does not know,
## and would drop anything else the next time it writes.
static func _died(by: String, depth: int, seconds: float) -> void:
	add("killed_%d_%s" % [depth, by])
	_counts["longest_" + by] = maxf(seconds, _counts.get("longest_" + by, 0.0))
	_counts["shortest_" + by] = minf(seconds, _counts.get("shortest_" + by, INF))


## Four of the headstones, each [killer, number], or empty as long as nobody has died since this is counted. `usual`: who did it most often, and how
## often. `deepest`: who did it most often in the deepest world anybody died in, and which. `longest`, `shortest`: the grave in seconds, all its worlds.
static func stones() -> Dictionary:
	var times := {}
	var there := {}
	var deepest := 0
	var found := {"usual": [], "deepest": [], "longest": [], "shortest": []}
	var ids := _counts.keys()
	ids.sort()  # as many of each: always the same one, before and after a save
	for id: String in ids:
		var much: float = _counts[id]
		if id.begins_with("killed_"):
			var parts := id.split("_", true, 2)
			times[parts[2]] = times.get(parts[2], 0.0) + much
			if int(parts[1]) > deepest:
				deepest = int(parts[1])
				there = {}
			if int(parts[1]) == deepest:
				there[parts[2]] = much
		elif id.begins_with("longest_") and (found.longest.is_empty() or much > found.longest[1]):
			found.longest = [id.trim_prefix("longest_"), much]
		elif id.begins_with("shortest_") and (found.shortest.is_empty() or much < found.shortest[1]):
			found.shortest = [id.trim_prefix("shortest_"), much]
	if deepest > 0:
		var usual: String = times.keys().reduce(func(one, other): return other if times[other] > times[one] else one)
		found.usual = [usual, int(times[usual])]
		found.deepest = [there.keys().reduce(func(one, other): return other if there[other] > there[one] else one), deepest]
	return found


## How many deaths running that makes for the same killer. `boss` is the one who waited in that world, `vermin` whether it was some of his.
static func killed_by(what: String, boss := "", vermin := false) -> int:
	killer_again = killer_again + 1 if what == killer else 1
	killer = what
	stopped_before = boss if vermin and grudges.has(boss) else ""
	if what in BOSSES:
		grudges[what] = grudges.get(what, 0) + 1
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


## Used up as it begins; what comes of it is filled in later.
static func dug_daily(date: String, result: String, depth: int, seals: int, seconds: float) -> void:
	daily[date] = {"result": result, "world": depth, "seals": seals, "time": seconds}
	while daily.size() > DAYS:
		daily.erase(daily.keys().filter(func(other): return other != date).min())  # never the one just dug: the clock may have run ahead before
	save_file()


## The outfit you go to work in, if it is one and the first time. "" otherwise.
static func dressed_for() -> String:
	for id: String in SETS:
		if id not in sets and SLOTS.all(func(slot): return wearing.get(slot, "") in SETS[id][slot]):
			sets.append(id)
			save_file()
			return id
	return ""


static func looked_at(treat: String) -> void:
	news.erase(treat)
	if treat in fresh:
		fresh.erase(treat)
		save_file()
