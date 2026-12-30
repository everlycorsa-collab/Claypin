class_name Balls
extends LaptopApp
## Шарики, как в старых Lines: собери пять одного цвета в ряд.
## Шарик катится только по свободным клеткам. После пустого хода падают три новых.

const SIDE := 9
const CELL := 86.0
const ORIGIN := Vector2(90, 88)
const NEW_BALLS := 3
const ROW := 5
const STEPS: Array[Vector2i] = [Vector2i.UP, Vector2i.DOWN, Vector2i.LEFT, Vector2i.RIGHT]
const AXES: Array[Vector2i] = [Vector2i(1, 0), Vector2i(0, 1), Vector2i(1, 1), Vector2i(1, -1)]

var score := 0
var over := false

var _grid := {} # Vector2i -> номер цвета
var _next: Array = []
var _chosen := Vector2i(-1, -1)
var _path: Array = []
var _burst: Array = [] # лопающиеся клетки
var _burst_ticks := 0
var _fresh := {} # только что упавшие, ещё маленькие
var _count := 0
var _canvas: Node2D
var _score_label: Label


func _ready() -> void:
	add_window("Balls", Color(0.60, 0.62, 0.50))
	for x in SIDE:
		for y in SIDE:
			add_child(ClaySlab.create(_center(Vector2i(x, y)), Vector2(CELL - 2, CELL - 2), Color(0.36, 0.31, 0.30), 14.0, true))
	add_text("next", Rect2(960, 100, 300, 60), 46, INK)
	_score_label = add_text("", Rect2(960, 290, 500, 160), 50, INK)
	add_text("Pick a ball, then an empty cell.\nFive in a row go pop.", Rect2(960, 480, 540, 150), 34, INK)
	add_button(Rect2(960, 700, 300, 100), "again", RED, start)
	_canvas = add_canvas(_paint)
	start()


func start() -> void:
	_grid = {}
	_path = []
	_burst = []
	_fresh = {}
	_chosen = Vector2i(-1, -1)
	score = 0
	over = false
	_roll_next()
	_drop_new()


func _center(cell: Vector2i) -> Vector2:
	return ORIGIN + (Vector2(cell) + Vector2(0.5, 0.5)) * CELL


func _inside(cell: Vector2i) -> bool:
	return cell.x >= 0 and cell.y >= 0 and cell.x < SIDE and cell.y < SIDE


func _roll_next() -> void:
	_next = []
	for i in NEW_BALLS:
		_next.append(randi() % TINTS.size())


func _drop_new() -> void:
	var free := []
	for x in SIDE:
		for y in SIDE:
			if not _grid.has(Vector2i(x, y)):
				free.append(Vector2i(x, y))
	free.shuffle()
	for i in mini(NEW_BALLS, free.size()):
		_grid[free[i]] = _next[i]
		_fresh[free[i]] = 0
	_roll_next()
	Sfx.play("pop", 0.7, -8.0)
	_pop_rows()
	if _grid.size() - _burst.size() >= SIDE * SIDE:
		over = true
		GameState.best_balls = maxi(GameState.best_balls, score)
		Sfx.play("splat", 0.7)


## Находит ряды от пяти шариков одного цвета и лопает их.
func _pop_rows() -> bool:
	var found := {}
	for cell: Vector2i in _grid:
		for axis in AXES:
			var run := [cell]
			while _grid.get(run[-1] + axis, -1) == _grid[cell]:
				run.append(run[-1] + axis)
			if run.size() >= ROW:
				for member: Vector2i in run:
					found[member] = true
	if found.is_empty():
		return false
	_burst = found.keys()
	_burst_ticks = 4
	score += found.size() * 2 + (found.size() - ROW) * 4
	Sfx.play("boing", 1.6, -6.0)
	return true


## Кратчайший путь по свободным клеткам, пустой массив, если прохода нет.
func find_path(from: Vector2i, to: Vector2i) -> Array:
	var came := { from: from }
	var queue := [from]
	while queue:
		var cell: Vector2i = queue.pop_front()
		if cell == to:
			var path := []
			while cell != from:
				path.push_front(cell)
				cell = came[cell]
			return path
		for step in STEPS:
			var near := cell + step
			if _inside(near) and not _grid.has(near) and not came.has(near):
				came[near] = cell
				queue.append(near)
	return []


func press(point: Vector2) -> void:
	super(point)
	var cell := Vector2i(((point - ORIGIN) / CELL).floor())
	if over or _path or _burst or not _inside(cell):
		return
	if _grid.has(cell):
		_chosen = cell
		Sfx.play("pop", 1.3, -10.0)
	elif _grid.has(_chosen):
		_path = find_path(_chosen, cell)
		if _path.is_empty():
			Sfx.play("rattle", 0.8)


func hover(point: Vector2) -> bool:
	return super(point) or _inside(Vector2i(((point - ORIGIN) / CELL).floor()))


func tick() -> void:
	_count += 1
	for cell: Vector2i in _fresh.keys():
		_fresh[cell] += 1
		if _fresh[cell] > 3:
			_fresh.erase(cell)
	if _burst:
		_burst_ticks -= 1
		if _burst_ticks == 0:
			for cell: Vector2i in _burst:
				_grid.erase(cell)
			_burst = []
	elif _path:
		var to: Vector2i = _path.pop_front()
		_grid[to] = _grid[_chosen]
		_grid.erase(_chosen)
		_chosen = to
		Sfx.play("step", 1.6, -10.0)
		if _path.is_empty():
			_chosen = Vector2i(-1, -1)
			if not _pop_rows():
				_drop_new()
	_score_label.text = "score %d\nbest %d" % [score, maxi(score, GameState.best_balls)]
	_canvas.queue_redraw()


func _paint() -> void:
	for cell: Vector2i in _grid:
		var wide := 76.0
		var tall := 76.0
		var hop := 0.0
		if cell in _burst:
			wide = 76.0 + (4 - _burst_ticks) * 9.0
			tall = 76.0 - (4 - _burst_ticks) * 19.0
		elif _fresh.has(cell):
			wide = 26.0 + _fresh[cell] * 14.0
			tall = wide
		elif cell == _chosen and _path.is_empty(): # выбранный подпрыгивает
			hop = [0.0, 8.0, 12.0, 8.0, 0.0, 0.0][_count % 6]
			if _count % 6 > 3:
				wide = 84.0
				tall = 66.0
		_ball(_center(cell) - Vector2(0, hop), Vector2(wide, tall), _grid[cell])
	for i in _next.size():
		_ball(Vector2(1005 + i * 90, 210), Vector2(76, 76), _next[i])
	if over:
		_canvas.draw_string(ThemeDB.fallback_font, ORIGIN + Vector2(0, 430), "NO ROOM!", HORIZONTAL_ALIGNMENT_CENTER, SIDE * CELL, 130, CREAM)


func _ball(at: Vector2, area: Vector2, tint: int) -> void:
	_canvas.draw_texture_rect(BALL, Rect2(at - area / 2.0, area), false, TINTS[tint])
