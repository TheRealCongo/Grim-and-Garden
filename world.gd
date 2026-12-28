extends Node2D
## One run through the Loam: places what the level asks for and runs loot, secrets, mini dungeons and hazards.

const Beside := preload("res://beside.gd")
const Player := preload("res://player.gd")
const Enemy := preload("res://enemy.gd")
const Duke := preload("res://boss.gd")
const Widow := preload("res://widow.gd")
const Morell := preload("res://morell.gd")
const Count := preload("res://count.gd")
const Butler := preload("res://butler.gd")
const Heap := preload("res://heap.gd")
const Level := preload("res://level.gd")
const Content := preload("res://content.gd")
const Progress := preload("res://progress.gd")
const Gerald := preload("res://gerald.gd")
const Perkins := preload("res://perkins.gd")
const Visits := preload("res://visits.gd")
const Ledger := preload("res://ledger.gd")
const Fights := preload("res://fights.gd")
const Pages := preload("res://pages.gd")
const Portraits := preload("res://portraits.gd")
const Sound := preload("res://sound.gd")
const Scouts := preload("res://scouts.gd")
const Sprouts := preload("res://sprouts.gd")
const Pairs := preload("res://pairs.gd")
const Daily := preload("res://daily.gd")
const Seeds := preload("res://seeds.gd")
const Rescue := preload("res://rescue.gd")
const Keys := preload("res://keys.gd")
const Settings := preload("res://ui/settings.gd")
const Tools := preload("res://tools.gd")
const Words := preload("res://words.gd")
const Dungeon := preload("res://dungeon.gd")
const DungeonLevel := preload("res://dungeon_level.gd")
const HouseLevel := preload("res://house_level.gd")

const Champion := preload("res://champion.gd")
const BOSSES := {"duke": Duke, "widow": Widow, "morell": Morell, "count": Count}
const KIND_OF := {"t": "turnip", "g": "grub", "p": "puffer", "w": "wasp", "b": "briarling", "n": "needler", "k": "mole",
	"s": "private", "r": "mortar", "h": "hog", "e": "heapling", "q": "teapot", "v": "tailcoat"}
const TILE := Level.TILE
const REACH := 62.0  # how close you must stand to use something
const JAR_HEAL := 35.0
const PLANT_MULCH := 10.0
const POT_REACH := 90.0  # with the Lucky Button pots burst
const POT_DAMAGE := 40.0
const THORN_MULCH := 25.0
const THORN_BLOOD := 20.0
const THREATS := ["Vermin are tougher, and have learned a new trick", "Tougher again. Some have overgrown", "They are as far gone as you are"]
const SEALS_NEEDED := 3  # out of the four landmarks that hold one

const DART_SPEED := 360.0
const DART_RADIUS := 10.0
const ARM := 0.6  # of a floor: no blow lands across more than that
const DRAG := 0.75  # the Empty Hourglass
const BATTED := 3.0  # a thorn you hit back flies faster and does this much more damage
const GOURD_FLIGHT := 0.5
const GOURD_REACH := 120.0
const GOURD_DAMAGE := 65.0
const ALLY_TIME := 9.0
const ALLY_SPEED := 240.0
const LOOM_CYCLE := 4.5
const LOOM_WARN := 0.6
const LOOM_DAMAGE := 18.0
const GUN_DAMAGE := 24.0  # each shell on the Proving Ground
const WIRE_SNARE := 0.9
const WIRE_DAMAGE := 8.0
const COCOON_FUSE := 0.55
const COCOON_REACH := 115.0
const COCOON_DAMAGE := 70.0  # to vermin; you take a quarter
const NURSERY_WAKE := 250.0  # this close to the middle, or one burst cradle, and all of them begin to rock
const NURSERY_FIRST := 1.6
const NURSERY_NEXT := 1.5

const SPORE_SPEED := 0.7  # of a thorn's: bouncing spores are slower, but they stay
const SPORE_TIME := 4.5
const SHELL_TIME := 1.3  # a pumpkin shell's flight
const SHELL_HARM := 40.0  # to vermin it lands on
const SHELL_DAZE := 2.4
const BAT_REACH := 340.0
const BEAM_REACH := 330.0
const BEAM_ARC := deg_to_rad(40.0)
const BEAM_TURN := 0.6
const BEAM_NOTICE := 0.5  # this long in the light, standing, raises the alarm
const BEAM_OUT := 7.0
const ALARM_DAMAGE := 20.0
const FLAG_REACH := 130.0
const FLAG_TIME := 14.0
const RAKE_SPEED := 620.0
const HORN_CLEARS := 5.0  # clouds go so much faster while Old Wheezer breathes them in
const PUFF_TIME := 0.9
const BAT_NEAR := 40.0  # a shell that comes down this close to him can be batted wherever he aims
const FRONT_LATE := 0.45  # the Starched Front meets a shell in the last moments of its flight, as the Shovel does
const POST_FAN := 0.22  # radians: with Return to Sender two more thorns fly beside the batted one
const POST_APART := 150.0  # and two more shells land so far left and right: far enough that one vermin gets only one of them
const LURED := 3.0  # seconds a bell or a coat is more interesting than he is
const BELL_REACH := 500.0
const COAT_REACH := 420.0
const SHELL_ON := 190.0  # with Flat Side a batted shell hops on so far
const TEA_TIME := 4.0  # a puddle of tea stays hot

const PEACE_TIME := 3.0  # after a boss, before the floor cracks open. Then it waits until you look into it
const ABYSS_OPEN := 0.95  # so long it takes to open
const ABYSS := Vector2(205.0, 46.0)  # how far it reaches from its middle, on the screen
const ABYSS_STAND := 1.34  # this many tiles towards the bottom of the screen, on both axes, you stand while you look into it
const LOOK_TIME := 1.7  # you look, and it looks like a hand
const GRAB_TIME := LOOK_TIME + 3.15  # from the look until you are gone
const GRAB_SKIP := 1.3  # after this much of it you may skip the rest
const CAPTION_TIME := 4.6  # what a boss says to you can be read this long
const FAREWELL_SKIP := 0.5  # the same for the end of the last boss
const FAREWELL_TIME := 5.6  # the end of the last boss, until the picture is all sun
const Strength := preload("res://strength.gd")
const FALL_HP := 0.5  # you land in the next strata with at least this share of your health

const GEYSER_CYCLE := 2.6
const GEYSER_ON := 0.7
const GEYSER_WARN := 0.5
const GEYSER_DAMAGE := 16.0

const EYE_CYCLE := 5.2
const EYE_WARN := 1.0
const EYE_OPEN := 1.2
const EYE_DAMAGE := 14.0

## What you hear when you reach for a relic that is still held.
const BOUND := {
	"loom": "Threads hold it fast. Bat the thorns back at the stones.",
	"nursery": "Silk holds it fast until the last cradle is empty.",
	"colours": "Not under their flag. Stand by the pole until yours is up.",
	"range": "Chained to the iron dummies. Only a shell can break them.",
	"banquet": "Not before you have finished. Clear every plate.",
	"pendulum": "Locked in the clock. Hit all four weights before it strikes.",
}

## Levels inside a level, behind a door in one: what stands on the display when you come in.
const DUNGEONS := {
	"night": ["The Night Shift", "They dig from nine to five. It is always nine.", "Staff only"],
	"weigh_house": ["The Weigh House", "In the end, everybody is weighed. You are early.", "Kindly stand on the plate"],
	"dampley_hall": ["Dampley Hall", "Tradesmen use the back door. This is the back door.", "Nobody answers. It is open"],
}
const RULES := {"weigh_house": "res://weigh_house.gd", "dampley_hall": "res://dampley_hall.gd"}  # the cave's are dungeon.gd, and theirs build on it
const DIGGERS := {"night": ["mole", "delve"], "weigh_house": ["suet", "suet_thin"], "dampley_hall": ["dampley", "tailcoat"]}  # who comes out of nowhere there: they are read in as soon as the door hangs
const DUNGEON_SHARE := 0.4  # so often a world that can have a dungeon has one
const GATE_WARNS := 13.0 * TILE  # so near the open gate he hears that he still has a key
const KEY_LATER := 2.4  # seconds: first the word about the wax seal, then the one about the key
const CROSS_SHUT := 1.0  # seconds from the door until all is dark: then you are on the other side
const CROSS_TIME := 2.5  # until you can move again
const CROSS_SKIP := 0.3  # after so much of it you may skip the rest
const CROSS_GRACE := 1.5  # nothing hurts you for so long afterwards
## What belongs to the ground you stand on, and not to you or to the run. All of it is set aside while you are somewhere else, and lies
## there as you left it; and what it is over there to begin with. A list begins empty.
const LAND := {"level": null, "dungeon": null, "enemies": [], "boss": null, "fight": null, "piles": [], "pots": [], "plants": [], "things": [], "geysers": [],
	"blasts": [], "clouds": [], "truffles": [], "bell": {}, "coats": [], "darts": [], "wires": [], "cocoons": [], "gourds": [], "allies": [], "looms": [],
	"watchers": [], "targets": [], "flag": 0.0, "soil": Vector2.ZERO, "asking": {}, "heap": null, "gerald": null, "pairs": null, "sprouts": null,
	"scouts": null, "rescue": null, "left_over": [], "abyss": Vector2.INF, "gape": 0.0, "peered": false, "remains": {}, "here": -1, "region": "",
	"regions_seen": [], "ambush_wave": 0, "_eye_struck": false, "_last_tile": Vector2i(-1, -1), "_next_region": "", "_region_steps": 0}

## Heirloom seeds for what you beat, in every strata the same: a mini-boss or a trial (their wax seal), a hollow, a boss. They are kept when you die.
const SEEDS := {"seal": 3, "hollow": 3, "boss": 12}
const SPARE := 40.0  # the mulch in a relic you have already

