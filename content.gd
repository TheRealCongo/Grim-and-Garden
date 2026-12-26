extends RefCounted
## Names, texts and numbers for mutations, relics and enemies.

const FAMILY_COLORS := {"rotten": Color("8fae3c"), "bloom": Color("b05cc0"), "burrow": Color("d8c080")}

## Each grows three times: `text` is what it does at first, `more` what it does after the second and the third time, each in full and with the numbers of the code (before the general bonus). First what it does for you in plain words, then the numbers. Nobody can picture a pixel, so the later cards say how much further it reaches than at tier 1. tests/test_rules.gd measures them. There is one growth to each `place`.
const MUTATIONS := {
	"spore_burst": {"family": "rotten", "place": "back", "name": "Spore Burst", "text": "vermin you kill leave a cloud: 26 damage a second to the others", "more": ["vermin you kill leave a cloud: 39 damage a second to the others, 32% wider than tier 1", "vermin you kill leave a cloud: 52 damage a second to the others, 68% wider than tier 1"]},
	"festering": {"family": "rotten", "place": "shovel", "name": "Festering Shovel", "text": "your shovel poisons: 45% of the hit again, and 8 damage a second for 3 s. The poisoned hit 10% softer", "more": ["your shovel poisons: 80% of the hit again, and 14 damage a second for 3 s. The poisoned hit 20% softer", "your shovel poisons: 115% of the hit again, and 20 damage a second for 6 s. The poisoned hit 30% softer"]},
	"comfy_rot": {"family": "rotten", "place": "belly", "name": "Comfortable Rot", "text": "a full jar never slows you. Its stink hurts vermin near you from 100 mulch up: 9 damage a second", "more": ["a full jar never slows you. Its stink hurts vermin from 100 mulch up: 16 a second, 29% further than tier 1", "a full jar never slows you. Its stink hurts vermin from 100 mulch up: 27 a second, 64% further than tier 1"]},
	"mold": {"family": "rotten", "place": "belly", "name": "Stubborn Mold", "text": "a hit that would kill you leaves you with 35 health instead. Works once a run", "more": ["a hit that would kill you leaves you with 35 health instead. Works twice a run", "a hit that would kill you leaves you with 56 health instead. Works three times a run"]},
	"thorns": {"family": "bloom", "place": "shoulders", "name": "Thorns", "text": "vermin that hit you take 22 damage, and so do those that touch you while you play dead", "more": ["vermin that hit you take 44 damage, and so do those that touch you while you play dead", "vermin that hit you take 66 damage, and so do those that touch you while you play dead"]},
	"pumpkin": {"family": "bloom", "place": "shoulders", "name": "Pumpkin Wake", "text": "getting up from playing dead sets off a blast: 60 damage to vermin near you", "more": ["getting up from playing dead sets off a blast: 100 damage to vermin, 25% wider than tier 1", "getting up from playing dead sets off a blast: 150 damage to vermin, 50% wider than tier 1"]},
	"roots": {"family": "bloom", "place": "feet", "name": "Deep Roots", "text": "playing dead heals you 50% more for the same mulch", "more": ["playing dead heals you 80% more for the same mulch", "playing dead heals you 120% more for the same mulch"]},
	"sap": {"family": "bloom", "place": "spray", "name": "Pressurised Sap", "text": "your spray reaches 35% further, does 60% more damage and uses 30% less mulch", "more": ["your spray reaches 50% further, does 100% more damage and uses 50% less mulch", "your spray reaches 65% further, does 150% more damage and uses 65% less mulch"]},
	"paws": {"family": "burrow", "place": "spray", "name": "Mole Paws", "text": "you can dash again sooner: after 0.48 s instead of 0.8", "more": ["you can dash again sooner: after 0.4 s instead of 0.8", "you can dash again sooner: after 0.26 s instead of 0.8"]},
	"tunnel": {"family": "burrow", "place": "head", "name": "Tunnel Dash", "text": "dashing through vermin does 28 damage", "more": ["dashing through vermin does 50 damage", "dashing through vermin does 84 damage, slows them and stops their attack (not bosses or mini-bosses)"]},
	"claw": {"family": "burrow", "place": "shovel", "name": "Second Claw", "text": "you swing 39% faster", "more": ["you swing 67% faster", "you swing 100% faster"]},
	"worm": {"family": "burrow", "place": "head", "name": "Worm Sense", "text": "cracked walls hide secrets: now they glow, and show on your map", "more": ["cracked walls glow. Your map shows them, and mulch and moles too", "cracked walls glow, your map shows them, mulch and moles, and worms bring you mulch while you play dead"]},
}

