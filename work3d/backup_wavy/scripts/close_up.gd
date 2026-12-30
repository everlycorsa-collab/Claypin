class_name CloseUp
extends CanvasLayer
## Предмет во весь экран. Справа покачивается глиняная стрелка: выйти.
## Наследники рисуют на board (ноль в середине экрана) и отвечают на press, hover и key.

signal closed

const ART := Vector2(2600, 1184)
const ARROW_SIDE := 170.0

var board := Node2D.new()

var _art := ""
var _arrow := Sprite2D.new()
var _tick := 0


static func open(art: String) -> CloseUp:
	var view := CloseUp.new()
	view._art = art
	return view


func _ready() -> void:
	layer = 10
	var backdrop := ColorRect.new()
	backdrop.color = Color(0.12, 0.08, 0.06)
	backdrop.set_anchors_preset(Control.PRESET_FULL_RECT)
	backdrop.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(backdrop)
	add_child(board)
	if _art:
		var picture := Sprite2D.new()
		picture.texture = load("res://assets/closeups/%s.jpg" % _art)
		board.add_child(picture)
	_arrow.texture = preload("res://assets/closeups/arrow.png")
	add_child(_arrow)
	get_viewport().size_changed.connect(_fit)
	_fit()
	StopMotion.ticked.connect(_on_tick)
	_build()


# ---------- Что переопределяет наследник ----------

func _build() -> void:
	pass


func _tick_view() -> void:
	pass


func press(_point: Vector2) -> void:
	pass


func release() -> void:
	pass


## Вернуть true, если под курсором есть что нажать.
func hover(_point: Vector2) -> bool:
	return false


func key(_event: InputEventKey) -> void:
	pass


# ---------- Общее ----------

func _input(event: InputEvent) -> void:
	if event is InputEventKey:
		get_viewport().set_input_as_handled()
		if event.pressed and event.keycode == KEY_ESCAPE:
			leave()
		elif event.pressed:
			key(event)
		return
	if not (event is InputEventMouse):
		return
	get_viewport().set_input_as_handled()
	var screen_point: Vector2 = event.position
	var point: Vector2 = board.get_global_transform_with_canvas().affine_inverse() * screen_point
	var on_arrow := screen_point.distance_to(_arrow.position) < ARROW_SIDE * 0.6
	if event is InputEventMouseMotion:
		var touchable := hover(point) or on_arrow
		Input.set_default_cursor_shape(Input.CURSOR_POINTING_HAND if touchable else Input.CURSOR_ARROW)
	elif event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT:
		if not event.pressed:
			release()
		elif on_arrow:
			leave()
		else:
			press(point)


func leave() -> void:
	Sfx.play("pop", 0.8, -6.0)
	closed.emit()


func _on_tick() -> void:
	_tick += 1
	_arrow.offset.x = [0.0, 6.0, 14.0, 20.0, 14.0, 6.0][(_tick / 2) % 6]
	_tick_view()


func _fit() -> void:
	var area := get_viewport().get_visible_rect().size
	board.position = area / 2.0
	board.scale = Vector2.ONE * minf(1.0, area.x / 2105.0)
	_arrow.scale = Vector2.ONE * ARROW_SIDE / 256.0
	_arrow.position = Vector2(area.x - 105.0, area.y / 2.0)