var progress := Progress.new()
var earned := 0  # seeds this run
var rng := RandomNumberGenerator.new()
var level: Level
var player: Player
var enemies: Array[Enemy] = []
var boss: Enemy = null
var strata := {}  # the entry of Content.STRATA this run is in
var piles: Array[Dictionary] = []    # {pos, amount, family}
var pots: Array[Vector2] = []
var plants: Array[Dictionary] = []   # {pos, family}: dig them up for mulch
var things: Array[Dictionary] = []   # {kind: relic / jar / page / portrait / tool / thorns, pos, ...}
var geysers: Array[Dictionary] = []  # {pos, phase}
var blasts: Array[Dictionary] = []   # {pos, radius, left, time, damage, cloud}
var clouds: Array[Dictionary] = []   # {pos, radius, left, dps, hurts}
var truffles: Array[Dictionary] = []  # {pos, left}
var bell := {}  # {pos, left}: the Safety Bell, while it rings
var coats: Array[Dictionary] = []  # {pos, left}: the Spare Coat, never more than one
var darts: Array[Dictionary] = []    # {pos, way, damage, left, owner}: thorns in the air; owner is the player once batted
var wires: Array[Dictionary] = []    # {a, b}
var cocoons: Array[Dictionary] = []  # {pos, fuse, hatch}: fuse runs once hit, hatch only for the Widow's own
var gourds: Array[Dictionary] = []   # {from, to, left}: in the air
var allies: Array[Dictionary] = []   # {pos, left, bite}: bone moles on your side, or with `turnip` a Volunteer
var looms: Array[Dictionary] = []    # {pos, phase, shot, quiet}: a stone, horn or gun; quiet once you hit it with its own thorn
var watchers: Array[Dictionary] = []  # {pos, turn, lit, out}: lantern caps; lit counts up while they see you, out while they are dark
var targets: Array[Vector2] = []     # iron dummies only a shell can break
var flag := 0.0  # how far your colours are up
var soil := Vector2.ZERO  # where a dandelion seed can resprout
var time := 0.0
var asking := {}  # a relic he wants with his belt full: which one goes back? See swap()
var trading := {}  # {growths, wares}: one of the first for one of the others? See trade() and ui/trade.gd
var daily := ""  # the date, if this is a Daily Grave
var seed_text := ""  # what this grave is dug from, see seeds.gd. "" in a Daily Grave, and where start() was given a number
var time_above := 0.0  # and the seconds it took to get this far down
var fight: Fights = null  # against the boss, from the moment he wakes. See fights.gd
var over := ""  # "", "won", "lost" or "descended": dragged below, and waiting for go_down() or go_home()
var heap: Heap = null  # the rules of the last strata, while you are in it
var gerald: Gerald = null
var pairs: Pairs = null  # what two things on him do together
var sprouts: Sprouts = null  # what has grown on him and flies or lies about
var scouts: Scouts = null  # what the boss sends after you
var rescue: Rescue = null  # who walks in on the last fight
var gerald_gave := false  # his present for this run
var gerald_hit := false  # in this run
var gerald_sulks := false  # he sits further away the next time
var left_over: Array[Dictionary] = []  # {pos, what}: beside the shaft, by how the last run ended. Only to be looked at.
var descent := 0.0  # runs down once a boss is beaten: first some peace, then it stands still at GRAB_TIME until you look, then the pull
var abyss := Vector2.INF  # the middle of the crack, once it is there
var gape := 0.0  # seconds since it began to open
var peered := false  # you have looked
var remains := {}  # {pos, boss}: the heap a beaten boss leaves; the last one's {size} too
var farewell := 0.0  # seconds of the last boss's end still to come; the run is won and booked from its first moment
var _won_at := 0.0
var shovel_win := false  # nothing but the shovel hurt that boss
var descended := 0  # how many strata this run has behind it
var shake := 0.0
var here := -1  # the landmark the player is in, or -1
var region := ""
static var _made := {}  # a land that is already dug, see prepare()
var regions_seen: Array[String] = []
var seals := 0
var banner := ""
var banner_tip := ""
var banner_left := 0.0
var caption := {}  # {who, text, left}: what a boss says, on a slip of paper
## How much the vermin have learned from you: one step for every three growths at their last tier.
var threat := 0
var ambush_wave := 0
var secrets_found := 0
var page_found := false  # a torn page in this run
var secrets_total := 0
var _eye_struck := false
var _last_tile := Vector2i(-1, -1)
var _next_region := ""
var _region_steps := 0
var _groups := 0
var dungeon: Dungeon = null  # the rules of the one you are in; null out in the world
var crossing := {}  # {to, age, from, door, done}: the step through a door
var _outside := {}  # LAND as you left it out there, and where you stood
var _inside := {}  # the same in there, once you have come out
var visit := {}  # what this time down there has cost so far, see visits.gd
var cellar := {}  # the dungeon of this world: {kind, place: of the mini-boss who has its key, key: he has it, won, done: nothing left in there, warned}, or {}
var deals := true  # only checks that hang doors of their own turn it off
var perkins := {}  # who follows him, once he has chosen him: {pos, way, does: "walks", "sweeps" or "waits", ...}, see perkins.gd
var _key_told := 0.0  # seconds until the word about the key
var _cave := {}  # {land, task}: the one behind the door, being dug while you are still on your way to it

@onready var actors: Node2D = $Actors
@onready var view: Node2D = $View
@onready var camera: Camera2D = $Camera


## Digs the land for the next run beside the game, on the title or while this one lies on the losing screen: most take a
## third of a second, but one in twenty is thrown away so often that it takes two. `below`: the seed of the grave that goes on
## down there; "" for a new grave, which has the seed that was typed, or a random one. Call it as often as you like.
static func prepare(the_strata: Dictionary, below := "") -> void:
	var asked := below if below != "" else Seeds.next
	if not is_prepared() or (not _made.is_empty() and _made.asked == asked and _made.land.strata == the_strata):
		return
	_drop_made()
	var land := Level.new()
	land.strata = the_strata
	land.with_portrait = Portraits.is_missing(the_strata.boss)
	var text := asked if asked != "" else Seeds.random()
	var dice := RandomNumberGenerator.new()
	dice.seed = Daily.dice(text, Content.STRATA.find(the_strata))
	land.dungeon = dungeon_of(the_strata, dice.state).get("kind", "")
	_made = {"land": land, "dice": dice, "asked": asked, "text": text, "task": Beside.begin(land.generate.bind(dice))}


## Which dungeon a world has, and which of its mini-bosses the key: {kind, holder}, or {}. `state`: that of its dice before it is dug. These
## are dice of their own, so that nothing else in that world is any different for it.
static func dungeon_of(the_strata: Dictionary, state: int) -> Dictionary:
	var own := RandomNumberGenerator.new()
	own.seed = hash([state, "dungeon"])
	var comes := own.randf() < DUNGEON_SHARE
	var holder: String = ["loot", "elite"][own.randi() % 2]
	return {"kind": the_strata.dungeon, "holder": holder} if comes and the_strata.has("dungeon") else {}


static func is_prepared() -> bool:
	return _made.is_empty() or Beside.is_done(_made.task)


## Returns what was made, once it is finished.
static func _drop_made() -> Dictionary:
	var made := _made
	_made = {}
	if not made.is_empty():
		Beside.wait(made.task)
	return made


func _ready() -> void:
	_add_inputs()
	progress.load_file()
	rng.randomize()
	start(-1 if daily == "" else Daily.dice(daily, 0))


## Builds a new grotto. The same number always gives the same one. Without one it is dug from `seed_text`: what was typed or a random one in a
## new grave, and the same one all the way down. `faller`: the undertaker who comes down from the last one.
func start(run_seed := -1, arena := false, faller: Player = null) -> void:
	if run_seed >= 0:
		rng.seed = run_seed
	_forget_aside()
	for child in actors.get_children():
		if child != faller:
			actors.remove_child(child)
			child.queue_free()
	for list: Array in [enemies, piles, pots, things, geysers, blasts, clouds, truffles, plants, regions_seen, darts, wires, cocoons, looms, gourds, allies, watchers, targets, coats]:
		list.clear()
	bell = {}
	boss = null
	fight = null
	time_above = time_above + time if faller != null else 0.0
	time = 0.0
	over = ""
	descent = 0.0
	abyss = Vector2.INF
	gape = 0.0
	peered = false
	farewell = 0.0
	remains = {}
	descended = descended + 1 if faller != null else 0
	shake = 0.0
	here = -1
	region = ""
	_next_region = ""
	_region_steps = 0
	seals = 0
	threat = threat if faller != null else 0
	earned = 0
	_last_tile = Vector2i(-1, -1)
	banner_left = 0.0
	caption = {}
	asking = {}
	trading = {}
	cellar = {}
	perkins = {}
	_key_told = 0.0
	ambush_wave = 0
	flag = 0.0
	secrets_found = 0
	_eye_struck = false
	progress.strata = clampi(progress.strata, 0, progress.open_strata() - 1)
	strata = Content.STRATA[progress.strata]
	var hangs := daily == "" and Portraits.is_missing(strata.boss)  # nothing in a Daily Grave comes home
	var made := _drop_made()
	if run_seed >= 0 or arena:
		seed_text = ""
	elif faller == null:
		seed_text = Seeds.next if Seeds.next != "" else made.text if made.get("asked") == "" else Seeds.random()
		Seeds.next = ""
	if seed_text != "":
		rng.seed = Daily.dice(seed_text, progress.strata)
	var below := dungeon_of(strata, rng.state) if deals and not arena else {}
	if not made.is_empty() and (made.text != seed_text or made.land.strata != strata or made.land.with_portrait != hangs or made.land.dungeon != below.get("kind", "")):
		made = {}
	level = Level.new() if made.is_empty() else made.land
	level.strata = strata
	level.with_portrait = hangs
	level.dungeon = below.get("kind", "")
	scouts = Scouts.new(self)
	sprouts = Sprouts.new(self)
	pairs = Pairs.new(self)
	heap = Heap.new(self) if strata.boss == "count" else null
	rescue = Rescue.new(self) if strata.boss == "count" else null
	if faller != null:
		player.let_go()
		player.dashed_from = Vector2.INF
		player.hp = maxf(player.hp, player.max_hp() * FALL_HP)
	else:
		player = Player.new()
		player.world = self
		player.equip(progress.carries("hand"), progress.carries("back"))
		player.hp = player.max_hp()
		player.refusals = int(player.bench("fussy"))
		actors.add_child(player)
		if progress.level("satchel") > 1:
			for family: String in player.pack:
				player.pack[family] = player.pack_max() / 4.0 / player.pack.size()
		player.tea = player.tea_max() * Strength.now.tea_start if player.worn.cost > 0.0 else 0.0
	if gerald != null:
		gerald.hush()
	left_over.clear()
	if arena:
		gerald = null
		level.make_arena()
		player.position = Vector2(level.size) * TILE / 2.0
	else:
		if made.is_empty():
			level.generate(rng)
		else:
			rng.state = made.dice.state  # as if it had been rolled here
		_lay_cellar(below)
		for mark in level.marks:
			_place(mark)
		if strata.boss == "duke" and level.evening.has_area() and daily == "" and not progress.owns("trowel"):
			things.append({"kind": "tool", "id": "trowel", "pos": level.clear_spot(level.evening)})
		page_found = page_found and faller != null
		if not level.portrait.is_empty():
			things.append({"kind": "portrait", "id": strata.boss, "pos": level.portrait.pos})
		if not page_found and daily == "":
			things.append_array([Pages.hide(level)].filter(func(page): return not page.is_empty()))
		gerald = Gerald.new(self, level.beside_the_trail(6.5 if gerald_sulks else 4.5), gerald_sulks)
		gerald_gave = gerald_gave and faller != null and descended != 3  # down there he has something else for you
		gerald_hit = gerald_hit and faller != null
		if faller == null:
			_leave_things()
		gerald_sulks = false
		if progress.level("keepsake") > 0 and faller == null:
			offer_relics(player.position + Vector2(-60, -60), Content.RELICS)
			for thing in things.slice(-2):
				thing.box = true
	if daily != "":
		Ledger.dug_daily(daily, "left", progress.strata + 1, 0, time_above)
	secrets_total = level.tiles.count(Level.CRACKED) - (0 if level.portrait.is_empty() else 1) + level.places.filter(func(place): return place.type == "nook").size()
	view.reset()
	camera.position = view.iso(player.position)


## What the last run left behind: flowers after a win, mushrooms on a death, worms where you gave up. Whoever has got you
## three times running has come to show his trophy, and the Count's hat lies with Gerald after his end.
func _leave_things() -> void:
	var outfit := Ledger.dressed_for()
	if outfit != "":
		player.tell("%s. The Ledger has a word about it." % Ledger.SETS[outfit].name)
	if Ledger.last.is_empty():
		return
	var spots := _beside_the_shaft()
	var again: bool = Ledger.last.result == "lost" and Ledger.killer_again >= 3 and Ledger.last.by == Ledger.killer and Content.ENEMIES.has(Ledger.killer) and not BOSSES.has(Ledger.killer) and Ledger.killer not in ["delve", "suet", "dampley"]  # those of the dungeons stay where they live
	if again and not spots.is_empty():
		left_over.append({"pos": spots.pop_back(), "what": "trophy", "kind": Ledger.killer})
	for at: Vector2 in spots.slice(0, 3):
		left_over.append({"pos": at, "what": {"won": "sprout_bloom", "lost": "sprout_rotten", "gave_up": "sprout_burrow"}[Ledger.last.result]})
	if Ledger.last.result == "won" and Ledger.last.by == "count":
		left_over.append({"pos": level.slide(gerald.pos, Vector2(46, -14), 8.0), "what": "count_hat"})


