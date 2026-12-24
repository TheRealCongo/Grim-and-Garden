extends Node
## How much work the picture may be, as the settings have it. Below full size the world is drawn into a smaller picture of its
## own, which is then stretched over the window and sharpened; the writing on top always has every pixel. At full size
## nothing is in between.

const Settings := preload("res://ui/settings.gd")

const WORLD := 2  # the layer the world is on: the window skips it while the small picture shows it

var view: Node2D
var page: CanvasLayer
var small: SubViewport = null
var shown := CanvasLayer.new()
var _levels := {}  # paint -> how elaborate it is now
var _since := 0.0


func _init(of: Node2D) -> void:
	view = of
	add_to_group("picture")
	process_mode = PROCESS_MODE_ALWAYS


func _ready() -> void:
	page = view.get_node("../PageLayer")
	view.world.visibility_layer = WORLD
	shown.layer = 1  # where the page lies otherwise: under the HUD
	shown.visible = false
	var stretched := TextureRect.new()
	stretched.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	stretched.mouse_filter = Control.MOUSE_FILTER_IGNORE
	stretched.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	stretched.material = ShaderMaterial.new()
	stretched.material.shader = load("res://sharpen.gdshader")
	shown.add_child(stretched)
	add_child(shown)
	get_tree().root.size_changed.connect(_fit)
	adopt()


func _enter_tree() -> void:
	if not RenderingServer.frame_pre_draw.is_connected(_follow):
		RenderingServer.frame_pre_draw.connect(_follow)
	if is_node_ready():  # back from the title, where somebody may have been at the settings
		adopt()


func _exit_tree() -> void:
	RenderingServer.frame_pre_draw.disconnect(_follow)
	get_tree().root.canvas_cull_mask |= WORLD


## Takes over what the settings say.
func adopt() -> void:
	if not is_node_ready() and view.ground.material == null:
		return
	_repaint(view.page, "res://page.gdshader", Settings.preset("page"))
	_repaint(view.ground.material, "res://ground.gdshader", Settings.preset("ground"))
	view.page.set_shader_parameter("bright", Settings.now.brightness)
	view.take_pages(Settings.preset("small"))
	_since = 1.0
	if Settings.now.resolution < 1.0:
		if small == null:
			small = SubViewport.new()
			small.world_2d = view.get_world_2d()
			small.disable_3d = true
			small.size_2d_override_stretch = true
			small.gui_disable_input = true
			small.render_target_update_mode = SubViewport.UPDATE_ALWAYS
			add_child(small)
			page.reparent.call_deferred(small)  # the paper lies over the small picture
			shown.get_child(0).texture = small.get_texture()
		_fit()
	elif small != null:
		page.reparent.call_deferred(view.world)
		shown.get_child(0).texture = null
		small.queue_free()
		small = null
	shown.visible = small != null
	if small != null:
		get_tree().root.canvas_cull_mask &= ~WORLD
	else:
		get_tree().root.canvas_cull_mask |= WORLD


## A paint comes in three levels, chosen when it is mixed, so that the simple ones really are less work.
func _repaint(paint: ShaderMaterial, file: String, level: int) -> void:
	if _levels.get(file, 2) == level:
		return
	_levels[file] = level
	if level == 2:
		paint.shader = load(file)
		return
	var simple := Shader.new()
	simple.code = load(file).code.replace("#define LEVEL 2", "#define LEVEL %d" % level)
	paint.shader = simple


func _fit() -> void:
	if small == null:
		return
	var wide := view.get_viewport_rect().size
	var window := Vector2(get_tree().root.size)
	var pixels: float = minf(window.x / wide.x, window.y / wide.y) * Settings.now.resolution
	small.size = Vector2i((wide * pixels).round()).max(Vector2i(320, 180))
	small.size_2d_override = Vector2i(wide)
	view.page.set_shader_parameter("grain", 1.0 / Settings.now.resolution)
	view.ground.material.set_shader_parameter("grain", 1.0 / Settings.now.resolution)


## The small picture looks where the window looks. Asked at the last moment, when the camera has moved.
func _follow() -> void:
	if small != null:
		small.canvas_transform = get_tree().root.canvas_transform


## Lights are dear for weak cards: only the nearest few shine.
func _process(delta: float) -> void:
	_since += delta
	if _since < 0.25:
		return
	_since = 0.0
	var most: int = Settings.preset("glows")
	if most >= view.glows.size():
		for glow in view.glows:
			glow.enabled = true
		return
	var near: Array = range(view.glows.size())
	var here: Vector2 = view.world.player.position
	near.sort_custom(func(a, b): return view.glow_spots[a].distance_squared_to(here) < view.glow_spots[b].distance_squared_to(here))
	for i in near.size():
		view.glows[near[i]].enabled = i < most
