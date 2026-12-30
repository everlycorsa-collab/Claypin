class_name Terminal
extends CloseUp
## Старый компьютер: командная строка с приколами. Печатает по буквам на щелчках StopMotion.
## Подсказки к командам лежат в книге на полке.

const MONO := preload("res://assets/closeups/DejaVuSansMono.woff2")
const GREEN := Color(0.62, 0.86, 0.50)
const AREA := Rect2(-610, -455, 1230, 760)
const FONT_SIZE := 32
const LINE := 41.0
const COLUMNS := 63
const LETTERS_PER_TICK := 9
const ALARM_TICKS := 48
const KEYS := ["qwertyuiop", "asdfghjkl", "zxcvbnm_"]

var alarmed := false
var room_cleared := false

var _lines: Array[String] = []
var _queue: Array[String] = []
var _half_typed := 0 # сколько букв видно в первой строке очереди
var _typed := ""
var _alarm := 0
var _blackout := 0
var _text := Node2D.new()
var _red := ColorRect.new()
var _keyboard: Array = [] # [{ rect, value }], только на сенсорных экранах


func _init() -> void:
	_art = "monitor"


func _build() -> void:
	board.add_child(_text)
	_text.draw.connect(_draw_text)
	if DisplayServer.is_touchscreen_available():
		_add_keyboard()
	_red.color = Color(0.9, 0.05, 0.0, 0.42)
	_red.set_anchors_preset(Control.PRESET_FULL_RECT)
	_red.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_red.visible = false
	add_child(_red)
	_boot()


func _boot() -> void:
	_lines.clear()
	_print(["> BOOT SEQUENCE..."] + _status() + ["", "Type a command. Lost? Try help."])


func _status() -> Array:
	if GameState.powered:
		return ["> MAIN GRID: ONLINE", "> BACKUP GRID: also fine, thanks for asking",
			"> LAST EVENT: some penguin fixed it", "> ACTION REQUIRED: use the door"]
	return ["> MAIN GRID: OFFLINE", "> BACKUP GRID: OFFLINE", "> LAST EVENT: PHASE SYNC FAILURE",
		"> ACTION REQUIRED: restore fusebox", "  wire order: see NETWORK STATUS screen, lobby",
		"> STATUS: awaiting technician..."]


# ---------- Команды ----------

func run(raw: String) -> void:
	_flush()
	_lines.append("> " + raw)
	var words := raw.strip_edges().to_lower().trim_prefix("/").split(" ", false)
	if words.is_empty():
		return
	var rest := " ".join(words.slice(1))
	match words[0]:
		"help":
			_print(["available commands:", "  help    this list", "  status  what is broken", "  ls      list files",
				"  whoami  who am I", "  ping    is anyone out there", "  exit    leave me alone",
				"the rest is in the manual: yellow book, shelf by the laptop"])
		"status":
			_print(_status())
		"ls":
			_print(["fusebox.log", "network_map.png", "passwords.txt.locked", "do_not_open.exe"])
		"whoami":
			_print(["penguin_intern (uid=1000, root=false)"])
		"sudo":
			_print(["Permission denied: penguins are not in the sudoers file.", "This incident will be reported."])
		"ping":
			var host := rest.left(20) if rest else "the-mothership"
			_print(["PING %s: 56 data bytes" % host, "64 bytes from %s: time=0.02 ms" % host,
				"64 bytes from %s: time=4200.00 ms" % host, "64 bytes from %s: time=NaN ms" % host,
				"4 sent, 3 received, 1 is still thinking"])
		"reboot":
			_print(["Rebooting main grid...", "...", "[WARN] brownout detected on line 3"])
			_blackout = 30
		"clear_room", "clearroom":
			_clear_room()
		"clear":
			if rest == "room":
				_clear_room()
			else:
				_lines.clear()
		"alarm", "fire", "firealarm":
			_raise_alarm()
		"exit", "quit":
			leave()
		"do_not_open.exe":
			_print(["It says do NOT open."])
		_:
			_print(["%s: command not found. Not even close." % words[0].left(30)])


func _clear_room() -> void:
	var count := 0
	for room: String in GameState.splats:
		count += GameState.splats[room].size()
	if count == 0:
		_print(["Nothing to clean. Suspicious."])
		return
	GameState.splats = {}
	room_cleared = true
	_print(["Cleaning crew dispatched.", "Clay splats found: %d. Step back and watch." % count])


func _raise_alarm() -> void:
	alarmed = true
	_alarm = ALARM_TICKS
	Sfx.play("siren")
	_print(["!!! FIRE ALARM ACTIVATED !!!", "The book said NOT to. You had ONE job."])


# ---------- Печать ----------

