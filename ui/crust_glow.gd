extends Node2D
## The crust on the screen: a glowing blue outline round the coffin of health while it is there. It flashes with each blow it takes and
## gets more cracks the less of it is left. The blow that uses it up breaks it into splinters of light, once and short. Nothing waits
## for it. Breathing and flashing only change how strong it shines, so nothing is drawn anew.

const Ink := preload("res://ui/ink.gd")

const EDGE := Vector2(25, 25)  # of the picture, round the coffin
const COFFIN := Vector2(266, 52)
const TIME := 0.65
const BITS := 26
const FLASH := 0.22  # seconds
const CRACKS: Array[Vector2] = [Vector2(212, -1), Vector2(96, 53), Vector2(58, -2), Vector2(238, 53), Vector2(146, -1)]  # in this order, on the outline

var time := INF  # since it broke
var glow := 0.0  # 1 while there is a crust
var cracks := 0  # how many of them show
var _hit := 0.0  # runs down after a blow
var _had := 0.0
var _player: Node2D
var _clock := 0.0
var _drawn_time := INF


## Once for each picture.
func follow(player: Node2D, delta: float) -> void:
	if player != _player:
		_player = player
		_had = player.crust
		time = INF
		queue_redraw()
	_clock += delta
	if _had > 0.0 and player.crust <= 0.0 and player.hp > 0.0:
		time = 0.0
		glow = 0.0
	elif player.crust > 0.0 and _had <= 0.0:
		time = INF
		queue_redraw()
	elif time < INF:
		time += delta
		if time > TIME:
			time = INF
	if player.crust > 0.0 and player.crust < _had:
		_hit = 1.0
	_hit = move_toward(_hit, 0.0, delta / FLASH)
	_had = player.crust
	var worn := clampi(int((1.0 - player.crust / maxf(player.crust_max(), 1.0)) * (CRACKS.size() + 1)), 0, CRACKS.size())
	if worn != cracks:
		cracks = worn
		queue_redraw()
	if player.crust > 0.0:
		glow = move_toward(glow, 1.0, delta * 5.0)
	else:
		glow = 0.0
	self_modulate = Color.WHITE.lerp(Color(2.2, 2.0, 1.6), _hit) if time == INF else Color.WHITE
	self_modulate.a = glow * (0.9 + 0.1 * sin(_clock * 2.6)) if time == INF else 1.0
	if time < INF or _drawn_time < INF:
		_drawn_time = time
		queue_redraw()


func _draw() -> void:
	if time == INF:
		if _had > 0.0:
			Ink.draw(self, "health_shield", -EDGE)
			for i in cracks:
				var lean := 3.0 if i % 2 == 0 else -3.0
				var line := PackedVector2Array([Vector2(-lean, -9), Vector2(lean, -3), Vector2(-lean, 2), Vector2(lean * 0.6, 9)])
				for k in line.size():
					line[k] += CRACKS[i]
				draw_polyline(line, Ink.INK, 4.0)
		return
	if time < 0.07:  # once more, bright, a little too large
		var size := 1.0 + 0.8 * time
		Ink.draw(self, "health_shield", COFFIN / 2.0 - (COFFIN / 2.0 + EDGE) * size, size, Color(1.5, 1.8, 2.0))
	for i in BITS:  # out from all round the edge
		var way := TAU * (i + 0.5) / BITS
		var from := COFFIN / 2.0 + Vector2(cos(way) * COFFIN.x, sin(way) * COFFIN.y) / 2.0
		var far := 34.0 + 62.0 * absf(sin(i * 5.7))
		var part := clampf(time / TIME, 0.0, 1.0)
		var at := from + Vector2.from_angle(way + 0.5 * sin(i * 3.1)) * Vector2(1.0, 0.8) * far * (1.0 - pow(1.0 - part, 3.0)) + Vector2(0, 60.0 * part * part)
		var texture := Ink.picture("shield_bit_%d" % (i % 4))
		var full := texture.get_size() / 2.0
		draw_set_transform(at, i * 1.9 + part * (3.0 if i % 2 == 0 else -3.0), Vector2.ONE * (0.7 + 0.7 * absf(sin(i * 2.3))) * (1.0 - 0.4 * part))
		draw_texture_rect(texture, Rect2(-full / 2.0, full), false, Color(1, 1, 1, 1.0 - smoothstep(0.45, 1.0, part)))
	draw_set_transform(Vector2.ZERO)
