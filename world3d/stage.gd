extends SubViewport
## A sheet of characters, painted anew for every frame: each of them stands in a cell of its own, in three dimensions, seen from
## where the picture is seen from. The view then draws the cells in its own order, like the frames of a sheet from the disk.
## One unit is a tile; y is up.

const Model := preload("res://world3d/model.gd")
const WIDE := 67.882  # flat pixels for one unit across the screen
const FAR := 60.0
const FLOATS := 20  # a place, a colour, and four numbers
const WIDTHS := [1022, 2046, 4094]  # no picture on the disk has one of these: view.gdshader knows the cells by it
const STEP := 128
const COARSER := 0.7  # the shadows are painted that much smaller
const PATIENCE := 45  # frames until a sheet that has become too large gets smaller: all of it is work, also where nobody stands
const GAP := 3  # pixels round a cell
const NEW := [5, 250]  # frames and milliseconds: the card may need as long for whoever it has not painted yet, and leaves him out until then
const KEY := Vector3(-0.578, 0.505, 0.641)  # where the light comes from, as seen on the screen: always the same

## The same cells once more, seen from the light: where something else is nearer to it, there is shadow.
class Shadows extends SubViewport:
	var camera := Camera3D.new()

	func _init() -> void:
		own_world_3d = true
		gui_disable_input = true
		positional_shadow_atlas_size = 0
		render_target_update_mode = SubViewport.UPDATE_ALWAYS
		size = Vector2i(WIDTHS[0], STEP)
		var dark := Environment.new()
		dark.background_mode = Environment.BG_COLOR
		dark.background_color = Color.BLACK
		camera.environment = dark
		camera.projection = Camera3D.PROJECTION_ORTHOGONAL
		camera.near = 1.0
		camera.far = FAR * 2.0
		add_child(camera)

	func _ready() -> void:
		camera.make_current()


## Where the cells go: row after row.
class Rows:
	var next := Vector2i.ZERO
	var high := 0
	var idle := 0
	var most := 0  # that it needed since

	func begin() -> void:
		next = Vector2i.ZERO
		high = 0

	func room(pixels: Vector2, sheet: SubViewport) -> Vector2:
		var needs := Vector2i(pixels.ceil()) + Vector2i(GAP, GAP) * 2
		if needs.x > sheet.size.x:
			sheet.size.x = WIDTHS.filter(func(width): return width >= mini(needs.x, WIDTHS[-1]))[0]
		if next.x + needs.x > sheet.size.x:
			next = Vector2i(0, next.y + high)
			high = 0
		var at := next
		next.x += needs.x
		high = maxi(high, needs.y)
		if next.y + high > sheet.size.y:
			sheet.size.y = ceili((next.y + high) / float(STEP)) * STEP
			idle = 0
		return Vector2(at + Vector2i(GAP, GAP))

	## It grows at once, and shrinks when it has been too large for a while.
	func finish(sheet: SubViewport) -> void:
		most = maxi(most, maxi(ceili((next.y + high) / float(STEP)), 1) * STEP)
		idle = idle + 1 if most < sheet.size.y else 0
		if idle > PATIENCE:
			sheet.size.y = most
		if idle == 0 or idle > PATIENCE:
			idle = 0
			most = 0


## Many of one kind, handed to the graphics card in one piece.
class Crowd:
	var many := MultiMesh.new()
	var node := MultiMeshInstance3D.new()
	var room := 0

	func _init(mesh: Mesh, material: Material, stage: Node) -> void:
		many.transform_format = MultiMesh.TRANSFORM_3D
		many.use_colors = true
		many.use_custom_data = true
		many.mesh = mesh
		node.multimesh = many
		node.custom_aabb = AABB(Vector3(-1000, -1000, -1000), Vector3(2000, 2000, 2000))
		node.material_override = material
		stage.add_child(node)
		RenderingServer.multimesh_set_custom_aabb(many.get_rid(), node.custom_aabb)

	func show(list: PackedFloat32Array) -> void:
		var count := list.size() / FLOATS
		node.visible = count > 0
		if not node.visible:
			return
		if count > room:
			room = maxi(count, room * 2 + 4)
			many.instance_count = room
		many.visible_instance_count = count
		var whole := list.duplicate()
		whole.resize(room * FLOATS)
		RenderingServer.multimesh_set_buffer(many.get_rid(), whole)


