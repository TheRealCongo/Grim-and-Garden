extends RefCounted
## Names, texts and numbers for mutations, relics and enemies.

const FAMILY_COLORS := {"rotten": Color("8fae3c"), "bloom": Color("b05cc0"), "burrow": Color("d8c080")}

## Each grows three times: `text` is what it does at first, `more` what it does after the second and the third time, each in full and with the numbers of the code (before the general bonus). Nobody can picture a pixel, so distances are in shovel lengths: 1 is as far as the Shovel hits. tests/test_rules.gd measures them. There is one growth to each `place`.
const MUTATIONS := {
	"spore_burst": {"family": "rotten", "place": "back", "name": "Spore Burst", "text": "kills leave a cloud 1.7 shovel lengths wide that does 26 damage a second to vermin", "more": ["kills leave a cloud 2.3 shovel lengths wide that does 39 damage a second to vermin", "kills leave a cloud 2.9 shovel lengths wide that does 52 damage a second to vermin"]},
	"festering": {"family": "rotten", "place": "shovel", "name": "Festering Shovel", "text": "shovel hits poison for 45% of their damage, and 8 a second for 3 s", "more": ["shovel hits poison for 80% of their damage, and 14 a second for 3 s", "shovel hits poison for 115% of their damage, and 20 a second for 6 s"]},
	"comfy_rot": {"family": "rotten", "place": "belly", "name": "Comfortable Rot", "text": "gas from 100 mulch: 9 damage a second within 1.3 shovel lengths, never slows", "more": ["gas from 100 mulch: 16 damage a second within 1.6 shovel lengths, never slows", "gas from 100 mulch: 27 damage a second within 2.1 shovel lengths, never slows"]},
	"mold": {"family": "rotten", "place": "belly", "name": "Stubborn Mold", "text": "survive one killing blow, with 35 health", "more": ["survive two killing blows, with 35 health each time", "survive three killing blows, with 56 health each time"]},
	"thorns": {"family": "bloom", "place": "shoulders", "name": "Thorns", "text": "attackers take 22 damage, and so does whoever touches your corpse", "more": ["attackers take 44 damage, and so does whoever touches your corpse", "attackers take 66 damage, and so does whoever touches your corpse"]},
	"pumpkin": {"family": "bloom", "place": "shoulders", "name": "Pumpkin Wake", "text": "you explode when you get up: 60 damage within 1.2 shovel lengths", "more": ["you explode when you get up: 100 damage within 1.5 shovel lengths", "you explode when you get up: 150 damage within 1.8 shovel lengths"]},
	"roots": {"family": "bloom", "place": "feet", "name": "Deep Roots", "text": "composting heals 50% more", "more": ["composting heals 80% more", "composting heals 120% more"]},
	"sap": {"family": "bloom", "place": "spray", "name": "Pressurised Sap", "text": "spray reaches 35% further, does 60% more damage and costs 30% less mulch", "more": ["spray reaches 50% further, does 100% more damage and costs 50% less mulch", "spray reaches 65% further, does 150% more damage and costs 65% less mulch"]},
	"paws": {"family": "burrow", "place": "spray", "name": "Mole Paws", "text": "dash is ready again after 0.48 s, not 0.8", "more": ["dash is ready again after 0.4 s, not 0.8", "dash is ready again after 0.26 s, not 0.8"]},
	"tunnel": {"family": "burrow", "place": "head", "name": "Tunnel Dash", "text": "dashing through vermin does 28 damage", "more": ["dashing through vermin does 50 damage", "dashing through vermin does 84 damage and slows them. All but bosses lose their attack"]},
	"claw": {"family": "burrow", "place": "shovel", "name": "Second Claw", "text": "you swing 39% faster", "more": ["you swing 67% faster", "you swing 100% faster"]},
	"worm": {"family": "burrow", "place": "head", "name": "Worm Sense", "text": "cracked walls glow, and show on your map", "more": ["your map shows cracked walls, mulch and moles", "your map shows cracked walls, mulch and moles. Worms bring mulch to your corpse"]},
}

const PLACES := {"head": "On the head", "shoulders": "On the shoulders", "back": "On the back", "belly": "On the belly", "shovel": "On the shovel hand", "spray": "On the spray hand", "coat": "On the coat", "feet": "On the feet"}

const RELICS := {
	"nail": {"name": "Coffin Nail", "text": "+25% shovel damage"},
	"spats": {"name": "Spat Boots", "text": "after a dash you run half as fast again for 1.5 s"},
	"pack": {"name": "Deep Pockets", "text": "the jar holds 40 more and is never overfull. Look dead, and those 40 heal at once"},
	"locket": {"name": "Mourner's Locket", "text": "a kill heals 2. Each one within 3 s of the last heals 2 more, up to 10"},
	"pallor": {"name": "Pallor Powder", "text": "you look dead twice as fast, and the first blow on your corpse gives nothing away"},
	"gloves": {"name": "Digger's Gloves", "text": "scoop from further, without slowing"},
	"salts": {"name": "Smelling Salts", "text": "get up at once, or dash straight out of being dead: that dash is always ready"},
	"jar_lid": {"name": "Pickled Heart", "text": "+30 health, and healed now"},
	"button": {"name": "Lucky Button", "text": "pots always hold something good, and burst at the vermin beside them"},
	"wick": {"name": "Trimmed Wick", "text": "your light reaches further: you see more of the land"},
	"truffle": {"name": "Truffle Shuffle", "text": "each dash plants a truffle that bursts and dazes"},
	"weeds": {"name": "Widow's Weeds", "text": "half a second of spray turns vermin brittle: +60% shovel damage"},
	"gourd": {"name": "Gourd Grenade", "text": "throw one every 7 s (Q, or Y on a pad): it bursts, stuns, and knocks the General's cap off"},
	"dandelion": {"name": "The Golden Dandelion", "text": "die once as a seed: reach soil in 10 s to resprout"},
}

## Growths and relics that do something extra together. A growth joins in from its second tier.
const SYNERGIES := {
	"fermented": {"needs": ["festering", "sap"], "name": "Fermented Sap", "text": "your spray poisons just like your shovel, and poison does half as much again to the wet"},
	"rooted": {"needs": ["roots", "tunnel"], "name": "Rooted Burrow", "text": "lying still, not even blind vermin find you"},
	"fungal_cap": {"needs": ["spore_burst", "pumpkin"], "name": "Fungal Cap", "text": "getting up leaves a cloud that does 80 damage a second"},
	"moles": {"needs": ["gourd", "roots", "tunnel"], "name": "Skeleton Crew", "text": "each gourd wakes two bone moles that fight for you"},
	"splinter": {"needs": ["truffle", "spore_burst"], "name": "Splinter Truffles", "text": "truffles burst wider and leave a cloud that does 80 damage a second"},
}

const CURSED := {
	"tooth": {"name": "The Red Tooth", "text": "+60% shovel damage, but -35 health"},
	"hourglass": {"name": "The Empty Hourglass", "text": "vermin do everything a quarter slower, you walk and swing a tenth slower"},
	"glutton": {"name": "The Glutton's Spoon", "text": "double mulch, but it heals half: you lie twice as long, and grow twice as fast"},
	"candle": {"name": "The Black Candle", "text": "half a second of spray sets vermin on fire for 30 damage a second, and one beside them. But you see less"},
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
