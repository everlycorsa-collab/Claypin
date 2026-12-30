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
	lobby._door_tries = 1; tap(Vector2(1650, 700))
	while lobby._door_tries < 2: await fr(1)
	await fr(20)
	for i in 14: await fr(1); await shot("a%02d" % i)
	await idle(); print("x ", lobby.claypin.position.x)
	quit()
