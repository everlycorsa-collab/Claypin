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
	await fr(12); await shot("01_start")
	tap(Vector2(700, 600)); await fr(8); await shot("02_walk_left"); await idle(); await fr(8); await shot("03_desk"); print("x ", lobby.claypin.position.x)
	tap(Vector2(1650, 700)); for i in 8: await fr(1); await shot("04_walk%d" % i)
	while not lobby.claypin.busy: await fr(1)
	await fr(9); await shot("05_door1"); await idle()
	tap(Vector2(1650, 700)); while lobby._door_tries < 2: await fr(1)
	await fr(16); await shot("06_inhale"); await fr(3); await shot("07_spit"); await fr(4); await shot("08_fly"); await fr(6); await shot("09_flat"); await idle(); print("x ", lobby.claypin.position.x)
	tap(Vector2(1650, 700)); while lobby._door_tries < 3: await fr(1)
	await fr(1); await shot("10_knock"); await idle()
	tap(Vector2(2100, 900)); while not lobby.claypin.busy: await fr(1)
	await fr(17); await shot("11_cactus"); await idle(); print("clay ", lobby.claypin.has_clay); await fr(6); await shot("12_has_clay")
	ev(lobby.claypin.position + Vector2(0, -200), 1, true); await fr(3); await shot("13_aim"); ev(Vector2(1650, 650), 1, false)
	await idle(); await fr(5); await shot("14_splat"); print("clay ", lobby.claypin.has_clay, " door kids ", lobby.door.get_child_count())
	tap(Vector2(2100, 900)); await fr(2); await idle(); tap(Vector2(2450, 900)); await fr(6); await shot("15_walk_clay"); await idle()
	ev(Vector2(2720, 400), 2, true); await idle(); await fr(100); await shot("16_wall_drip"); print("wall ", lobby.get_node("Splats").get_child_count())
	tap(Vector2(3500, 500)); await idle(); await fr(12); await shot("17_right"); print("x ", lobby.claypin.position.x)
	quit()
