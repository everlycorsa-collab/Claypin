class_name Laptop
extends CloseUp
## Ноутбук на стойке: рабочий стол и три бесполезные программы.

const SCREEN := Rect2(-775, -480, 1550, 876)

var _app: LaptopApp = null


func _init() -> void:
	_art = "laptop"


func _build() -> void:
	board.add_child(ClaySlab.create(SCREEN.get_center(), SCREEN.size, Color(0.30, 0.42, 0.44), 34.0))
	show_app(Desktop.new())


func show_app(app: LaptopApp) -> void:
	if _app:
		_app.queue_free()
	_app = app
	_app.position = SCREEN.position
	_app.opened.connect(show_app)
	_app.finished.connect(func() -> void: show_app(Desktop.new()))
	board.add_child(_app)


func _tick_view() -> void:
	_app.tick()


func press(point: Vector2) -> void:
	_app.press(point - SCREEN.position)


func release() -> void:
	_app.release()


func hover(point: Vector2) -> bool:
	return _app.hover(point - SCREEN.position)


func key(event: InputEventKey) -> void:
	_app.key(event)
