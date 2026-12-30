shader_type canvas_item;
// Выпучивает или втягивает середину двери, края остаются на месте.

uniform float bulge = 0.0;
uniform vec2 uv_from = vec2(0.0);
uniform vec2 uv_to = vec2(1.0);

void fragment() {
	vec2 d = (UV - uv_from) / (uv_to - uv_from) * 2.0 - 1.0;
	float w = (1.0 - d.x * d.x) * (1.0 - d.y * d.y);
	vec2 q = d * (1.0 - bulge * w);
	COLOR = texture(TEXTURE, mix(uv_from, uv_to, q * 0.5 + 0.5));
	COLOR.rgb *= 1.0 - bulge * 1.4 * dot(d, vec2(0.5, 0.8)) * (1.0 - d.x * d.x * d.x * d.x);
}
