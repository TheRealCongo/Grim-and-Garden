extends SceneTree
## Starts while another program holds all the books shut, plays on, and saves again once it has let go. tests/held_shut.py is the other program.
##   python tests/held_shut.py

const Ledger := preload("res://ledger.gd")
const Progress := preload("res://progress.gd")
const Settings := preload("res://ui/settings.gd")
const Fights := preload("res://fights.gd")
const DIARY := "user://held_fights.jsonl"
const BOOKS := {
	"held_ledger.json": '{"counts": {"deaths": 26}, "name": "Mortimer", "asked": true}',
	"held_shelves.json": '{"shelves": 3, "seeds": 70, "runs": 9, "strata": 2, "keys": ["duke", "widow"], "tools": {"rake": 1}, "bought": {}, "carried": {}}',
	"held_settings.json": '{"brightness": 1.2, "alt": true}',
}

var bad := 0


func check(ok: bool, what: String) -> void:
	bad += int(not ok)
	print("ok      " if ok else "FAILED  ", what)


## Says something to the other program and waits until it has done it.
func ask(what: String) -> void:
	print("ASKS ", what)
	while not FileAccess.file_exists("user://" + what):
		OS.delay_msec(10)


func whole() -> bool:
	return BOOKS.keys().all(func(book): return FileAccess.get_file_as_string("user://" + book) == BOOKS[book] and not FileAccess.file_exists("user://" + book + ".new") and not FileAccess.file_exists("user://" + book + ".broken"))


func open_all() -> RefCounted:
	Ledger.open("user://held_ledger.json")
	Settings.open("user://held_settings.json")
	var shelves: RefCounted = Progress.new()
	shelves.path = "user://held_shelves.json"
	shelves.load_file()
	return shelves


func save_all(shelves: RefCounted) -> void:
	Ledger.save_file()
	Settings.save_file()
	shelves.save_file()


func _initialize() -> void:
	for book: String in BOOKS:
		FileAccess.open("user://" + book, FileAccess.WRITE).store_string(BOOKS[book])
	Ledger.patience = 1
	Fights.path = DIARY
	Fights.add({"boss": "duke", "result": "won", "seconds": 60.0})
	var fight := FileAccess.get_file_as_string(DIARY)
	ask("hold")
	Fights.add({"boss": "widow", "result": "lost"})
	check(Fights.last(1)[0].boss == "widow", "a fight that cannot be written down is still known")
	var shelves := open_all()
	check(Ledger.count("deaths") == 0 and shelves.seeds == 0, "held shut, nothing can be read")
	Ledger.called = "Nobody"
	Settings.change("brightness", 0.8)
	shelves.seeds += 5
	shelves.strata = 1
	shelves.keys.append("duke")
	save_all(shelves)
	ask("let_go")
	check(whole() and FileAccess.get_file_as_string(DIARY) == fight, "and nothing was written, over them or beside them")
	Fights.add({"boss": "count", "result": "left"})
	Fights._known = null
	check(Fights.last().map(func(entry): return entry.boss) == ["count", "widow", "duke"], "the fight from before goes in with the next one")
	var other: RefCounted = Progress.new()  # the grave reads the shelves for itself: the title's own must not take that for theirs
	other.path = shelves.path
	other.load_file()
	save_all(shelves)
	check(Ledger.count("deaths") == 26 and Ledger.called == "Mortimer", "let go: the next save reads the ledger first")
	check(is_equal_approx(Settings.now.brightness, 1.2), "the settings too")
	check(shelves.seeds == 75 and shelves.keys == ["duke", "widow"] and shelves.strata == 1 and shelves.tools.has("rake"), "the shelves too, and what was found since is on top: %d seeds" % shelves.seeds)
	shelves = open_all()
	check(Ledger.count("deaths") == 26 and shelves.seeds == 75, "and all of it is in the files")
	Ledger.patience = 5
	for book: String in BOOKS:
		FileAccess.open("user://" + book, FileAccess.WRITE).store_string(BOOKS[book])
	ask("hold_for_a_moment")
	shelves = open_all()
	check(Ledger.count("deaths") == 26 and shelves.seeds == 70, "held for a quarter of a second only, nobody notices")
	print("ALL PASSED" if bad == 0 else "%d FAILED" % bad)
	quit(int(bad > 0))
