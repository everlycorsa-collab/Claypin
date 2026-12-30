class_name News
extends LaptopApp
## Браузер с местными новостями. Последняя новость зависит от того, починен ли щиток.

const PAPER := Color(0.93, 0.87, 0.75)

var _open := -1


static func stories() -> Array:
	var grid := ["Power is back. Nobody knows who to thank",
		"The lights returned this afternoon. Management thanked the electrician, the weather and the coffee machine. A penguin in a tie was seen nearby but was not asked for comment."] if GameState.powered else [
		"Office is offline. Staff forced to talk to each other",
		"The network has been down since morning. Four wires in the server room are said to be in the wrong order. The right order is on the big screen in the lobby, where everyone can see it and nobody looks."]
	return [
		grid,
		["Cactus denies everything", "The lobby cactus, accused of pricking eleven people this week, says it was standing still the whole time. Witnesses confirm this. The investigation continues, with gloves."],
		["Clay found on the wall again", "Third time this month. The cleaning crew suspects someone short, blue and very accurate. Sources say one word in the old terminal makes it all disappear."],
		["Door wins Employee of the Month", "It has never been late, never left early and has not let anyone in. 'A true professional,' says the boss, who is still outside."],
		["Weather: beige, with a chance of ceiling", "Tomorrow will be the same as today. The rug is expected to remain on the floor. Umbrellas are not needed but look nice."],
	]


func _ready() -> void:
	_show(-1)


func _show(index: int) -> void:
	_open = index
	buttons.clear()
	for child in get_children():
		child.queue_free()
	add_window("The Daily Lump", PAPER)
	var address := "http://daily-lump.clay" + ("" if GameState.powered else "    (offline copy, slightly stale)")
	add_child(ClaySlab.create(Vector2(SIZE.x / 2.0, 114), Vector2(SIZE.x - 50, 80), Color(0.99, 0.96, 0.9), 20.0))
	add_text(address, Rect2(60, 86, 1400, 52), 28, INK)
	if index >= 0:
		_show_story(stories()[index])
		return
	add_text("THE DAILY LUMP", Rect2(60, 146, 1430, 90), 70, RED, true)
	var list := stories()
	for i in list.size():
		var rect := Rect2(60, 250 + i * 118, 1430, 104)
		add_child(ClaySlab.create(rect.get_center(), rect.size, Color(0.84, 0.74, 0.58) if i else Color(0.88, 0.66, 0.42), 24.0))
		add_text(list[i][0], Rect2(rect.position + Vector2(36, 0), rect.size - Vector2(60, 0)), 40, INK)
		buttons.append({ rect = rect, act = _turn.bind(i) })


func _show_story(story: Array) -> void:
	add_text(story[0], Rect2(90, 170, 1370, 150), 58, RED)
	add_text(story[1], Rect2(90, 330, 1370, 330), 40, INK)
	add_button(Rect2(90, 730, 260, 84), "< back", Color(0.45, 0.36, 0.52), _turn.bind(-1))


func _turn(index: int) -> void:
	Sfx.play("knock", 1.6, -10.0)
	_show.call_deferred(index)