const PLACES := {"head": "On the head", "shoulders": "On the shoulders", "back": "On the back", "belly": "On the belly", "shovel": "On the shovel hand", "spray": "On the spray hand", "coat": "On the coat", "feet": "On the feet"}

const RELICS := {
	"nail": {"name": "Coffin Nail", "text": "+25% shovel damage"},
	"spats": {"name": "Spat Boots", "text": "after each dash you run 50% faster for 1.5 s"},
	"pack": {"name": "Deep Pockets", "text": "your jar holds 40 more mulch and never slows you. Play dead, and the top 40 turn into health at once"},
	"locket": {"name": "Mourner's Locket", "text": "a kill heals 2 health. Kill again within 3 s and it heals 4, then 6, up to 10"},
	"pallor": {"name": "Pallor Powder", "text": "vermin take you for dead in half the time. The first hit while you play dead does not give you away"},
	"gloves": {"name": "Digger's Gloves", "text": "you scoop mulch from 80% further away, and scooping no longer slows you"},
	"salts": {"name": "Smelling Salts", "text": "you get up from playing dead at once, or dash straight out of it, even right after a dash"},
	"jar_lid": {"name": "Pickled Heart", "text": "+30 maximum health, filled up at once"},
	"button": {"name": "Lucky Button", "text": "every pot holds something good, never vermin, and bursts for 40 damage to vermin beside it"},
	"wick": {"name": "Trimmed Wick", "text": "your light reaches 25% further, and the view moves back to show more land"},
	"truffle": {"name": "Truffle Shuffle", "text": "each dash leaves a truffle. Vermin that touch it take 30 damage and are stunned"},
	"weeds": {"name": "Widow's Weeds", "text": "vermin sprayed for half a second take 60% more shovel damage"},
	"gourd": {"name": "Gourd Grenade", "text": "every 7 s you can throw a gourd (Q, or Y on a pad): 65 damage and a stun. It knocks the General's cap off"},
	"dandelion": {"name": "The Golden Dandelion", "text": "once a run, death turns you into a seed. Fly to the glowing soil within 10 s and you live again"},
}

## Growths and relics that do something extra together. A growth joins in from its second tier.
const SYNERGIES := {
	"fermented": {"needs": ["festering", "sap"], "name": "Fermented Sap", "text": "your spray poisons too, and poison hurts sprayed vermin 50% more"},
	"rooted": {"needs": ["roots", "tunnel"], "name": "Rooted Burrow", "text": "while you play dead, no vermin can find you, not even the blind ones that go by smell"},
	"fungal_cap": {"needs": ["spore_burst", "pumpkin"], "name": "Fungal Cap", "text": "getting up from playing dead leaves a cloud that does 80 damage a second to vermin"},
	"moles": {"needs": ["gourd", "roots", "tunnel"], "name": "Skeleton Crew", "text": "each gourd you throw wakes two bone moles that fight for you"},
	"splinter": {"needs": ["truffle", "spore_burst"], "name": "Splinter Truffles", "text": "the truffles you leave burst wider, into a cloud that does 80 damage a second to vermin"},
}

const CURSED := {
	"tooth": {"name": "The Red Tooth", "text": "+60% shovel damage, but 35 less maximum health"},
	"hourglass": {"name": "The Empty Hourglass", "text": "vermin do everything 25% slower. You walk and swing 10% slower"},
	"glutton": {"name": "The Glutton's Spoon", "text": "each mulch counts as two but heals half. Growths come twice as fast, and playing dead takes twice as long"},
	"candle": {"name": "The Black Candle", "text": "half a second of spray sets vermin alight: 30 damage a second. One neighbour burns too. You see less"},
}

