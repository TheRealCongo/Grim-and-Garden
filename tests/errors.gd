extends Logger
## Counts the script errors of a test run, and shapes that cannot be drawn. A script error only ends the function it happens in,
## and the checks after it would never be missed: without this, a broken test passes.
##   var errors := Errors.listen()   ...   errors.report() is how many there were

var _many := 0
var _lock := Mutex.new()


static func listen() -> Logger:
	var errors = load("res://tests/errors.gd").new()
	OS.add_logger(errors)
	return errors


func _log_error(_function: String, _file: String, _line: int, code: String, rationale: String, _editor: bool, type: int, _traces: Array[ScriptBacktrace]) -> void:
	if type == ERROR_TYPE_SCRIPT or "Invalid polygon" in code + rationale:  # may come from another thread
		_lock.lock()
		_many += 1
		_lock.unlock()


func report() -> int:
	_lock.lock()
	var many := _many
	_lock.unlock()
	if many > 0:
		print("FAIL  %d errors in scripts or shapes, see above" % many)
	return many
