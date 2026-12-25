extends RefCounted
## One picture hangs in every world, where nobody would look: in a sealed room of its own (level.gd digs it), behind a wall
## with a pale patch on it. What the one in the picture wears is yours for good once you have found it. Whoever looks out
## for them gets there: Gerald glances that way, bits of the frame lie along the way, and a torn page may name the place.

const Ledger := preload("res://ledger.gd")

## By the boss of the world: who is in the picture, and what of it hangs in the wardrobe then.
const PICTURES := {
	"duke": {"treat": "gardener_smock", "name": "The First Gardener", "text": "He planted the Duke. He has been sorry since."},
	"widow": {"treat": "groom_tails", "name": "The Ninth Husband, Unfinished", "text": "He left during the sitting. Wise man."},
	"morell": {"treat": "cook_apron", "name": "The Company Cook", "text": "Decorated by the enemy."},
	"count": {"treat": "old_livery", "name": "The Butler, Before the Dust", "text": "Still waiting to be dismissed."},
}
const REACH := 44.0


## Whether the one of this world has yet to be found.
static func is_missing(boss: String) -> bool:
	return PICTURES.has(boss) and not Ledger.has(PICTURES[boss].treat)


## It is yours now, and what there is to say about that.
static func find(boss: String) -> String:
	Ledger.add("portrait_" + boss)
	return "\"%s\". %s" % [PICTURES[boss].name, PICTURES[boss].text]


## What somebody wrote on the back of a torn page: near which place it hangs.
static func whisper(level: RefCounted) -> String:
	var nearest := {}
	for place: Dictionary in level.places:
		if place.type not in ["secret", "nook", "hollow", "evening"] and (nearest.is_empty() or place.pos.distance_to(level.portrait.pos) < nearest.pos.distance_to(level.portrait.pos)):
			nearest = place
	return "\"Took it off the wall. Not far from %s.\"" % nearest.name.replace("The ", "the ")
