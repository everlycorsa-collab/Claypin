class_name Door
extends Node2D
## Дверь вылеплена отдельной деталью, под ней темнота. Поэтому она может трястись и пухнуть.

const LEAF := Rect2(1475, 409, 344, 631) # место двери на фоне

@onready var leaf: Sprite2D = $Leaf
var _home := Vector2.ZERO


func _ready() -> void:
	position = LEAF.get_center()
	_home = position


func contains(point: Vector2) -> bool:
	return LEAF.has_point(point)


func rattle(count: int, power := 7.0) -> void:
	for i in count:
		position = _home + Vector2(power if i % 2 == 0 else -power, randf_range(-3, 3))
		rotation = randf_range(-0.012, 0.012)
		if i % 2 == 0:
			Sfx.play("rattle")
		await StopMotion.frames(1)
	position = _home
	rotation = 0.0


## Поворот на петлях справа: 1 закрыта, 0 распахнута ребром к нам.
func swing(from: float, to: float) -> void:
	for i in range(1, 8):
		var width := lerpf(from, to, i / 7.0)
		scale.x = width
		position.x = _home.x + LEAF.size.x / 2.0 * (1.0 - width)
		var shade := lerpf(0.55, 1.0, width)
		modulate = Color(shade, shade, shade)
		await StopMotion.frames(1)


## Положительное значение надувает дверь наружу, отрицательное втягивает.
func bulge(amount: float) -> void:
	leaf.material.set_shader_parameter("bulge", amount)


func wobble_out() -> void:
	for amount: float in [0.55, -0.3, 0.2, -0.12, 0.06, 0.0]:
		bulge(amount)
		await StopMotion.frames(1)
