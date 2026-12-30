class_name ShelfView
extends CloseUp
## Полка у ноутбука. На ней стоит гайд по терминалу, его можно открыть и почитать.

const GUIDE_AT := Vector2(320, 32)
const GUIDE_AREA := Rect2(185, -115, 275, 305)

var _guide := Sprite2D.new()
var _hovered := false
var _manual: Node2D = null


func _init() -> void:
	_art = "shelf"


func _build() -> void:
	_guide.texture = preload("res://assets/closeups/guide.png")
	_guide.offset = Vector2(0, -150) # шатается, стоя на нижнем крае
	_guide.position = GUIDE_AT + Vector2(0, 150)
	board.add_child(_guide)


func _tick_view() -> void:
	if _hovered and _manual == null:
		_guide.rotation = [-0.05, 0.0, 0.05, 0.0][(_tick / 2) % 4]
	elif _tick % 50 < 6: # изредка сама напоминает о себе
		_guide.rotation = 0.04 if _tick % 2 == 0 else -0.04
	else:
		_guide.rotation = 0.0


func hover(point: Vector2) -> bool:
	_hovered = GUIDE_AREA.has_point(point)
	return _hovered or _manual != null


func press(point: Vector2) -> void:
	if _manual:
		_close_manual()
	elif GUIDE_AREA.has_point(point):
		_manual = Manual.new()
		board.add_child(_manual)
		Sfx.play("whoosh", 1.4)


## Стрелка сначала закрывает книгу, потом уводит от полки.
func leave() -> void:
	if _manual:
		_close_manual()
	else:
		super()


func _close_manual() -> void:
	_manual.queue_free()
	_manual = null
	Sfx.play("knock", 1.2, -6.0)