## Free places round the start, off the trail and out of everybody's way.
func _beside_the_shaft() -> Array[Vector2]:
	var spots: Array[Vector2] = []
	var middle: Vector2 = level.places[0].pos
	for i in 14:
		var at := middle + Vector2.from_angle(TAU * i * 5.0 / 14.0) * TILE * (2.6 + 0.5 * (i % 3))
		var tile := Level.tile_of(at)
		if level.blocked(at, 30.0) or at.distance_to(gerald.pos) < 120.0 or at.distance_to(player.position) < 90.0 \
				or level.trail.has(tile) or level.marks.any(func(mark): return mark.pos.distance_to(at) < 60.0) or spots.any(func(other): return other.distance_to(at) < 90.0):
			continue
		spots.append(at)
	return spots


func _place(mark: Dictionary) -> void:
	var at: Vector2 = mark.pos
	match mark.kind:
		"S": player.position = at
		"o": pots.append(at)
		"m": add_pile(at, 15.0, "bloom")
		"H": things.append({"kind": "jar", "pos": at})
		"C": offer_relics(at, Content.RELICS)
		"K": offer_relics(at, Content.RELICS, true)
		"X": offer_relics(at, Content.CURSED)
		"T": things.append({"kind": "thorns", "pos": at})
		"G": geysers.append({"pos": at, "phase": mark.ring * 0.31 * GEYSER_CYCLE})
		"P": plants.append({"pos": at, "family": Content.REGIONS[level.region_at(Level.tile_of(at))].family})
		"L": pass  # a light; the view sees to it
		"c": cocoons.append({"pos": at, "fuse": -1.0, "hatch": -1.0, "place": mark.place})
		"|": wires.append({"a": mark.ends[0], "b": mark.ends[1]})
		"Z": looms.append({"pos": at, "phase": mark.ring * 5 % 6 * LOOM_CYCLE / 6.0, "shot": true, "quiet": false})
		"W": watchers.append({"pos": at, "turn": _dice_at(at).randf() * TAU, "lit": 0.0, "out": 0.0})
		"V": targets.append(at)
		"Y": heap.tables.append({"pos": at, "eaten": 0.0})
		"Q": heap.pendulums.append({"a": mark.ends[0], "b": mark.ends[1], "phase": mark.ring * 0.25, "place": mark.place})
		"U": heap.weights.append({"pos": at, "wound": false})
		"B": spawn_guard("elite", at, mark.place)
		"M": spawn_guard("loot", level.slide(at, Vector2.ZERO, 24.0), mark.place).asleep = true
		"D": spawn(strata.boss, at).home_place = mark.place
		"$": _place_secret(at)
		"A", "E": pass
		_: spawn(KIND_OF[mark.kind], at).home_place = mark.place


## One find behind a crack. There are two to a room, but never two offers of relics.
func _place_secret(at: Vector2) -> void:
	var thrown := _dice_at(at)
	var find := thrown.randi_range(0, 3)
	if find == 0 and things.any(func(thing): return thing.kind == "relic" and thing.pos.distance_to(at) < 4.0 * TILE):
		find = 1
	match find:
		0: offer_relics(at, Content.RELICS)
		1: things.append({"kind": "jar", "pos": at})
		_: add_pile(at, 40.0, ["rotten", "bloom", "burrow"][thrown.randi_range(0, 2)])


## The dice for what is on offer. In a Daily Grave and wherever there is a seed each offer has its own, so that whoever has done the same is
## offered the same.
func dice(offer: String) -> RandomNumberGenerator:
	if daily + seed_text == "":
		return rng
	var own := RandomNumberGenerator.new()
	own.seed = (daily + seed_text + "/" + offer).hash()
	return own


## And for what else is only rolled while a world is laid out. Under a seed it may not depend on how strong the vermin before it had to be.
func _dice_at(at: Vector2) -> RandomNumberGenerator:
	return rng if seed_text == "" else dice("%d %s" % [progress.strata, Level.tile_of(at)])


## Two relics, of which you may take one, or with `both` the pair. `place`: whose they are, if not of the place where they lie.
func offer_relics(at: Vector2, pool: Dictionary, both := false, place := level.place_at(at)) -> void:
	var thrown := dice("relics %d %s" % [progress.strata, [place, pool == Content.CURSED] if place >= 0 else Level.tile_of(at)])
	var offered := things.filter(func(thing): return thing.kind == "relic" and (seed_text == "" or not thing.has("box"))).map(func(thing): return thing.id)
	var all := pool.keys()
	if seed_text != "":  # all of them in a row before any is left out, so that what he has already only changes its own turn
		for i in range(all.size() - 1, 0, -1):
			all.append(all.pop_at(thrown.randi() % (i + 1)))
	var choices := all.filter(func(id): return id not in player.relics and id not in offered)
	if choices.size() < 2:
		choices = all.filter(func(id): return id not in player.relics)
	if player.dandelion_used:  # it flies once a run, wherever it is now
		choices.erase("dandelion")
	if choices.is_empty():  # you own them all: a spare is worth mulch
		choices = all
	_groups += 1
	var spots := _side_by_side(at)
	for spot in spots:
		if choices.is_empty():
			break
		_groups += 1 if both else 0
		var id: String = choices.pop_front() if seed_text != "" else choices.pop_at(thrown.randi() % choices.size())
		things.append({"kind": "relic", "id": id, "pos": spot, "group": _groups, "cursed": pool == Content.CURSED, "place": level.place_at(at)})


## Two spots for two relics. Against a wall both would slide onto the same one, and nobody could reach for the lower.
func _side_by_side(at: Vector2) -> Array[Vector2]:
	var best: Array[Vector2] = [at, at]
	for turned: float in [0.0, 0.5, 0.25, -0.25]:
		var way := Vector2(40, 0).rotated(turned * PI)
		var two: Array[Vector2] = [level.slide(at, -way, 12.0), level.slide(at, way, 12.0)]
		if two[0].distance_to(two[1]) > best[0].distance_to(best[1]) + 8.0:
			best = two
	return best


func add_pile(at: Vector2, amount: float, family: String) -> void:
	piles.append({"pos": at, "amount": amount, "family": family})


## A mini-boss with a seal: the one that belongs to this kind of place.
func spawn_guard(type: String, at: Vector2, place: int) -> Enemy:
	var who: Dictionary = strata.guards[type]
	var enemy := spawn(who.kind, at, type != "elite")
	enemy.home_place = place
	if type == "elite":
		enemy.title = who.name
		enemy.seal = true
	else:
		enemy.crown(who)
	return enemy


func spawn(kind: String, at: Vector2, champion := false) -> Enemy:
	var enemy: Enemy = Champion.new() if champion else BOSSES[kind].new() if BOSSES.has(kind) else Butler.new() if kind == "butler" else Enemy.new()
	enemy.setup(kind, self)
	if not champion:  # that one does it itself, once it has its name
		enemy.harden(threat)
	enemy.position = at
	enemy.home = at
	enemies.append(enemy)
	actors.add_child(enemy)
	view.Model.fetch([kind])
	if BOSSES.has(kind):
		boss = enemy
	return enemy


func kill(enemy: Enemy) -> void:
	Sound.play(enemy.kind + ("_defeat" if enemy == boss else "_die"), enemy.position)
	enemies.erase(enemy)
	if dungeon != null:
		dungeon.fell(enemy)
	shake = maxf(shake, 5.0)
	if enemy.worth > 0.0:  # some come again and again, and are not to be farmed
		Ledger.add("slain_" + enemy.kind)
		add_pile(enemy.position, enemy.stats.mulch * enemy.worth, enemy.stats.family)
		player.mourn()
	if enemy.worth > 0.0 and player.grew("spore_burst"):
		clouds.append({"pos": enemy.position, "radius": player.by_tier("spore_burst", 0.0, 95.0, 125.0, 160.0), "left": 1.6, "dps": player.by_tier("spore_burst", 0.0, 26.0, 39.0, 52.0), "hurts": "vermin"})
	if enemy.kind == strata.elite:
		offer_relics(enemy.position, Content.RELICS, false, enemy.home_place)
	if enemy.seal:
		earn_seal()
		if not cellar.is_empty() and enemy.home_place == cellar.place:
			_give_key()
		if enemy.home_place >= 0 and level.places[enemy.home_place].type != "ambush":  # that one opens its gates first
			level.places[enemy.home_place].state = "done"
	enemy.queue_free()
	if enemy == boss:
		say(enemy.kind, Words.LAST[enemy.kind])
		caption.left = maxf(CAPTION_TIME, Words.ask_sound("say", "last_words_" + enemy.kind))
		earn_seeds("boss")
		if strata.boss not in progress.keys:
			progress.keys.append(strata.boss)
			Sound.play("key_taken")
		shovel_win = enemy.only_shovel
		end_fight("won")
		Visits.beaten(self)
		Ledger.won(strata.boss, progress.difficulty, time, shovel_win)
		if progress.strata + 1 >= Content.STRATA.size():
			_begin_farewell(enemy)
		elif over == "":
			_begin_descent(enemy)
		progress.save_file()


func finish(result: String) -> void:
	if descent > 0.0:  # the boss is beaten already: giving up only skips the rest of the way
		descent = 0.0
		over = "descended"
	elif over == "":
		if result == "lost":
			end_fight("lost", player.killer)
		over = result
		progress.runs += 1
		if result == "lost":
			progress.died()
		progress.save_file()


## "left": given up, or the game was closed. Whoever says so first is right.
func end_fight(result: String, by := "") -> void:
	Visits.end(self, result)
	if fight != null:
		fight.end(result, by)
		fight = null


## What a boss who is awake is about, "" for anybody else. Some let go of a thing before they are said to be at it.
func doing(kind: String) -> String:
	if boss == null or boss.kind != kind or not boss.awake:
		return ""
	return boss.mode if boss.mode != "rest" else boss.last_move


# ---------------------------------------------------------------- the way down

## The boss is a heap, the rest of the vermin crumbles, and nothing can hurt you any more.
func _begin_descent(fallen: Enemy) -> void:
	_clear_away(fallen)
	descent = PEACE_TIME + GRAB_TIME
	for thing in things:
		if thing.kind == "door":
			thing.open = false  # from here on it only goes further down
	shake = 12.0
	if level.places.size() > 1:
		level.places[1].state = "done"
		_shut(1, false)  # there may be something left out there
	player.tell("It is over. Take what is left, and catch your breath.")


## Whatever could still hurt or warn is gone at once.
func _clear_away(fallen: Enemy) -> void:
	remains = {"pos": fallen.position, "boss": fallen.kind}
	boss = null
	for enemy in enemies:
		add_pile(enemy.position, enemy.stats.mulch * enemy.worth, enemy.stats.family)
		enemy.hp = 0.0
		enemy.queue_free()
	for list: Array in [enemies, blasts, clouds, truffles, darts, cocoons, gourds, allies, watchers, coats]:
		list.clear()
	bell = {}
	if player.seed_left > 0.0:
		player.resprout()


## The last one sinks into his own heap, and the sun comes in. See view.gd (_draw_farewell).
func _begin_farewell(fallen: Enemy) -> void:
	finish("won")
	if over != "won":  # you were first
		boss = null
		return
	_won_at = time
	_clear_away(fallen)
	piles = piles.filter(func(pile): return pile.pos != fallen.position)  # he is that pile himself
	var swing := player.shovel_cooldown  # it is allowed to end
	player.let_go()
	player.shovel_cooldown = swing
	remains.size = fallen.size()
	farewell = FAREWELL_TIME
	shake = 14.0


func _run_farewell(delta: float) -> void:
	var was := FAREWELL_TIME - farewell
	farewell = maxf(farewell - delta, 0.0)
	time += delta  # the picture lives by this clock; the run's own time stopped with him
	player.shovel_cooldown = maxf(player.shovel_cooldown - delta, 0.0)
	player.grace_left = 0.0
	player.sore_left = 0.0
	for jerk: Array in [[1.5, 8.0], [1.9, 11.0], [2.3, 17.0], [3.1, 6.0]]:  # he sinks in three, then the hat lands: see view.gd
		if was < jerk[0] and was + delta >= jerk[0]:
			shake = jerk[1]
	if was > FAREWELL_SKIP and _skips():
		farewell = 0.0
	if farewell == 0.0:
		time = _won_at


