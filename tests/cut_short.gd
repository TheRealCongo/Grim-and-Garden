extends SceneTree
## Saves the ledger for ever, until somebody pulls the plug. tests/cut_short.py starts it, ends it in the middle and looks at what is left.
##   godot --headless --path . -s tests/cut_short.gd

const Ledger := preload("res://ledger.gd")


func _initialize() -> void:
	Ledger.open("user://cut_short.json")
	print("BEGUN")
	while true:
		Ledger.add("runs")
		Ledger.add("line_%d" % (Ledger.count("runs") % 300))  # as long as the book of somebody who has played for a while
		Ledger.save_file()
