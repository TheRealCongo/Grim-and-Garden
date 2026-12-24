extends "res://ui/ending.gd"
## Between two worlds: a boss is beaten, and the next one has you by the sock. Keep going, or go home with the key.

signal down
signal home

const NEXT_LIGHT := {"widow": Color("b0567a"), "morell": Color("83a04c"), "count": Color("d08a38")}
const HELD := Vector2(480, 92)  # where the hand has him; he swings round it
const FALLS := 1.0  # seconds from "Keep going" to the next world
## What else is falling: lane, size, seconds for the way up, where it begins.
const DRIFTING := {"boot": [322.0, 0.9, 11.0, 0.55], "watch": [30.0, 0.7, 16.0, 0.75], "letter": [244.0, 0.75, 12.0, 0.3],
	"candle": [650.0, 0.6, 18.0, 0.62], "wreath": [906.0, 0.7, 15.0, 0.6]}

var _falling := -1.0  # seconds since the hand let go


## The large pictures of this screen, so that they can be loaded before it opens. `next`: the boss below, `boss`: the beaten one.
static func pictures(next: String, boss: String) -> Array:
	var all := ["shaft_back", "shaft_glow", "deep_" + next, "arm_" + next, "grip_" + next, "hanging", "hat", "gerald", "key_" + boss, "page"] + DRIFTING.keys().map(func(id): return "drift_" + id)
	return all.map(func(id): return "res://ui/pictures/%s.png" % id).filter(func(file): return ResourceLoader.exists(file))


func _add_planks() -> void:
	_page_size = 0.86
	_add("Keep going", Rect2(938, 470, 316, 96), -0.02, _let_go, run.next.name)
	_add("Return to menu", Rect2(962, 582, 276, 86), 0.018, home.emit, "the key is yours")


func _ready() -> void:
	super()
	planks[0].grab_focus()


func _input(event: InputEvent) -> void:
	Ink.notice(event)
	if event.is_pressed() and not event.is_echo() and not event is InputEventMouseMotion:
		clock = maxf(clock, ALL_THERE)


func _let_go() -> void:
	if _falling >= 0.0:
		return
	_falling = 0.0
	for plank in planks:
		plank.disabled = true
	Ink.sound("page_turn", 0.7)


func _process(delta: float) -> void:
	_landed = true  # no stone here
	super(delta)
	if _falling >= 0.0:
		_falling += delta
		for plank in planks:
			plank.modulate.a = 1.0 - _falling * 2.5
		if _falling >= FALLS:
			down.emit()


func _draw() -> void:
	var gone := maxf(_falling, 0.0) / FALLS
	var drop := gone * gone * 1000.0  # how far he has fallen
	var tint: Color = NEXT_LIGHT[run.next.boss]
	Ink.draw(self, "shaft_back", Vector2(0, -30.0 * (1.0 - ease(_part(0.0, 1.2), 0.4))))
	var glow := 330.0 + 14.0 * sin(clock * 1.4) + 1100.0 * gone * gone
	draw_texture_rect(Ink.picture("shaft_glow"), Rect2(-20, 720 - glow, 1320, glow), false, Color(tint, lerpf(0.62 + 0.06 * sin(clock * 2.1), 1.0, gone)))
	Ink.draw(self, "deep_" + run.next.boss, Vector2(0, 590 - 60.0 * gone))
	_draw_drifting(gone)
	draw_set_transform(Vector2(-260.0 * gone, 420.0 * gone + 5.0 * sin(clock * 0.9)))
	Ink.draw(self, "arm_" + run.next.boss, Vector2.ZERO)
	if gone > 0.0:  # it slipped
		Ink.draw(self, "grip_" + run.next.boss, Vector2.ZERO)
	_draw_gerald(gone)
	draw_set_transform_matrix(Transform2D(0.05 * sin(clock * 1.25) + gone * 0.6, HELD + Vector2(0, drop + 5.0 * sin(clock * 0.9))))
	Ink.draw(self, "hanging", Vector2(-155, -74), 0.8)
	if gone == 0.0:
		draw_set_transform(Vector2(0, 5.0 * sin(clock * 0.9)))
		Ink.draw(self, "grip_" + run.next.boss, Vector2.ZERO)
	draw_set_transform(Vector2(520 + 10.0 * sin(clock * 0.7), 654 + 8.0 * sin(clock * 1.1) + drop * 0.5), 0.22 + 0.16 * sin(clock * 0.8))
	Ink.draw(self, "hat", Vector2(-49, -56), 0.6)  # just out of reach
	draw_set_transform(Vector2.ZERO)
	_draw_key(_part(0.3, 0.5), gone)
	if gone < 0.6:
		_draw_page()
	if gone > 0.75:
		draw_rect(Rect2(Vector2.ZERO, size), Color(Ink.INK, (gone - 0.75) * 4.0))


## Things that were lost down here rise past.
func _draw_drifting(gone: float) -> void:
	for id: String in DRIFTING:
		var way: Array = DRIFTING[id]
		var part := fposmod(clock / way[2] + way[3], 1.0)
		draw_set_transform(Vector2(way[0] + 14.0 * sin(clock * 0.6 + way[3] * 9.0), lerpf(790, -70, part) - 1500.0 * gone), clock * (0.35 if way[3] < 0.5 else -0.28) + way[3] * 7.0, Vector2.ONE * way[1])
		Ink.draw(self, "drift_" + id, Vector2(-55, -55))
	draw_set_transform(Vector2.ZERO)


## Gerald was going this way anyway. Nothing ever covers him.
func _draw_gerald(gone: float) -> void:
	var part := fposmod((clock - 1.0) / 17.0, 1.0) * 1.7
	if clock > 1.0 and part < 1.0:
		draw_set_transform(Vector2(282 + 10.0 * sin(clock * 0.8), lerpf(-200, 800, part) - 900.0 * gone), 0.06 * sin(clock * 1.1), Vector2.ONE * 0.84)
		Ink.draw(self, "gerald", Vector2(-90, -110))
	draw_set_transform(Vector2.ZERO)


func _draw_key(shown: float, gone: float) -> void:
	var tint := Color(1, 1, 1, shown * (1.0 - gone))
	var down_to := Vector2(764, 40.0 - 90.0 * (1.0 - ease(shown, 0.3)) - 500.0 * gone)
	draw_line(Vector2(764, -10), down_to + Vector2(0, 6), Color(Ink.INK, tint.a), 4.0, true)
	draw_set_transform(down_to, 0.07 * sin(clock * 1.7))
	Ink.draw(self, "key_" + run.boss, Vector2(-60, -4), 1.0, tint)
	draw_set_transform(Vector2.ZERO)
	var words := _part(0.7, 0.4) * (1.0 - gone)
	Ink.write_column(self, run.key, Vector2(764, 338), 250, 28, Color(Ink.OCHRE, words), Ink.tall)
	Ink.write_column(self, "opens " + run.next.name.replace("The ", "the "), Vector2(764, 366), 210, 21, Color(Ink.BONE, words))
