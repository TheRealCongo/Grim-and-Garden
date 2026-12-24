extends "res://ui/plank.gd"
## One of the three things that could grow on you.

const Content := preload("res://content.gd")
const KINDS := {"rotten": "Rot", "bloom": "Bloom", "burrow": "Burrow"}

var id := ""
var partner := ""
var number := ""
var tier := 1  # which time it would grow
var up := 0.0  # 0..1: risen out of the soil
var over := false  # one of them has been picked ...
var kept := false  # ... and it was this one
var _wrap := 0.0  # how far the wreath has grown
var _wither := 0.0


func _init(what: String, box: Rect2, lean: float, with: String, key: String, times: int) -> void:
	super(Content.MUTATIONS[what].name, box, lean)
	id = what
	partner = with
	number = key
	tier = times


func _pressed() -> void:
	pass  # the screen has its own sound for it


func _process(delta: float) -> void:
	super(delta)
	_wrap = move_toward(_wrap, 1.0 if kept else 0.0, delta * 3.0)
	_wither = move_toward(_wither, 1.0 if over and not kept else 0.0, delta * 2.2)


func _draw() -> void:
	var family: String = Content.MUTATIONS[id].family
	var base := pose()
	base.origin += Vector2(0, 560.0 * (1.0 - ease(up, 0.35)) + 420.0 * _wither * _wither)
	base = base * Transform2D(0.25 * _wither * (1.0 if tilt > 0.0 else -1.0), Vector2.ZERO)
	draw_set_transform_matrix(base)
	var tint := Color.WHITE.lerp(Color(0.45, 0.38, 0.28, 0.0), _wither) * Color(1, 1, 1).lerp(Color(0.86, 0.84, 0.81), 1.0 - lit)
	var ink := Color(Ink.INK, 1.0 - _wither)
	var half := size / 2.0
	if Ink.picture("m_card_" + family) != null:
		if twin:  # the one in the middle is the other way round: two of a family may lie side by side
			draw_set_transform_matrix(base * Transform2D(Vector2.LEFT, Vector2.DOWN, Vector2.ZERO))
		Ink.draw(self, "m_card_" + family, -half, 1.0, tint)
		draw_set_transform_matrix(base)
	else:
		draw_rect(Rect2(-half, size), Ink.PAPER * tint)
	var wreath := maxf(_wrap, lit)
	if Ink.picture("m_wreath") != null and wreath > 0.0:
		Ink.draw(self, "m_wreath", Vector2(-180, -240) * lerpf(1.06, 1.0, wreath), lerpf(1.06, 1.0, wreath), Color(1, 1, 1, wreath))
	Ink.write_middle(self, KINDS[family] + ", " + ["new", "tier 2 of 3", "tier 3 of 3"][tier - 1], Vector2(0, -140), 19, Color(Content.FAMILY_COLORS[family].darkened(0.84), ink.a))
	Ink.icon(self, id, Vector2(0, -78 + 3.0 * sin(Time.get_ticks_msec() / 400.0 + tilt * 90.0) * lit), 100.0 + 8.0 * lit, tint)
	Ink.write_middle(self, label, Vector2(0, 6), Ink.fitting(label, 200.0, 28), ink)
	var text: String = Content.MUTATIONS[id].text if tier == 1 else Content.MUTATIONS[id].more[tier - 2]
	Ink.write_column(self, text.left(1).to_upper() + text.substr(1) + ".", Vector2(0, 34), 194.0, 20, ink)
	if partner != "":
		Ink.write_column(self, "Wakes " + partner, Vector2(0, 122), 194.0, 18, Color(Ink.BLOOD, ink.a))
	Ink.write_middle(self, number, Vector2(0, 150), 20, Color(ink, 0.95 * ink.a))
