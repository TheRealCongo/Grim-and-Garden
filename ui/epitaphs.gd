extends RefCounted
## What the gravestone says. To change a line, or add one, edit the two tables; keep it to about eight words.

const Ledger := preload("res://ledger.gd")

## By what killed you.
const KILLERS := {
	"turnip": ["Lost to a vegetable", "Should have eaten his greens first", "Rooted for the wrong side"],
	"grub": ["Outsmarted by a larva", "It couldn't see him. It didn't need to", "Squashed by a baby"],
	"puffer": ["Held his breath. Not long enough", "There wasn't mushroom to dodge", "Died of a strong smell"],
	"wasp": ["Not allergic, but the bees got him", "An EpiPen doesn't fix a skill issue", "Should have brought jam"],
	"beetle": ["He had the right of way", "Stood in front of it to see what happens", "Run over at walking pace"],
	"duke": ["Crushed by royalty. Quite an honour", "Killed by a wheelbarrow with a title", "He did not bow"],
	"briarling": ["Nobody told him they come in packs", "Death by gardening", "He stopped to smell the roses"],
	"needler": ["Got the point", "Free acupuncture, no refunds", "He zigged"],
	"mole": ["Never looked down", "Whacked by the mole, for once", "Undermined"],
	"delve": ["Met the mother", "Should have wiped his feet", "Late for the night shift"],
	"suet": ["Dragged into local politics", "Was awarded a medal. At speed", "Tipped the scales. The wrong way"],
	"dampley": ["Had the rug pulled from under him", "Stood where the tea should be", "Put to bed with a warming pan"],
	"roof": ["The ceiling came to him", "Looked up a little late", "Buried on the spot"],
	"pallbearer": ["Professional courtesy only goes so far", "At least the coffin came to him", "Cut out the middleman"],
	"widow": ["Eight legs, no mercy", "Now she has something to cry about", "She's wept over better"],
	"private": ["Killed on the beat", "Outranked by a mushroom", "Trampled by a marching band"],
	"mortar": ["Look up, they said", "Caught it with his face", "It was a pumpkin. It still counts"],
	"hog": ["Mistaken for a truffle", "Blind, angry, and still better at this", "Went the whole hog"],
	"sergeant": ["Failed inspection", "Dropped. Did not give twenty", "Dishonourably discharged"],
	"morell": ["Buried with full military honours", "Saluted, then flattened", "Blown away by the brass section"],
	"heapling": ["Should have tidied up", "Killed by his own leftovers", "Taken out by the trash"],
	"teapot": ["Milk, two sugars, no survivors", "Short, stout and undefeated", "Late for tea. Now just late"],
	"tailcoat": ["Killed by an empty suit", "It wasn't even his size", "Overdressed for a funeral. His"],
	"butler": ["The butler did it", "Dinner is served. It's him", "You rang?"],
	"count": ["Reduced, reused, recycled", "Down for the Count", "Returned to the heap with thanks", "Stood up during the toast"],
	"geyser": ["The hiss was the hint", "Nature's kettle"],
	"eye": ["It saw him. He saw it see him", "He blinked first"],
	"wire": ["The bells rang. For him", "Announced his own arrival"],
	"cocoon": ["He poked it", "Somebody was sleeping in there"],
	"gun": ["Volunteered as target practice", "It was a salute. He stood in it"],
	"pendulum": ["Ran out of time", "Fell behind the times", "Struck at a quarter to"],
	"host": ["Was not on the list. Is now", "Ate with his hands. Paid with the rest", "Died between courses"],
	"loom": ["Stoned, in a manner of speaking", "Came apart at the seams"],
	"horn": ["Died of brass poisoning", "Should have covered his ears"],
	"beam": ["Stepped into the limelight", "Not ready for his close-up"],
	"seed": ["Got a second chance. Wasted it", "Even the seed gave up"],
}

## By how the run went; `fits` below says when. The first ones are rare, and always get their moment.
const RARE := {
	"first death": "First time? It gets worse",
	"50th death": "The coffin is on a loyalty card now",
	"third time running": "Again? AGAIN?",
	"boss nearly dead": "One more hit. Just one. Anyway",
}
const MOMENTS := {
	"playing dead": "He was only pretending. Then he wasn't",
	"cursed": "The label said cursed. He can read",
	"under a minute": "Here, briefly",
	"twenty minutes": "Twenty good minutes, one bad second",
	"never played dead": "Never tried playing dead. Nailed it first time",
	"full jar": "Died with a full jar. Saving it for what?",
	"gourd unused": "Owned a grenade. Forgot",
	"rich": "Rich. Dead, but rich",
	"no upgrades": "Refused all help. Got none",
	"no secrets": "Walked past every secret, whistling",
	"hit Gerald": "Gerald saw everything. Gerald is fine with it",
}
const ALWAYS: Array[String] = ["He dug this himself", "It was like this when he got here"]
const GAVE_UP := "Not dead. Just left"


static func fits(moment: String, run: Dictionary) -> bool:
	match moment:
		"first death": return run.deaths == 1
		"50th death": return run.deaths == 50
		"third time running": return run.same_killer >= 3
		"boss nearly dead": return run.boss_left > 0.0 and run.boss_left < 0.1
		"playing dead": return run.lying
		"cursed": return run.cursed
		"under a minute": return run.time < 60.0
		"twenty minutes": return run.time >= 1200.0 and run.time < 1500.0
		"never played dead": return not run.played_dead
		"full jar": return run.jar >= 1.0
		"gourd unused": return run.gourd and not run.threw
		"rich": return run.could_afford
		"no upgrades": return run.upgrades == 0
		"no secrets": return run.secrets == 0
		"hit Gerald": return run.hit_gerald
	return false


## Two deaths in three speak of the killer, the third of the run. Nothing comes back before its neighbours have had
## their turn, and never twice running; the ledger remembers.
static func choose(run: Dictionary) -> String:
	if run.gave_up:
		return GAVE_UP
	for moment: String in RARE:
		if fits(moment, run):
			return _take([RARE[moment]])
	var about: Array = ALWAYS.duplicate()
	for moment: String in MOMENTS:
		if fits(moment, run):
			about.append(MOMENTS[moment])
	var killer: Array = KILLERS.get(run.killer, [])
	return _take(killer if not killer.is_empty() and int(run.deaths) % 3 != 0 else about)


static func _take(lines: Array) -> String:
	var fresh := lines.filter(func(line): return line not in Ledger.told)
	if fresh.is_empty():
		var last: String = Ledger.told[-1]
		Ledger.told = Ledger.told.filter(func(line): return line not in lines)
		fresh = lines.filter(func(line): return line != last or lines.size() == 1)
	var line: String = fresh.pick_random()
	Ledger.told.append(line)
	return line
