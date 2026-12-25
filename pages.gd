extends RefCounted
## Torn pages from the making of the game. They lie in places that look like solid wall, one at most in a run, and the found
## ones hang in "How it was dug". The pictures come from ui/source/pages.py. They make nobody stronger.

const Ledger := preload("res://ledger.gd")

## In the order in which they hang. What we say about each of them.
const PAGES := {
	"hanging": "An early undertaker. Nobody had told him which way is up.",
	"tea": "The first sitting. He had brought his own tea.",
	"lying": "Practising. He has got much better at it.",
	"heads": "Twelve heads. He was only allowed one.",
	"under": "Dragged under, the first try. The hat did not want to come.",
	"topper": "A hat for the Count. Fish and fork included.",
	"gerald": "Gerald in clay. He did not get up for this either.",
	"count": "The Count in clay. Already a heap.",
	"hog": "A Truffle Hog in clay. It never saw the likeness.",
	"hands": "The General's hands, in a muddle. There were more than two.",
	"thumb": "The Count's hand. It was not supposed to like it.",
	"shop": "Another Potting Bench. Too much wallpaper.",
}
const CHANCE := 0.5  # that there is one in a world, as long as this run has not had its page


static func missing() -> Array:
	return PAGES.keys().filter(func(id): return id not in Ledger.pages)


## For a new world: where one lies and which one it is, or nothing. The world's own dice stay as they are.
static func hide(level: RefCounted) -> Dictionary:
	var dice := RandomNumberGenerator.new()
	dice.seed = hash(level.tiles) + 1
	var places: Array = level.places.filter(func(place): return place.type in ["nook", "hollow"])
	var left := missing()
	if left.is_empty() or places.is_empty() or dice.randf() > CHANCE:
		return {}
	var place: Dictionary = places[dice.randi() % places.size()]
	for way in 32:  # beside what lies there already, nearest to whoever looks
		var at: Vector2 = place.pos + Vector2(40.0 + way / 8 * 24.0, 0).rotated(PI / 2.0 + (way % 8 + 1) / 2 * (1 if way % 2 == 0 else -1) * PI / 4.0)
		if not level.blocked(at, 16.0) and level.marks.all(func(mark): return mark.pos.distance_to(at) > 34.0):
			return {"kind": "page", "id": left[dice.randi() % left.size()], "pos": at}
	return {}


## It is yours now, and what there is to say about that.
static func find(id: String) -> String:
	Ledger.pages.append(id)
	Ledger.save_file()
	return "A torn page, %d of %d. It hangs in \"How it was dug\" now." % [Ledger.pages.size(), PAGES.size()]
