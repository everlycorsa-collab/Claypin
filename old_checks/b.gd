extends SceneTree
var lobby; var out := "shots/"
func _initialize(): run.call_deferred()
func fr(n): await root.get_node("StopMotion").frames(n)
func shot(n):
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(out + n + ".png"); print("shot ", n)
func ev(p, b, down):
	var e := InputEventMouseButton.new(); e.button_index = b; e.pressed = down
	e.position = root.get_final_transform() * (lobby.get_global_transform_with_canvas() * p); e.global_position = e.position
	root.push_input(e)
func tap(p): ev(p, 1, true); ev(p, 1, false)
func idle():
	await fr(2)
	while lobby.claypin.busy or lobby.claypin.walking: await fr(1)
func run():
	lobby = load("res://lobby.tscn").instantiate(); root.add_child(lobby)
	await fr(4)
	lobby.claypin.position.x = 1900.0; await fr(8)
	tap(Vector2(3000, 300))
	for i in 8: await fr(1); await shot("b%d" % i)
	await idle(); lobby.claypin.has_clay = true; await fr(2)
	ev(Vector2(2720, 400), 2, true); await idle(); await fr(100); await shot("b9")
	quit()
