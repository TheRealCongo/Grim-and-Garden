extends SceneTree
## What shows Stubborn Mold at work: tufts beside the health bar that count right, and a burst at each save that starts over halfway, waits with the game and stops with him.
##   godot --headless --fixed-fps 60 --path . -s tests/mold_saves_test.gd
const Bot := preload("res://tests/bot.gd")
const Ledger := preload("res://ledger.gd")
const MoldSaves := preload("res://ui/mold_saves.gd")

var world: Node2D
var show: MoldSaves
var failures := 0


func _initialize() -> void:
	_run()


func _check(what: String, ok: bool) -> void:
	failures += int(not ok)
	print("ok      " if ok else "FAILED  ", what)


func _frames(count: int) -> void:
	for i in count:
		world.player.grace_left = 9.0  # only the blows of this test
		await process_frame


## A killing blow, or killing spores, and the next picture.
func _blow(spores := false) -> void:
	world.player.hp = 5.0
	world.player.grace_left = 0.0
	if spores:
		world.player.sicken(99.0, "spores")
	else:
		world.player.hurt(999.0, null, "count")
	await _frames(2)


func _new_life(tiers: int) -> void:
	world.start(3)
	await physics_frame
	for i in tiers:
		world.player.grow("mold")
	world.player.choices.clear()
	await _frames(3)


func _run() -> void:
	Ledger.path = ""
	world = Bot.open(self)
	await physics_frame
	await _new_life(3)
	var hud: Node = root.find_children("*", "Node2D", true, false).filter(func(node): return node is MoldSaves)[0].get_parent()
	show = hud._mold
	var player = world.player
	_check("three tufts, and nothing bursts before a blow", show.of == 3 and show.left == 3 and show.time == INF)
	player.hurt(1.0, null, "count")
	await _frames(2)
	_check("nothing to see at an ordinary blow", show.time == INF)
	await _blow()
	_check("first save: starts, 2 of 3 left, he stands", show.time < 0.1 and show.left == 2 and show.of == 3 and player.hp > 5.0)
	_check("the health bar flashes with it", hud._flash > 0.8)
	await _frames(20)
	_check("it runs along", show.time > 0.25 and show.time < 0.45)
	await _blow(true)
	_check("second save by spores 0.3 s later: starts over, 1 left", show.time < 0.1 and show.left == 1)
	await _frames(10)
	paused = true
	var held := show.time
	await _frames(30)
	_check("waits while the game is paused", show.time == held)
	paused = false
	await _frames(50)
	_check("over after a good second", show.time == INF)
	await _blow()
	_check("last save: none left", show.time < 0.1 and show.left == 0)
	await _frames(50)
	_check("and is over too, three empty tufts stay", show.time == INF and show.left == 0 and show.of == 3)
	await _new_life(0)
	_check("no mold, no tufts", show.of == 0)
	await _new_life(1)
	_check("a new life starts with full tufts", show.time == INF and show.left == 1 and show.of == 1)
	await _blow()
	_check("a single mold: the first is the last, of 1", show.left == 0 and show.of == 1)
	world.player.grow("mold")
	world.player.choices.clear()
	await _frames(60)
	_check("it grows again after that: one full, one empty", show.left == 1 and show.of == 2 and show.time == INF)
	await _blow()
	await _frames(10)
	await _blow()
	_check("dead: no burst over the body", world.player.hp <= 0.0 and show.time == INF)
	await _new_life(3)
	await _blow()
	await _frames(60)
	world.start(4, false, world.player)
	await _frames(5)
	_check("down in the next world: two left of three, and nothing bursts", show.left == 2 and show.of == 3 and show.time == INF)
	print("%d FAILED" % failures if failures else "ALL PASSED")
	quit(1 if failures else 0)