const REGIONS := {
	"litter": {"name": "The Litter Fields", "family": "bloom", "tint": Color(1.0, 0.94, 0.86), "map": Color("9a6b3e")},
	"fungal": {"name": "The Toadstool Thicket", "family": "rotten", "tint": Color(0.72, 0.92, 0.88), "map": Color("4f7a6c")},
	"garden": {"name": "The Pumpkin Rows", "family": "bloom", "tint": Color(1.0, 0.8, 0.86), "map": Color("8a5268")},
	"roots": {"name": "The Root Warrens", "family": "burrow", "tint": Color(1.06, 0.98, 0.8), "map": Color("a3905c")},
	"grave": {"name": "The Sour Yards", "family": "rotten", "tint": Color(0.84, 0.94, 0.78), "map": Color("6c7a55")},
	"briar": {"name": "The Briar Aisles", "family": "bloom", "map": Color("63603f")},
	"veil": {"name": "The Veil Woods", "family": "rotten", "map": Color("7d8296")},
	"bones": {"name": "The Bone Shelves", "family": "burrow", "map": Color("a89c82")},
	"crypt": {"name": "The Drowned Crypts", "family": "rotten", "map": Color("3f5e66")},
	"rose": {"name": "The Rose Vaults", "family": "bloom", "map": Color("7a2f3f")},
	"parade": {"name": "The Parade Ground", "family": "bloom", "map": Color("8c7a4a")},
	"powder": {"name": "The Powder Cellars", "family": "rotten", "map": Color("5c5a66")},
	"bunks": {"name": "The Bunk Beds", "family": "bloom", "map": Color("86603f")},
	"trench": {"name": "The Trench Rows", "family": "burrow", "map": Color("6b5236")},
	"ward": {"name": "The Field Infirmary", "family": "rotten", "map": Color("7f9484")},
	"parlour": {"name": "The Sunken Parlour", "family": "bloom", "map": Color("7a4a5c")},
	"cutlery": {"name": "The Cutlery Drifts", "family": "burrow", "map": Color("8a909a")},
	"peel": {"name": "The Peelings", "family": "rotten", "map": Color("7c7a3c")},
	"clocks": {"name": "The Clockwork Midden", "family": "burrow", "map": Color("9a7a44")},
	"court": {"name": "The Rotten Court", "family": "bloom", "map": Color("54607a")},
}

