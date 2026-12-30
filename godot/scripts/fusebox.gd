class_name Fusebox
extends CanvasLayer
## Крупный план щитка. Штекеры таскают мышкой в любые гнёзда, порядок проверяется сам.
## Клик мимо щитка закрывает его, воткнутое остаётся на месте.

signal closed(solved: bool)

const COLUMNS := [-390.0, -130.0, 130.0, 390.0]
const STUD_Y := -290.0
const HANG_Y := -90.0
const SOCKET_Y := 280.0
const PANEL := Vector2(1240, 940)
const GRAB_RADIUS := 85.0
const SOCKET_HALF := Vector2(105, 120)

var _plugs := {}
var _cables := {}
var _dragging := ""
var _grab_offset := Vector2.ZERO
var _done := false
var _board := Node2D.new()


func _ready() -> void:
	layer = 10
	_add_backdrop()
	add_child(_board)
	_center_board()
	get_viewport().size_changed.connect(_center_board)
	_add_slab(Vector2.ZERO, PANEL, Color("a39a90"), 70.0, false)
	for x: float in COLUMNS:
		_add_slab(Vector2(x, SOCKET_Y), Vector2(180, 200), Color("3a302b"), 40.0, true)
	var wires: Array = GameState.WIRES.keys()
	for i in wires.size():
		_add_slab(Vector2(COLUMNS[i], STUD_Y), Vector2(150, 130), GameState.WIRES[wires[i]], 40.0, false)
	for wire in wires:
		_cables[wire] = _add_cable(GameState.WIRES[wire])
	for wire in wires:
		var plug := ClayLump.create(GameState.WIRES[wire], 1.35)
		_board.add_child(plug)
		_plugs[wire] = plug
		_dock(wire)


func _input(event: InputEvent) -> void:
	if not (event is InputEventMouse):
		return
	get_viewport().set_input_as_handled()
	if _done:
		return
	var point: Vector2 = _board.make_input_local(event).position
	if event is InputEventMouseMotion:
		if _dragging:
			_move_plug(_dragging, point + _grab_offset)
		Input.set_default_cursor_shape(
			Input.CURSOR_POINTING_HAND if _dragging or _plug_at(point) else Input.CURSOR_ARROW)
	elif event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT:
		if event.pressed:
			_press(point)
		elif _dragging:
			_drop(point + _grab_offset)


func _press(point: Vector2) -> void:
	_dragging = _plug_at(point)
	if _dragging:
		_grab_offset = _center_of(_dragging) - point
		if GameState.plugs[_dragging] != -1:
			Sfx.play("pop")
		GameState.plugs[_dragging] = -1
	elif not Rect2(-PANEL / 2.0, PANEL).has_point(point):
		_done = true
		closed.emit(false)


func _drop(point: Vector2) -> void:
	var wire := _dragging
	_dragging = ""
	for i in COLUMNS.size():
		if Rect2(Vector2(COLUMNS[i], SOCKET_Y) - SOCKET_HALF, SOCKET_HALF * 2.0).has_point(point):
			for other in GameState.plugs: # гнездо занято: старый штекер вылетает
				if GameState.plugs[other] == i:
					GameState.plugs[other] = -1
					_dock(other)
					Sfx.play("pop")
			GameState.plugs[wire] = i
			Sfx.play("knock", 0.8)
			break
	_dock(wire)
	if GameState.wires_correct():
		_solve()


func _solve() -> void:
	_done = true
	await StopMotion.frames(4)
	Sfx.play("zap")
	for i in 8:
		_board.modulate = Color(1.7, 1.6, 1.2) if i % 2 == 0 else Color.WHITE
		_board.rotation = randf_range(-0.008, 0.008)
		await StopMotion.frames(1)
	_board.rotation = 0.0
	Sfx.play("power")
	_board.modulate = Color(1.2, 1.17, 1.05)
	await StopMotion.frames(8)
	closed.emit(true)


func _plug_at(point: Vector2) -> String:
	for wire in _plugs:
		if _center_of(wire).distance_to(point) < GRAB_RADIUS:
			return wire
	return ""


func _center_of(wire: String) -> Vector2:
	return _plugs[wire].position + _plugs[wire].size / 2.0


func _column_of(wire: String) -> float:
	return COLUMNS[GameState.WIRES.keys().find(wire)]


func _dock(wire: String) -> void:
	var slot: int = GameState.plugs[wire]
	_move_plug(wire, Vector2(_column_of(wire), HANG_Y) if slot == -1 else Vector2(COLUMNS[slot], SOCKET_Y))


func _move_plug(wire: String, to: Vector2) -> void:
	_plugs[wire].move_to(to)
	var from := Vector2(_column_of(wire), STUD_Y + 30.0)
	var middle := (from + to) / 2.0 + Vector2(0, maxf(20.0, from.distance_to(to) * 0.22))
	var points := PackedVector2Array()
	for i in 25:
		var t := i / 24.0
		points.append(from.lerp(middle, t).lerp(middle.lerp(to, t), t))
	_cables[wire].points = points


func _center_board() -> void:
	_board.position = get_viewport().get_visible_rect().size / 2.0


func _add_backdrop() -> void:
	var wall := AtlasTexture.new()
	wall.atlas = preload("res://assets/server_room.jpg")
	wall.region = Rect2(1460, 560, 453, 255) # дверцы шкафа крупным планом
	var backdrop := TextureRect.new()
	backdrop.texture = wall
	backdrop.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	backdrop.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	backdrop.set_anchors_preset(Control.PRESET_FULL_RECT)
	backdrop.modulate = Color(0.5, 0.47, 0.5)
	backdrop.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(backdrop)


func _add_slab(at: Vector2, size: Vector2, tint: Color, corner: float, inset: bool) -> void:
	var slab := ColorRect.new()
	slab.size = size
	slab.position = at - size / 2.0
	slab.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var clay := ShaderMaterial.new()
	clay.shader = preload("res://shaders/slab.gdshader")
	clay.set_shader_parameter("rect_size", size)
	clay.set_shader_parameter("corner", corner)
	clay.set_shader_parameter("inset", inset)
	clay.set_shader_parameter("clay_color", tint)
	slab.material = clay
	_board.add_child(slab)


func _add_cable(tint: Color) -> Line2D:
	var shade := Gradient.new() # поперёк кабеля: блик сверху, тень снизу
	shade.offsets = PackedFloat32Array([0.0, 0.3, 0.65, 1.0])
	shade.colors = PackedColorArray([Color(0.6, 0.6, 0.6), Color(1.15, 1.15, 1.15), Color(0.8, 0.8, 0.8), Color(0.35, 0.35, 0.35)])
	var texture := GradientTexture2D.new()
	texture.gradient = shade
	texture.width = 4
	texture.height = 32
	texture.fill_to = Vector2(0, 1)
	var cable := Line2D.new()
	cable.width = 38.0
	cable.default_color = tint
	cable.texture = texture
	cable.texture_mode = Line2D.LINE_TEXTURE_STRETCH
	cable.joint_mode = Line2D.LINE_JOINT_ROUND
	_board.add_child(cable)
	return cable
