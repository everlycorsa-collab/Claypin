extends Node
## Все звуки синтезируются при запуске, аудиофайлов в проекте нет.
## Чтобы заменить звук на записанный, достаточно подменить поток в _sounds.

const RATE := 22050

var _sounds := {}
var _players: Array[AudioStreamPlayer] = []


func _ready() -> void:
	_sounds = {
		"step": _make(0.09, func(t): return sin(TAU * (95.0 - 400.0 * t) * t) * exp(-t * 45.0) * 0.5),
		"knock": _make(0.16, func(t): return (sin(TAU * 170.0 * t) + 0.5 * sin(TAU * 410.0 * t)) * exp(-t * 38.0) * 0.6),
		"rattle": _make(0.14, func(t): return (randf_range(-0.5, 0.5) + sin(TAU * 120.0 * t)) * exp(-t * 30.0) * 0.5),
		"creak": _make(0.7, func(t): return signf(sin(TAU * (70.0 * t + 45.0 * t * t))) * sin(PI * t / 0.7) * 0.13),
		"boing": _make(0.8, func(t): return sin(TAU * 130.0 * t + 9.0 * sin(TAU * 11.0 * t) * exp(-t * 3.0)) * exp(-t * 4.5) * 0.6),
		"whoosh": _make(0.28, func(t): return randf_range(-1.0, 1.0) * sin(PI * t / 0.28) * 0.12),
		"pop": _make(0.12, func(t): return sin(TAU * (260.0 + 2600.0 * t) * t) * exp(-t * 22.0) * 0.5),
		"splat": _make(0.35, func(t): return (randf_range(-0.6, 0.6) * exp(-t * 26.0) + sin(TAU * (150.0 - 170.0 * t) * t) * exp(-t * 14.0)) * 0.6),
		"zap": _make(0.6, func(t): return signf(sin(TAU * 60.0 * t)) * randf_range(0.0, 1.0) * (0.5 + 0.5 * signf(sin(TAU * 9.0 * t))) * 0.25),
		"power": _make(1.4, func(t): return (sin(TAU * (50.0 * t + 40.0 * t * t)) + 0.4 * sin(TAU * (100.0 * t + 80.0 * t * t))) * sin(PI * t / 1.4) * 0.35),
		"siren": _make(3.6, func(t): return signf(sin(TAU * 720.0 * t + 120.0 * sin(TAU * t / 0.6))) * 0.07),
		"mumble": _make(0.75, _mumble),
	}
	for i in 8:
		var player := AudioStreamPlayer.new()
		add_child(player)
		_players.append(player)


func play(sound: String, pitch := 1.0, volume_db := 0.0) -> void:
	for player in _players:
		if not player.playing:
			player.stream = _sounds[sound]
			player.pitch_scale = pitch * randf_range(0.94, 1.06)
			player.volume_db = volume_db
			player.play()
			return


## Невнятное бормотание: несколько "слогов" с гуляющей высотой.
func _mumble(t: float) -> float:
	var syllable := fmod(t, 0.15) / 0.15
	var phase := TAU * (175.0 * t + 4.0 * sin(t * 13.0))
	var voice := sin(phase) + 0.6 * sin(phase * 2.0) + 0.35 * sin(phase * 3.0 + sin(t * 40.0))
	return voice * sin(PI * syllable) * 0.22


func _make(length: float, wave: Callable) -> AudioStreamWAV:
	var count := int(length * RATE)
	var data := PackedByteArray()
	data.resize(count * 2)
	for i in count:
		var fade := minf(1.0, float(count - i) / 200.0) # без щелчка в конце
		data.encode_s16(i * 2, int(clampf(wave.call(float(i) / RATE) * fade, -1.0, 1.0) * 32000.0))
	var stream := AudioStreamWAV.new()
	stream.format = AudioStreamWAV.FORMAT_16_BITS
	stream.mix_rate = RATE
	stream.data = data
	return stream
