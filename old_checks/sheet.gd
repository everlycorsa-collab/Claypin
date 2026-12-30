extends SceneTree
func _init():
	var d := "shots/"
	var names := []
	for f in DirAccess.get_files_at(d):
		if f.ends_with(".png") and not f.begins_with("sheet"): names.append(f)
	names.sort()
	var per := 8
	for s in ceili(names.size() / float(per)):
		var sheet := Image.create(1600, 1800, false, Image.FORMAT_RGB8)
		for i in per:
			if s * per + i >= names.size(): break
			var im := Image.load_from_file(d + names[s * per + i]); im.convert(Image.FORMAT_RGB8); im.resize(796, 448, Image.INTERPOLATE_LANCZOS)
			sheet.blit_rect(im, Rect2i(0, 0, 796, 448), Vector2i((i % 2) * 800, (i / 2) * 450))
		sheet.save_png(d + "sheet%d.png" % s)
	print(names); quit()
