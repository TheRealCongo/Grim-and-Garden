extends CanvasLayer
## What is seen first: black, the name of the studio fades in, the anvil falls beside it and the picture shakes. Once per start.
## It lies over the title, which is loaded behind it already. Any key, click, tap or button cuts it short.

signal over  ## everything has gone black: now the title may make itself heard

const Settings := preload("res://ui/settings.gd")
const Sound := preload("res://sound.gd")
const SETTLES := 3  # pictures: the first ones take long, everything has just been loaded, and the anvil would be down before its sound
const FADE_IN := 0.65  # s, the name
const WAITS := 0.45  # s, until the anvil is let go
const FALLS := 0.32
const HOLDS := 1.35
const FADE_OUT := 0.45
const LIFTS := 0.6  # the black, off the title
const FROM := -820.0
const SHAKES := 10.0  # px
const ASIDE := 38.0  # px: anvil and name are not equally wide, so that both together hang in the middle
const SHAKE := 0.22  # s

static var _seen := false

var _shaking := 0.0
var _tween: Tween
var _done := false

@onready var black: ColorRect = $Black
@onready var middle: Control = $Middle
@onready var words: VBoxContainer = $Middle/Words
@onready var anvil: Sprite2D = $Middle/Anvil
@onready var sparks: CPUParticles2D = $Middle/Sparks


## Only for the game itself, on its first title: not when a run is left, and not in tests, which build their own title.
static func is_due(title: Node) -> bool:
	return not _seen and title.get_tree().current_scene == title


func _ready() -> void:
	_seen = true
	var lies := anvil.position.y
	var size := anvil.scale
	words.modulate.a = 0.0
	anvil.position.y = FROM
	_tween = create_tween()
	_tween.tween_property(words, "modulate:a", 1.0, FADE_IN).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)
	_tween.parallel().tween_property(anvil, "position:y", lies, FALLS).set_delay(WAITS).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	_tween.tween_callback(_lands)
	_tween.tween_property(anvil, "scale", size * Vector2(1.12, 0.88), 0.05).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	_tween.tween_property(anvil, "scale", size, 0.14).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	_tween.tween_interval(HOLDS)
	_tween.tween_property(middle, "modulate:a", 0.0, FADE_OUT)
	_tween.tween_callback(_lift)
	_tween.pause()
	for i in SETTLES:
		await get_tree().process_frame
	if _done:
		return
	Sound.play("studio_anvil")  # one piece from the rush of air to the end of the ring, its blow at 0.77 s, where WAITS and FALLS put the landing
	_tween.play()


func _process(delta: float) -> void:
	_shaking = maxf(_shaking - delta, 0.0)
	var far: float = SHAKES * _shaking / SHAKE * Settings.now.get("shake", 1.0)
	middle.position = middle.get_viewport_rect().size / 2.0 + Vector2(ASIDE, 0) + Vector2(randf_range(-far, far), randf_range(-far, far))


## Whatever is pressed is meant for this, not for the title behind it.
func _input(event: InputEvent) -> void:
	if _done:
		return
	if event is InputEventKey or event is InputEventMouseButton or event is InputEventJoypadButton or event is InputEventScreenTouch:
		get_viewport().set_input_as_handled()
		if event.is_pressed() and not event.is_echo():
			_lift()


func _lands() -> void:
	_shaking = SHAKE
	sparks.restart()


func _lift() -> void:
	_done = true
	_tween.kill()
	Sound.stop("studio_anvil")  # or it would ring on into the music of the title
	middle.hide()
	over.emit()
	_tween = create_tween()
	_tween.tween_property(black, "color:a", 0.0, LIFTS)
	_tween.tween_callback(queue_free)
