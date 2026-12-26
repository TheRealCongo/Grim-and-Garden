extends Node2D
## Stubborn Mold on the screen: a tuft beside the health bar for each time it can still catch a killing blow, and an empty one for each
## time it has. When it does, that tuft bursts, and in the same moment one jumps out of his belly, with crumbs and splinters of bone.
## The last time they are only dust. Nothing waits for it, and it can start over halfway. The light that runs round him is in view.gd.
## Everything is in the measures of the screen, so it does not matter how the world below is drawn.

const Ink := preload("res://ui/ink.gd")

const ROW := Vector2(370, 29)  # the first tuft: right of the health bar, on its height. The bar is always as long as this
const APART := 31.0  # with a gap, or they are a caterpillar
const SIZE := 0.84
const TIME := 0.75
const CRUMBS := 15

var time := INF  # since the blow
var left := 0  # how often it can still save him
var of := 0
var belly := Vector2.ZERO  # where he is on the screen
var _used := 0
var _player: Node2D


## Once for each picture. `at`: the middle of him on the screen.
func follow(player: Node2D, at: Vector2, delta: float) -> void:
	if player != _player:
		_player = player
		_used = player.mold_used
		time = INF
	belly = at
	var tiers: int = player.tier("mold")
	if player.mold_used > _used:
		time = 0.0
	elif time < INF:
		time += delta
		if time > TIME or player.hp <= 0.0:
			time = INF
	elif tiers == of and left == tiers - player.mold_used:
		return
	_used = player.mold_used
	of = tiers
	left = maxi(of - _used, 0)
	queue_redraw()


func _draw() -> void:
	if of == 0:
		return
	for i in of:
		var bursts := i == left and time < 0.08  # it swells, and is gone
		_put("mold_tuft" if i < left or bursts else "mold_gone", ROW + Vector2(APART * i, 0), SIZE * (1.0 + (5.0 * time if bursts else 0.0)))
	if time == INF:
		return
	var bits := "mold_dust_%d" if left == 0 else "mold_crumb_%d"
	if time >= 0.08:
		for i in 5:
			var old := time - 0.08
			var away := Vector2.from_angle(i * 2.2) * (14.0 + 5.0 * i) * _soft(old / 0.2) + Vector2(0, 190.0 * old * old)
			_put(bits % (i % 4), ROW + Vector2(APART * left, 0) + away, (0.75 - 0.08 * i) * (1.0 - smoothstep(0.2, 0.5, old)), i * 2.0 + 6.0 * old)
	_draw_burst(bits)


## Upwards: a ring round him would look like one more warning on the ground.
func _draw_burst(bits: String) -> void:
	if time < 0.42:
		var up := 78.0 * _soft(time / 0.3)
		var size := 0.5 + 0.8 * _soft(time / 0.16)
		_put("mold_tuft" if left > 0 or time < 0.26 else "mold_dust_0", belly - Vector2(0, 6.0 + up), size * (1.0 - smoothstep(0.3, 0.42, time)), 0.5 * sin(time * 22.0))
	for i in CRUMBS:
		var side := (i + 0.5) / CRUMBS * 2.0 - 1.0  # -1 left .. 1 right
		var size := (0.75 + 0.35 * absf(sin(i * 3.1))) * _soft(time / 0.1)
		var high := 62.0 + 48.0 * absf(sin(i * 7.7))  # low: over his hat there is often a boss
		var falls := maxf(time - 0.24 - 0.08 * absf(sin(i * 5.3)), 0.0)
		var at := belly + Vector2.from_angle(-PI / 2.0 + side * 1.35) * (24.0 + high * _soft(time / 0.26)) + Vector2(side * 90.0 * falls, 420.0 * falls * falls)
		_put("mold_chip_%d" % (i % 2) if i % 3 == 1 else bits % (i % 4), at, size * (1.0 - smoothstep(0.12, 0.38, falls)), i * 2.0 + time * 7.0)


func _put(id: String, at: Vector2, size: float, turn := 0.0) -> void:
	var texture := Ink.picture(id)
	var full := texture.get_size() / 2.0
	draw_set_transform(at, turn, Vector2.ONE * size)
	draw_texture_rect(texture, Rect2(-full / 2.0, full), false)
	draw_set_transform(Vector2.ZERO)


func _soft(part: float) -> float:  # fast, then slower
	return 1.0 - pow(1.0 - clampf(part, 0.0, 1.0), 3.0)