## One world per strata. Beating its boss gives the key to the next. `solid` and `wet`: how much of the land is earth
## and water (less is more). `places` always starts with start, boss and the fenced yard. `radius` is in tiles.
const STRATA := [
	{
		"name": "The Loam Grotto", "boss": "duke", "elite": "beetle", "solid": 0.36, "wet": 0.42, "wires": 0, "cocoons": 0, "watchers": 0,
		"key": "The Duke's Key", "gate": "the Duke's gate", "gate_opens": "Three seals. Far away, the Duke's gate grinds open",
		"boss_name": "Duke Rutabaga, the Overgrown Sovereign", "won": "The Duke is Compost",
		"regions": ["litter", "fungal", "garden", "roots", "grave"],
		"places": {
			"start": {"name": "The Burial Shaft", "tip": "Win 3 of its 5 wax seals to open the Duke's garden", "radius": 6.0, "region": "litter"},
			"boss": {"name": "The Duke's Garden", "tip": "Duke Rutabaga, the Overgrown Sovereign", "radius": 9.0, "region": "garden"},
			"ambush": {"name": "The Open Grave", "tip": "Mini-boss: the Sexton has a wax seal. His vermin come first.", "radius": 8.0, "region": "grave"},
			"vigil": {"name": "The Vigil", "tip": "A wax seal lies under the Eye. Stones block its view.", "radius": 10.0, "region": "roots"},
			"gauntlet": {"name": "The Geyser Basin", "tip": "A wax seal lies in the middle. Wait for the hiss, then go.", "radius": 10.0, "region": "fungal"},
			"elite": {"name": "The Bramble Pit", "tip": "Mini-boss: Old Ironback has a wax seal. Make it charge into a rock.", "radius": 8.0, "region": "garden"},
			"loot": {"name": "The Potting Camp", "tip": "Take a relic. Mini-boss: Auntie Swede sleeps on a wax seal.", "radius": 5.0, "region": "litter"},
		},
		"waves": [["turnip", "wasp", "turnip", "wasp"], ["grub", "turnip", "puffer", "turnip"], ["puffer", "wasp", "wasp", "turnip", "wasp"]],
		"swarm": "wasp",
		"guards": {"loot": {"kind": "turnip", "name": "Auntie Swede", "size": 1.9, "hp": 700.0}, "elite": {"kind": "beetle", "name": "Old Ironback"},
			"ambush": {"kind": "grub", "name": "The Sexton", "size": 2.0, "hp": 480.0, "far": {"attack": "spit", "reach": 75.0, "start": 340.0}}},
	},
	{
		"name": "The Bramble Catacombs", "boss": "widow", "elite": "pallbearer", "solid": 0.24, "wet": 0.46, "wires": 26, "cocoons": 15, "watchers": 0,
		"key": "The Widow's Key", "gate": "the Widow's chapel", "gate_opens": "Three seals. Somewhere below, a widow stops weeping",
		"boss_name": "The Weeping Bramble Widow", "won": "The Widow Weeps No More",
		"regions": ["briar", "veil", "bones", "crypt", "rose"],
		"places": {
			"start": {"name": "The Second Shaft", "tip": "Win 3 of its 5 wax seals to open the Widow's chapel. Mind the wires.", "radius": 6.0, "region": "bones"},
			"boss": {"name": "The Widow's Chapel", "tip": "The Weeping Bramble Widow", "radius": 10.0, "region": "rose"},
			"ambush": {"name": "The Long Engagement", "tip": "Mini-boss: a bridesmaid has a wax seal. The guests come first.", "radius": 8.0, "region": "veil"},
			"loom": {"name": "The Loom", "tip": "For a wax seal: bat the thorns back at the stones.", "radius": 10.0, "region": "briar"},
			"nursery": {"name": "The Nursery", "tip": "For a wax seal: burst the cradles before they hatch.", "radius": 9.0, "region": "crypt"},
			"elite": {"name": "The Pallbearer's Round", "tip": "Mini-boss: Mr. Mortimer has a wax seal. Hit him from behind.", "radius": 8.0, "region": "bones"},
			"loot": {"name": "The Dowry", "tip": "Take a relic. Mini-boss: The Best Man sleeps on a wax seal.", "radius": 5.0, "region": "rose"},
		},
		"waves": [["briarling", "briarling", "needler", "briarling"], ["mole", "needler", "briarling", "briarling"], ["needler", "needler", "briarling", "briarling", "mole"]],
		"swarm": "briarling",
		"guards": {"loot": {"kind": "needler", "name": "The Best Man", "size": 2.3, "hp": 1350.0}, "elite": {"kind": "pallbearer", "name": "Mr. Mortimer"},
			"ambush": {"kind": "briarling", "name": "Always the Bridesmaid", "size": 2.1, "hp": 560.0, "far": {"again": true, "damage": 16.0}}},
	},
	{
		"name": "The Spore Barracks", "boss": "morell", "elite": "sergeant", "solid": 0.28, "wet": 0.5, "wires": 0, "cocoons": 0, "watchers": 16,
		"key": "The General's Key", "gate": "the General's redoubt", "gate_opens": "Three seals. Somewhere ahead, a drum begins to roll",
		"boss_name": "General \"Iron-Spore\" Morell", "won": "The General is Discharged",
		"regions": ["parade", "powder", "bunks", "trench", "ward"],
		"places": {
			"start": {"name": "The Third Shaft", "tip": "Win 3 of its 5 wax seals to open the redoubt. Lie down when the light finds you.", "radius": 6.0, "region": "trench"},
			"boss": {"name": "The General's Redoubt", "tip": "General \"Iron-Spore\" Morell", "radius": 10.0, "region": "parade"},
			"ambush": {"name": "The Unknown Soldiers", "tip": "Mini-boss: Private Plot has a wax seal. His comrades come first.", "radius": 8.0, "region": "ward"},
			"colours": {"name": "The Colours", "tip": "For a wax seal: stand by the pole until your flag is up.", "radius": 10.0, "region": "parade"},
			"range": {"name": "The Proving Ground", "tip": "For a wax seal: lure the shells onto the iron dummies.", "radius": 10.0, "region": "powder"},
			"elite": {"name": "The Drill Yard", "tip": "Mini-boss: Sergeant Stumps has a wax seal. Thin his ranks first.", "radius": 8.0, "region": "bunks"},
			"loot": {"name": "The Quartermaster's Stores", "tip": "Take a relic. Mini-boss: The Quartermaster sleeps on a wax seal.", "radius": 5.0, "region": "powder"},
		},
		"waves": [["private", "private", "private", "private"], ["hog", "private", "mortar", "private"], ["mortar", "private", "private", "hog", "private"]],
		"swarm": "private",
		"guards": {"loot": {"kind": "hog", "name": "The Quartermaster", "size": 2.0, "hp": 1250.0, "far": {"damage": 31.0}}, "elite": {"kind": "sergeant", "name": "Sergeant Stumps"},
			"ambush": {"kind": "private", "name": "Private Plot", "size": 1.8, "hp": 800.0, "far": {"windup": 0.6, "damage": 23.0}}},
	},
	{
		"name": "The Heap", "boss": "count", "elite": "butler", "solid": 0.3, "wet": 0.48, "wires": 0, "cocoons": 0, "watchers": 0,
		"key": "The Count's Key", "gate": "the Count's court", "gate_opens": "Three seals. Somewhere below, a dinner bell rings",
		"boss_name": "Count Compost, Lord of the Heap", "won": "The Count is Compost. Again.",
		"regions": ["parlour", "cutlery", "peel", "clocks", "court"],
		"places": {
			"start": {"name": "The Last Shaft", "tip": "Win 3 of its 5 wax seals to open the Count's court. Mulch left lying gets up.", "radius": 6.0, "region": "peel"},
			"boss": {"name": "The Count's Court", "tip": "Count Compost, Lord of the Heap", "radius": 10.0, "region": "court"},
			"ambush": {"name": "The Waiting List", "tip": "Mini-boss: Sunday Best has a wax seal. The others come first.", "radius": 8.0, "region": "court"},
			"banquet": {"name": "The Dinner Party", "tip": "For a wax seal: clear every plate. Play dead when the host looks up.", "radius": 9.0, "region": "parlour"},
			"pendulum": {"name": "The Grandfather Clock", "tip": "For a wax seal: hit all four weights before the clock strikes.", "radius": 10.0, "region": "clocks"},
			"elite": {"name": "The Servants' Hall", "tip": "Mini-boss: Mr. Grimsby has a wax seal. Strike while he bows.", "radius": 8.0, "region": "cutlery"},
			"loot": {"name": "The Lost Property", "tip": "Take a relic. Mini-boss: The Good China sleeps on a wax seal.", "radius": 5.0, "region": "peel"},
		},
		"waves": [["heapling", "heapling", "tailcoat", "heapling"], ["teapot", "tailcoat", "heapling", "heapling"], ["teapot", "tailcoat", "heapling", "tailcoat", "heapling"]],
		"swarm": "heapling",
		"guards": {"loot": {"kind": "teapot", "name": "The Good China", "size": 2.5, "hp": 1800.0}, "elite": {"kind": "butler", "name": "Mr. Grimsby"},
			"ambush": {"kind": "tailcoat", "name": "Sunday Best", "size": 1.7, "hp": 850.0, "far": {"damage": 21.0}}},
	},
]
## Which vermin roam where. t turnip, g grub, p puffer, w wasp, b briarling, n needler, k bone mole, s private, r mortar,
## h truffle hog, e heapling, q teapot, v tailcoat; more letters, more of them.
const PACKS := {"litter": "tttw", "fungal": "ppgt", "garden": "ttww", "roots": "ggwt", "grave": "gpww",
	"briar": "bbbn", "veil": "bbnp", "bones": "kkbn", "crypt": "kpnb", "rose": "bbnn",
	"parade": "sssr", "powder": "rspp", "bunks": "sssh", "trench": "hhsr", "ward": "sphr",
	"parlour": "qqev", "cutlery": "vveq", "peel": "eeeq", "clocks": "vvqe", "court": "eqve"}

