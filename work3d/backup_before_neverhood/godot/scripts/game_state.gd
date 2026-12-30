extends Node
## Что игра помнит между комнатами.

const WIRES := {
	green = Color("57944f"),
	gray = Color("a89c94"),
	blue = Color("4a74b0"),
	orange = Color("d9713c"),
}

var powered := false
var order: Array = [] # правильный порядок проводов слева направо
var plugs := {} # цвет -> номер гнезда или -1
var has_clay := false
var door_tries := 0
var tunnel_known := false
var came_from := "" # комната, из которой Клейпин только что вышел
var best_tetris := 0 # рекорды ноутбука живут, пока открыта игра
var best_balls := 0
var splats := {} # комната -> [{ at, seed, on_door }]


func _ready() -> void:
	reset()


func reset() -> void:
	powered = false
	order = WIRES.keys()
	order.shuffle()
	plugs = {}
	for wire in WIRES:
		plugs[wire] = -1
	has_clay = false
	door_tries = 0
	tunnel_known = false
	came_from = ""
	splats = {}


func wires_correct() -> bool:
	for i in order.size():
		if plugs[order[i]] != i:
			return false
	return true
