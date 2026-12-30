class_name ClaySlab
extends ColorRect
## Пластилиновая пластина с центром в заданной точке; inset делает из неё вдавленное гнездо.


static func create(at: Vector2, area: Vector2, tint: Color, corner := 40.0, inset := false) -> ClaySlab:
	var slab := ClaySlab.new()
	slab.size = area
	slab.position = at - area / 2.0
	slab.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var clay := ShaderMaterial.new()
	clay.shader = preload("res://shaders/slab.gdshader")
	clay.set_shader_parameter("rect_size", area)
	clay.set_shader_parameter("corner", corner)
	clay.set_shader_parameter("inset", inset)
	clay.set_shader_parameter("clay_color", tint)
	slab.material = clay
	return slab