func _run_descent(delta: float) -> void:
	if abyss != Vector2.INF:
		for jerk: Array in [[0.32, 12.0], [0.6, 15.0], [0.88, 20.0]]:  # it opens further: see view.gd
			if gape < jerk[0] and gape + delta >= jerk[0]:
				shake = jerk[1]
		gape += delta
	if not peered:
		descent = maxf(descent - delta, GRAB_TIME)
		if abyss != Vector2.INF:
			player.position = beside_abyss(player.position)
		elif descent == GRAB_TIME:
			_open_abyss()
		elif descent < GRAB_TIME + 1.2:
			shake = maxf(shake, 5.0)
		return
	var was := descent
	descent = maxf(descent - delta, 0.0)
	for jerk: Array in [[LOOK_TIME, 9.0], [LOOK_TIME + 2.08, 9.0]]:  # the hand comes up, and down you go
		if was > GRAB_TIME - jerk[0] and descent <= GRAB_TIME - jerk[0]:
			shake = jerk[1]
	if descent == 0.0 or descent < GRAB_TIME - GRAB_SKIP and _skips():
		descent = 0.0
		over = "descended"


## The floor breaks open near you, or near the heap if you have wandered off: on bare ground, with room around it for the hand.
func _open_abyss() -> void:
	var View := Player.View
	var heap: Vector2 = remains.get("pos", player.position)
	var from: Vector2 = View.iso(player.position if player.position.distance_to(heap) < 700.0 else heap)
	var up := Vector2(0, -View.iso(Vector2.ONE.rotated(-View.turn) * ABYSS_STAND * Level.TILE).y)
	var lamps: Array = level.marks.filter(func(mark): return mark.kind == "L").map(func(mark): return View.iso(mark.pos))
	var solid: Array = (pots + things.map(func(thing): return thing.pos) + geysers.map(func(geyser): return geyser.pos)).map(func(at): return View.iso(at))
	abyss = View.flat(from + up)
	for tries in 48:  # first where nothing at all is in the way, then where the heap only keeps its distance, then wherever there is ground
		var ring := tries % 16
		var clear := Vector2(-235, 165) if tries < 16 else Vector2(-195, 125)
		var found := false
		for i in 1 if ring == 0 else 16:
			var spot := from + Vector2.from_angle(TAU * i / 16.0) * Vector2(1.0, 0.6) * ring * 32.0  # where you would stand
			var gap: Vector2 = View.iso(heap) - spot
			if tries < 32 and absf(gap.x) < 345.0 and gap.y > clear.x and gap.y < clear.y:
				continue
			if tries < 32 and lamps.any(func(lamp): return absf(lamp.x - spot.x) < (270.0 if lamp.y < spot.y else 60.0) and lamp.y - spot.y > -130.0 and lamp.y - spot.y < 100.0):
				continue
			if solid.any(func(at): return ((at - spot - up) / (ABYSS * 1.25)).length() < 1.0):
				continue
			var room := [Vector2(-90, 60), Vector2(0, 60), Vector2(90, 60)]
			for x in [-240, -120, 0, 120, 240]:
				room.append_array([Vector2(x, -145), Vector2(x, -88), Vector2(x, -25)])
			if room.all(func(point): return level.tile_at(Level.tile_of(View.flat(spot + point))) == Level.FLOOR):
				abyss = View.flat(spot + up)
				found = true
				break
		if found:
			break
	for pile in piles:
		pile.pos = beside_abyss(pile.pos)
	gape = 0.0
	player.tell("The floor has opened. It can wait until you are ready.")


## Where somebody at `at` stands who cannot stand on nothing.
func beside_abyss(at: Vector2) -> Vector2:
	if abyss == Vector2.INF:
		return at
	var off: Vector2 = Player.View.iso(at) - Player.View.iso(abyss)
	var far := (off / ABYSS).length()
	if far >= 1.0:
		return at
	var beside: Vector2 = Player.View.flat(Player.View.iso(abyss) + (off / far if far > 0.01 else Vector2(0, ABYSS.y)))
	return at if level.blocked(beside, player.RADIUS) else beside


## You looked. It is not empty.
func _peer() -> void:
	peered = true
	player.let_go()
	player.tell("The abyss looks like a hand...")


## The hand has you: from here on the screen is its own.
func snatched() -> bool:
	return over == "descended" or peered and descent < GRAB_TIME - LOOK_TIME + 0.3


static func _skips() -> bool:
	return ["shovel", "dash", "use", "restart"].any(func(action): return Input.is_action_just_pressed(action))


## How far you have been pulled down: 0 while you are free, 1 when you are gone.
func pulled() -> float:
	return 1.0 if over == "descended" else 1.0 - minf(descent / GRAB_TIME, 1.0) if descent > 0.0 else 0.0


## Nothing can hurt you once the boss is beaten or the run is over, nor while everybody stares at Gerald.
func is_safe() -> bool:
	return over != "" or descent > 0.0 or not crossing.is_empty() or (rescue != null and rescue.spares())


## How fast vermin live, and what they throw. The Empty Hourglass slows it all.
func tempo() -> float:
	return DRAG if "hourglass" in player.relics else 1.0


## Nobody strikes across a height: from a gallery into the hall, through the railing. What is thrown or shot goes over it. Only the houses
## have floors.
func apart(a: Vector2, b: Vector2) -> bool:
	return dungeon != null and level.has_method("height_at") and absf(level.height_at(a) - level.height_at(b)) >= ARM


func held() -> bool:
	return rescue != null and rescue.holds()


# ---------------------------------------------------------------- a level inside the level

## The dungeon of this world, if the seed has given it one. Its door is locked, and one mini-boss has the key.
func _lay_cellar(below: Dictionary) -> void:
	var place := level.places.find_custom(func(one): return one.type == below.get("holder"))
	if place < 0 or level.door_at == Vector2.INF:
		return
	cellar = {"kind": below.kind, "place": place, "key": false, "won": false, "done": false, "warned": false}
	open_door(below.kind, level.door_at)


## Who has it.
func _key_holder() -> String:
	return strata.guards[level.places[cellar.place].type].name


func _give_key() -> void:
	cellar.key = true
	_key_told = KEY_LATER
	for thing in things:
		if thing.kind == "door":
			thing.open = true


func _tell_of_key(delta: float) -> void:
	if _key_told <= 0.0:
		return
	_key_told -= delta
	if _key_told <= 0.0:
		Sound.play("key_taken")
		announce("A key: " + DUNGEONS[cellar.kind][0], "Its door is on your map now. Going in is up to you.")


## What the slip at a door says.
func door_says(door: Dictionary) -> String:
	if door.to == "out":
		return "You may come down again"
	if door.open:
		return DUNGEONS[door.to][2] + "\nYou may come back out whenever you like"
	return "Locked. %s has the key" % _key_holder() if descent <= 0.0 else "Shut. Everything has sunk a little. It does not open any more"


## The big one in there is dead.
func big_one_fell() -> void:
	Ledger.add("dungeons_beaten")
	if not cellar.is_empty():
		cellar.won = true


## There is to be a door into a dungeon here. First the cave behind it is dug, beside the game.
## `again`: so many times none could be dug.
func open_door(kind: String, at: Vector2, again := 0) -> void:
	_drop_cave()
	var land: DungeonLevel = DungeonLevel.new() if kind == "night" else HouseLevel.new()
	land.kind = kind
	view.Model.fetch(DIGGERS[kind])
	land.strata = strata.duplicate()
	land.strata.regions = land.grounds()
	var dice_for: Array = [level.dug_from, kind, progress.strata]
	if again > 0:
		dice_for.append(again)
	_cave = {"land": land, "kind": kind, "at": at, "again": again, "task": Beside.begin(land.dig.bind(kind, hash(dice_for)))}


func is_digging() -> bool:
	return _cave.get("task", -1) >= 0


## It only stands there once the cave is finished. If none could be dug, there never was a door, and nobody hears of it; but where a mini-boss
## has a key to it, it is dug anew with other dice.
func _hang_door() -> void:
	if not is_digging() or not Beside.is_done(_cave.task):
		return
	Beside.wait(_cave.task)
	_cave.task = -1
	if _cave.land.found:
		things.append({"kind": "door", "pos": _cave.at, "to": _cave.kind, "open": cellar.is_empty() or cellar.key})
	elif not cellar.is_empty():
		open_door(_cave.kind, _cave.at, _cave.again + 1)
	else:
		_cave = {}


## The cave behind it, once it is finished.
func _drop_cave() -> DungeonLevel:
	var land: DungeonLevel = _cave.get("land")
	if is_digging():
		Beside.wait(_cave.task)
	_cave = {}
	return land


## Through the door into a dungeon. The first time it is dug and furnished; after that it is as you left it.
func enter(kind: String) -> void:
	var first := _inside.is_empty()
	var from: Vector2 = crossing.get("from", player.position)
	_outside = _set_aside(_inside)
	_outside.at = from
	_inside = {}
	player.let_go()
	player.dashed_from = Vector2.INF
	if first:
		scouts = Scouts.new(self)
		sprouts = Sprouts.new(self)
		pairs = Pairs.new(self)
		var cave := _drop_cave()
		level = cave
		things.append({"kind": "door", "pos": cave.door, "to": "out", "open": true})
	player.position = (level as DungeonLevel).start
	view.change_land(first)
	if first:
		dungeon = _rules_of(kind).new(self)
		dungeon.furnish()
	else:
		_harden_all()
		dungeon.back()
	perkins = {}  # he comes after him
	Visits.begin(self, kind)
	announce(DUNGEONS[kind][0], DUNGEONS[kind][1])


static func _rules_of(kind: String) -> Script:
	if not RULES.has(kind):
		return Dungeon
	return load(RULES[kind] if ResourceLoader.exists(RULES[kind]) else "res://tests/bare_house.gd")


## And out again, beside the door you came in by.
func leave() -> void:
	Visits.end(self, "came out")
	perkins = {}
	dungeon.left()
	_inside = _set_aside(_outside)
	player.let_go()
	player.dashed_from = Vector2.INF
	player.position = _outside.at
	_outside = {}
	_harden_all()
	view.change_land(false)
	banner_left = 0.0


## Puts everything in LAND away and lays out `other` instead, or what a new land begins with. Who lives here stops living until then.
func _set_aside(other: Dictionary) -> Dictionary:
	for enemy in enemies:
		actors.remove_child(enemy)
	var away := {}
	for what: String in LAND:
		var now = get(what)
		away[what] = now
		if other.has(what):
			set(what, other[what])
		elif now is Array:
			var fresh: Array = now.duplicate()  # it keeps its type
			fresh.clear()
			set(what, fresh)
		else:
			set(what, LAND[what].duplicate() if LAND[what] is Dictionary else LAND[what])
	for enemy in enemies:
		actors.add_child(enemy)
	return away


## You may have grown over there, and that was heard here too.
func _harden_all() -> void:
	for enemy in enemies:
		enemy.harden(threat)


func _forget_aside() -> void:
	if is_digging():
		_cave.land.unwanted = true
	_drop_cave()
	for away: Dictionary in [_outside, _inside]:
		for enemy in away.get("enemies", []):
			if is_instance_valid(enemy):
				enemy.free()
	_outside = {}
	_inside = {}
	dungeon = null
	visit = {}
	crossing = {}
	if is_instance_valid(actors):
		actors.process_mode = Node.PROCESS_MODE_INHERIT


func _notification(what: int) -> void:
	if what == NOTIFICATION_PREDELETE:
		_forget_aside()


