class_name Splat
extends ColorRect
## Клякса на стене: шлёпается, потом лениво стекает и остаётся навсегда.

const SHADER := preload("res://shaders/clay.gdshader")
const SIZE := Vector2(420, 640)
const CENTER := Vector2(210, 190) # середина удара внутри прямоугольника


var _dried := false
var _gone := false


static func create(at: Vector2, seed_value: float, dried := false) -> Splat:
	var splat := Splat.new()
	splat._dried = dried
	splat.size = SIZE
	splat.position = at - CENTER
	splat.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var clay := ShaderMaterial.new()
	clay.shader = SHADER
	clay.set_shader_parameter("rect_size", SIZE)
	clay.set_shader_parameter("center", CENTER)
	clay.set_shader_parameter("seed", seed_value)
	splat.material = clay
	return splat


func _ready() -> void:
	if _dried: # висит с прошлого визита
		material.set_shader_parameter("drip", 1.0)
		return
	for spread: float in [0.55, 1.2, 0.95, 1.03, 1.0]:
		material.set_shader_parameter("spread", spread)
		await StopMotion.frames(1)
	await StopMotion.frames(10)
	for i in 30:
		if _gone:
			return
		material.set_shader_parameter("drip", (i + 1) / 30.0)
		await StopMotion.frames(3)


## Отлипает от стены и падает.
func fall() -> void:
	_gone = true
	pivot_offset = CENTER
	Sfx.play("pop", 0.7, -4.0)
	for shape: Vector2 in [Vector2(1.12, 0.9), Vector2(0.9, 1.1)]:
		scale = shape
		await StopMotion.frames(1)
	var speed := 20.0
	while global_position.y < 1300.0:
		position.y += speed
		rotation += 0.06
		speed += 26.0
		await StopMotion.frames(1)
	queue_free()
