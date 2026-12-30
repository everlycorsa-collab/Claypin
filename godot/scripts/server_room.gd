extends Room
## Серверная: щиток с проводами и низкий лаз обратно в лобби, ведро глины и пугливый сосед.

const LOBBY := "res://lobby.tscn"
const HATCH_X := 430.0


func _place_claypin() -> void:
	claypin.position.x = HATCH_X
	claypin.look(1)
	if GameState.came_from == "lobby":
		claypin.crawl(1.0)


func _enter() -> void:
	if GameState.came_from != "lobby":
		return
	await StopMotion.frames(4)
	await _crawl(1.0, 0.0)
	Sfx.play("pop")
	for shape: Vector2 in [Vector2(0.82, 1.22), Vector2(1.1, 0.9), Vector2.ONE]: # распрямился
		claypin.squash(shape.x, shape.y)
		await StopMotion.frames(1)


func _act(action: String) -> void:
	match action:
		"fusebox":
			await _fusebox_scene()
		"hatch":
			await _crawl(0.0, 1.0)
			await go_to(LOBBY)
		"bucket":
			await _dig_scene(Vector2(3010, 870))
		"board":
			await _board_scene(Vector2(2160, 640))
		"neighbour":
			await _neighbour_scene()


func _crawl(from: float, to: float) -> void:
	for i in range(1, 7):
		claypin.crawl(lerpf(from, to, i / 6.0))
		if i % 2 == 0:
			Sfx.play("step", 1.4, -6.0)
		await StopMotion.frames(1)


## Кто-то зелёный выглядывает из-за стойки. Подошёл, а там никого.
func _neighbour_scene() -> void:
	$Lights.scare()
	Sfx.play("pop", 1.6, -4.0)
	claypin.set_pose("whatdaheck")
	await StopMotion.frames(10)
	claypin.set_pose("waaat")
	Sfx.play("mumble", 1.2, -4.0)
	await StopMotion.frames(12)


func _fusebox_scene() -> void:
	claypin.set_pose("allgood")
	if GameState.powered: # чинить больше нечего
		Sfx.play("mumble", 1.4)
		await StopMotion.frames(12)
		return
	await StopMotion.frames(5)
	Sfx.play("creak", 1.6, -4.0)
	var fusebox := Fusebox.new()
	add_child(fusebox)
	var solved: bool = await fusebox.closed
	fusebox.queue_free()
	if solved:
		await _power_on()


## Свет моргает и загорается, Клейпин подпрыгивает от радости.
func _power_on() -> void:
	GameState.powered = true
	for lit: bool in [false, true, false, false, true, false, true]:
		_light.color = Color(1.12, 1.1, 1.0) if lit else DARK * 0.86
		if lit:
			Sfx.play("rattle", 2.0, -10.0)
		await StopMotion.frames(1)
	_light.color = Color.WHITE
	claypin.set_pose("hi")
	Sfx.play("mumble", 1.5)
	for hop in 2:
		for lift: float in [-60.0, -90.0, -60.0, 0.0]:
			claypin.set_air(Vector2(0, lift), 0.0)
			await StopMotion.frames(1)
		Sfx.play("step")
	await StopMotion.frames(6)
