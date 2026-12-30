extends SceneTree
var out := "shots/"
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
	tap(Vector2(1683, 700)); while fb() == null: await fr(1)
	await fr(2)
func start(p):
	change_scene_to_file(p); await process_frame; await process_frame; await idle()
func run():
	await start("res://lobby.tscn")
	tap(Vector2(2105, 900)); await idle(); tap(Vector2(2105, 900)); await idle(); print("clay ", lobby.claypin.has_clay)
	ev(lobby.claypin.position + Vector2(0, -200), 1, true); await fr(2); ev(lobby.claypin.position + Vector2(0, -200), 1, false); await idle(); print("cancel keeps ", lobby.claypin.has_clay)
	ev(lobby.claypin.position + Vector2(0, -200), 1, true); await fr(2); ev(Vector2(2700, 300), 1, false); await idle(); print("thrown ", not lobby.claypin.has_clay, " splats ", gs.splats.lobby.size())
	print("DONE r2"); quit()
