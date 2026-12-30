extends CanvasLayer
## Переход между комнатами: чёрная диафрагма, как в старых мультфильмах.

const TICKS := 6

var _rect := ColorRect.new()


func _ready() -> void:
	layer = 100
	_rect.set_anchors_preset(Control.PRESET_FULL_RECT)
	_rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_rect.visible = false
	var iris := ShaderMaterial.new()
	iris.shader = preload("res://shaders/iris.gdshader")
	_rect.material = iris
	add_child(_rect)


func close(center: Vector2) -> void:
	await _animate(center, 1.0, 0.0)


func open(center: Vector2) -> void:
	await _animate(center, 0.0, 1.0)
	_rect.visible = false


func _animate(center: Vector2, from: float, to: float) -> void:
	var size := get_viewport().get_visible_rect().size
	_rect.material.set_shader_parameter("rect_size", size)
	_rect.material.set_shader_parameter("center", center)
	_rect.material.set_shader_parameter("radius", from * size.length())
	_rect.visible = true
	for i in range(1, TICKS + 1):
		await StopMotion.frames(1)
		var t := lerpf(from, to, float(i) / TICKS)
		_rect.material.set_shader_parameter("radius", t * t * size.length())
