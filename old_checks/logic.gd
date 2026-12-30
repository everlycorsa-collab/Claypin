extends SceneTree
var bad := 0
func ok(c, n):
	if not c: bad += 1
	print("ok   " if c else "FAIL ", n)
func _initialize(): run.call_deferred()
func run():
	await process_frame
	var gs = root.get_node("GameState")
	var T = load("res://scripts/tetris.gd"); var t = T.new(); root.add_child(t)
	for x in 10:
		if x != 4 and x != 5: t._grid[Vector2i(x, 19)] = 0
	t._kind = 1; t._cells = T.SHAPES[1].duplicate(); t._at = Vector2i(4, 0); t._drop()
	ok(t._full == [19], "row detected"); for i in 5: t.tick()
	ok(t.lines == 1 and t.score == 100, "row cleared"); ok(t._grid.size() == 2 and t._grid.has(Vector2i(4, 19)), "rest fell down")
	for i in 7:
		t.start(); t._kind = i; t._cells = T.SHAPES[i].duplicate(); t._at = Vector2i(5, 8)
		for r in 4: t._turn()
		if t._cells != T.SHAPES[i]: ok(false, "rotation %d" % i)
	t.start(); t._kind = 0; t._cells = T.SHAPES[0].duplicate(); t._at = Vector2i(5, 8); t._turn()
	for i in 12: t._move(Vector2i.LEFT)
	t._turn(); ok(t._cells.all(func(c): return (c + t._at).x >= 0), "wall kick stays inside")
	t.start(); var n := 0
	while not t.over and n < 5000: t._drop(); t.tick(); n += 1
	ok(t.over, "tetris ends"); t.start(); ok(not t.over and t._grid.is_empty(), "tetris restarts"); t.queue_free()
	var B = load("res://scripts/balls.gd"); var b = B.new(); root.add_child(b)
	ok(b._grid.size() == 3, "three balls at start")
	b._grid = {}; for x in 4: b._grid[Vector2i(x, 0)] = 2
	b._grid[Vector2i(4, 5)] = 2; b.press(b._center(Vector2i(4, 5))); b.press(b._center(Vector2i(4, 0)))
	ok(b._path.size() == 5, "shortest path"); for i in 12: b.tick()
	ok(b._grid.is_empty() and b.score == 10, "five popped, no new balls")
	for a in B.AXES:
		b._grid = {}; for i in 5: b._grid[Vector2i(2, 5) + a * i if a.y < 0 else Vector2i(2, 2) + a * i] = 1
		ok(b._pop_rows() and b._burst.size() == 5, "row along %s" % a); b._burst = []
	b._grid = { Vector2i(0, 0): 1, Vector2i(1, 0): 2, Vector2i(0, 1): 3 }
	ok(b.find_path(Vector2i(0, 0), Vector2i(5, 5)).is_empty(), "walled ball cannot move")
	b.start(); n = 0
	while not b.over and n < 500: b._drop_new(); b._burst = []; n += 1
	ok(b.over, "balls end"); b.start(); ok(not b.over, "balls restart"); b.queue_free()
	var m = load("res://scripts/terminal.gd").new(); root.add_child(m)
	var out := func(c): m._lines.clear(); m._queue.clear(); m.run(c); m._flush(); return "\n".join(m._lines)
	for c in ["help", "ls", "whoami", "status", "sudo rm -rf", "ping bob", "alarm"]: ok(not "not found" in out.call(c), c)
	ok("not found" in out.call("dance"), "unknown command"); ok(m.alarmed, "alarm raised")
	ok("Nothing" in out.call("clear_room"), "nothing to clear")
	for c in ["clear_room", "/clear_room", "clear room", "CLEAR_ROOM"]:
		gs.splats = { lobby = [{}, {}], server = [{}] }; m.room_cleared = false
		ok("found: 3" in out.call(c) and gs.splats.is_empty() and m.room_cleared, c)
	var e := InputEventKey.new(); e.physical_keycode = KEY_L; e.unicode = "д".unicode_at(0); m.key(e); ok(m._typed == "l", "russian layout")
	print("DONE logic, bad ", bad); quit()