## Everybody of one kind: the bodies, their ink, and what the light sees of them.
class Kind:
	var here := PackedFloat32Array()  # FLOATS for each of them, for the bodies and the ink
	var there := PackedFloat32Array()  # and for the light
	var crowds: Array[Crowd]
	var since := [Engine.get_process_frames(), Time.get_ticks_msec()]

	func _init(model: Model, stage: Node, shadows: SubViewport) -> void:
		crowds = [Crowd.new(model.meshes.faces, model.look("", shadows.get_texture()), stage), Crowd.new(model.meshes.ink, model.look("INK"), stage), Crowd.new(model.meshes.cast, model.look("CASTS"), shadows)]
		if model.meshes.has("air"):
			crowds.append(Crowd.new(model.meshes.air, model.look("AIR", shadows.get_texture()), stage))

	func show() -> void:
		crowds[0].show(here)
		crowds[1].show(here)
		crowds[2].show(there)
		if crowds.size() > 3:
			crowds[3].show(here)
		here.clear()
		there.clear()

	func free_all() -> void:
		for crowd in crowds:
			crowd.node.queue_free()

var fine := 1.0  # pixels in here for one flat pixel
var shadows := Shadows.new()
var casts := true
var _kinds := {}  # model -> Kind
var _blobs: Crowd
var _dark := PackedFloat32Array()  # FLOATS for each of those
var _camera := Camera3D.new()
var _here := Rows.new()
var _there := Rows.new()


func _init() -> void:
	own_world_3d = true
	transparent_bg = true
	gui_disable_input = true
	positional_shadow_atlas_size = 0
	render_target_update_mode = SubViewport.UPDATE_ALWAYS
	size = Vector2i(WIDTHS[0], STEP)
	_camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	_camera.near = 1.0
	_camera.far = FAR * 2.0
	add_child(_camera)


func _ready() -> void:
	add_child(shadows)
	RenderingServer.viewport_set_parent_viewport(shadows.get_viewport_rid(), get_viewport_rid())  # so it is painted before this
	_camera.make_current()
	var square := ArrayMesh.new()
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = PackedVector3Array([Vector3(0, 0, 0), Vector3(1, 0, 0), Vector3(1, 0, 1), Vector3(0, 0, 1)])
	arrays[Mesh.ARRAY_TEX_UV] = PackedVector2Array([Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 1)])
	arrays[Mesh.ARRAY_INDEX] = PackedInt32Array([0, 1, 2, 0, 2, 3])
	square.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	var dark := ShaderMaterial.new()
	dark.shader = load("res://world3d/blob.gdshader")
	dark.render_priority = -1
	_blobs = Crowd.new(square, dark, self)


## An empty sheet. `laid`: how the land lies, as the view has it.
func begin(laid: Transform2D, pixels: float) -> void:
	fine = pixels
	var right := Vector3(laid.x.x, 0, laid.y.x).normalized()
	var back := Vector3(laid.x.y, 0, laid.y.y).normalized() * cos(PI / 6.0) + Vector3(0, 0.5, 0)
	_camera.basis = Basis(right, back.cross(right), back)
	var key := _camera.basis * KEY
	var across := Vector3.UP.cross(key).normalized()
	shadows.camera.basis = Basis(across, key.cross(across), key)
	_here.begin()
	_there.begin()