## Nobody may be shaken off by going through a door.
func is_quiet() -> bool:
	return dungeon.is_quiet() if dungeon != null else enemies.all(func(enemy): return not enemy.alert or enemy.position.distance_to(player.position) > Scouts.QUIET)


func _cross(delta: float) -> void:
	var skips: bool = crossing.age > CROSS_SKIP and _skips()
	crossing.age += delta
	if not crossing.done:
		player.position = player.position.move_toward(crossing.door, 40.0 * delta)
		if crossing.age >= CROSS_SHUT or skips:
			crossing.age = CROSS_SHUT
			crossing.done = true
			if crossing.to == "out":
				leave()
			else:
				enter(crossing.to)
	elif crossing.age >= CROSS_TIME or skips:
		crossing = {}
		actors.process_mode = Node.PROCESS_MODE_INHERIT
		player.grace_left = CROSS_GRACE
		player.sore_left = 0.0


## The world itself, wherever you are.
func level_outside() -> Level:
	return level if _outside.is_empty() else _outside.level


## How dark it is while you go through a door: 0 as always, 1 nothing to be seen.
func between_doors() -> float:
	if crossing.is_empty():
		return 0.0
	return smoothstep(0.15, CROSS_SHUT - 0.1, crossing.age) if not crossing.done else 1.0 - smoothstep(CROSS_SHUT + 0.25, CROSS_TIME - 0.2, crossing.age)


## The share of their usual health and damage vermin have in this run.
func toughness() -> float:
	return Strength.now.fall_hp[descended]


## The same run goes on in the next strata.
func go_down() -> void:
	if over == "descended":
		progress.strata += 1
		start(-1 if daily == "" else Daily.dice(daily, progress.strata), false, player)
		player.tell("They heard you fall. The vermin here are wide awake.")


## The run ends here, as a win.
func go_home() -> void:
	if over == "descended":
		progress.runs += 1
		progress.save_file()


func earn_seeds(what: String) -> void:
	var found := roundi(SEEDS[what] * progress.factor("seeds"))
	earned += found
	progress.seeds += found
	Ledger.add("seeds", found)


func _physics_process(delta: float) -> void:
	shake = maxf(shake - 30.0 * delta, 0.0)
	if not caption.is_empty() and (banner_left <= 0.0 or over != ""):  # one thing at a time
		caption.left -= delta
		if caption.left <= 0.0:
			caption = {}
	if farewell > 0.0:
		_run_farewell(delta)
	if gerald != null and is_safe():
		gerald.hush()
	if over != "":
		return
	if rescue != null and rescue.run(delta):
		return
	if not crossing.is_empty():
		_cross(delta)
		return
	_hang_door()
	_tell_of_key(delta)
	time += delta
	banner_left = maxf(banner_left - delta, 0.0)
	_look_around()
	if descent > 0.0:
		_run_descent(delta)
		if not peered and over == "":  # whatever cannot hurt anybody goes on while the floor waits for you
			if gerald != null:
				gerald.run(delta)
			_run_blasts(delta)
			_run_clouds(delta)
			_run_raked(delta)
			_run_truffles(delta)
			_run_lures(delta)
			_run_darts(delta)
			_run_looms()
			_run_gourds(delta)
			Perkins.run(self, delta)
			sprouts.run(delta)
			pairs.run(delta)
			_pick_up()
		return
	if gerald != null:
		gerald.run(delta)
	if heap != null:
		heap.run(delta)
	if dungeon != null:
		dungeon.run(delta)
		Visits.count(self, delta)
	else:
		scouts.run(delta)
		_run_places(delta)
	_run_blasts(delta)
	_run_clouds(delta)
	_run_raked(delta)
	_run_truffles(delta)
	_run_lures(delta)
	_run_darts(delta)
	_run_wires()
	_run_cocoons(delta)
	_run_looms()
	_run_gourds(delta)
	sprouts.run(delta)
	pairs.run(delta)
	_run_watchers(delta)
	Perkins.run(self, delta)
	for geyser in geysers:
		if geyser.pos.distance_to(player.position) < 27.0 and geyser_state(geyser) == "on":
			player.hurt(GEYSER_DAMAGE, null, "geyser")
	_pick_up()


## What you only have to walk over.
func _pick_up() -> void:
	for thing in things:
		if thing.kind == "jar" and thing.pos.distance_to(player.position) < 34.0:
			var spare: bool = player.max_hp() - player.hp < JAR_HEAL and player.flask < player.flask_max()  # all of it would not go into him
			if not spare and player.hp >= player.max_hp():
				continue
			if spare:
				player.flask += 1
				player.tell("Into the flask. %d of %d." % [player.flask, player.flask_max()])
				Sound.play("scoop_mulch")
			else:
				player.heal(JAR_HEAL)
				Sound.play("jar_drunk")
			things.erase(thing)
			break
		if thing.kind == "page" and thing.pos.distance_to(player.position) < 40.0:
			page_found = true
			player.tell(Pages.find(thing.id))
			if things.any(func(other): return other.kind == "portrait"):
				caption = {"who": "On the back of it", "text": Portraits.whisper(level), "left": CAPTION_TIME}
			Sound.play("page_turn")
			things.erase(thing)
			break
		if thing.kind == "portrait" and thing.pos.distance_to(player.position) < Portraits.REACH:
			player.tell(Portraits.find(thing.id))
			Sound.play("portrait_found")
			things.erase(thing)
			break
		if thing.kind == "tool" and thing.pos.distance_to(player.position) < 40.0:
			progress.find_tool(thing.id)
			player.tell("%s. Nobody sells rust. It is in your shed now." % Tools.TOOLS[thing.id].name.trim_prefix("the ").capitalize())
			Sound.play("relic_taken")
			things.erase(thing)
			break


## Notices which landmark or region you walk into, and fills in the map.
func _look_around() -> void:
	var tile := Level.tile_of(player.position)
	if tile == _last_tile:
		return
	_last_tile = tile
	view.map_seen(level.look_around(player.position, 11))
	if dungeon != null:
		return
	here = level.place_at(player.position)
	if here >= 0:
		if not level.places[here].visited:
			level.places[here].visited = true
			if level.places[here].type == "nook":
				secrets_found += 1
				Ledger.add("secrets")
			if level.places[here].type == "evening" and daily == "" and Ledger.count("evening") == 0:  # nothing in a Daily Grave comes home
				Ledger.add("evening")
				Ledger.save_file()
				player.tell("The Ledger has a line about it.")
			announce(level.places[here].name, level.places[here].tip.replace(" a wax seal", " a wax seal and a key") if holds_key(level.places[here]) else level.places[here].tip)
		return
	var ground := level.region_at(tile)
	if ground != region and dungeon == null:  # the cave has only one name
		_region_steps = _region_steps + 1 if ground == _next_region else 1
		_next_region = ground
		if _region_steps >= 4:  # not for every step along a ragged border
			region = ground
			if ground not in regions_seen:
				regions_seen.append(ground)
				announce(Content.REGIONS[ground].name, "")


## Something on you has grown to its last tier. Every third time, everything down here takes note.
func stir() -> void:
	var now: int = Strength.anger(player.tiers.values().count(player.TIERS))
	if now <= threat:
		return
	threat = now
	for enemy: Enemy in enemies:
		enemy.harden(threat)
	Sound.play("relic_cursed")
	shake = maxf(shake, 8.0)
	announce("They are growing too", THREATS[now - 1])


func announce(title: String, tip: String) -> void:
	banner = title
	banner_tip = tip
	banner_left = 4.0


func say(who: String, text: String) -> void:
	if text != "":
		caption = {"who": Words.SPEAKERS[who], "text": text, "left": CAPTION_TIME}
		banner_left = minf(banner_left, 0.5)


func _run_places(delta: float) -> void:
	var court: Dictionary = level.places[1] if level.places.size() > 1 else {}
	if not court.is_empty() and court.state == "" and seals >= SEALS_NEEDED:
		court.state = "open"
		_shut(1, false)
		player.tell(strata.gate_opens)
	if not cellar.is_empty() and cellar.key and not cellar.won and not cellar.warned and court.get("state") == "open" and player.position.distance_to(court.pos) < GATE_WARNS:
		cellar.warned = true
		player.tell("You still have a key. Once %s falls, its door stays shut." % strata.boss_name.get_slice(",", 0))
	if here < 0:
		return
	var place := level.places[here]
	match place.type:
		"ambush":
			if place.state == "" and player.position.distance_to(place.pos) < 110.0:
				place.state = "shut"
				_shut(here, true)
				_ambush(place)
			elif place.state == "shut" and enemies.all(func(enemy): return enemy.home_place != here):
				if ambush_wave < strata.waves.size():
					_ambush(place)
				else:
					place.state = "done"
					Ledger.add("dungeons")
					_shut(here, false)
					offer_relics(place.pos, Content.RELICS)
		"boss":
			if place.state == "open" and player.position.distance_to(place.pos) < 8.2 * TILE:
				place.state = "shut"
				_shut(here, true)
				boss.awake = true
				fight = Fights.new(self)
				say(boss.kind, Words.greeting(boss.kind))
		"nursery":
			if place.state == "" and (player.position.distance_to(place.pos) < NURSERY_WAKE or cocoons.any(func(cocoon): return cocoon.fuse >= 0.0 and cocoon.get("place", -1) == here)):
				place.state = "awake"
				_rock_cradles()
		"colours":
			if place.state == "":
				_raise_flag(place, delta)
		"vigil":
			if eye_state() != "open":
				_eye_struck = false
			elif not _eye_struck and not player.lying and seen_by_eye():
				_eye_struck = true
				player.hurt(EYE_DAMAGE, null, "eye")


## The Eye stands on a solid stone, so look from just beside it, on your side.
func seen_by_eye() -> bool:
	var eye: Vector2 = level.places[here].pos
	return level.in_sight(eye + eye.direction_to(player.position) * TILE * 1.2, player.position)


func earn_seal() -> void:
	seals += 1
	Ledger.add("seals")
	earn_seeds("seal")
	if seals > SEALS_NEEDED:
		announce("A spare wax seal", "The gate is open already, but it is worth seeds")
	else:
		announce("A wax seal", "%d of %d. %s" % [seals, SEALS_NEEDED, strata.gate_opens.split(". ")[1] if seals == SEALS_NEEDED else "Three open " + strata.gate])


## Places that still have a seal to give.
func holds_seal(place: Dictionary) -> bool:
	return place.state != "done" and place.type in ["elite", "loot", "ambush", "vigil", "gauntlet", "loom", "nursery", "colours", "range", "banquet", "pendulum"]


## Whether the key to the dungeon of this world is still to be had here.
func holds_key(place: Dictionary) -> bool:
	return not cellar.is_empty() and not cellar.key and dungeon == null and is_same(level.places[cellar.place], place)


## The door on the map: {at, state: "locked", "open" or "done"}, or {} as long as he knows nothing of it.
func door_mark() -> Dictionary:
	if cellar.is_empty() or dungeon != null or descent > 0.0 or not (cellar.key or level.is_seen(Level.tile_of(level.door_at))):
		return {}
	return {"at": level.door_at, "state": "done" if cellar.done else "open" if cellar.key else "locked"}


## The mini-boss you are fighting, or null.
func guard() -> Enemy:
	for enemy: Enemy in enemies:
		if enemy.title != "" and enemy.alert and enemy.position.distance_to(player.position) < 900.0:
			return enemy
	return null


func _shut(index: int, closed: bool) -> void:
	for tile: Vector2i in level.places[index].doors:
		level.set_tile(tile, Level.SHUT if closed else Level.FLOOR)
	if closed:  # nobody gets stuck in a closing gate
		for body: Node2D in enemies + [player]:
			for i in 20:
				if not level.blocked(body.position, 16.0) or body.position.distance_to(level.places[index].pos) > (level.places[index].radius + 4.0) * TILE:
					break
				body.position = body.position.move_toward(level.places[index].pos, 12.0)
	view.tiles_changed()
	shake = 8.0


