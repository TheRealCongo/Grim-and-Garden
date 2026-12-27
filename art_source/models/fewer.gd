extends SceneTree
## After export.py: takes out the faces nobody would miss, and picks still fewer for the shadows. Then ink and
## shadows get lists of their own. A seam in the colours splits a corner in two or three; they see no colours and need it once.
## Godot --headless --path . -s art_source/models/fewer.gd -- [ids]     (none: all that have not been through here)

const FOLDER := "res://models/"
const SEEN := 0.005  # units, half a pixel at 1280x720: so far may the outline be off. At 0.012 pupils came through shut lids and bent elbows tore (mortar); buttons go first
const CAST := 0.04  # and so far the shadow: body.gdshader forgives about as much
const STRIDES := {"position": 6, "uv": 4, "pen": 4, "normal": 4, "bones": 8, "look": 4}  # bytes for a corner


func _initialize() -> void:
	var ids := OS.get_cmdline_user_args()
	for file in DirAccess.get_files_at(FOLDER):
		if file.ends_with(".mdl") and (ids.is_empty() or file.get_basename() in ids):
			_do(FOLDER + file)
	quit()


func _do(path: String) -> void:
	var file := FileAccess.open(path, FileAccess.READ)
	var kind := file.get_buffer(4)
	var long := file.get_32()
	var packed := file.get_32()
	var plain := file.get_32()
	var head: Dictionary = JSON.parse_string(file.get_buffer(long).get_string_from_utf8())
	var bytes := file.get_buffer(packed).decompress(plain, FileAccess.COMPRESSION_DEFLATE)
	file.close()
	var part := {}
	for entry: Array in head.arrays:
		part[entry[0]] = bytes.slice(int(entry[1]), int(entry[1] + entry[2]))
	if head.has("upto"):
		return
	var many := int(head.corners)
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	var places := PackedVector3Array()
	var normals := PackedVector3Array()
	var uvs := PackedVector2Array()
	for i in many:
		places.append(Vector3(part.position.decode_half(i * 6), part.position.decode_half(i * 6 + 2), part.position.decode_half(i * 6 + 4)))
		normals.append(Vector3(part.normal.decode_s8(i * 4), part.normal.decode_s8(i * 4 + 1), part.normal.decode_s8(i * 4 + 2)).normalized())
		uvs.append(Vector2(part.uv.decode_half(i * 4), part.uv.decode_half(i * 4 + 2)))
	arrays[Mesh.ARRAY_VERTEX] = places
	arrays[Mesh.ARRAY_NORMAL] = normals
	arrays[Mesh.ARRAY_TEX_UV] = uvs
	var seen: PackedInt32Array = part.faces.to_int32_array()
	var was := seen.size() / 3
	var cast := seen
	if part.has("casting"):  # from before there were lists for the ink
		cast = part.casting.to_int32_array()
		part.erase("casting")
	else:
		arrays[Mesh.ARRAY_INDEX] = seen
		var maker := ImporterMesh.new()
		maker.add_surface(Mesh.PRIMITIVE_TRIANGLES, arrays)
		maker.generate_lods(60, 25, [])
		for i in maker.get_surface_lod_count(0):
			if maker.get_surface_lod_size(0, i) < SEEN:
				seen = maker.get_surface_lod_indices(0, i)
			if maker.get_surface_lod_size(0, i) < CAST:
				cast = maker.get_surface_lod_indices(0, i)
	var air := _airy(seen, part, true)  # what one can see through is painted last, and casts no shadow
	seen = _airy(seen, part, false)
	cast = _airy(cast, part, false)
	# whoever needs fewer corners comes first, so that everybody only takes the beginning of the corners
	var same := {}
	var lists := {"ink": _shared(_inked(seen, part), part, ["position", "bones", "normal"], same)}
	var there := {}
	for corner: int in same.values():
		var key := _key(corner, part, ["position", "bones"])
		if not there.has(key):
			there[key] = corner
	lists.cast = _shared(cast, part, ["position", "bones"], there)
	lists.faces = seen
	if not air.is_empty():
		lists.air = air
	var place := {}  # old corner -> new corner
	head.upto = {}
	for name: String in lists:
		arrays[Mesh.ARRAY_INDEX] = lists[name]
		var tool := SurfaceTool.new()
		tool.create_from_arrays(arrays)
		tool.optimize_indices_for_cache()
		lists[name] = tool.commit_to_arrays()[Mesh.ARRAY_INDEX]
		for corner in lists[name]:
			if not place.has(corner):
				place[corner] = place.size()
		head.upto[name] = place.size()
	for name: String in STRIDES:
		var kept := PackedByteArray()
		for corner: int in place:
			kept.append_array(part[name].slice(corner * STRIDES[name], (corner + 1) * STRIDES[name]))
		part[name] = kept
	for name: String in lists:
		part[name] = _renamed(lists[name], place)
	head.corners = place.size()
	head.arrays = []
	var body := PackedByteArray()
	for name: String in part:
		head.arrays.append([name, body.size(), part[name].size()])
		body.append_array(part[name])
	var words := JSON.stringify(head).to_utf8_buffer()
	var small := body.compress(FileAccess.COMPRESSION_DEFLATE)
	file = FileAccess.open(path, FileAccess.WRITE)
	file.store_buffer(kind)
	for number in [words.size(), small.size(), body.size()]:
		file.store_32(number)
	file.store_buffer(words)
	file.store_buffer(small)
	print("%s: %d faces, now %s, corners %s; %d KB" % [path.get_file(), was, lists.keys().map(func(name): return "%s %d" % [name, lists[name].size() / 3]), head.upto, file.get_position() / 1024])


func _key(corner: int, part: Dictionary, by: Array) -> String:
	return "".join(by.map(func(name): return part[name].slice(corner * STRIDES[name], (corner + 1) * STRIDES[name]).hex_encode()))


## The same faces, but corners that agree in these things are one. `same`: the one that stands for them, filled on the way.
func _shared(list: PackedInt32Array, part: Dictionary, by: Array, same: Dictionary) -> PackedInt32Array:
	var now := PackedInt32Array()
	for corner in list:
		var key := _key(corner, part, by)
		if not same.has(key):
			same[key] = corner
		now.append(same[key])
	return now


## Only the faces one can see through (steam, gas), or only the others.
func _airy(list: PackedInt32Array, part: Dictionary, thin: bool) -> PackedInt32Array:
	var now := PackedInt32Array()
	for i in range(0, list.size(), 3):
		if (part.bones.decode_half(list[i] * 8 + 6) < 0.0) == thin:
			now.append_array(list.slice(i, i + 3))
	return now


## Only the faces that have a line somewhere.
func _inked(list: PackedInt32Array, part: Dictionary) -> PackedInt32Array:
	var now := PackedInt32Array()
	for i in range(0, list.size(), 3):
		if part.normal[list[i] * 4 + 3] or part.normal[list[i + 1] * 4 + 3] or part.normal[list[i + 2] * 4 + 3]:
			now.append_array(list.slice(i, i + 3))
	return now


func _renamed(list: PackedInt32Array, place: Dictionary) -> PackedByteArray:
	var now := PackedInt32Array()
	for corner in list:
		now.append(place[corner])
	return now.to_byte_array()
