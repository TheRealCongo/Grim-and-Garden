class_name PackedSheet
extends ResourceFormatLoader
## Loads the character sheets of the exported game, which addons/packed_sheets packs. Godot finds this by its class name and asks
## it before its own loaders; the rest of the game goes on asking for "res://art/duke_0.png". In the project itself there are no packed files.

const ENDING := ".packed"


func _get_recognized_extensions() -> PackedStringArray:
	return ["png"]


func _handles_type(type: StringName) -> bool:
	return type in [&"Texture2D", &"ImageTexture"]


func _get_resource_type(path: String) -> String:
	return "ImageTexture" if _exists(path) else ""


func _recognize_path(path: String, _type: StringName) -> bool:
	return _exists(path)


func _exists(path: String) -> bool:
	return path.begins_with("res://art/") and FileAccess.file_exists(path + ENDING)


func _load(path: String, _original_path: String, _use_sub_threads: bool, _cache_mode: int) -> Variant:
	var file := FileAccess.open(path + ENDING, FileAccess.READ)
	if file == null:
		return FileAccess.get_open_error()
	var size := Vector2i(file.get_32(), file.get_32())
	var format := file.get_32() as Image.Format
	var length := file.get_32()
	var plain := file.get_buffer(file.get_length() - file.get_position()).decompress(length, FileAccess.COMPRESSION_ZSTD)
	if plain.size() != length:
		return ERR_FILE_CORRUPT
	return ImageTexture.create_from_image(Image.create_from_data(size.x, size.y, false, format, plain))
