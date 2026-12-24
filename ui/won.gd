extends "res://ui/ending.gd"
## Everybody is buried. He sits on top of it, with tea and company, and nothing is chasing him. Then the credits.

signal credits

const SUN := Vector2(452, 300)
const LEAVES := 16


func _add_planks() -> void:
	_page_size = 0.86
	_add("Roll the credits", Rect2(938, 470, 316, 96), -0.02, credits.emit, "it took a village")
	_add("Return to menu", Rect2(972, 586, 256, 64), 0.018, leave.emit)


func _ready() -> void:
	super()
	planks[0].grab_focus()


func _process(delta: float) -> void:
	_landed = true  # no stone here
	super(delta)


func _draw() -> void:
	Ink.draw(self, "won_sky", Vector2.ZERO)
	var risen := ease(_part(0.0, 1.6), 0.35)
	draw_set_transform(SUN + Vector2(0, 170.0 * (1.0 - risen)), clock * 0.05, Vector2.ONE * (1.0 + 0.012 * sin(clock * 1.3)))
	Ink.draw(self, "won_sun", Vector2(-380, -380))
	draw_set_transform(Vector2.ZERO)
	_draw_leaves(0)
	Ink.draw(self, "won_heap", Vector2.ZERO)
	_draw_sitter("gerald", Vector2(268, 520), Vector2(90, 214), 1.0, 0.7)
	_draw_sitter("sitting", Vector2(486, 592), Vector2(206, 482), 0.92, 0.0)
	_draw_leaves(1)
	_draw_page()


## They breathe. It is a good evening for it.
func _draw_sitter(id: String, at: Vector2, foot: Vector2, large: float, off: float) -> void:
	var breath := 0.008 * sin(clock * 1.7 + off)
	draw_set_transform(at, 0.006 * sin(clock * 0.8 + off), Vector2(1.0 - breath, 1.0 + breath) * large)
	Ink.draw(self, id, -foot)
	draw_set_transform(Vector2.ZERO)


## Some behind them, some in front.
func _draw_leaves(which: int) -> void:
	for i in range(which, LEAVES, 2):
		var part := fposmod(clock / (9.0 + i % 5) + i * 0.618, 1.0)
		var at := Vector2(lerpf(-60, 960, part), 60.0 + fmod(i * 137.0, 420.0) + 90.0 * part + 34.0 * sin(clock * 1.1 + i * 2.0))
		draw_set_transform(at, clock * (0.9 + 0.1 * (i % 4)) + i, Vector2(1.0, 0.5 + 0.5 * absf(sin(clock * 1.4 + i))) * (0.6 + 0.12 * (i % 4)))
		Ink.draw(self, "won_leaf", Vector2(-30, -20), 1.0, [Color.WHITE, Color("d8c0a0"), Color("c8d890")][i % 3])
	draw_set_transform(Vector2.ZERO)