## attack: lunge = rush at you; slam = hit all around; spit = lob a spore cloud; needle = shoot a thorn; charge = rush until it meets a wall;
## mortar = lob a shell from afar; tea = pour a scalding line. `again`: turns round and rushes once more if it missed. `beat`: only starts a blow on the drum, this many seconds apart.
const ENEMIES := {
	"turnip": {"hp": 70.0, "speed": 160.0, "radius": 17.0, "damage": 22.0, "reach": 24.0, "windup": 0.5, "start": 150.0,
		"attack": "lunge", "rush": 760.0, "rush_time": 0.24, "steady": 1.0, "sighted": true, "sense": 430.0, "mulch": 15.0, "family": "bloom"},
	"grub": {"hp": 130.0, "speed": 85.0, "radius": 25.0, "damage": 32.0, "reach": 62.0, "windup": 0.6, "start": 50.0,
		"attack": "slam", "steady": 0.15, "sighted": false, "sense": 360.0, "mulch": 25.0, "family": "burrow"},
	"puffer": {"hp": 85.0, "speed": 95.0, "radius": 20.0, "damage": 12.0, "reach": 70.0, "windup": 0.7, "start": 330.0,
		"attack": "spit", "steady": 0.7, "sighted": true, "sense": 460.0, "mulch": 20.0, "family": "rotten"},
	"wasp": {"hp": 30.0, "speed": 220.0, "radius": 13.0, "damage": 15.0, "reach": 20.0, "windup": 0.35, "start": 130.0,
		"attack": "lunge", "rush": 860.0, "rush_time": 0.2, "steady": 1.5, "sighted": true, "sense": 480.0, "mulch": 10.0, "family": "burrow"},
	"beetle": {"hp": 560.0, "speed": 110.0, "radius": 36.0, "damage": 38.0, "reach": 40.0, "windup": 0.8, "start": 420.0,
		"attack": "charge", "rush": 640.0, "rush_time": 1.6, "steady": 0.05, "sighted": true, "sense": 560.0, "mulch": 50.0, "family": "burrow"},
	"duke": {"hp": 5500.0, "speed": 145.0, "radius": 46.0, "damage": 40.0, "reach": 62.0, "windup": 0.8, "start": 0.0,
		"attack": "charge", "rush": 780.0, "rush_time": 1.1, "steady": 0.0, "sighted": true, "sense": 2000.0, "mulch": 60.0, "family": "bloom"},
	"briarling": {"hp": 50.0, "speed": 215.0, "radius": 15.0, "damage": 20.0, "reach": 22.0, "windup": 0.4, "start": 140.0,
		"attack": "lunge", "rush": 820.0, "rush_time": 0.22, "steady": 1.2, "sighted": true, "sense": 460.0, "mulch": 12.0, "family": "bloom"},
	"needler": {"hp": 100.0, "speed": 90.0, "radius": 19.0, "damage": 24.0, "reach": 30.0, "windup": 0.75, "start": 400.0,
		"attack": "needle", "steady": 0.7, "sighted": true, "sense": 520.0, "mulch": 20.0, "family": "rotten"},
	"mole": {"hp": 150.0, "speed": 175.0, "radius": 24.0, "damage": 38.0, "reach": 72.0, "windup": 0.65, "start": 46.0,
		"attack": "slam", "steady": 0.2, "sighted": false, "burrows": true, "sense": 420.0, "mulch": 25.0, "family": "burrow"},
	"pallbearer": {"hp": 850.0, "speed": 95.0, "radius": 34.0, "damage": 34.0, "reach": 100.0, "windup": 0.85, "start": 85.0,
		"attack": "slam", "steady": 0.05, "sighted": true, "sense": 560.0, "mulch": 50.0, "family": "rotten"},
	"widow": {"hp": 10000.0, "speed": 175.0, "radius": 42.0, "damage": 66.0, "reach": 90.0, "windup": 0.6, "start": 0.0,
		"attack": "slam", "steady": 0.0, "sighted": true, "sense": 2000.0, "mulch": 60.0, "family": "bloom"},
	"private": {"hp": 75.0, "speed": 180.0, "radius": 16.0, "damage": 29.0, "reach": 22.0, "windup": 0.45, "start": 185.0,
		"attack": "lunge", "rush": 860.0, "rush_time": 0.25, "beat": 1.7, "steady": 0.9, "sighted": true, "sense": 480.0, "mulch": 14.0, "family": "bloom"},
	"mortar": {"hp": 115.0, "speed": 80.0, "radius": 23.0, "damage": 31.0, "reach": 78.0, "windup": 0.6, "start": 560.0,
		"attack": "mortar", "steady": 0.3, "sighted": true, "sense": 560.0, "mulch": 22.0, "family": "rotten"},
	"hog": {"hp": 170.0, "speed": 150.0, "radius": 24.0, "damage": 40.0, "reach": 32.0, "windup": 0.65, "start": 330.0,
		"attack": "charge", "rush": 690.0, "rush_time": 0.95, "steady": 0.3, "sighted": false, "sense": 440.0, "mulch": 26.0, "family": "burrow"},
	"sergeant": {"hp": 680.0, "speed": 115.0, "radius": 32.0, "damage": 32.0, "reach": 92.0, "windup": 0.8, "start": 70.0,
		"attack": "slam", "steady": 0.05, "sighted": true, "sense": 560.0, "mulch": 50.0, "family": "bloom"},
	"morell": {"hp": 12000.0, "speed": 135.0, "radius": 46.0, "damage": 38.0, "reach": 125.0, "windup": 0.7, "start": 0.0,
		"attack": "horn", "steady": 0.0, "sighted": true, "sense": 2000.0, "mulch": 60.0, "family": "rotten"},
	"heapling": {"hp": 60.0, "speed": 195.0, "radius": 14.0, "damage": 23.0, "reach": 20.0, "windup": 0.4, "start": 135.0,
		"attack": "lunge", "rush": 800.0, "rush_time": 0.21, "steady": 1.3, "sighted": true, "sense": 440.0, "mulch": 10.0, "family": "rotten"},
	"teapot": {"hp": 130.0, "speed": 100.0, "radius": 20.0, "damage": 25.0, "reach": 58.0, "windup": 0.75, "start": 380.0,
		"attack": "tea", "steady": 0.6, "sighted": true, "sense": 500.0, "mulch": 20.0, "family": "bloom"},
	"tailcoat": {"hp": 105.0, "speed": 185.0, "radius": 19.0, "damage": 27.0, "reach": 27.0, "windup": 0.5, "start": 290.0,
		"attack": "lunge", "rush": 720.0, "rush_time": 0.52, "again": true, "steady": 0.9, "sighted": false, "sense": 440.0, "mulch": 18.0, "family": "burrow"},
	"butler": {"hp": 1400.0, "speed": 120.0, "radius": 26.0, "damage": 36.0, "reach": 95.0, "windup": 0.85, "start": 380.0,
		"attack": "slam", "steady": 0.05, "sighted": true, "sense": 560.0, "mulch": 50.0, "family": "rotten"},
	"count": {"hp": 15000.0, "speed": 140.0, "radius": 48.0, "damage": 46.0, "reach": 118.0, "windup": 0.8, "start": 0.0,
		"attack": "slam", "steady": 0.0, "sighted": true, "sense": 2000.0, "mulch": 60.0, "family": "rotten"},
}


## What a growth does at a tier.
static func does(id: String, tier: int) -> String:
	return MUTATIONS[id].text if tier < 2 else MUTATIONS[id].more[tier - 2]


## How many places there is something for.
static func places() -> int:
	return PLACES.keys().filter(func(place): return MUTATIONS.values().any(func(growth): return growth.place == place)).size()
