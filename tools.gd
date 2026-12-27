extends RefCounted
## The tool shed: what the undertaker can carry in his hand and on his back. Everything a tool does in numbers, what it says about
## itself, what it costs and how it gets better is here; player.gd, world.gd and fx.gd read it. What you own is in progress.gd.
## The drawing layer of a tool has the name of its id, see ui/outfit.gd.

const PLACES := ["hand", "back"]
const FIRST := {"hand": "shovel", "back": "sprayer"}  # what everybody begins with

## `verb`: what the button does. `seeds`: its price; 0: not for sale. `deed`: a count of the ledger that has to be there first.
## `good`, `bad`: what it is for and what it is not for, in a line each.
## In the hand: `damage` a stroke, within `reach` and `arc` (degrees), one `every` so many seconds, which throws back by `push`. A shell can
## be batted in the last `late` seconds of its flight.
## `steps` are bought one after the other. `gives` replaces numbers of the tool; what else a step does is asked for by its id.
const TOOLS := {
	"shovel": {"place": "hand", "name": "the Shovel", "verb": "shovel", "seeds": 0,
		"text": "Digs, hits, bats things back. The one Accounting keeps asking about.",
		"good": "Everything, and best of all what flies at you", "bad": "Nothing in particular",
		"damage": 25.0, "reach": 110.0, "arc": 160.0, "every": 0.42, "push": 260.0, "late": 0.45,
		"steps": [
			{"id": "flat_side", "name": "Flat Side", "seeds": 15, "text": "What you bat back goes through the first one it hits"},
			{"id": "quick_wrist", "name": "Quick Wrist", "seeds": 30, "text": "Batting something back readies the next swing at once"}]},
	"rake": {"place": "hand", "name": "the Rake", "verb": "rake", "seeds": 20,
		"text": "Drags vermin and mulch to your feet, and you to whoever is too heavy. Lies beside your corpse, teeth up.",
		"good": "Whoever keeps their distance", "bad": "Crowds behind you",
		"damage": 34.0, "reach": 150.0, "arc": 90.0, "every": 0.6, "push": 0.0, "late": 0.32,
		"drag": 95.0, "springs": 1, "trap": 40.0, "trap_daze": 1.5,  # drags this far; how often it springs a nap, for how much
		"steps": [
			{"id": "longer_handle", "name": "Longer Handle", "seeds": 15, "text": "Reaches a fifth further", "gives": {"reach": 180.0, "drag": 125.0}},
			{"id": "both_ends", "name": "Both Ends", "seeds": 30, "text": "Two can step on it in one nap", "gives": {"springs": 2}},
			{"id": "tidy", "name": "Tidy", "seeds": 30, "text": "Mulch you rake in goes straight into the jar"}]},
	"scythe": {"place": "hand", "name": "the Scythe", "verb": "cut", "seeds": 30, "deed": {"count": "fooled", "need": 40, "text": "Fool 40 vermin by lying still"},
		"text": "One slow, wide cut. Lie dead for a full second, and the first cut after it goes all the way round, for double.",
		"good": "Crowds, and those who get up again", "bad": "Whoever is too close: only the handle hits them. No scooping while it swings",
		"damage": 44.0, "reach": 150.0, "arc": 200.0, "every": 0.8, "push": 200.0, "late": 0.32,
		"handle": 30.0, "handle_damage": 22.0, "rise": 1.0, "rise_harm": 2.0, "rise_time": 3.0,  # nearer than this only the handle hits
		"steps": [
			{"id": "whetstone", "name": "Whetstone", "seeds": 15, "text": "The blade begins much closer to you", "gives": {"handle": 14.0}},
			{"id": "harvest_home", "name": "Harvest Home", "seeds": 30, "text": "Three felled in one cut ready the next at once"}]},
	"trowel": {"place": "hand", "name": "the Rusty Trowel", "verb": "stab", "seeds": 0, "found": "Lies in a garden nobody shows to visitors, in the first world",
		"text": "Short and very quick. Rust gets into the blood, and every fifth stab knocks a crumb of mulch loose.",
		"good": "One at a time, from very close", "bad": "Crowds. They hardly notice being hit",
		"damage": 12.0, "reach": 85.0, "arc": 110.0, "every": 0.2, "push": 60.0, "late": 0.32,
		"bleeds": 6.0, "bleed_time": 3.0, "crumb": 4.0, "crumb_every": 5,  # the crumb is taken from the heap they would leave
		"steps": [
			{"id": "lockjaw", "name": "Lockjaw", "seeds": 15, "text": "Bleeding vermin take a third longer to strike"},
			{"id": "to_the_jar", "name": "Straight to the Jar", "seeds": 30, "text": "Crumbs need no scooping"}]},

	"sprayer": {"place": "back", "name": "the Sprayer", "verb": "spray", "seeds": 0,
		"text": "Turns compost tea into misery. Burns vermin and slows them down.",
		"good": "Whatever is large and does not move much", "bad": "An empty tank",
		"damage": 45.0, "cost": 1.0, "reach": 200.0, "arc": 44.0, "settle": 1.0,  # damage a second, and how many seconds of tea that takes
		"steps": [
			{"id": "cold_mulch", "name": "Cold Tea", "seeds": 15, "text": "A second of it interrupts whatever vermin were about to do. Not bosses"},
			{"id": "fine_rose", "name": "Fine Rose", "seeds": 30, "text": "Sprays twice as wide and a fifth shorter", "gives": {"arc": 88.0, "reach": 160.0}}]},
	"wheezer": {"place": "back", "name": "Old Wheezer", "verb": "breathe in", "seeds": 30, "deed": {"count": "scooped", "need": 1500, "text": "Scoop up 1500 mulch"},
		"text": "Hold it: mulch, thorns, spores and small vermin fly into the horn. Let go, and the last thing comes back out. Needs no compost tea.",
		"good": "Whoever shoots, and small vermin that are half dead", "bad": "Whoever throws nothing. And it wheezes: you take twice as long to look dead",
		"damage": 42.0, "cost": 0.0, "reach": 240.0, "arc": 40.0, "settle": 2.0,  # damage of what comes out
		"walk": 0.7, "shots": 1, "pull": 420.0, "pull_vermin": 90.0, "small": 20.0,  # how fast mulch and vermin up to this size come
		"eats": ["wasp", "turnip", "briarling", "private", "heapling"],
		"steps": [
			{"id": "longer_horn", "name": "Longer Horn", "seeds": 15, "text": "Reaches a quarter further", "gives": {"reach": 300.0}},
			{"id": "second_lung", "name": "Second Lung", "seeds": 30, "text": "Keeps the last two things, and both come out", "gives": {"shots": 2}},
			{"id": "the_cough", "name": "The Cough", "seeds": 30, "text": "Let go with an overfull jar, and everything near is blown away"}]},
}


## A tool as it is after so many steps: its numbers, and `can`, the ids of the steps.
static func made(id: String, steps: int) -> Dictionary:
	var tool: Dictionary = TOOLS[id].duplicate()
	tool.id = id
	tool.can = []
	for step: Dictionary in TOOLS[id].steps.slice(0, steps):
		tool.can.append(step.id)
		tool.merge(step.get("gives", {}), true)
	return tool


static func in_place(place: String) -> Array:
	return TOOLS.keys().filter(func(id): return TOOLS[id].place == place)
