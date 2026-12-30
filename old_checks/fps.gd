extends SceneTree
func _initialize(): run.call_deferred()
func run():
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	change_scene_to_file("res://lobby.tscn")
	await create_timer(3).timeout
	for n in [0, 5, 15]:
		while root.get_node("GameState").splats.get("lobby", []).size() < n:
			current_scene._stick(Vector2(900 + 90 * (root.get_node("GameState").splats.get("lobby", []).size()), 400))
		await create_timer(2).timeout
		var a := Engine.get_frames_drawn(); await create_timer(3).timeout
		print(n, " splats: ", (Engine.get_frames_drawn() - a) / 3, " fps at ", root.size)
	quit()
