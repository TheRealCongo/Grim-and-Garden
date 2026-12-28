extends SceneTree
## Closes the game while a world and a dungeon are being dug and bodies and pictures are being read, and looks whether all of it has ended
## before the tree is gone.
##   godot --headless --path . -s tests/test_closing.gd

const World := preload("res://world.gd")
const View := preload("res://view.gd")
const Model := preload("res://world3d/model.gd")
const HouseLevel := preload("res://house_level.gd")
const Content := preload("res://content.gd")
const OURS := ["res://beside.gd", "res://updater.gd"]  # the updater has a thread of its own, and waits for it in _exit_tree()

var failures := 0
var passed := 0
var jobs := {}  # what -> its task
var files := []  # and what is being read
var held: Array = []  # somebody still needs the world while it is taken down


func _initialize() -> void:
	for file in _scripts("res://"):
		if file not in OURS and not file.begins_with("res://tests/") and not file.begins_with("res://dev/") and not file.begins_with("res://addons/"):
			var text := FileAccess.get_file_as_string(file)
			check(not text.contains("WorkerThreadPool.") and not text.contains("Thread.new(") and not text.contains("load_threaded"), file + " begins nothing beside the game on its own", true)
	await process_frame
	var world: Node = load("res://world.tscn").instantiate()
	world.progress.path = ""
	held.append(world)
	world.strata = Content.STRATA[0]
	world.level = HouseLevel.new()
	world.view = View.new()
	Model.fetch(["gerald"])
	check(Model.of("gerald").paint != null and not Model.of("gerald").meshes.is_empty(), "a body that is read ahead has its paint and its meshes")
	World.prepare(Content.STRATA[0])
	jobs["the next world"] = World._made.task
	Model.fetch(["duke", "mole", "beetle"])
	check(Model._coming.size() == 3, "there are bodies to read")
	for name: String in Model._coming:
		jobs[name] = Model._coming[name][0]
		files.append(Model.FOLDER + name + ".png")
		check(ResourceLoader.load_threaded_get_status(files[-1]) != ResourceLoader.THREAD_LOAD_INVALID_RESOURCE, name + ": its paint is asked for from outside, not loaded inside the job")
	View.fetch(Content.STRATA[0], ["res://world.tscn"])
	var pictures: Array = View._kept.keys().filter(func(file): return View._kept[file] == null)
	check(not pictures.is_empty(), "there are pictures to read")
	files.append_array(pictures)
	world.open_door("weigh_house", Vector2.ZERO)
	jobs["the dungeon behind a door"] = world._cave.task
	check(not jobs.values().all(_is_done), "something is still going on when the game is closed")
	root.tree_exited.connect(_gone)
	quit()


func _gone() -> void:
	for what: String in jobs:
		check(_is_done(jobs[what]), what + ": ended before the game did")
	for file: String in files:  # what has been taken is not known there any more
		check(ResourceLoader.load_threaded_get_status(file) == ResourceLoader.THREAD_LOAD_INVALID_RESOURCE, file.get_file() + ": read before the game ended")
	print("ALL %d CHECKS PASSED" % passed if failures == 0 else "%d FAILED" % failures)
	if failures > 0:
		quit(1)


func _is_done(job: int) -> bool:
	if ResourceLoader.exists("res://beside.gd"):
		return load("res://beside.gd").is_done(job)
	return WorkerThreadPool.is_task_completed(job)


func _scripts(folder: String) -> Array[String]:
	var found: Array[String] = []
	for file in DirAccess.get_files_at(folder):
		if file.ends_with(".gd"):
			found.append(folder.path_join(file))
	for inner in DirAccess.get_directories_at(folder):
		if not inner.begins_with("."):
			found.append_array(_scripts(folder.path_join(inner)))
	return found


func check(good: bool, what: String, quiet := false) -> void:
	if good:
		passed += 1
		if not quiet:
			print("ok    ", what)
	else:
		failures += 1
		print("FAIL  ", what)
