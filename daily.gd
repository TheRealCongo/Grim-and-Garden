extends RefCounted
## The Daily Grave: one world a day, the same for everybody who digs that date, dug with the same kit. One chance: it is used up the moment the
## run starts. The date is the one where you are, so it changes at your own midnight. Nothing you find there comes home; how it went is kept in the ledger.
##   if Daily.is_open(): var world := Daily.dig()   (then into the tree with it, as with any other world)

const Ledger := preload("res://ledger.gd")
const Progress := preload("res://progress.gd")

const KIT := {"coat": 2, "blade": 2, "gut": 1, "satchel": 1, "boots": 1}  # levels of the potting bench


static var later := 0  # seconds; for the checks, which cannot wait for midnight


static func today() -> String:
	return date_at(Time.get_unix_time_from_system() + later, Time.get_time_zone_from_system().bias)


## `bias`: minutes the clock in this room is ahead of UTC.
static func date_at(time: float, bias: int) -> String:
	return Time.get_date_string_from_unix_time(floori(time) + bias * 60)


## Whether today's is still to be had. A clock that was wrong once costs the day it showed, and no other.
static func is_open() -> bool:
	return not Ledger.daily.has(today())


## Today's world, not yet in the tree; null if you have had it.
static func dig() -> Node2D:
	if not is_open():
		return null
	var world: Node2D = load("res://world.tscn").instantiate()
	world.daily = today()
	world.progress = Progress.new()
	world.progress.path = ""  # shelves of its own, which are never written down
	world.progress.bought = KIT.duplicate()
	return world


## Where a day's dice begin, in each of its worlds.
static func dice(date: String, strata: int) -> int:
	return (date + "/%d" % strata).hash()
