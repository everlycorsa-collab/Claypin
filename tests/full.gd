extends SceneTree
var out := OS.get_environment("SHOTS") + "/"
var lobby:
	get: return current_scene
var gs:
	get: return root.get_node("GameState")
func _initialize():
	run.call_deferred()
	create_timer(65).timeout.connect(func(): print("TIMEOUT"); quit())
func fr(n): await root.get_node("StopMotion").frames(n)
func shot(n):
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(out + n + ".png")
func scr(p): return root.get_final_transform() * (lobby.get_global_transform_with_canvas() * p)
func raw(at, b, down):
	var e := InputEventMouseButton.new(); e.button_index = b; e.pressed = down
	e.position = at; e.global_position = at; root.push_input(e)
func ev(p, b, down): raw(scr(p), b, down)
func tap(p): ev(p, 1, true); ev(p, 1, false)
func mv(at):
	var e := InputEventMouseMotion.new(); e.position = at; e.global_position = at; root.push_input(e)
func idle():
	await fr(2)
	while not is_instance_valid(lobby) or not lobby.is_node_ready() or lobby._leaving or lobby.claypin.busy or lobby.claypin.walking: await fr(1)
func boxed(p): return root.get_final_transform() * (root.get_visible_rect().size / 2.0 + p)
func fb():
	for c in lobby.get_children(): if c.has_method("_dock"): return c
	return null
func drag(w, slot):
	var f = fb(); var a = boxed(f._center_of(w)); var b = boxed(Vector2(f.COLUMNS[slot], f.SOCKET_Y))
	raw(a, 1, true); await fr(1); mv((a + b) / 2.0); await fr(1); mv(b); await fr(1); raw(b, 1, false); await fr(1)
func here(n): return is_instance_valid(lobby) and lobby.name == n
func openbox():
	tap(Vector2(2590, 700)); while fb() == null: await fr(1)
	await fr(2)
func start(p):
	change_scene_to_file(p); await process_frame; await process_frame; await idle()
func run():
	await start("res://lobby.tscn"); await shot("f01_lobby")
	tap(Vector2(300, 400)); while not lobby._close_up: await fr(1)
	await fr(14); await shot("f02_board"); print("order ", gs.order); raw(Vector2(600, 300), 1, true); raw(Vector2(600, 300), 1, false); await idle(); await shot("f03_back")
	tap(Vector2(2105, 900)); await idle(); print("clay ", lobby.claypin.has_clay)
	ev(Vector2(1650, 600), 2, true); await idle()
	tap(Vector2(2400, 800)); await fr(3)
	while not lobby._leaving: await fr(1)
	await fr(2); await shot("f04_iris"); await idle(); print("room ", lobby.name); await fr(3); await shot("f05_server")
	await openbox(); await shot("f06_box")
	for i in 4: await drag(gs.order[i], i); if i == 1: await shot("f07_half")
	await shot("f08_solved"); await fr(8); await shot("f08b"); while fb() != null: await fr(1)
	await fr(9); await shot("f09_power"); await idle(); print("powered ", gs.powered)
	tap(Vector2(430, 900)); await fr(3)
	while not here("Lobby"): await fr(1)
	await fr(9); await shot("f10_exit_tunnel"); await idle(); await shot("f11_lobby_lit"); print("door splats ", lobby.door.get_child_count())
	tap(Vector2(1650, 700)); await fr(3)
	while not lobby.claypin.busy: await fr(1)
	await fr(14); await shot("f12_open")
	while lobby.claypin.get_index() > lobby.door.get_index(): await fr(1)
	await fr(5); await shot("f13_in"); await fr(5); await shot("f14_closing")
	while gs.powered: await fr(1)
	await idle(); print("restart powered ", gs.powered, " x ", lobby.claypin.position.x)
	print("DONE full"); quit()
