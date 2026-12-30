class_name LaptopApp
extends Node2D
## Программа ноутбука. Рисует себя в прямоугольнике SIZE с нулём в левом верхнем углу.

signal opened(app: LaptopApp)
signal finished

const SIZE := Vector2(1550, 876)
const BAR := 70.0
const INK := Color(0.20, 0.14, 0.12)
const CREAM := Color(0.93, 0.86, 0.72)
const RED := Color(0.72, 0.24, 0.16)
const BLOCK := preload("res://assets/closeups/block.png")
const BALL := preload("res://assets/closeups/ball.png")
const TINTS: Array[Color] = [Color("d9503f"), Color("e39a3b"), Color("e6d05a"), Color("5fae57"), Color("4fb3b0"), Color("4f78d1"), Color("a066b8")]

var buttons: Array = [] # [{ rect, act }]


func tick() -> void:
	pass


func press(point: Vector2) -> void:
	for button: Dictionary in buttons:
		if button.rect.has_point(point):
			button.act.call()
			return


func release() -> void:
	pass


func hover(point: Vector2) -> bool:
	return buttons.any(func(button: Dictionary) -> bool: return button.rect.has_point(point))


func key(_event: InputEventKey) -> void:
	pass


## Окно программы: фон, заголовок и крестик.
func add_window(title: String, tint: Color) -> void:
	add_child(ClaySlab.create(SIZE / 2.0, SIZE, tint, 34.0))
	add_child(ClaySlab.create(Vector2(SIZE.x / 2.0, 40), Vector2(SIZE.x - 10, 84), Color(0.45, 0.36, 0.52), 22.0))
	add_text(title, Rect2(40, 6, 1000, 64), 36, CREAM)
	add_button(Rect2(SIZE.x - 96, 8, 76, 60), "X", RED, func() -> void:
		Sfx.play("pop", 0.9, -8.0)
		finished.emit())


func add_button(rect: Rect2, caption: String, tint: Color, act: Callable) -> void:
	add_child(ClaySlab.create(rect.get_center(), rect.size, tint, 20.0))
	add_text(caption, rect, int(minf(44.0, rect.size.y * 0.55)), CREAM, true)
	buttons.append({ rect = rect, act = act })


func add_text(text: String, rect: Rect2, font_size: int, tint: Color, centered := false) -> Label:
	var label := Label.new()
	label.text = text
	label.mouse_filter = Control.MOUSE_FILTER_IGNORE
	label.autowrap_mode = TextServer.AUTOWRAP_WORD
	label.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER if centered else HORIZONTAL_ALIGNMENT_LEFT
	label.add_theme_font_size_override("font_size", font_size)
	label.add_theme_color_override("font_color", tint)
	label.position = rect.position
	label.size = rect.size
	add_child(label)
	return label


## Слой поверх окна, на котором программа рисует игру.
func add_canvas(painter: Callable) -> Node2D:
	var canvas := Node2D.new()
	canvas.draw.connect(painter)
	add_child(canvas)
	return canvas
