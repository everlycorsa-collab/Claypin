extends Room
## Лобби: дверь заперта, пока в серверной не подключены провода.

const SERVER := "res://server_room.tscn"
const TUNNEL_X := 2410.0

@onready var door: Door = $Door


func _ready() -> void:
	if GameState.powered:
		$DoorHole.color = Color(1.0, 0.86, 0.58)
	super()


func _place_claypin() -> void:
	if GameState.came_from == "server":
		claypin.position.x = TUNNEL_X
		claypin.step_inside(1.0)


func _enter() -> void:
	if GameState.came_from == "server":
		await _walk_through(1.0, 0.0)


func _act(action: String) -> void:
	match action:
		"door":
			if GameState.powered:
				await _door_opens()
			else:
				await _door_scene()
		"cactus":
			await _cactus_scene()
		"tunnel":
			if not GameState.tunnel_known:
				GameState.tunnel_known = true
				await _tunnel_scene()
			await _go_into_tunnel()
		"board":
			await _board_scene(Vector2(500, 500))
		"laptop":
			await _look_closer(Vector2(850, 740), Laptop.new())
		"shelf":
			await _look_closer(Vector2(1025, 490), ShelfView.new())
		"cabinet":
			await _look_closer(Vector2(2900, 640), CloseUp.open("cabinet"))
		"terminal":
			await _terminal_scene()
		"plant":
			await _plant_scene()


# ---------- Дверь ----------

func _door_scene() -> void:
	GameState.door_tries += 1
	match (GameState.door_tries - 1) % 3:
		0:
			await _door_stuck()
		1:
			await _door_spits()
		2:
			await _door_knocks_back()


## Дёргает ручку, дверь только трясётся.
func _door_stuck() -> void:
	claypin.set_pose("whatdaheck")
	await StopMotion.frames(4)
	for pull in 2:
		claypin.body.rotation = 0.07
		await StopMotion.frames(2)
		claypin.body.rotation = -0.09
		await door.rattle(5 + pull * 3, 5.0 + pull * 4.0)
	claypin.body.rotation = 0.0
	await StopMotion.frames(4)
	claypin.set_pose("whatdahell")
	Sfx.play("mumble", 0.9)
	await StopMotion.frames(14)


## Дверь втягивает живот, надувается и выплёвывает его кувырком.
func _door_spits() -> void:
	claypin.set_pose("whatdaheck")
	claypin.body.rotation = -0.09
	await door.rattle(6)
	claypin.body.rotation = 0.0
	Sfx.play("creak")
	for i in 7:
		door.bulge(-0.07 * (i + 1))
		claypin.body.rotation = 0.012 * (i + 1) # его тянет к двери
		await StopMotion.frames(1)
	claypin.set_pose("whatdahell")
	await StopMotion.frames(4)

	Sfx.play("boing")
	door.wobble_out()
	var from := claypin.position.x
	const FLIGHT := 9
	# Летит не дальше 240: иначе шлёпнется за столом и шутку не будет видно.
	for i in range(1, FLIGHT + 1):
		var t := float(i) / FLIGHT
		claypin.position.x = lerpf(from, from - 240.0, t)
		claypin.set_air(Vector2(0, -420.0 * 4.0 * t * (1.0 - t)), -TAU * t)
		await StopMotion.frames(1)
	claypin.set_air(Vector2.ZERO, 0.0)
	Sfx.play("splat", 0.8)
	for shape: Vector2 in [Vector2(1.55, 0.35), Vector2(1.6, 0.3), Vector2(1.6, 0.3), Vector2(1.6, 0.3), Vector2(1.6, 0.3), Vector2(1.6, 0.3)]:
		claypin.squash(shape.x, shape.y)
		await StopMotion.frames(1)
	Sfx.play("pop")
	claypin.set_pose("whatdaheck")
	for shape: Vector2 in [Vector2(0.8, 1.25), Vector2(1.12, 0.88), Vector2(0.96, 1.05), Vector2.ONE]:
		claypin.squash(shape.x, shape.y)
		await StopMotion.frames(1)
	Sfx.play("mumble", 1.2)
	await StopMotion.frames(12)


## Он вежливо стучит, и дверь стучит в ответ.
func _door_knocks_back() -> void:
	claypin.set_pose("hi")
	for i in 3:
		claypin.body.rotation = 0.08
		Sfx.play("knock")
		await StopMotion.frames(2)
		claypin.body.rotation = 0.0
		await StopMotion.frames(2)
	claypin.set_pose("whatdaheck")
	await StopMotion.frames(14)
	for i in 3:
		Sfx.play("knock", 0.6, 3.0)
		door.bulge(0.3)
		await StopMotion.frames(1)
		door.bulge(0.0)
		await StopMotion.frames(3)
	claypin.set_pose("whatdahell")
	claypin.squash(0.88, 1.12)
	await StopMotion.frames(8)
	claypin.squash(1.0, 1.0)
	for i in 5: # пятится, не сводя глаз с двери
		claypin.position.x -= 32.0
		claypin.body.rotation = 0.05 if i % 2 == 0 else -0.05
		Sfx.play("step", 1.3, -6.0)
		await StopMotion.frames(2)
	claypin.body.rotation = 0.0
	await StopMotion.frames(4)


