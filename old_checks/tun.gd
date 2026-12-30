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
func enter(tag, every, known):
	gs.reset(); gs.tunnel_known = known
	change_scene_to_file("res://lobby.tscn"); await process_frame; await process_frame; await idle()
	var t := 0; var clicks := 0
	while here("Lobby") and t < 220:
		if t == 0 or (every > 0 and t % every == 0): tap(Vector2(2430, 800)); clicks += 1
		await fr(1); t += 1
	print(tag, ": clicks ", clicks, ", seconds ", t / 12.0, ", entered ", not here("Lobby"))
	if here("Lobby"): return
	await idle()
func run():
	await enter("one tap, known", 0, true)
	await enter("one tap, first time", 0, false)
	await enter("tapping every 0.5s, known", 6, true)
	await enter("tapping every 0.25s, first", 3, false)
	print("DONE T"); quit()
