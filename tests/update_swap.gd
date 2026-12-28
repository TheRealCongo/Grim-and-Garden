extends Node2D
## The whole game of tests/update_swap.py: small enough to be packed twice in a moment. The old one fetches the new one with the real updater.gd,
## and does what the title does: it draws all the time, and a picture and a sound are needed for the first time when the files have changed places already.

const Updater := preload("res://updater.gd")
const SLOW := 2.5  # seconds until the new one says that it is there

var updater := Updater.new()
var clock := 0.0
var _was := ""


## Something that never rests, like the sounds of the game.
class Restless extends Node:
	var updater: Updater

	func _init() -> void:
		process_mode = PROCESS_MODE_ALWAYS

	func _process(_delta: float) -> void:
		if updater.state == "starting":
			print("sound: ", load("res://late.tres"))


func _ready() -> void:
	if Updater.version() == "BETA 2.0":
		if OS.get_environment("SWAP_NEW") == "falls over":
			get_tree().quit()
		return
	var server := OS.get_environment("SWAP_SERVER")
	Updater.home = server
	Updater.source = server + "releases"
	add_child(updater)
	var restless := Restless.new()
	restless.updater = updater
	get_tree().root.add_child.call_deferred(restless)
	updater.look()


func _process(delta: float) -> void:
	clock += delta
	if Updater.version() == "BETA 2.0":
		if clock > SLOW:
			Updater.arrived()
			get_tree().quit()
		return
	if updater.state != _was:
		_was = updater.state
		print("state: ", _was, " ", updater.why)
	if updater.state == "idle" and not updater.found.is_empty():
		updater.fetch()
	elif updater.state == "failed" and clock > 1.0:  # everything as it was: then the picture is there as well
		print("back, and the picture is ", late().get_size())
		get_tree().quit()
	queue_redraw()


func _draw() -> void:
	if updater.state == "starting":
		draw_rect(Rect2(Vector2.ZERO, late().get_size()), Color.WHITE)


func late() -> Texture2D:
	return load("res://late.png")
