extends "res://ui/thing.gd"
## The gramophone in the greenhouse. Everybody you have buried leaves a record; a press puts on the next one. While it is
## chosen it shows its sleeves, also those that are still empty.

const Ledger := preload("res://ledger.gd")
const Sound := preload("res://sound.gd")
const Settings := preload("res://ui/settings.gd")
const Content := preload("res://content.gd")

const SLEEVE := 52.0
const HORN := Vector2(34, 44)  # the near lip of its mouth
const COLORS := {"": Color("a04526"), "duke": Color("80577a"), "widow": Color("c98f86"), "morell": Color("4c6a5c"), "count": Color("5f7a3a")}
var clock := 0.0  # stands still while nothing is to be heard


func _init(box: Rect2, at: Vector2) -> void:
	super("Gramophone", box, "gramophone", at, 152, 0.02, 14)


## The title's own tune first, then whoever has left one.
static func shelf() -> Array:
	return [""] + Sound.records()


static func on() -> String:
	return Ledger.record if Ledger.record in Sound.records() else ""


static func whose(boss: String) -> String:
	if boss == "":
		return "House music"
	for strata in Content.STRATA:
		if strata.boss == boss:
			return strata.key.replace("The ", "").replace(" Key", " record")
	return ""


func _pressed() -> void:
	var records := shelf()
	if records.size() == 1:
		shudder = 1.0
		Ink.sound("menu_refused")
		return
	Sound.put_on(records[(records.find(on()) + 1) % records.size()])


static func is_heard() -> bool:
	return Settings.now.Master > 0.0 and Settings.now.Music > 0.0


func _process(delta: float) -> void:
	super(delta)
	if is_heard():
		clock += delta


func _draw() -> void:
	super()
	for i in 3:  # what comes out of the horn
		var way := fmod(clock * 0.22 + i / 3.0, 1.0)
		var at := HORN + Vector2(-38.0 * way + 9.0 * sin(clock * 1.7 + i * 2.1), -118.0 * way)
		_note(Transform2D(0.3 * sin(clock * 1.3 + i), at), sin(PI * way) * (0.85 if is_heard() else 0.0), i == 1)
	if lit > 0.0:
		_draw_sleeves(lit)


func _note(base: Transform2D, seen: float, double: bool) -> void:
	draw_set_transform_matrix(base)
	for shadow in [true, false]:
		var color := Color(Ink.INK if shadow else Ink.BONE, seen)
		var thick := 5.0 if shadow else 0.0
		for x: float in ([0.0, 13.0] if double else [0.0]):
			draw_circle(Vector2(x, 0), 4.6 + thick / 2.0, color, true, -1.0, true)
			draw_line(Vector2(x + 3.8, 0), Vector2(x + 3.8, -19), color, 2.0 + thick, true)
		draw_line(Vector2(3.8, -19), Vector2(16.8, -19) if double else Vector2(11, -11), color, 3.6 + thick, true)
	draw_set_transform_matrix(Transform2D.IDENTITY)


## A card over the horn: what is on, what can be put on, and what somebody still has.
func _draw_sleeves(seen: float) -> void:
	var all: Array = [""] + Sound.RECORDS
	var have := shelf()
	var step := SLEEVE + 5.0
	var wide_card := step * all.size() + 64.0
	var box := Rect2((size.x - wide_card) / 2.0, -190.0 - 8.0 * seen, wide_card, 190.0)
	draw_set_transform_matrix(Transform2D.IDENTITY)
	Ink.card(self, box)
	Ink.write_middle(self, whose(on()), Vector2(box.get_center().x, box.position.y + 46.0), 24, Ink.BLOOD, Ink.tall)
	for i in all.size():
		var middle := box.position + Vector2(32.0 + step * (i + 0.5), 92.0)
		var boss: String = all[i]
		draw_set_transform(middle, 0.05 * sin(i * 2.7 + 0.6), Vector2.ONE * (1.1 if boss == on() else 0.94))
		var sleeve := Rect2(-SLEEVE / 2.0, -SLEEVE / 2.0, SLEEVE, SLEEVE)
		if boss in have:
			draw_rect(sleeve, COLORS[boss])
			var texture := Ink.picture("x_hat" if boss == "" else "killer_" + boss)
			var part := texture.get_size() * (SLEEVE - 8.0) / maxf(texture.get_width(), texture.get_height())
			draw_texture_rect(texture, Rect2(-part / 2.0, part), false)
		else:
			draw_rect(sleeve, Color(Ink.INK, 0.2))
			Ink.write_middle(self, "? ? ?", Vector2(0, 7), 19, Ink.WRITTEN, Ink.tall)
		draw_rect(sleeve, Ink.INK, false, 3.0 if boss == on() else 1.8, true)
	draw_set_transform(Vector2.ZERO)
	var text := "All of them. Nobody left to complain." if have.size() == all.size() else "Empty sleeves: bury the owner first."
	Ink.write_middle(self, text, Vector2(box.get_center().x, box.end.y - 38.0), Ink.fitting(text, box.size.x - 70.0, 20))
