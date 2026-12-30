class_name Room
extends Node2D
## Общее для всех комнат: куда нажали, туда идём; у предметов разыгрываются короткие немые сценки.
## Интерфейса нет специально, все ответы игроку даёт сам мир.
## Комната-наследник описывает свои предметы в _act() и появление героя в _enter().

signal clicked

const WALK_MIN := 330.0
const WALK_MAX := 3230.0
const WALL := Rect2(40, 60, 3496, 930) # куда может прилепиться глина
const FLOOR_Y := 1080.0
const TAP_MS := 300 # короче этого нажатие на себя считается кликом, а не прицеливанием
const DARK := Color(0.93, 0.88, 0.87) # пока нет питания

@export var room_name := ""

var _pending: Hotspot = null
var _aiming := false
var _leaving := false
var _close_up := false
var _scripted := false # идёт сам по ходу сценки, клики его не сбивают
var _tapped := false
var _pressed_at := 0
var _light := CanvasModulate.new()

@onready var claypin: Claypin = $Claypin
@onready var ball: ColorRect = $Ball
@onready var camera: Camera2D = $Camera


func _ready() -> void:
	add_child(_light)
	_light.color = Color.WHITE if GameState.powered else DARK
	ball.visible = false
	claypin.has_clay = GameState.has_clay
	claypin.arrived.connect(_on_arrived)
	for splat: Dictionary in GameState.splats.get(room_name, []):
		_place_splat(splat, true)
	claypin.busy = true
	_place_claypin()
	camera.position.x = claypin.position.x
	camera.reset_smoothing()
	await Iris.open(_on_screen(claypin.position + Vector2(0, -200)))
	await _enter()
	_end_scene()


func _process(_delta: float) -> void:
	if not _close_up:
		camera.position.x = claypin.position.x


# ---------- Что переопределяет комната ----------

func _act(_action: String) -> void:
	pass


func _place_claypin() -> void:
	pass


func _enter() -> void:
	pass


# ---------- Управление ----------

func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventMouseMotion:
		_on_pointer_moved(make_input_local(event).position)
	elif event is InputEventMouseButton:
		var point: Vector2 = make_input_local(event).position
		if event.button_index == MOUSE_BUTTON_LEFT:
			if event.pressed:
				_tapped = true
				clicked.emit()
				_on_pressed(point)
			elif _aiming:
				_on_released(point)
		elif event.button_index == MOUSE_BUTTON_RIGHT and event.pressed:
			if claypin.has_clay and not claypin.busy and not _scripted:
				_throw(point)


func _on_pointer_moved(point: Vector2) -> void:
	if _aiming:
		claypin.look(1 if point.x > claypin.position.x else -1)
		_hold_clay_up()
	var touchable := _hotspot_at(point) != null or (claypin.has_clay and claypin.contains(point))
	Input.set_default_cursor_shape(Input.CURSOR_POINTING_HAND if touchable else Input.CURSOR_ARROW)


func _on_pressed(point: Vector2) -> void:
	if claypin.busy or _scripted:
		return
	if claypin.has_clay and claypin.contains(point):
		_pressed_at = Time.get_ticks_msec()
		_aiming = true
		claypin.busy = true
		claypin.walking = false
		claypin.reset_body()
		claypin.set_pose("hi")
		_hold_clay_up()
		Sfx.play("pop", 0.8, -8.0)
		return
	_head_to(point)


func _head_to(point: Vector2) -> void:
	_pending = _hotspot_at(point)
	claypin.walk_to(_pending.stand_x if _pending else clampf(point.x, WALK_MIN, WALK_MAX))


func _on_released(point: Vector2) -> void:
	_aiming = false
	if claypin.contains(point): # отпустили на себе, значит передумали
		_end_scene()
		# Быстрый клик, а за спиной предмет: хотели к предмету, просто герой его заслонил.
		if Time.get_ticks_msec() - _pressed_at < TAP_MS and _hotspot_at(point):
			_head_to(point)
	else:
		_throw(point)


func _hotspot_at(point: Vector2) -> Hotspot:
	for hotspot: Hotspot in $Hotspots.get_children():
		if hotspot.get_rect().has_point(point):
			return hotspot
	return null


func _on_arrived() -> void:
	if _pending == null:
		return
	var hotspot := _pending
	_pending = null
	claypin.look(hotspot.look)
	claypin.busy = true
	await _act(hotspot.action)
	_end_scene()


func _end_scene() -> void:
	if _leaving:
		return
	claypin.busy = false
	claypin.rest()


# ---------- Общие сценки ----------

## Идёт сам, управление на это время отключено.
func _walk_scripted(x: float) -> void:
	_scripted = true
	claypin.walk_to(x)
	claypin.busy = false
	await claypin.arrived
	claypin.busy = true
	_scripted = false


## Пауза, которую игрок может оборвать кликом. Перед сценкой сбросить _tapped.
func _beat(ticks: int) -> void:
	for i in ticks:
		if _tapped:
			return
		await StopMotion.frames(1)


func go_to(scene: String) -> void:
	_leaving = true
	GameState.came_from = room_name
	GameState.has_clay = claypin.has_clay
	await Iris.close(_on_screen(claypin.position + Vector2(0, -150)))
	get_tree().change_scene_to_file(scene)


