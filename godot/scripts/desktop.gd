class_name Desktop
extends LaptopApp
## Рабочий стол ноутбука.

const TETRIS_ICON := [Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(2, 1)]


func _ready() -> void:
	_icon(330, "News", func() -> void: opened.emit(News.new()))
	_icon(775, "Tetris", func() -> void: opened.emit(Tetris.new()))
	_icon(1220, "Balls", func() -> void: opened.emit(Balls.new()))
	add_canvas(_draw_icons).name = "Icons"
	add_text("PenguinOS 95 (percent of it works)", Rect2(40, 800, 900, 60), 30, CREAM)
	add_text("battery: yes", Rect2(1230, 800, 290, 60), 30, CREAM)


func _icon(x: float, caption: String, act: Callable) -> void:
	var rect := Rect2(x - 160, 220, 320, 400)
	add_child(ClaySlab.create(Vector2(x, 370), Vector2(280, 280), CREAM, 50.0))
	add_text(caption, Rect2(x - 160, 530, 320, 80), 50, CREAM, true)
	buttons.append({ rect = rect, act = func() -> void:
		Sfx.play("pop", 1.2, -6.0)
		act.call() })


func _draw_icons() -> void:
	var canvas: Node2D = get_node("Icons")
	canvas.draw_string(ThemeDB.fallback_font, Vector2(235, 330), "NEWS", HORIZONTAL_ALIGNMENT_LEFT, -1, 70, RED)
	for i in 4:
		canvas.draw_line(Vector2(238, 365 + i * 32), Vector2(422 - (60 if i == 3 else 0), 365 + i * 32), INK, 9.0)
	for cell: Vector2 in TETRIS_ICON:
		canvas.draw_texture_rect(BLOCK, Rect2(Vector2(664, 296) + cell * 74.0, Vector2(74, 74)), false, TINTS[0])
	for i in 3:
		canvas.draw_texture_rect(BALL, Rect2(Vector2(1110 + i * 73, 390 - (i % 2) * 90), Vector2(76, 76)), false, TINTS[[1, 3, 5][i]])
