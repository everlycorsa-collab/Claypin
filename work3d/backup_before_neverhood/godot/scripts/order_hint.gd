extends Node2D
## Подсказка к щитку: четыре комка на экране сети, слева направо в нужном порядке.

const GAP := 56.0


func _ready() -> void:
	for i in GameState.order.size():
		var lump := ClayLump.create(GameState.WIRES[GameState.order[i]], 0.5)
		lump.position = Vector2(i * GAP, i * 1.5) - lump.size / 2.0
		add_child(lump)