## Экран сети: камера наезжает на подсказку и ждёт клика.
func _board_scene(center: Vector2) -> void:
	claypin.set_pose("whatdaheck")
	await _zoom_in(center, 1.9)
	Sfx.play("mumble", 1.1, -4.0)
	await clicked
	await _zoom_out()


## Камера подъезжает к предмету, потом он открывается во весь экран. Ждёт, пока игрок выйдет.
func _look_closer(center: Vector2, view: CloseUp) -> void:
	claypin.set_pose("whatdaheck")
	await _zoom_in(center, 2.6)
	add_child(view)
	await view.closed
	view.hide()
	view.set_process_input(false)
	Input.set_default_cursor_shape(Input.CURSOR_ARROW)
	await _zoom_out()
	view.queue_free()


func _zoom_in(center: Vector2, zoom: float) -> void:
	_close_up = true
	camera.position = center
	var tween := create_tween().set_trans(Tween.TRANS_SINE)
	tween.tween_property(camera, "zoom", Vector2(zoom, zoom), 0.6)
	await tween.finished


func _zoom_out() -> void:
	_close_up = false
	camera.position.y = 592.0
	var tween := create_tween().set_trans(Tween.TRANS_SINE)
	tween.tween_property(camera, "zoom", Vector2.ONE, 0.5)
	await tween.finished


## Лезет в горшок: укол, а если руки свободны, ещё и комок глины.
func _cactus_scene() -> void:
	claypin.set_pose("whatdaheck")
	for i in 4:
		claypin.body.rotation = 0.05 * (i + 1)
		await StopMotion.frames(2)
	Sfx.play("mumble", 1.7)
	claypin.set_pose("whatdahell")
	for lift: float in [-70.0, -110.0, -110.0, -60.0, 0.0]:
		claypin.set_air(Vector2(-12, lift), -0.08)
		await StopMotion.frames(1)
	claypin.reset_body()
	claypin.squash(1.15, 0.85)
	await StopMotion.frames(2)
	claypin.squash(1.0, 1.0)
	if claypin.has_clay:
		await StopMotion.frames(6)
		return
	await _catch_clay(Vector2(claypin.position.x + 170.0, 930))


## Роется в горшке или ведре. Здесь ничто не колется, глина достаётся честным трудом.
func _dig_scene(from: Vector2) -> void:
	claypin.set_pose("whatdaheck")
	for i in 6:
		claypin.body.rotation = 0.16 if i % 2 == 0 else 0.09
		Sfx.play("rattle", 1.5, -12.0)
		await StopMotion.frames(2)
	claypin.body.rotation = 0.0
	if claypin.has_clay:
		claypin.set_pose("waaat")
		await StopMotion.frames(10)
		return
	await _catch_clay(from)


## Комок вылетает из горшка прямо в руки.
func _catch_clay(from: Vector2) -> void:
	Sfx.play("pop")
	await _fly(from, claypin.position + Vector2(0, -170), 260.0, 8)
	claypin.has_clay = true
	claypin.squash(1.08, 0.93)
	Sfx.play("knock", 0.7, -8.0)
	await StopMotion.frames(2)
	claypin.squash(1.0, 1.0)
	await StopMotion.frames(6)


# ---------- Глина ----------

func _hold_clay_up() -> void:
	claypin.clay.position = Vector2(167.0 * claypin.facing, -410) - claypin.clay.size / 2.0


func _throw(point: Vector2) -> void:
	var target := point.clamp(WALL.position, WALL.end)
	claypin.busy = true
	claypin.walking = false
	claypin.reset_body()
	claypin.look(1 if target.x > claypin.position.x else -1)
	claypin.set_pose("hi")
	_hold_clay_up()
	for lean: float in [-0.08, -0.14, -0.14]: # замах
		claypin.body.rotation = lean * claypin.facing
		await StopMotion.frames(1)
	claypin.body.rotation = 0.12 * claypin.facing
	var from := claypin.position + Vector2(167.0 * claypin.facing, -410)
	claypin.has_clay = false
	Sfx.play("whoosh")
	var distance := from.distance_to(target)
	await _fly(from, target, 40.0 + distance * 0.15, clampi(int(distance / 150.0), 3, 11))
	Sfx.play("splat")
	_stick(target)
	claypin.body.rotation = 0.0
	await StopMotion.frames(5)
	claypin.set_pose("allgood")
	await StopMotion.frames(8)
	_end_scene()


func _fly(from: Vector2, to: Vector2, arc: float, ticks: int) -> void:
	ball.visible = true
	for i in range(ticks + 1):
		var t := float(i) / ticks
		ball.position = from.lerp(to, t) - Vector2(0, arc * 4.0 * t * (1.0 - t)) - ball.size / 2.0
		ball.rotation = i * 0.7
		await StopMotion.frames(1)
	ball.visible = false


func _stick(point: Vector2) -> void:
	var splat := { at = point, seed = randf() * 100.0, on_door = _hits_door(point) }
	GameState.splats.get_or_add(room_name, []).append(splat)
	_place_splat(splat, false)


func _hits_door(_point: Vector2) -> bool:
	return false


func _place_splat(splat: Dictionary, dried: bool) -> void:
	$Splats.add_child(Splat.create(splat.at, splat.seed, dried))


func _on_screen(point: Vector2) -> Vector2:
	camera.force_update_scroll()
	return get_canvas_transform() * point