## Питание есть: дверь вежливо открывается, Клейпин уходит на свет. Конец уровня.
func _door_opens() -> void:
	claypin.set_pose("whatdaheck")
	await StopMotion.frames(4)
	Sfx.play("creak", 1.2)
	await door.swing(1.0, 0.12)
	claypin.set_pose("hi")
	Sfx.play("mumble", 1.5)
	await StopMotion.frames(8)

	claypin.walk_to(1640.0)
	claypin.busy = false
	await claypin.arrived
	claypin.busy = true
	claypin.set_pose("idle")
	move_child(claypin, door.get_index()) # теперь дверь закроется перед ним
	await _walk_through(0.0, 0.6)
	Sfx.play("creak", 1.5)
	await door.swing(0.12, 1.0)
	Sfx.play("knock", 0.5, 4.0)
	await door.rattle(3)
	await StopMotion.frames(10)
	_leaving = true
	await Iris.close(_on_screen(door.position))
	await StopMotion.frames(8)
	GameState.reset()
	get_tree().reload_current_scene()


# ---------- Тоннель ----------

## Кричит в темноту, темнота отвечает.
func _tunnel_scene() -> void:
	claypin.set_pose("whatdaheck")
	claypin.body.rotation = 0.1
	await StopMotion.frames(6)
	Sfx.play("mumble", 1.1)
	await StopMotion.frames(16)
	Sfx.play("mumble", 0.75, -8.0)
	await StopMotion.frames(12)
	Sfx.play("mumble", 0.4, 0.0)
	await StopMotion.frames(6)
	claypin.set_pose("whatdahell")
	claypin.body.rotation = 0.0
	claypin.squash(0.88, 1.12)
	await StopMotion.frames(14)


func _go_into_tunnel() -> void:
	claypin.walk_to(TUNNEL_X)
	claypin.busy = false
	await claypin.arrived
	claypin.busy = true
	await _walk_through(0.0, 1.0)
	await go_to(SERVER)


## Уходит вглубь проёма или выходит из него: 0 на пороге, 1 в темноте.
func _walk_through(from: float, to: float) -> void:
	for i in range(1, 7):
		claypin.step_inside(lerpf(from, to, i / 6.0))
		if i % 2 == 0:
			Sfx.play("step", 1.0, -6.0)
		await StopMotion.frames(1)


# ---------- Правый угол: терминал и цветок ----------

func _terminal_scene() -> void:
	var terminal := Terminal.new()
	var result := { cleared = false, alarmed = false }
	terminal.closed.connect(func() -> void:
		result.cleared = terminal.room_cleared
		result.alarmed = terminal.alarmed)
	await _look_closer(Vector2(3135, 760), terminal)
	if result.cleared:
		await _shed_splats()
	if result.alarmed: # сделал то, чего книга просила не делать
		claypin.set_pose("whatdahell")
		for i in 6:
			claypin.body.rotation = 0.05 if i % 2 == 0 else -0.05
			await StopMotion.frames(1)
		claypin.body.rotation = 0.0
		await StopMotion.frames(8)


## Команда clear_room: кляксы отлипают одна за другой и падают.
func _shed_splats() -> void:
	claypin.set_pose("waaat")
	for splat: Splat in _splats():
		splat.fall()
		await StopMotion.frames(2)
	await StopMotion.frames(12)
	claypin.set_pose("allgood")
	await StopMotion.frames(8)


func _splats() -> Array:
	return ($Splats.get_children() + door.get_children()).filter(func(node: Node) -> bool: return node is Splat)


## Роется в горшке. Этот цветок не колется, глина достаётся честным трудом.
func _plant_scene() -> void:
	claypin.set_pose("whatdaheck")
	for i in 6:
		claypin.body.rotation = 0.16 if i % 2 == 0 else 0.09
		Sfx.play("rattle", 1.5, -12.0)
		await StopMotion.frames(2)
	claypin.body.rotation = 0.0
	if claypin.has_clay:
		claypin.set_pose("waaat")
		await StopMotion.frames(10)
		return
	await _catch_clay(Vector2(3400, 1050))


# ---------- Глина на двери ----------

func _hits_door(point: Vector2) -> bool:
	return door.contains(point)


## Попали в дверь: клякса приклеивается к ней и трясётся вместе с ней.
func _place_splat(splat: Dictionary, dried: bool) -> void:
	if splat.on_door:
		door.add_child(Splat.create(splat.at - door.position, splat.seed, dried))
	else:
		super(splat, dried)