## Room for somebody who reaches so far, see reach() in model.gd. The box is in flat pixels round his feet, and there is as much of
## the sheet for it as `size_share` asks.
func cell(reach: Array[Rect2], size_share := 1.0) -> Dictionary:
	var box := Rect2(reach[0].position * WIDE, reach[0].size * WIDE)
	var pixels := fine * size_share
	var place := {"box": box, "source": Rect2(_here.room(box.size * pixels, self), box.size * pixels), "size": size_share}
	place.foot = place.source.position - box.position * pixels
	if casts:
		var far := 0.0
		for one in reach:
			far = maxf(far, maxf(maxf(-one.position.x, one.end.x), maxf(-one.position.y, one.end.y)))
		pixels *= COARSER
		place.shadow = _there.room(reach[1].size * WIDE * pixels, shadows) - reach[1].position * WIDE * pixels
		place.deep = 0.45 / (far * 1.42 * size_share)
	return place


## Somebody into a cell; several who belong together may share one.
## `hole`: see body.gdshader.
func put(id: String, place: Dictionary, facing: float, column: int, hole := 0.0) -> void:
	var kind: Kind = _kinds.get(id)
	if kind == null:
		kind = Kind.new(Model.of(id), self, shadows)
		_kinds[id] = kind
	var c: float = cos(facing) * place.size
	var s: float = sin(facing) * place.size
	var flows: Array = Model.of(id).flows
	var flow: float = flows[column] if not flows.is_empty() else 0.0
	var at := _at(place.foot, _camera.basis)
	kind.here.append_array([c, 0.0, -s, at.x, 0.0, place.size, 0.0, at.y, s, 0.0, c, at.z, hole, flow, 1.0, 1.0, column, place.get("deep", 0.0), place.shadow.x if casts else 0.0, place.shadow.y if casts else 0.0])
	if casts:
		at = _at(place.shadow / COARSER, shadows.camera.basis)
		kind.there.append_array([c, 0.0, -s, at.x, 0.0, place.size, 0.0, at.y, s, 0.0, c, at.z, 1.0, flow, 1.0, 1.0, column, place.deep, 0.0, 0.0])


## Whether he is sure to be seen in his cell.
func sure(id: String) -> bool:
	var kind: Kind = _kinds.get(id)
	return kind != null and Engine.get_process_frames() - kind.since[0] > NEW[0] and Time.get_ticks_msec() - kind.since[1] > NEW[1]


## The soft shadow under him, `wide` units to each side; `before` him, if he does not stand where his feet were.
func shade(place: Dictionary, wide: float, before := Vector3.ZERO, much := 0.34) -> void:
	var w: float = wide * 2.5 * place.size
	var at: Vector3 = _at(place.foot, _camera.basis) + before * place.size
	_dark.append_array([w, 0.0, 0.0, at.x - w / 2.0, 0.0, 1.0, 0.0, at.y, 0.0, 0.0, w, at.z - w / 2.0, 1.0, 1.0, 1.0, much, 0.0, 0.0, 0.0, 0.0])


## Where a pixel of the sheet is in the room, for whoever looks at it like that.
func _at(pixel: Vector2, seen: Basis) -> Vector3:
	return (seen.x * pixel.x - seen.y * pixel.y) / (WIDE * fine)


## Everybody has a cell: hands it all over.
func finish() -> void:
	_here.finish(self)
	_there.finish(shadows)
	var busy := _kinds.values().any(func(kind): return not kind.here.is_empty())
	render_target_update_mode = SubViewport.UPDATE_ALWAYS if busy else SubViewport.UPDATE_DISABLED
	shadows.render_target_update_mode = SubViewport.UPDATE_ALWAYS if busy and casts else SubViewport.UPDATE_DISABLED
	_look(_camera, Vector2(size))
	_look(shadows.camera, Vector2(shadows.size) / COARSER)
	for kind: Kind in _kinds.values():
		kind.show()
	_blobs.show(_dark)
	_dark.clear()


func _look(camera: Camera3D, pixels: Vector2) -> void:
	camera.size = pixels.y / (WIDE * fine)
	camera.position = _at(pixels / 2.0, camera.basis) + camera.basis.z * FAR


## A new grotto, with other people in it.
func empty() -> void:
	for kind: Kind in _kinds.values():
		kind.free_all()
	_kinds.clear()
