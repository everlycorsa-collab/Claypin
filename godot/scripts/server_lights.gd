extends Node2D
## Живое в серверной: лампочки стоек, вентилятор, капли глины над ведром и зелёный сосед.
## Без питания горят редкие красные лампочки, а вентилятор стоит.

const ON: Array[Color] = [Color("9fd46a"), Color("9fd46a"), Color("f0c860"), Color("7fb0d8")]
const OFF := Color("e2553c")
const DRIP_FROM := Vector2(3007, 678)
const DRIP_TO := Vector2(3010, 845)
const DRIP_EVERY := 46
const HIDDEN := -10.0 # сосед целиком за стойкой
const PEEK := 92.0

var _tick := 0
var _colors: Array[Color] = []
var _scared := 0
var _peek := HIDDEN

@onready var fan: Sprite2D = $Fan
@onready var drip: ColorRect = $Drip
@onready var neighbour: Sprite2D = $Window/Neighbour


func _ready() -> void:
	_colors.resize(ServerLeds.AT.size())
	drip.visible = false
	StopMotion.ticked.connect(_on_tick)
	_on_tick()


## На соседа нажали: прячется и какое-то время боится.
func scare() -> void:
	_scared = 70


func _on_tick() -> void:
	_tick += 1
	for i in _colors.size():
		if _tick % 2 == 1 and randf() < 0.3 or _tick == 1:
			if GameState.powered:
				_colors[i] = ON[i % ON.size()] if randf() < 0.75 else Color(0.1, 0.16, 0.12)
			else:
				_colors[i] = OFF if i % 7 == 0 and randf() < 0.6 else Color(0.13, 0.1, 0.1)
	queue_redraw()
	if GameState.powered:
		fan.rotation += 0.55
	elif _tick % 60 < 4: # дёргается, но не заводится
		fan.rotation += [0.12, 0.06, -0.1, -0.08][_tick % 60]
	_drip_tick()
	_neighbour_tick()


func _drip_tick() -> void:
	var t := _tick % DRIP_EVERY
	drip.visible = t < 12
	if t < 6: # набухает
		drip.scale = Vector2.ONE * (0.1 + 0.05 * t)
		drip.position = DRIP_FROM - drip.size / 2.0
	elif t < 12:
		var fall := (t - 5) / 6.0
		drip.position = DRIP_FROM.lerp(DRIP_TO, fall * fall) - drip.size / 2.0


func _neighbour_tick() -> void:
	_scared = maxi(0, _scared - 1)
	var out := _scared == 0 and _tick % 150 > 60
	_peek = move_toward(_peek, PEEK if out else HIDDEN, 14.0 if out else 34.0)
	neighbour.position.x = _peek - 80.0
	neighbour.rotation = 0.12 + (0.05 if _tick % 24 < 12 else 0.0)


func _draw() -> void:
	for i in _colors.size():
		draw_circle(ServerLeds.AT[i], 17.0, Color(_colors[i], 0.18))
		draw_circle(ServerLeds.AT[i], 9.0, _colors[i])
