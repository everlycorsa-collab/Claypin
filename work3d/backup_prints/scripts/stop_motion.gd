extends Node
## Общий "затвор камеры": вся анимация в игре меняется только на его щелчках.
## Камера при этом едет плавно, как в кукольном мультфильме.

signal ticked

const FPS := 12.0

var _time := 0.0


func _process(delta: float) -> void:
	_time += delta
	if _time >= 1.0 / FPS:
		_time = fmod(_time, 1.0 / FPS)
		ticked.emit()


## Подождать n кадров: await StopMotion.frames(3)
func frames(n: int) -> void:
	for i in n:
		await ticked
