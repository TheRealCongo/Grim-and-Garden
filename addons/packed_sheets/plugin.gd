@tool
extends EditorPlugin

var packer := preload("packer.gd").new()


func _enter_tree() -> void:
	add_export_plugin(packer)


func _exit_tree() -> void:
	remove_export_plugin(packer)
