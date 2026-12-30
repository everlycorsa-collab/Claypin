class_name Claypin
extends Node2D
## Герой. Стоит на фиксированной линии пола, position указывает на точку между ступнями.

signal arrived

const HEIGHT := 440.0
const STEP := 40.0 # пикселей за кадр анимации

# У исходных кадров ходьбы разная посадка: середина туловища, макушка и подошва измерены по альфе.
# Кадры 5 и 6 нарисованы лицом влево, поэтому их зеркалим.
const WALK := [
	{ x = 249, top = 54, bottom = 443, look = 1 },
	{ x = 259, top = 61, bottom = 442, look = 1 },
	{ x = 249, top = 59, bottom = 433, look = 1 },
	{ x = 255, top = 59, bottom = 434, look = 1 },
	{ x = 256, top = 75, bottom = 471, look = -1 },
	{ x = 255, top = 73, bottom = 477, look = -1 },
	{ x = 253, top = 75, bottom = 477, look = 1 },
	{ x = 263, top = 83, bottom = 475, look = 1 },
]
const WALK_CROP := Rect2(100, 10, 300, 468) # по краям кадров остался мусор от вырезания фона

# Куда смотрит герой на исходной картинке.
const POSES := { idle = -1, allgood = -1, waaat = -1, whatdaheck = 1, whatdahell = 1, hi = 1 }

var facing := 1
var busy := false # идёт сценка: ходьба и дыхание выключены
var has_clay := false:
	set(value):
		has_clay = value
		clay.visible = value
		if not busy and not walking:
			rest()

var walking := false
var _target_x := 0.0
var _frame := 0
var _idle_ticks := 0
var _art_look := 1
var _squash := Vector2.ONE
var _walk_textures: Array[Texture2D] = []
var _pose_textures := {}

@onready var body: Node2D = $Body
@onready var sprite: Sprite2D = $Body/Sprite
@onready var clay: ColorRect = $Body/Clay
@onready var shadow: Sprite2D = $Shadow


func _ready() -> void:
	for i in WALK.size():
		_walk_textures.append(load("res://assets/claypin/walk_%d.png" % (i + 1)))
	for pose in POSES:
		_pose_textures[pose] = load("res://assets/claypin/%s.webp" % pose)
	clay.visible = false
	rest()
	StopMotion.ticked.connect(_on_tick)


func walk_to(x: float) -> void:
	_target_x = x
	walking = true


## Обычная стойка. С глиной в руках планшет убран.
func rest() -> void:
	reset_body()
	set_pose("whatdahell" if has_clay else "idle")
	_idle_ticks = 0


func reset_body() -> void:
	position.y = Room.FLOOR_Y
	scale = Vector2.ONE
	modulate = Color.WHITE
	body.position = Vector2.ZERO
	body.rotation = 0.0
	squash(1.0, 1.0)


func set_pose(pose: String) -> void:
	sprite.region_enabled = false
	sprite.material.set_shader_parameter("enabled", false)
	sprite.texture = _pose_textures[pose]
	sprite.offset = Vector2(-256, -510)
	_place_art(HEIGHT / 510.0, POSES[pose])
	clay.position = Vector2(0, -170) - clay.size / 2.0


func squash(x: float, y: float) -> void:
	_squash = Vector2(x, y)
	body.scale = _squash


func look(direction: int) -> void:
	facing = direction
	sprite.scale.x = absf(sprite.scale.x) * facing * _art_look


func contains(point: Vector2) -> bool:
	return Rect2(-150, -HEIGHT, 300, HEIGHT).has_point(to_local(point))


## Клейпин целиком в воздухе: тень остаётся на полу.
func set_air(offset: Vector2, turn: float) -> void:
	body.position = offset
	body.rotation = turn
	shadow.modulate.a = clampf(1.0 + offset.y / 400.0, 0.3, 1.0)


## Уход вглубь дверного проёма: 0 на линии пола, 1 далеко в темноте.
func step_inside(depth: float) -> void:
	position.y = Room.FLOOR_Y - 65.0 * depth
	scale = Vector2.ONE * (1.0 - 0.28 * depth)
	modulate = Color.WHITE.lerp(Color(0.12, 0.08, 0.08), depth)


## В низкий лаз приходится сплющиваться.
func crawl(depth: float) -> void:
	step_inside(depth)
	squash(1.0 + 0.1 * depth, 1.0 - 0.35 * depth)


func _place_art(art_scale: float, art_look: int) -> void:
	_art_look = art_look
	sprite.scale = Vector2(art_scale * facing * art_look, art_scale)


func _on_tick() -> void:
	if busy:
		return
	if walking:
		_walk_tick()
	else:
		_idle_tick()


func _walk_tick() -> void:
	var distance := _target_x - position.x
	if absf(distance) <= STEP:
		position.x = _target_x
		walking = false
		rest()
		arrived.emit()
		return
	facing = 1 if distance > 0.0 else -1
	position.x += STEP * facing
	_frame = (_frame + 1) % WALK.size()
	var info: Dictionary = WALK[_frame]
	sprite.texture = _walk_textures[_frame]
	sprite.region_enabled = true
	sprite.material.set_shader_parameter("enabled", true)
	sprite.region_rect = WALK_CROP
	sprite.offset = Vector2(WALK_CROP.position.x - info.x, WALK_CROP.position.y - info.bottom)
	# Зеркальный кадр отражается вокруг середины туловища, а не вокруг края картинки.
	_place_art(HEIGHT / 395.0, info.look)
	body.rotation = 0.0
	squash(1.0, 1.0)
	clay.position = Vector2(95.0 * facing, -190) - clay.size / 2.0
	if _frame % 4 == 1:
		Sfx.play("step", 1.0, -6.0)


func _idle_tick() -> void:
	_idle_ticks += 1
	if _idle_ticks % 3 == 0: # дыхание и лёгкое "дрожание" пластилина между кадрами
		var breath := sin(_idle_ticks * 0.16) * 0.012
		squash(1.0 - breath, 1.0 + breath)
		body.rotation = randf_range(-0.004, 0.004)
	if has_clay:
		return
	match _idle_ticks % 96:
		70:
			set_pose("whatdahell")
		82:
			set_pose("idle")
