shader_type canvas_item;

uniform vec2 rect_size = vec2(100.0);
uniform vec2 center = vec2(0.0);
uniform float radius = 0.0;

void fragment() {
	float d = distance(UV * rect_size, center);
	COLOR = vec4(0.05, 0.03, 0.03, smoothstep(radius - 3.0, radius, d));
}
