class_name Manual
extends Node2D
## Разворот книги "Terminal for teapots": подсказки к командам терминала.

const INK := Color(0.24, 0.16, 0.13)
const RED := Color(0.70, 0.17, 0.10)
const PAPER := Color(0.93, 0.86, 0.72)
const PAGE := Vector2(780, 1000)

const COMMANDS := [
	["help", "when you are lost. You are."],
	["status", "tells what is broken today"],
	["ls", "shows files. Touch nothing."],
	["whoami", "for a small identity crisis"],
	["ping bob", "checks if Bob is alive"],
	["sudo", "ask politely, get refused"],
]


func _ready() -> void:
	var shade := ColorRect.new()
	shade.color = Color(0, 0, 0, 0.55)
	shade.size = Vector2(4000, 2400)
	shade.position = -shade.size / 2.0
	shade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(shade)
	add_child(ClaySlab.create(Vector2.ZERO, Vector2(1660, 1080), Color(0.85, 0.62, 0.2), 40.0))
	for side: float in [-1.0, 1.0]:
		add_child(ClaySlab.create(Vector2(side * 392.0, -8), PAGE, PAPER, 26.0))
	var ink := Node2D.new()
	ink.draw.connect(_write.bind(ink))
	add_child(ink)


func _write(on: Node2D) -> void:
	var left := -720.0
	_line(on, "CHAPTER 1", Vector2(left, -400), 30, RED)
	_line(on, "Hello, teapot!", Vector2(left, -330), 62, INK)
	_line(on, "The old computer by the door", Vector2(left, -265), 34, INK)
	_line(on, "listens to words. Type one, hit Enter:", Vector2(left, -222), 34, INK)
	for i in COMMANDS.size():
		var y := -135.0 + i * 100.0
		_line(on, COMMANDS[i][0], Vector2(left, y), 42, RED, true)
		_line(on, COMMANDS[i][1], Vector2(left, y + 40.0), 31, INK)

	var right := 70.0
	_line(on, "CHAPTER 2", Vector2(right, -400), 30, RED)
	_line(on, "Useful magic", Vector2(right, -330), 62, INK)
	_line(on, "clear_room", Vector2(right, -240), 42, RED, true)
	_line(on, "wipes all clay off the walls.", Vector2(right, -200), 31, INK)
	_line(on, "Who threw it? Nobody will ask.", Vector2(right, -162), 31, INK)
	_line(on, "reboot", Vector2(right, -85), 42, RED, true)
	_line(on, "turn it off and on again.", Vector2(right, -45), 31, INK)
	_line(on, "90% of the job, honestly.", Vector2(right, -7), 31, INK)

	var wobbly := PackedVector2Array([Vector2(62, 62), Vector2(400, 50), Vector2(722, 66), Vector2(714, 260), Vector2(724, 440), Vector2(390, 432), Vector2(58, 446), Vector2(68, 250), Vector2(62, 58)])
	on.draw_polyline(wobbly, RED, 9.0, true)
	_line(on, "alarm", Vector2(275, 150), 72, RED, true)
	_line(on, "DO NOT TYPE THIS!", Vector2(150, 232), 52, RED)
	_line(on, "Not ever. Not even once.", Vector2(150, 296), 36, INK)
	_line(on, "We mean it. You are already", Vector2(150, 346), 36, INK)
	_line(on, "thinking about it. Stop.", Vector2(150, 392), 36, INK)


func _line(on: Node2D, text: String, at: Vector2, size: int, tint: Color, mono := false) -> void:
	var font: Font = Terminal.MONO if mono else ThemeDB.fallback_font
	on.draw_string(font, at, text, HORIZONTAL_ALIGNMENT_LEFT, -1, size, tint)
