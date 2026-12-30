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
	await start("res://server_room.tscn")
	await openbox(); var o = gs.order
	await drag(o[0], 1); await drag(o[1], 1); print("swap ", gs.plugs[o[0]], " ", gs.plugs[o[1]])
	await drag(o[0], 0); await drag(o[2], 3); await drag(o[3], 2); print("wrong full solved=", gs.wires_correct(), " open=", fb() != null); await shot("g01_wrong")
	raw(boxed(Vector2(-800, 0)), 1, true); raw(boxed(Vector2(-800, 0)), 1, false); await idle(); print("closed ", fb() == null, " powered ", gs.powered)
	await openbox(); print("kept ", gs.plugs); await drag(o[2], 2); print("popped ", gs.plugs[o[3]]); await drag(o[3], 3); await fr(1)
	while fb() != null: await fr(1)
	await idle(); print("powered ", gs.powered)
	tap(Vector2(2590, 700)); await idle(); print("reopen ", fb() != null)
	tap(Vector2(700, 900)); await idle(); await fr(2); await shot("g02_desk")
	tap(Vector2(3010, 950)); await idle(); ev(Vector2(1300, 300), 2, true); await idle(); print("splats ", gs.splats)
	tap(Vector2(430, 900)); await fr(3); while lobby.claypin.position.y > 1040: await fr(1)
	await shot("g03_crawl")
	while not here("Lobby"): await fr(1)
	await idle(); tap(Vector2(2400, 800)); await fr(3)
	while not here("ServerRoom"): await fr(1)
	await fr(11); await shot("g04_enter"); await idle(); await shot("g05_splat_kept")
	print("DONE edge"); quit()
