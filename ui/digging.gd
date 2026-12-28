extends Control
## The black while a world is made: he digs, and the clods fly. Leaves as soon as everything it needs is loaded.

const Ink := preload("res://ui/ink.gd")
const Outfit := preload("res://ui/outfit.gd")
const View := preload("res://view.gd")
const World := preload("res://world.gd")
const Content := preload("res://content.gd")

const DARKENS := 0.3  # seconds until all is black
const LEAST := 0.4  # it is seen for at least this long
const MOST := 6.0  # whatever is not there by then is loaded at once
const FEET := Vector2(612, 452)
const SIZE := 1.05
const HEAVE := 1.1  # seconds from one shovelful to the next
const THROWN := 0.36  # when the earth leaves the blade

var clock := 0.0
var strata: Dictionary
var then: Callable
var more: Array
var outfit: Array[String]
var _gone := false


## Calls `then` at once if the pictures of that strata are there, otherwise as soon as they are, with this over `parent`.
## The 3D models are not worth this screen by themselves: they go on being read beside the game.
static func first(parent: Control, the_strata: Dictionary, what: Callable) -> void:
	if View.fetch(the_strata):
		what.call()
	elif not parent.has_node("Digging"):
		parent.add_child(load("res://ui/digging.gd").new(the_strata, what))


func _init(the_strata: Dictionary, what: Callable, files := []) -> void:
	name = "Digging"
	strata = the_strata
	then = what
	more = files
	outfit = Outfit.layers(View._all_art().characters)
	modulate.a = 0.0
	mouse_filter = MOUSE_FILTER_STOP
	z_index = 1


func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)


## Nothing below hears a key any more.
func _input(event: InputEvent) -> void:
	if not event is InputEventMouseMotion:
		get_viewport().set_input_as_handled()


func _process(delta: float) -> void:
	if _gone:
		queue_free()
		return
	clock += minf(delta, 0.05)
	modulate.a = minf(clock / DARKENS, 1.0)
	queue_redraw()
	if (View.fetch(strata, more) and View.Model.is_fetched() and World.is_prepared() and clock >= LEAST) or clock > MOST:
		_gone = true
		then.call()


func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), Ink.INK)
	var flicker := 1.0 + 0.02 * sin(clock * 9.0) + 0.015 * sin(clock * 23.0)
	for ring in 14:  # the light of a lantern
		draw_set_transform(FEET + Vector2(10, -60), 0.0, Vector2(1.0, 0.72))
		draw_circle(Vector2.ZERO, (330.0 - ring * 20.0) * flicker, Color(0.85, 0.6, 0.3, 0.022))
	draw_set_transform(Vector2.ZERO)
	Ink.draw(self, "open_grave", FEET - Vector2(68, 57) / 0.82 * SIZE, SIZE / 0.82)
	var beat := fmod(clock + 0.1, HEAVE)
	for i in 11:  # the last shovelful, from the blade over his shoulder; behind him, so that none of it hides his face
		var t := beat - THROWN - i * 0.011
		if t < 0.0 or t > 0.72:
			continue
		var push := Vector2(300.0 + 17.0 * (i * 7 % 11), -560.0 - 17.0 * (i * 4 % 11))
		var wide := 4.5 + i * 5 % 7
		draw_set_transform(FEET + Vector2(-70, -28) + push * t + Vector2(0, 850.0) * t * t, clock * 5.0 + i)
		var clod := PackedVector2Array([Vector2(-wide, -wide * 0.3), Vector2(-wide * 0.2, -wide * 0.8), Vector2(wide, -wide * 0.2), Vector2(wide * 0.4, wide * 0.7), Vector2(-wide * 0.6, wide * 0.6), Vector2(-wide, -wide * 0.3)])
		draw_colored_polygon(clod, Color("7a5238"))
		draw_polyline(clod, Color("120c10"), 2.0, true)
	draw_set_transform(Vector2.ZERO)
	Outfit.undertaker(self, outfit, "scoop", minf(beat, Ink.lasts(outfit[0], "scoop") - 0.01), 2, FEET, SIZE)
	Ink.poster(self, "Digging" + ".".repeat(1 + int(clock * 3.0) % 3), Vector2(556, 632), 36, Ink.BONE)
