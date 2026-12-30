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
	tap(Vector2(1683, 700)); while fb() == null: await fr(1)
	await fr(2)
func start(p):
	change_scene_to_file(p); await process_frame; await process_frame; await idle()
func view():
	for c in lobby.get_children(): if c is CanvasLayer and c.has_method("leave"): return c
	return null
func opened():
	while view() == null: await fr(1)
	await fr(2); return view()
func at(v, p): return root.get_final_transform() * (v.board.get_global_transform_with_canvas() * p)
func hit(v, p): raw(at(v, p), 1, true); raw(at(v, p), 1, false); await fr(1)
func bye(v): var p = root.get_final_transform() * v._arrow.position; raw(p, 1, true); raw(p, 1, false); await fr(1)
func type(s):
	for c in s:
		var e := InputEventKey.new(); e.pressed = true; e.unicode = c.unicode_at(0); root.push_input(e)
	var e := InputEventKey.new(); e.pressed = true; e.keycode = KEY_ENTER; root.push_input(e); await fr(2)
func app(v, p): await hit(v, v.SCREEN.position + p)
func run():
	await start("res://lobby.tscn")
	tap(Vector2(830, 740)); var v = await opened(); await shot("h01_desktop")
	await app(v, Vector2(330, 370)); await shot("h02_news"); await app(v, Vector2(700, 300)); await fr(1); await shot("h03_story")
	await app(v, Vector2(200, 770)); await fr(1); await app(v, Vector2(1492, 38)); await fr(1)
	await app(v, Vector2(775, 370)); await fr(1)
	for i in 9: v._app._drop(); v._app.tick()
	await fr(2); await shot("h04_tetris"); await app(v, Vector2(1492, 38)); await fr(1)
	await app(v, Vector2(1220, 370)); await fr(1)
	for i in 6: v._app._drop_new()
	await fr(5); await shot("h05_balls"); await bye(v); await idle(); print("laptop closed ", view() == null, " zoom ", lobby.camera.zoom)
	tap(Vector2(1100, 400)); v = await opened(); await shot("h06_shelf"); await hit(v, Vector2(320, 32)); await fr(1); await shot("h07_book")
	await bye(v); print("book closed, shelf open ", v._manual == null, " ", view() != null); await bye(v); await idle(); await shot("h08_back"); print("DONE A"); quit()
