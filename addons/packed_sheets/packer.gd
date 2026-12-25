@tool
extends EditorExportPlugin
## Puts every sheet of art/ that lies ready for the graphics card into the exported game as a zstd file of half the size.
## packed_sheet.gd takes it out again. Not one pixel changes.

const PackedSheet := preload("res://packed_sheet.gd")


func _get_name() -> String:
	return "Packed sheets"


func _export_file(path: String, _type: String, _features: PackedStringArray) -> void:
	if not path.begins_with("res://art/") or path.get_extension() != "png":
		return
	var settings := ConfigFile.new()
	if settings.load(path + ".import") != OK or settings.get_value("params", "compress/mode") != 2:
		return
	var image := (load(path) as Texture2D).get_image()
	var plain := image.get_data()
	var file := StreamPeerBuffer.new()
	for number: int in [image.get_width(), image.get_height(), image.get_format(), plain.size()]:
		file.put_u32(number)
	file.put_data(plain.compress(FileAccess.COMPRESSION_ZSTD))
	add_file(path + PackedSheet.ENDING, file.data_array, false)
	skip()
