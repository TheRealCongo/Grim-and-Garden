extends CanvasLayer
## Stays on top of everything: shows the frames per second if you want, and keeps quiet while you are in another window.

const Ink := preload("res://ui/ink.gd")
const Settings := preload("res://ui/settings.gd")

var _words := Control.new()
var _drawn := 0


func _ready() -> void:
	layer = 90
	process_mode = Node.PROCESS_MODE_ALWAYS
	_words.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_words.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_words.draw.connect(func():
		var text := "%d" % Engine.get_frames_per_second()
		var wide := Ink.width(text, 20) + 16.0
		_words.draw_rect(Rect2(_words.size.x - wide, _words.size.y - 28, wide, 28), Color(Ink.INK, 0.7))
		Ink.write(_words, text, Vector2(_words.size.x - wide + 8, _words.size.y - 8), 20, Ink.BONE))
	add_child(_words)


func _process(_delta: float) -> void:
	_drawn += 1
	if _drawn == 10:
		Settings.it_works()
	_words.visible = Settings.now.fps
	_words.queue_redraw()


func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_FOCUS_OUT and Settings.now.quiet_away:
		AudioServer.set_bus_mute(0, true)
	elif what == NOTIFICATION_APPLICATION_FOCUS_IN:
		AudioServer.set_bus_mute(0, Settings.now.Master == 0.0)
