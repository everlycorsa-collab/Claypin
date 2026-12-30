shader_type canvas_item;
// Пластилиновая пластина со скруглёнными краями; inset превращает её во вдавленное гнездо.

uniform vec2 rect_size = vec2(100.0);
uniform float corner = 40.0;
uniform float bevel = 22.0;
uniform bool inset = false;
uniform vec3 clay_color : source_color = vec3(0.6, 0.56, 0.52);

float hash(vec2 p) {
	vec3 q = fract(vec3(p.xyx) * 0.1031);
	q += dot(q, q.yzx + 33.33);
	return fract((q.x + q.y) * q.z);
}

float grid_noise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * f * (f * (f * 6.0 - 15.0) + 10.0);
	return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), f.x),
		mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), f.x), f.y);
}

// Две повёрнутые сетки гасят друг друга, и клеточки не видно.
float noise(vec2 p) {
	return 0.5 * (grid_noise(mat2(vec2(0.8, 0.6), vec2(-0.6, 0.8)) * p) + grid_noise(mat2(vec2(0.35, -0.94), vec2(0.94, 0.35)) * p * 1.13 + 31.7));
}

float edge(vec2 p) {
	vec2 q = abs(p) - rect_size * 0.5 + corner + 8.0;
	float wave = 7.0 * noise(p * 0.02 + 40.0);
	return -(length(max(q, 0.0)) + min(max(q.x, q.y), 0.0) - corner) - wave;
}

float height(vec2 p) {
	float side = clamp(edge(p) / bevel, 0.0, 1.0);
	float h = sqrt(1.0 - (1.0 - side) * (1.0 - side)) * bevel * 0.8;
	return (inset ? -h : h) + noise(p * 0.018) * 9.0 + noise(p * 0.06) * 2.0;
}

void fragment() {
	vec2 p = (UV - 0.5) * rect_size;
	float h = height(p);
	vec3 normal = normalize(vec3(h - height(p + vec2(2.0, 0.0)), h - height(p + vec2(0.0, 2.0)), 2.4));
	normal.xy *= -1.0;
	float light = max(dot(normal, normalize(vec3(0.5, 0.7, 0.8))), 0.0);
	COLOR = vec4(clay_color * (0.3 + 0.85 * light), smoothstep(0.0, 2.0, edge(p)));
}
