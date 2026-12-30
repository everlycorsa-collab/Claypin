class_name Tetris
extends LaptopApp
## Простой тетрис из глиняных кубиков. Стрелки или кнопки на экране.

const COLS := 10
const ROWS := 20
const CELL := 39.0
const ORIGIN := Vector2(580, 82)
const SHAPES := [
	[Vector2i(-1, 0), Vector2i(0, 0), Vector2i(1, 0), Vector2i(2, 0)],
	[Vector2i(0, 0), Vector2i(1, 0), Vector2i(0, 1), Vector2i(1, 1)],
	[Vector2i(-1, 0), Vector2i(0, 0), Vector2i(1, 0), Vector2i(0, 1)],
	[Vector2i(-1, 0), Vector2i(0, 0), Vector2i(1, 0), Vector2i(1, 1)],
	[Vector2i(-1, 0), Vector2i(0, 0), Vector2i(1, 0), Vector2i(-1, 1)],
	[Vector2i(-1, 0), Vector2i(0, 0), Vector2i(0, 1), Vector2i(1, 1)],
	[Vector2i(1, 0), Vector2i(0, 0), Vector2i(0, 1), Vector2i(-1, 1)],
]
const SQUARE := 1
const POINTS := [0, 100, 300, 500, 800]

var score := 0
var lines := 0
var over := false

var _grid := {} # Vector2i -> номер цвета
var _kind := 0
var _next := 0
var _cells: Array = []
var _at := Vector2i.ZERO
var _bag: Array = []
var _wait := 0
var _held := Vector2i.ZERO # кнопка на экране, которую держат
var _held_ticks := 0
var _full: Array = [] # строки, которые сейчас сплющиваются
var _squash := 0
var _canvas: Node2D
var _score_label: Label


func _ready() -> void:
	add_window("Tetris", Color(0.66, 0.56, 0.46))
	add_child(ClaySlab.create(ORIGIN + Vector2(COLS, ROWS) * CELL / 2.0, Vector2(COLS, ROWS) * CELL + Vector2(26, 20), Color(0.24, 0.19, 0.2), 16.0))
	add_button(Rect2(60, 500, 150, 130), "<", Color(0.45, 0.36, 0.52), _hold.bind(Vector2i.LEFT))
	add_button(Rect2(380, 500, 150, 130), ">", Color(0.45, 0.36, 0.52), _hold.bind(Vector2i.RIGHT))
	add_button(Rect2(220, 420, 150, 130), "turn", Color(0.35, 0.52, 0.45), _turn)
	add_button(Rect2(220, 580, 150, 130), "down", Color(0.45, 0.36, 0.52), _hold.bind(Vector2i.DOWN))
	_score_label = add_text("", Rect2(1060, 420, 430, 240), 46, INK)
	add_text("next", Rect2(1060, 110, 300, 60), 46, INK)
	add_text("arrow keys work too,\nspace drops", Rect2(60, 110, 460, 130), 34, INK)
	add_button(Rect2(1060, 700, 300, 100), "again", RED, start)
	_canvas = add_canvas(_paint)
	start()


func start() -> void:
	_grid = {}
	_bag = []
	_full = []
	_held = Vector2i.ZERO
	score = 0
	lines = 0
	over = false
	_next = _draw_kind()
	_spawn()


func _draw_kind() -> int:
	if _bag.is_empty():
		_bag = range(SHAPES.size())
		_bag.shuffle()
	return _bag.pop_back()


func _spawn() -> void:
	_kind = _next
	_next = _draw_kind()
	_cells = SHAPES[_kind].duplicate()
	_at = Vector2i(4, 0)
	_wait = 0
	if not _fits(_cells, _at):
		over = true
		GameState.best_tetris = maxi(GameState.best_tetris, score)
		Sfx.play("splat", 0.7)


func _fits(cells: Array, at: Vector2i) -> bool:
	for cell: Vector2i in cells:
		var p := cell + at
		if p.x < 0 or p.x >= COLS or p.y >= ROWS or _grid.has(p):
			return false
	return true


func _busy() -> bool:
	return over or not _full.is_empty()