func _ambush(place: Dictionary) -> void:
	Sound.play("coffin_open", place.pos)
	var kinds: Array = strata.waves[ambush_wave]
	ambush_wave += 1
	if ambush_wave == strata.waves.size():  # the last to get up is the one with the seal
		var guard := spawn_guard("ambush", place.pos if player.position.distance_to(place.pos) > 120.0 else level.slide(place.pos, player.position.direction_to(place.pos) * 200.0, 24.0), here)
		guard.alert = true
		guard.last_known = player.position
		announce(guard.title, "The seal is on this one")
		kinds = kinds.slice(0, 2)  # and brings only two
	for i in kinds.size():
		var offset := Vector2.from_angle(TAU * (i + 0.5) / kinds.size()) * Vector2(330, 210)
		var at := level.slide(place.pos, offset, 24.0)  # never inside a wall
		var enemy := spawn(kinds[i], at)
		enemy.home_place = here
		enemy.alert = true
		enemy.last_known = player.position


## "shut", "warn" or "open". It never opens again once its relic is taken.
func eye_state() -> String:
	if here >= 0 and level.places[here].state == "done":
		return "shut"
	var clock := fmod(time, EYE_CYCLE)
	return "open" if clock > EYE_CYCLE - EYE_OPEN else "warn" if clock > EYE_CYCLE - EYE_OPEN - EYE_WARN else "shut"


func geyser_state(geyser: Dictionary) -> String:
	var clock := fmod(time + geyser.phase, GEYSER_CYCLE)
	return "on" if clock > GEYSER_CYCLE - GEYSER_ON else "warn" if clock > GEYSER_CYCLE - GEYSER_ON - GEYSER_WARN else "off"


## `by`: who or what to blame.
func add_blast(at: Vector2, radius: float, delay: float, damage: float, by: String, cloud := false) -> void:
	blasts.append({"pos": at, "radius": radius, "left": delay, "time": delay, "damage": damage, "by": by, "what": doing(by), "cloud": cloud})


func _run_blasts(delta: float) -> void:
	for blast in blasts.duplicate():
		if "front" in player.relics and player.dash_left > 0.0 and blast.has("from") and blast.left < FRONT_LATE and blast.pos.distance_to(player.position) < BAT_NEAR:
			_bat_shell(blast, player.position.direction_to(blast.owner.position if is_instance_valid(blast.owner) else blast.from), true)
			continue
		blast.left -= delta * tempo()
		if blast.left > 0.0:
			continue
		blasts.erase(blast)
		if blast.has("from"):
			_land_shell(blast)
		if blast.cloud:
			clouds.append({"pos": blast.pos, "radius": blast.radius, "left": 2.2, "dps": 20.0, "hurts": "player", "by": blast.by, "what": blast.get("what", "")})
			clouds[-1].left = blast.get("stays", TEA_TIME if blast.has("tea") else 2.2)
			clouds[-1].tea = blast.has("tea")
		else:
			if blast.has("from") or blast.has("tea") or blast.by not in ["suet", "dampley"]:  # what they do themselves has sounds of its own
				Sound.play({"delve": "lump_lands", "suet": "fat_lands", "dampley": "gob_lands"}.get(blast.by, "shell_land"), blast.pos)
			shake = maxf(shake, 6.0)
		if blast.pos.distance_to(player.position) < blast.radius + player.RADIUS * 0.5:
			player.hurt(blast.damage, null, blast.by, blast.get("what", ""))


func _run_clouds(delta: float) -> void:
	for cloud in clouds.duplicate():
		cloud.left -= delta
		if cloud.left <= 0.0:
			clouds.erase(cloud)
		elif cloud.hurts == "player":
			if cloud.pos.distance_to(player.position) < cloud.radius:
				player.sicken(cloud.dps * delta, cloud.by, cloud.get("what", ""))
		else:
			for enemy in enemies.duplicate():
				if enemy.position.distance_to(cloud.pos) < cloud.radius + enemy.stats.radius:
					enemy.hurt(cloud.dps * delta, Vector2.ZERO)


## Mulch on the teeth of the rake.
func _run_raked(delta: float) -> void:
	for pile in piles.duplicate():
		if pile.has("raked"):
			pile.pos = pile.pos.move_toward(pile.raked, RAKE_SPEED * delta)
			if pile.pos == pile.raked:
				pile.erase("raked")
				player.take_raked(pile)


func _run_truffles(delta: float) -> void:
	for truffle in truffles.duplicate():
		truffle.left -= delta
		if truffle.left <= 0.0:
			truffles.erase(truffle)
		elif enemies.any(func(enemy): return enemy.position.distance_to(truffle.pos) < enemy.stats.radius + 16.0 and not enemy.get("buried")):
			truffles.erase(truffle)
			_burst(truffle.pos)


func _burst(at: Vector2) -> void:
	Sound.play("truffle_burst", at)
	var splinter: bool = "splinter" in player.synergies
	var reach := 150.0 if splinter else 90.0
	shake = maxf(shake, 5.0)
	clouds.append({"pos": at, "radius": reach, "left": 1.8 if splinter else 0.25, "dps": Strength.now.splinter if splinter else 0.0, "hurts": "vermin"})
	for enemy in enemies.duplicate():
		if enemy.position.distance_to(at) < reach + enemy.stats.radius:
			enemy.daze(1.6)
			enemy.hurt(30.0 * player.power(), at.direction_to(enemy.position) * 120.0)


## The Safety Bell rings there, and everybody near it or near him goes to look, the blind ones too.
func ring_bell(at: Vector2) -> void:
	bell = {"pos": at, "left": LURED}
	Sound.play("safety_bell", at)
	for enemy in enemies:
		if minf(enemy.position.distance_to(at), enemy.position.distance_to(player.position)) < BELL_REACH:
			var after_him := enemy.alert
			if enemy.lure(at, LURED) and after_him:
				Ledger.add("fooled")


## The Spare Coat lies there. Only who can see it cares.
func leave_coat(at: Vector2) -> void:
	coats.assign([{"pos": at, "left": LURED}])
	Sound.play("coat_lies", at)
	for enemy in enemies:
		if enemy.stats.sighted and enemy.position.distance_to(at) < COAT_REACH and level.in_sight(enemy.position, at):
			enemy.lure(at, LURED)


func _run_lures(delta: float) -> void:
	for coat in coats.duplicate():
		coat.left -= delta
		if coat.left <= 0.0:
			coats.erase(coat)
			if pairs.on("empty_coat"):
				pairs.burst_coat(coat.pos)
	if not bell.is_empty():
		bell.left -= delta
		if bell.left <= 0.0:
			bell = {}


# ---------------------------------------------------------------- the Bramble Catacombs

func shoot(from: Vector2, way: Vector2, damage: float, owner: Node2D, by: String, bounces := 0) -> void:
	if owner == null:
		Sound.play("thorn_shot", from)
	darts.append({"pos": from + way * 30.0, "way": way, "damage": damage, "left": 2.6 if bounces == 0 else SPORE_TIME, "owner": owner, "by": by, "what": doing(by), "bounces": bounces, "spore": bounces > 0})


func dart_speed(dart: Dictionary) -> float:
	return DART_SPEED * (1.9 if dart.owner == player else SPORE_SPEED if dart.get("spore", false) else 1.0)


func _run_darts(delta: float) -> void:
	for dart in darts.duplicate():
		var gone: float = delta * (1.0 if dart.owner == player else tempo())
		dart.left -= gone
		var step: Vector2 = dart.way * dart_speed(dart) * gone
		if dart.get("bounces", 0) > 0 and _stops_dart(dart.pos + step):
			_bounce(dart, step)
		else:
			dart.pos += step
		if dart.owner == player and dart.get("load", "thorn") in ["thorn", "spore"]:
			for loom in looms:
				if not loom.quiet and loom.pos.distance_to(dart.pos) < 44.0:
					loom.quiet = true
					Sound.play("stone_silenced", loom.pos)
					dart.left = 0.0
					shake = maxf(shake, 6.0)
					var awake := looms.filter(func(other): return not other.quiet).size()
					if level.places[here].type == "colours":
						player.tell("A horn is stopped. %d still blow." % awake)
					else:
						player.tell("A stone falls silent. %d still spin." % awake if awake > 0 else "The Loom is still. Take one.")
		if dart.left <= 0.0 or _stops_dart(dart.pos):
			darts.erase(dart)
		elif dart.owner == player:
			for enemy in enemies.duplicate():
				if enemy.position.distance_to(dart.pos) < enemy.stats.radius + DART_RADIUS and not enemy.get("buried") and enemy != dart.get("passed"):
					if dart.get("through", false):
						dart.through = false
						dart.passed = enemy
					else:
						darts.erase(dart)
					if enemy.has_method("pierce") and dart.get("load", "thorn") in ["thorn", "spore"]:
						enemy.pierce()
					if dart.has("load"):
						player.wet(enemy, player.SOAKED)
					enemy.hurt(dart.damage * BATTED * player.power(), dart.way * 160.0, not dart.has("load") and not dart.get("dashed", false))
					break
		elif dart.pos.distance_to(player.position) < player.RADIUS + DART_RADIUS and not player.lying:  # they fly over a corpse
			if player.dash_left > 0.0 and pairs.catch_dart(dart):
				darts.erase(dart)
				continue
			if "front" in player.relics and player.dash_left > 0.0:
				Sound.play("front_turns", dart.pos)
				_send_back(dart, dart.pos.direction_to(dart.owner.position) if is_instance_valid(dart.owner) else -dart.way, true)
				continue
			darts.erase(dart)
			player.hurt(dart.damage, null, dart.by, dart.get("what", ""))


## What Old Wheezer takes out of the air: thorns, spores and plates are gone and returned by name, clouds only thin out.
func breathe_in(in_horn: Callable, delta: float) -> Array[String]:
	var caught: Array[String] = []
	for dart in darts.duplicate():
		if dart.owner != player and in_horn.call(dart.pos, DART_RADIUS):
			darts.erase(dart)
			caught.append("spore" if dart.get("spore", false) else "thorn")
			Sound.play("spore_bounce", dart.pos)
	for cloud in clouds:
		if cloud.hurts == "player" and in_horn.call(cloud.pos, cloud.radius * 0.5):
			cloud.left -= delta * HORN_CLEARS
	return caught


## And what comes out of it again.
func puff_out(what: String, way: Vector2) -> void:
	darts.append({"pos": player.position + way * 30.0, "way": way, "damage": player.spray_damage() / BATTED / player.power(), "left": PUFF_TIME, "owner": player, "by": "", "bounces": 0, "spore": what == "spore", "load": what})


## From now on this one is his, and with Return to Sender two more like it. `dashed`: off the Starched Front, which is no shovel.
func _send_back(dart: Dictionary, way: Vector2, dashed := false) -> void:
	dart.owner = player
	dart.way = way
	dart.left = 1.6
	dart.through = not dashed and player.can("flat_side")
	dart.dashed = dashed
	if "letters" in player.relics:
		Sound.play("return_to_sender", dart.pos)
		for side: float in [-POST_FAN, POST_FAN]:
			var more := dart.duplicate()
			more.way = way.rotated(side)
			darts.append(more)


func _stops_dart(at: Vector2) -> bool:
	return level.tile_at(Level.tile_of(at)) in [Level.WALL, Level.CRACKED, Level.TREE, Level.HARD]


## Turns a spore back at whatever side of a wall it met.
func _bounce(dart: Dictionary, step: Vector2) -> void:
	Sound.play("spore_bounce", dart.pos)
	dart.bounces -= 1
	var flat := _stops_dart(dart.pos + Vector2(step.x, 0))
	var steep := _stops_dart(dart.pos + Vector2(0, step.y))
	if flat or not steep:
		dart.way.x = -dart.way.x
	if steep or not flat:
		dart.way.y = -dart.way.y
	if dart.bounces == 0:
		dart.left = minf(dart.left, 1.2)


