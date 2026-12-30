class_name ClayLump
extends ColorRect
## Цветной комок глины 120x120 с центром посередине.

const SIDE := 120.0


static func create(tint: Color, zoom := 1.0) -> ClayLump:
	var lump := ClayLump.new()
	lump.size = Vector2(SIDE, SIDE)
	lump.pivot_offset = lump.size / 2.0
	lump.scale = Vector2(zoom, zoom)
	lump.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var clay := ShaderMaterial.new()
	clay.shader = preload("res://shaders/clay.gdshader")
	clay.set_shader_parameter("rect_size", lump.size)
	clay.set_shader_parameter("center", lump.size / 2.0)
	clay.set_shader_parameter("ball", true)
	clay.set_shader_parameter("seed", randf() * 100.0)
	clay.set_shader_parameter("clay_color", tint)
	lump.material = clay
	return lump


func move_to(center: Vector2) -> void:
	position = center - size / 2.0