func _move(step: Vector2i) -> bool:
	if _busy():
		return false
	if _fits(_cells, _at + step):
		_at += step
		if step == Vector2i.DOWN:
			_wait = 0
		return true
	if step == Vector2i.DOWN:
		_land()
	return false


func _turn() -> void:
	if _busy() or _kind == SQUARE:
		return
	var turned := _cells.map(func(c: Vector2i) -> Vector2i: return Vector2i(-c.y, c.x))
	for kick: Vector2i in [Vector2i.ZERO, Vector2i.LEFT, Vector2i.RIGHT, Vector2i.UP, Vector2i(-2, 0), Vector2i(2, 0), Vector2i.DOWN]:
		if _fits(turned, _at + kick):
			_cells = turned
			_at += kick
			Sfx.play("pop", 1.5, -14.0)
			return


func _drop() -> void:
	while _move(Vector2i.DOWN):
		pass


func _land() -> void:
	for cell: Vector2i in _cells:
		_grid[cell + _at] = _kind
	Sfx.play("knock", 0.8, -8.0)
	_held = Vector2i.ZERO
	for y in ROWS:
		if range(COLS).all(func(x: int) -> bool: return _grid.has(Vector2i(x, y))):
			_full.append(y)
	if _full:
		_squash = 4
		Sfx.play("splat", 1.3, -4.0)
	else:
		_spawn()


func _collapse() -> void:
	var packed := {}
	for p: Vector2i in _grid:
		if p.y not in _full:
			packed[p + Vector2i(0, _full.filter(func(y: int) -> bool: return y > p.y).size())] = _grid[p]
	_grid = packed
	score += POINTS[_full.size()]
	lines += _full.size()
	_full = []
	_spawn()


func tick() -> void:
	if _full:
		_squash -= 1
		if _squash == 0:
			_collapse()
	elif not over:
		if _held != Vector2i.ZERO:
			_held_ticks += 1
			if _held_ticks > 2:
				_move(_held)
		_wait += 1
		if _wait >= maxi(2, 9 - lines / 8):
			_wait = 0
			_move(Vector2i.DOWN)
	_score_label.text = "score %d\nlines %d\nbest %d" % [score, lines, maxi(score, GameState.best_tetris)]
	_canvas.queue_redraw()


func _hold(step: Vector2i) -> void:
	_held = step
	_held_ticks = 0
	_move(step)


func release() -> void:
	_held = Vector2i.ZERO


func key(event: InputEventKey) -> void:
	match event.keycode:
		KEY_LEFT:
			_move(Vector2i.LEFT)
		KEY_RIGHT:
			_move(Vector2i.RIGHT)
		KEY_DOWN:
			_move(Vector2i.DOWN)
		KEY_UP:
			if not event.echo:
				_turn()
		KEY_SPACE:
			if not event.echo:
				if over:
					start()
				else:
					_drop()
		KEY_ENTER:
			if over:
				start()


func _paint() -> void:
	for p: Vector2i in _grid:
		var rect := Rect2(ORIGIN + Vector2(p) * CELL, Vector2(CELL, CELL))
		if p.y in _full: # строка плющится
			rect = rect.grow_individual(4, -CELL * 0.11 * (4 - _squash), 4, -CELL * 0.11 * (4 - _squash))
		_canvas.draw_texture_rect(BLOCK, rect, false, TINTS[_grid[p]] if not over else TINTS[_grid[p]].darkened(0.45))
	if _full.is_empty() and not over:
		for cell: Vector2i in _cells:
			if (cell + _at).y >= 0:
				_canvas.draw_texture_rect(BLOCK, Rect2(ORIGIN + Vector2(cell + _at) * CELL, Vector2(CELL, CELL)), false, TINTS[_kind])
	for cell: Vector2i in SHAPES[_next]:
		_canvas.draw_texture_rect(BLOCK, Rect2(Vector2(1140, 220) + Vector2(cell) * 62.0, Vector2(62, 62)), false, TINTS[_next])
	if over:
		_canvas.draw_string(ThemeDB.fallback_font, ORIGIN + Vector2(0, 380), "SPLAT!", HORIZONTAL_ALIGNMENT_CENTER, COLS * CELL, 92, CREAM)