## Whether a blow struck now would meet this thing of a dungeon. Asked by whatever shows beforehand what will happen.
func would_strike(at: Vector2, room: float) -> bool:
	return at.distance_to(player.position) < player.held.reach + room and absf(player.swings_to().angle_to(at - player.position)) < player.swing_arc() / 2.0 and not apart(at, player.position)


## What else the shovel meets: thorns and shells fly back the way you aim, wires snap, cocoons light up, lantern caps burst.
## Returns how many things it has batted.
func swing_at(aim: Vector2, reach: float, arc: float) -> int:
	var batted := 0
	var in_swing := func(at: Vector2, room: float) -> bool:
		return at.distance_to(player.position) < reach + room and absf(aim.angle_to(at - player.position)) < arc / 2.0
	for dart in darts.duplicate():
		if dart.owner != player and in_swing.call(dart.pos, 26.0):
			_send_back(dart, aim)
			batted += 1
			Sound.play("thorn_batted", dart.pos)
			shake = maxf(shake, 4.0)
	for blast in blasts.duplicate():
		if blast.has("from") and blast.left < player.held.late and (in_swing.call(blast.pos, 26.0) or blast.pos.distance_to(player.position) < BAT_NEAR):
			_bat_shell(blast, aim)
			batted += 1
	for watcher in watchers.duplicate():
		if in_swing.call(watcher.pos, 16.0):
			watchers.erase(watcher)
			Sound.play("lantern_burst", watcher.pos)
			add_pile(watcher.pos, PLANT_MULCH, "rotten")
	if gerald != null and in_swing.call(gerald.pos, 16.0):
		gerald.struck()
	if heap != null:
		heap.struck(in_swing)
	if dungeon != null and dungeon.has_method("struck"):
		dungeon.struck(func(at: Vector2, room: float) -> bool: return in_swing.call(at, room) and not apart(at, player.position))
	for wire in wires.duplicate():
		if in_swing.call(Geometry2D.get_closest_point_to_segment(player.position, wire.a, wire.b), 0.0):
			wires.erase(wire)
			Sound.play("wire_cut", player.position)
	for cocoon in cocoons:
		if cocoon.fuse < 0.0 and in_swing.call(cocoon.pos, 16.0):
			cocoon.fuse = COCOON_FUSE
			cocoon.shovel = true
			Sound.play("cocoon_fuse", cocoon.pos)
	return batted


func wire_at(at: Vector2) -> bool:
	return wires.any(func(wire): return Geometry2D.get_closest_point_to_segment(at, wire.a, wire.b).distance_to(at) < 14.0)


func _run_wires() -> void:
	if player.dash_left > 0.0 or player.seed_left > 0.0 or player.perk("boots") > 1:
		return
	for wire in wires.duplicate():
		if Geometry2D.get_closest_point_to_segment(player.position, wire.a, wire.b).distance_to(player.position) < 9.0:
			wires.erase(wire)
			Sound.play("tripwire_bells", player.position)
			player.snared_left = WIRE_SNARE
			player.hurt(WIRE_DAMAGE, null, "wire")
			_rouse()


## Bells and alarms are heard far around.
func _rouse() -> void:
	for enemy in enemies:
		if enemy != boss and enemy.home_place < 0 and enemy.position.distance_to(player.position) < 620.0:
			enemy.alert = true
			enemy.last_known = player.position


func _run_cocoons(delta: float) -> void:
	for cocoon in cocoons.duplicate():
		if cocoon.fuse >= 0.0:
			cocoon.fuse -= delta
			if cocoon.fuse < 0.0:
				cocoons.erase(cocoon)
				_pop(cocoon)
		elif cocoon.hatch > 0.0:
			cocoon.hatch -= delta
			if cocoon.hatch <= 0.0:
				cocoons.erase(cocoon)
				Sound.play("cocoon_hatch", cocoon.pos)
				var hatchling := spawn(cocoon.get("holds", "briarling"), cocoon.pos)
				hatchling.alert = true
				hatchling.last_known = player.position
				hatchling.home_place = cocoon.get("place", -1)


## One cradle after the other hatches, the furthest first: burst the rest before they do.
func _rock_cradles() -> void:
	Sound.play("cradles_rock")
	player.tell("The cradles begin to rock. Burst them before they hatch!")
	shake = maxf(shake, 6.0)
	var rocking := cocoons.filter(func(cocoon): return cocoon.get("place", -1) == here)
	rocking.sort_custom(func(a, b): return a.pos.distance_to(player.position) > b.pos.distance_to(player.position))
	for i in rocking.size():
		rocking[i].hatch = NURSERY_FIRST + i * NURSERY_NEXT
		rocking[i].holds = "needler" if i % 4 == 3 else "briarling"


## A burst cocoon hurts everything around it, stuns, and lights the next one.
func _pop(cocoon: Dictionary) -> void:
	Sound.play("cocoon_burst", cocoon.pos)
	_boom(cocoon.pos, COCOON_REACH, COCOON_DAMAGE, 2.2, cocoon.get("shovel", false))
	if player.position.distance_to(cocoon.pos) < COCOON_REACH:
		player.hurt(COCOON_DAMAGE * 0.25, null, "cocoon")


## The burst of a cocoon or a gourd, as vermin and other cocoons feel it.
func _boom(at: Vector2, reach: float, damage: float, daze: float, shovel: bool) -> void:
	shake = maxf(shake, 7.0)
	clouds.append({"pos": at, "radius": reach, "left": 0.3, "dps": 0.0, "hurts": "vermin"})
	for enemy in enemies.duplicate():
		if enemy.position.distance_to(at) < reach + enemy.stats.radius:
			enemy.daze(daze)
			enemy.hurt(damage * player.power(), at.direction_to(enemy.position) * 260.0, shovel)
	for other in cocoons:
		if other.fuse < 0.0 and other.pos.distance_to(at) < reach:
			other.fuse = 0.18
			other.shovel = shovel


func throw_gourd(from: Vector2, to: Vector2) -> void:
	Sound.play("gourd_throw", from)
	gourds.append({"from": from, "to": to, "left": GOURD_FLIGHT})


func _run_gourds(delta: float) -> void:
	for gourd in gourds.duplicate():
		gourd.left -= delta
		if gourd.left > 0.0:
			continue
		gourds.erase(gourd)
		if gourd.has("lump"):
			dungeon.lump_lands(gourd.to, gourd.amount)
			continue
		Sound.play("shell_land" if gourd.has("shell") else "gourd_burst", gourd.to)
		_boom(gourd.to, GOURD_REACH, GOURD_DAMAGE, SHELL_DAZE if gourd.has("shell") else 1.8, gourd.has("shell") and not gourd.get("dashed", false))
		_break_targets(gourd.to, GOURD_REACH)
		if gourd.get("through", false):
			gourds.append({"from": gourd.to, "to": level.slide(gourd.to, gourd.from.direction_to(gourd.to) * SHELL_ON, 14.0), "left": GOURD_FLIGHT, "shell": true})
		var middle := Level.tile_of(gourd.to)
		for y in range(-2, 3):
			for x in range(-2, 3):
				if level.tile_at(middle + Vector2i(x, y)) == Level.CRACKED:
					break_wall(middle + Vector2i(x, y))
		if "moles" in player.synergies and not gourd.has("shell"):
			for side in [-30.0, 30.0]:
				allies.append({"pos": gourd.to + Vector2(side, 0), "left": ALLY_TIME, "bite": 0.0})
	for ally in allies.duplicate():
		var turnip: bool = ally.has("turnip")
		var walks: bool = turnip or ally.has("body")
		if turnip and player.lying and player.tier("volunteers") == player.TIERS:  # they do as he does, and get up when he does
			continue
		ally.left -= delta
		ally.bite -= delta
		if ally.left <= 0.0:
			allies.erase(ally)
			continue
		var prey: Enemy = null
		for enemy in enemies:
			if walks and (enemy.get("asleep") or enemy.get("buried") or not level.in_sight(ally.pos, enemy.position)):
				continue
			if enemy.position.distance_to(ally.pos) < (prey.position.distance_to(ally.pos) if prey != null else 420.0):
				prey = enemy
		if prey == null:
			_send(ally, player.position, ALLY_SPEED * delta * (1.0 if ally.pos.distance_to(player.position) > 70.0 else 0.0))
		elif prey.position.distance_to(ally.pos) > prey.stats.radius + 20.0:
			_send(ally, prey.position, ALLY_SPEED * delta)
		elif ally.bite <= 0.0:
			ally.bite = 0.5
			if ally.has("body"):
				pairs.pay(prey, Strength.now.body * player.power(), ally.pos.direction_to(prey.position) * 40.0)
			else:
				prey.hurt((Strength.now.helper_bite if turnip else Strength.now.mole_bite) * player.power(), ally.pos.direction_to(prey.position) * 40.0)


## Moles dig, so nothing is in their way. Turnips walk.
func _send(ally: Dictionary, to: Vector2, step: float) -> void:
	var next: Vector2 = ally.pos.move_toward(to, step)
	if next != ally.pos:
		ally.way = (next - ally.pos).angle()
	ally.pos = level.slide(ally.pos, next - ally.pos, 12.0) if ally.has("turnip") or ally.has("body") else next


## Seconds until this stone of the Loom shoots.
func loom_wait(loom: Dictionary) -> float:
	return LOOM_CYCLE - fmod(time + loom.phase, LOOM_CYCLE)


func _run_looms() -> void:
	if here < 0 or level.places[here].state == "done" or level.places[here].type not in ["loom", "colours", "range"]:
		return
	var type: String = level.places[here].type
	if (type == "colours" and (flag == 0.0 or level.places[here].state != "")) or (type == "range" and targets.is_empty()):
		return
	for loom in looms:
		if loom.quiet:
			continue
		if loom_wait(loom) < 0.1:
			if not loom.shot:
				loom.shot = true
				if type == "range":
					lob(loom.pos, player.position, GUN_DAMAGE, null, "gun")
					lob(loom.pos, level.slide(player.position, Vector2.from_angle(rng.randf() * TAU) * 125.0, 10.0), GUN_DAMAGE, null, "gun", 78.0, SHELL_TIME + 0.5)
				else:
					shoot(loom.pos + loom.pos.direction_to(player.position) * 22.0, loom.pos.direction_to(player.position), LOOM_DAMAGE, null, "horn" if type == "colours" else "loom", 3 if type == "colours" else 0)
		else:
			loom.shot = loom_wait(loom) > LOOM_WARN


# ---------------------------------------------------------------- the Spore Barracks

## A pumpkin shell: a marked circle that you can also bat back, just before it lands.
func lob(from: Vector2, to: Vector2, damage: float, owner: Node2D, by: String, radius := 78.0, time := SHELL_TIME) -> void:
	if by != "delve":  # hers are earth, and one hears her throw them
		Sound.play("shell_whistle", to, SHELL_TIME / time if by == "suet" else 1.0)  # his lumps are not so long in the air as a shell
	add_blast(to, radius, time, damage, by)
	blasts[-1].from = from
	blasts[-1].owner = owner


func _land_shell(blast: Dictionary) -> void:
	_break_targets(blast.pos, blast.radius)
	if blast.has("mulch"):
		add_pile(blast.pos, blast.mulch, ["rotten", "bloom", "burrow"][rng.randi_range(0, 2)])
	if blast.has("lump"):
		dungeon.lies_there(piles[-1])
		return
	for enemy in enemies.duplicate():
		if enemy != boss and enemy.position.distance_to(blast.pos) < blast.radius:
			enemy.hurt(SHELL_HARM, blast.pos.direction_to(enemy.position) * 200.0)