func _print(lines: Array) -> void:
	for line: String in lines:
		while line.length() > COLUMNS:
			_queue.append(line.left(COLUMNS))
			line = line.substr(COLUMNS)
		_queue.append(line)


func _flush() -> void:
	_lines.append_array(_queue)
	_queue.clear()
	_half_typed = 0


func _tick_view() -> void:
	if _alarm > 0:
		_alarm -= 1
		_red.visible = _alarm > 0 and (_alarm / 3) % 2 == 0
	if _queue:
		_half_typed += LETTERS_PER_TICK
		if _half_typed >= _queue[0].length():
			_lines.append(_queue.pop_front())
			_half_typed = 0
	elif _blackout > 0:
		_blackout -= 1
		if _blackout == 18:
			Sfx.play("zap", 0.7, -6.0)
		elif _blackout == 0:
			Sfx.play("power", 1.2, -6.0)
			_boot()
	_text.queue_redraw()


func _dark() -> bool:
	return _blackout > 0 and _blackout < 18 and _queue.is_empty()


func _draw_text() -> void:
	if _dark():
		return
	var rows := int((AREA.size.y - (KEYS.size() + 1) * 104.0 if _keyboard else AREA.size.y) / LINE) - 1
	var shown := _lines.duplicate()
	if _queue:
		shown.append(_queue[0].left(_half_typed))
	shown = shown.slice(maxi(0, shown.size() - rows))
	var at := AREA.position + Vector2(0, LINE)
	for line: String in shown:
		_glow(at, line)
		at.y += LINE
	if _queue.is_empty() and _blackout == 0:
		_glow(at, "> " + _typed + ("█" if _tick % 10 < 6 else ""))


func _glow(at: Vector2, line: String) -> void:
	_text.draw_string(MONO, at + Vector2(0, 3), line, HORIZONTAL_ALIGNMENT_LEFT, -1, FONT_SIZE, Color(GREEN, 0.18))
	_text.draw_string(MONO, at, line, HORIZONTAL_ALIGNMENT_LEFT, -1, FONT_SIZE, GREEN)


# ---------- Ввод ----------

func key(event: InputEventKey) -> void:
	if event.keycode == KEY_ENTER or event.keycode == KEY_KP_ENTER:
		_enter("enter")
	elif event.keycode == KEY_BACKSPACE:
		_enter("back")
	elif event.unicode >= 32 and event.unicode < 127:
		_enter(char(event.unicode))
	elif event.unicode > 127 and event.physical_keycode >= KEY_A and event.physical_keycode <= KEY_Z:
		_enter(char(event.physical_keycode).to_lower()) # русская раскладка: берём саму клавишу


func _enter(value: String) -> void:
	if _blackout > 0:
		return
	_flush() # начали набирать: ответ допечатывается сразу
	Sfx.play("knock", 2.2, -16.0)
	match value:
		"enter":
			var command := _typed
			_typed = ""
			if command.strip_edges():
				run(command)
		"back":
			_typed = _typed.left(-1)
		_:
			if _typed.length() < COLUMNS - 4:
				_typed += value


func press(point: Vector2) -> void:
	for button: Dictionary in _keyboard:
		if button.rect.has_point(point):
			_enter(button.value)
			return
	_flush()


func hover(point: Vector2) -> bool:
	return _keyboard.any(func(button: Dictionary) -> bool: return button.rect.has_point(point))


func _add_keyboard() -> void:
	var top := AREA.end.y - (KEYS.size() + 1) * 104.0 + 60.0
	for row in KEYS.size():
		for i in KEYS[row].length():
			var letter: String = KEYS[row][i]
			_add_key(Vector2((i - (KEYS[row].length() - 1) / 2.0) * 118.0, top + row * 104.0), 108.0, letter, letter)
	var last := top + KEYS.size() * 104.0
	_add_key(Vector2(-430, last), 220.0, "back", "back")
	_add_key(Vector2(0, last), 560.0, " ", "")
	_add_key(Vector2(430, last), 220.0, "enter", "enter")


func _add_key(at: Vector2, width: float, value: String, caption: String) -> void:
	var area := Vector2(width, 94)
	board.add_child(ClaySlab.create(at, area, Color(0.62, 0.56, 0.48), 22.0))
	var label := Label.new()
	label.text = caption
	label.size = area
	label.position = at - area / 2.0
	label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	label.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	label.mouse_filter = Control.MOUSE_FILTER_IGNORE
	label.add_theme_font_size_override("font_size", 40)
	label.add_theme_color_override("font_color", Color(0.2, 0.14, 0.11))
	board.add_child(label)
	_keyboard.append({ rect = Rect2(at - area / 2.0, area), value = value })
