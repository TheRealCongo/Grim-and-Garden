extends RefCounted
## Enter Seed: every ordinary grave is dug from a short word, and whoever types the same one digs the same grave, down to the last world of it.
## Difficulty, bench and rewards are everybody's own. A Daily Grave is dug from its date and has none.
##   Seeds.next = Seeds.clean(typed)   (then into the ground, as with any other grave)

const Ledger := preload("res://ledger.gd")

const LONGEST := 12
const SIGNS := "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
const PLAIN := "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"  # nobody has to ask whether that is a zero

static var next := ""  # what was typed for the next grave, already clean; "" for a random one. The start of that grave uses it up


## Whether there is anything to type yet: the Count has been beaten once, however hard it was.
static func is_open() -> bool:
	return Ledger.count("beat_count") > 0


## What is left of it as a seed. "" if there is nothing usable in it.
static func clean(typed: String) -> String:
	var kept := ""
	for sign in typed.to_upper():
		if sign in SIGNS:
			kept += sign
	return kept.left(LONGEST)


static func random() -> String:
	var word := ""
	for i in 6:
		word += PLAIN[randi() % PLAIN.length()]
	return word