## Back to whoever fired it, or onto an iron dummy, if you aim roughly that way; otherwise just far off.
func _bat_shell(blast: Dictionary, aim: Vector2, dashed := false) -> void:
	Sound.play("front_turns" if dashed else "shell_batted", blast.pos)
	blasts.erase(blast)
	shake = maxf(shake, 6.0)
	var goals: Array[Vector2] = targets.duplicate()
	if is_instance_valid(blast.owner):
		goals.append(blast.owner.position)
	var to: Vector2 = player.position + aim * BAT_REACH
	var best := 0.7
	for goal in goals:
		var off := absf(aim.angle_to(goal - player.position))
		if off < best and goal.distance_to(player.position) < BAT_REACH * 2.0:
			best = off
			to = goal
	gourds.append({"from": blast.pos, "to": to, "left": GOURD_FLIGHT, "shell": true, "through": not dashed and player.can("flat_side"), "dashed": dashed})
	if blast.has("lump"):  # it does not burst, it lies there and counts, and it stays one
		gourds[-1].merge({"lump": true, "amount": blast.mulch, "to": dungeon.lands(blast.pos, Vector2(level.scale.across) if dashed else aim)}, true)
	elif "letters" in player.relics:
		Sound.play("return_to_sender", blast.pos)
		for side: float in [-1.0, 1.0]:
			var more := gourds[-1].duplicate()
			more.to = to
			for step in 5:  # in one leap it would stop short at every wall
				more.to = level.slide(more.to, blast.pos.direction_to(to).orthogonal() * side * POST_APART / 5.0, 14.0)
			gourds.append(more)


func _break_targets(at: Vector2, reach: float) -> void:
	for target: Vector2 in targets.duplicate():
		if target.distance_to(at) < reach + 14.0:
			targets.erase(target)
			Sound.play("stone_silenced", target)
			level.set_tile(Level.tile_of(target), Level.FLOOR)
			view.tiles_changed()
			shake = maxf(shake, 7.0)
			player.tell("An iron dummy falls. %d still stand." % targets.size() if not targets.is_empty() else "The guns fall silent. Take one.")


## Your colours rise while you stand by the pole, and sink when you leave it or lie down.
func _raise_flag(place: Dictionary, delta: float) -> void:
	var by_the_pole: bool = player.position.distance_to(place.pos) < FLAG_REACH and not player.lying
	flag = clampf(flag + (delta if by_the_pole else delta * -0.5) / FLAG_TIME, 0.0, 1.0)
	if flag >= 1.0:
		place.state = "up"
		shake = 8.0
		player.tell("Your colours fly over the yard. Take one.")


func in_beam(watcher: Dictionary) -> bool:
	var offset: Vector2 = player.position - watcher.pos
	return not player.lying and offset.length() < BEAM_REACH and absf(Vector2.from_angle(watcher.turn).angle_to(offset)) < BEAM_ARC / 2.0 \
		and level.in_sight(watcher.pos, player.position)


## Lantern caps sweep their light round. A corpse is no news; anyone else gets three shells and company.
func _run_watchers(delta: float) -> void:
	for watcher in watchers:
		watcher.out = maxf(watcher.out - delta, 0.0)
		if watcher.out > 0.0:
			continue
		if not in_beam(watcher):
			watcher.lit = maxf(watcher.lit - delta, 0.0)
			watcher.turn = fmod(watcher.turn + BEAM_TURN * delta, TAU)
			continue
		watcher.lit += delta
		if watcher.lit >= BEAM_NOTICE:
			watcher.lit = 0.0
			watcher.out = BEAM_OUT
			Sound.play("lantern_alarm", watcher.pos)
			player.tell("Alarm! Move!")
			_rouse()
			for i in 3:
				var spread := Vector2.ZERO if i == 0 else Vector2.from_angle(rng.randf() * TAU) * 110.0
				lob(watcher.pos, level.slide(player.position, spread, 10.0), ALARM_DAMAGE, null, "beam", 78.0, SHELL_TIME + i * 0.45)


## Marks soil a good drift away from where you fell.
func plant_soil() -> void:
	soil = player.position
	for i in 60:
		var at := player.position + Vector2.from_angle(rng.randf() * TAU) * rng.randf_range(380.0, 620.0)
		if not level.blocked(at, 30.0) and not level.paths.get_id_path(Level.tile_of(player.position), Level.tile_of(at)).is_empty():
			soil = at
			return


## The nearest thing the use button would act on, or an empty dictionary.
func usable() -> Dictionary:
	var best := {}
	for thing in things:
		if thing.kind not in ["jar", "page", "portrait", "tool"] and thing.pos.distance_to(player.position) < REACH + (12.0 if thing.kind == "thorns" else 0.0) \
				and (best.is_empty() or thing.pos.distance_to(player.position) < best.pos.distance_to(player.position)):
			best = thing
	if best.is_empty() and abyss != Vector2.INF and gape > ABYSS_OPEN and not peered:
		var off: Vector2 = Player.View.iso(player.position) - Player.View.iso(abyss)
		if (off / (ABYSS + Vector2(60, 40))).length() < 1.0:
			return {"kind": "abyss", "pos": abyss}
	if dungeon != null:
		var own: Dictionary = dungeon.usable()
		if best.is_empty() or not own.is_empty() and own.pos.distance_to(player.position) < best.pos.distance_to(player.position):
			return own
	return best


## Some mini dungeons hold their relics until you have done what they ask.
func is_bound(thing: Dictionary) -> bool:
	if thing.kind != "relic" or thing.place < 0:
		return false
	match level.places[thing.place].type:
		"loom": return looms.any(func(loom): return not loom.quiet)
		"nursery": return cocoons.any(func(cocoon): return cocoon.get("place", -1) == thing.place) or enemies.any(func(enemy): return enemy.home_place == thing.place) or _is_too_late(thing)
		"colours": return level.places[thing.place].state == ""
		"range": return not targets.is_empty()
		"banquet", "pendulum": return level.places[thing.place].state == ""
	return false


## The cradles and the flag crumble with the boss, and that is not your doing.
func _is_too_late(thing: Dictionary) -> bool:
	return descent > 0.0 and level.places[thing.place].type in ["nursery", "colours"] and level.places[thing.place].state != "done"


## What holds it.
func bond(thing: Dictionary) -> String:
	return "Too late. This one had to be won while they lived." if _is_too_late(thing) else BOUND[level.places[thing.place].type]


func use(thing: Dictionary) -> void:
	if is_bound(thing):
		Sound.play("relic_bound")
		player.tell(bond(thing))
	elif thing.kind == "relic":
		if here >= 0 and level.places[here].type in ["vigil", "gauntlet", "loom", "nursery", "colours", "range", "banquet", "pendulum"] and level.places[here].state != "done":
			level.places[here].state = "done"
			Ledger.add("dungeons")
			earn_seal()
		elif here >= 0 and level.places[here].type == "hollow" and level.places[here].state != "done":
			level.places[here].state = "done"
			Ledger.add("dungeons")
			earn_seeds("hollow")
		if thing.id not in player.relics and player.relics.size() >= player.LOOPS:
			asking = thing
		else:
			_take(thing)
	elif thing.kind == "abyss":
		_peer()
	elif thing.kind == "door" and not thing.open:
		Sound.play("door_refuses", thing.pos)
		if descent <= 0.0:
			view.map_seen(level.look_around(level.places[cellar.place].pos, 1))
			player.tell("Locked. %s has the key, and is on your map now." % _key_holder())
	elif thing.kind == "door":
		if not is_quiet():
			player.tell("Not with somebody on your heels.")
			return
		player.let_go()
		Sound.play("night_door")
		crossing = {"to": thing.to, "age": 0.0, "from": player.position, "door": thing.pos, "done": false}
		actors.process_mode = Node.PROCESS_MODE_DISABLED
	elif dungeon != null:
		dungeon.use(thing)
	elif thing.kind == "thorns":
		if player.pack_total() >= THORN_MULCH:
			player.spend(THORN_MULCH)
		elif player.hp > THORN_BLOOD:
			player.hp -= THORN_BLOOD
		else:
			return
		Sound.play("thorns_cleared", thing.pos)
		level.set_tile(Level.tile_of(thing.pos), Level.FLOOR)
		view.tiles_changed()
		things.erase(thing)
		shake = 5.0


## His answer: this one goes back into the ground, or with "" the new one stays where it is.
func swap(out: String) -> void:
	var thing := asking
	asking = {}
	if out != "":
		_take(thing, out)


## His answer at the trade: this growth a tier less for that ware, or both "" to keep what he has.
func trade(growth: String, ware: String) -> void:
	trading = {}
	if growth == "" or ware == "" or dungeon == null:
		return
	player.wilt(growth)
	threat = mini(threat, Strength.anger(player.tiers.values().count(player.TIERS)))  # whatever comes from now on is as angry as he is grown
	var up := Content.levels_up(player.lift(ware))
	player.lend(ware)
	view.sprouted()
	dungeon.taken("trade")
	var info: Dictionary = Content.MUTATIONS[growth]
	var is_now: String = "are" if growth in Content.MANY else "is"
	player.tell("Done. %s %s %s, and your %s is %s." % [info.name, is_now, "down to tier %d" % player.tier(growth) if player.grew(growth) else "gone", progress.UPGRADES[ware].name, up])


func _take(thing: Dictionary, instead := "") -> void:
	Sound.play("relic_cursed" if thing.get("cursed", false) else "relic_taken")
	if thing.id in player.relics:
		add_pile(thing.pos, SPARE, Content.MUTATIONS.values()[rng.randi() % Content.MUTATIONS.size()].family)
		player.tell("You have one of these. It crumbles into mulch.")
	else:
		player.take_relic(thing.id, instead)
	for other in things.duplicate():
		if other.get("group", 0) == thing.group:
			things.erase(other)


func smash_pot(at: Vector2) -> void:
	Sound.play("pot_break", at)
	pots.erase(at)
	shake = maxf(shake, 2.0)
	var roll := rng.randf()
	if "button" in player.relics:
		roll *= 0.6
		clouds.append({"pos": at, "radius": POT_REACH, "left": 0.3, "dps": 0.0, "hurts": "vermin"})
		for enemy in enemies.duplicate():
			if enemy.position.distance_to(at) < POT_REACH + enemy.stats.radius and not enemy.get("asleep"):
				enemy.hurt(POT_DAMAGE * player.power(), at.direction_to(enemy.position) * 200.0)
	if pairs.on("help_wanted"):
		pairs.hire(at)
	if roll < 0.12:
		things.append({"kind": "jar", "pos": at})
	elif roll < 0.6:
		add_pile(at, 12.0, ["rotten", "bloom", "burrow"][rng.randi_range(0, 2)])
	elif roll < 0.72:
		spawn(strata.swarm, at).alert = true


func dig_up(plant: Dictionary) -> void:
	Sound.play("shovel_earth", plant.pos)
	plants.erase(plant)
	add_pile(plant.pos, PLANT_MULCH, plant.family)
	shake = maxf(shake, 2.0)


func break_wall(tile: Vector2i) -> void:
	Sound.play("secret_found")
	level.set_tile(tile, Level.FLOOR)
	view.tiles_changed()
	if tile == level.portrait.get("door"):  # what is in there is worth nothing to anybody else
		shake = 7.0
		return
	secrets_found += 1
	Ledger.add("secrets")
	shake = 7.0
	banner_left = 0.0


func _exit_tree() -> void:
	if gerald != null:
		gerald.hush()


func _process(delta: float) -> void:
	view.turn_view(delta)
	camera.zoom = Vector2.ONE * view.close_in(delta)
	camera.position = view.looks_at() + Vector2(0, -32.0 * view.near - view.look_up())
	camera.offset = Vector2(randf_range(-shake, shake), randf_range(-shake, shake)) * Settings.now.shake / camera.zoom + Vector2(0, -20)


static func _add_inputs() -> void:
	Keys.add()
