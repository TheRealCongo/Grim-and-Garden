extends "res://ui/plank.gd"
## An upgrade on the shelves of the potting bench: the thing itself and its label. A click picks it, another one buys it.

const REST := 150.0  # where the shelf is, from the top of the button

var id := ""
var progress: RefCounted
var stamp := 0.0  # jumps to 1 when bought
var _only_picked := false


func _init(upgrade: String, the_progress: RefCounted, box: Rect2, lean: float) -> void:
	super(the_progress.UPGRADES[upgrade].name, box, lean)
	id = upgrade
	progress = the_progress
	mouse_entered.disconnect(grab_focus)  # or the way to the Buy button would change your choice
	focus_entered.connect(func(): _only_picked = Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT))


## Whether this press was the click that picked it.
func only_picked() -> bool:
	var was := _only_picked
	_only_picked = false
	return was


func _pressed() -> void:
	pass  # the bench knows whether you bought it


func _process(delta: float) -> void:
	super(delta)
	stamp = move_toward(stamp, 0.0, delta * 1.8)


func _draw() -> void:
	var price: int = progress.price(id)
	var most: int = progress.UPGRADES[id].levels
	var able: bool = price <= progress.seeds
	var x := size.x / 2.0
	if lit > 0.0:
		Ink.draw(self, "hole", Vector2(x - 83.0 * lit, REST - 4.0 - 151.0 * lit), 0.755 * lit)
	var lift := maxf(lit, 0.35 if is_hovered() else 0.0)
	var grown := 0.78 + 0.03 * lift + 0.22 * sin(stamp * PI) - 0.05 * kick
	draw_set_transform(Vector2(x, REST - 3.0 * lift), shudder * sin(shudder * 40.0) * 0.08, Vector2.ONE * grown)
	Ink.draw(self, id if able else id + "_dear", Vector2(-80, -186))
	draw_set_transform(Vector2(x, REST + 44.0), tilt + shudder * sin(shudder * 40.0) * 0.04)
	Ink.draw(self, other("label_plain" if able else "label_dear"), Vector2(-101, -32))
	if lit > 0.0:
		Ink.draw(self, "label_lit", Vector2(-101, -32), 1.0, Color(1, 1, 1, lit))
	var color := Ink.WRITTEN.lerp(Ink.BONE, lit)
	Ink.write_middle(self, label, Vector2(-2, -5), 22, color)
	Ink.tally(self, Vector2(-86, 18), progress.level(id), most, color, 13.0 if most < 6 else 11.0)
	if price == 0:
		Ink.write_middle(self, "full", Vector2(62, 23), 21, Ink.LEAF.darkened(0.3).lerp(Ink.BONE, lit))
	else:
		Ink.draw(self, "seed", Vector2(36, 2), 0.85)
		Ink.write(self, str(price), Vector2(60, 24), 24, color)
		if not able:  # crossed out
			draw_line(Vector2(34, 27), Vector2(90, 8), Ink.BLOOD.lerp(Ink.BONE, lit), 2.6, true)
