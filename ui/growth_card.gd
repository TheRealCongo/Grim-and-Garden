extends "res://ui/plank.gd"
## One of the three things that could grow on you.

const Content := preload("res://content.gd")
const KINDS := {"rotten": "Rot", "bloom": "Bloom", "burrow": "Burrow"}

const ROOM := 98.0  # for the text above the red board

var id := ""
var old := ""  # what it would take the place of
var then := ""  # which pairs it would wake or end
var number := ""
var tier := 1  # which time it would grow
var up := 0.0  # 0..1: risen out of the soil
var over := false  # one of them has been picked ...
var kept := false  # ... and it was this one
var _wrap := 0.0  # how far the wreath has grown
var _wither := 0.0


func _init(what: String, box: Rect2, lean: float, with: Array, key: String, times: int) -> void:
	super(Content.MUTATIONS[what].name, box, lean)
	id = what
	old = with[0]
	then = with[1]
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
	var paper := tint if old == "" else tint * Color(0.93, 0.74, 0.68)  # something would have to go for it
	var ink := Color(Ink.INK, 1.0 - _wither)
	var half := size / 2.0
	if Ink.picture("m_card_" + family) != null:
		if twin:  # the one in the middle is the other way round: two of a family may lie side by side
			draw_set_transform_matrix(base * Transform2D(Vector2.LEFT, Vector2.DOWN, Vector2.ZERO))
		Ink.draw(self, "m_card_" + family, -half, 1.0, paper)
		draw_set_transform_matrix(base)
	else:
		draw_rect(Rect2(-half, size), Ink.PAPER * paper)
	var wreath := maxf(_wrap, lit)
	if Ink.picture("m_wreath") != null and wreath > 0.0:
		Ink.draw(self, "m_wreath", Vector2(-180, -240) * lerpf(1.06, 1.0, wreath), lerpf(1.06, 1.0, wreath), Color(1, 1, 1, wreath))
	var taken := old != ""
	var info: Dictionary = Content.MUTATIONS[id]
	Ink.write_middle(self, Content.PLACES[info.place], Vector2(0, -156), 22, ink)
	Ink.write_middle(self, KINDS[family] + ", " + ["new", "tier 2 of 3", "tier 3 of 3"][tier - 1], Vector2(0, -136), 18, Color(Content.FAMILY_COLORS[family].darkened(0.84), ink.a))
	var rise := 20.0 if taken else 0.0  # the red board takes its room from the picture
	Ink.icon(self, id, Vector2(0, -78 - rise * 0.5 + 3.0 * sin(Time.get_ticks_msec() / 400.0 + tilt * 90.0) * lit), 92.0 - rise + 8.0 * lit, tint)
	Ink.write_middle(self, label, Vector2(0, -2 - rise), Ink.fitting(label, 200.0, 28), ink)
	var text := Content.does(id, tier)
	text = text.left(1).to_upper() + text.substr(1) + "."
	var low := 146.0  # the text ends above this
	if then != "":
		Ink.write_middle(self, then, Vector2(0, 142 if not taken else 156), Ink.fitting(then, 200.0, 18), Color(Ink.BLOOD, ink.a))
		low = 126.0
	if taken:  # a red board nailed across it, with what would go
		low = 92.0
		var gone: String = "Replaces " + Content.MUTATIONS[old].name
		Ink.strip(self, "coffin_lit", Rect2(-146, 92, 292, 46), 62, Color(1, 1, 1, ink.a))
		Ink.icon(self, old, Vector2(-112, 115), 44.0, tint)
		Ink.write_middle(self, gone, Vector2(18, 122), Ink.fitting(gone, 200.0, 21), Color(Ink.BONE, ink.a))
	Ink.write_column(self, text, Vector2(0, 26 - rise), 200.0, small(text, ROOM if taken else low - 14.0), ink)
	Ink.write_middle(self, number, Vector2(0, 166 if not taken else 184), 20, Color(ink, 0.95 * ink.a))


## The largest writing that fits into so much height.
static func small(text: String, high: float) -> int:
	var fits := 20
	while fits > 14 and Ink.plain.get_multiline_string_size(text, HORIZONTAL_ALIGNMENT_CENTER, 200.0, fits).y > high:
		fits -= 1
	return fits
