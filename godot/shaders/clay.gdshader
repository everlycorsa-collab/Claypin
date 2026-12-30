shader_type canvas_item;
// Комок глины (ball) или клякса с потёками. Форма собрана из слипшихся капель, свет слева сверху.

uniform vec2 rect_size = vec2(100.0);
uniform vec2 center = vec2(50.0);
uniform float seed = 1.0;
uniform float spread = 1.0;
uniform float drip : hint_range(0.0, 1.0) = 0.0;
uniform bool ball = false;
uniform vec3 clay_color : source_color = vec3(0.56, 0.38, 0.25);

float hash(float n) {
	return fract(sin(n * 127.1 + seed * 11.7) * 4375.85);
}

float hash2(vec2 p) {
	vec3 q = fract(vec3(p.xyx) * 0.1031 + fract(seed * 0.137));
	q += dot(q, q.yzx + 33.33);
	return fract((q.x + q.y) * q.z);
}

float noise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * f * (f * (f * 6.0 - 15.0) + 10.0);
	return mix(mix(hash2(i), hash2(i + vec2(1.0, 0.0)), f.x),
		mix(hash2(i + vec2(0.0, 1.0)), hash2(i + vec2(1.0, 1.0)), f.x), f.y);
}

float field(vec2 p) {
	if (ball) {
		float r = 40.0 + 5.0 * noise(p * 0.05 + 7.0);
		return r * r / (dot(p, p) + 1.0);
	}
	vec2 q = p / spread;
	float f = 48.0 * 48.0 / (dot(q, q) + 60.0);
	for (int i = 0; i < 9; i++) {
		float k = float(i);
		float a = (k + 0.7 * hash(k)) / 9.0 * TAU;
		vec2 c = vec2(cos(a), sin(a)) * mix(45.0, 105.0, hash(k + 20.0));
		float r = mix(13.0, 30.0, hash(k + 40.0));
		vec2 d = q - c;
		f += r * r / (dot(d, d) + 40.0);
	}
	for (int i = 0; i < 3; i++) {
		float k = float(i);
		float x = (k - 1.0) * 42.0 + 24.0 * (hash(k + 60.0) - 0.5);
		float len = 40.0 + drip * mix(90.0, 330.0, hash(k + 70.0));
		float y = clamp(p.y, 0.0, len);
		float r = mix(9.0, 14.0, hash(k + 80.0)) * mix(0.7, 1.25, y / len);
		vec2 d = p - vec2(x, y);
		f += drip > 0.0 ? pow(r * r / (dot(d, d) + 8.0), 1.6) : 0.0;
	}
	return f;
}

float height(vec2 p) {
	float body = 1.0 - exp(-max(field(p) - 1.0, 0.0) * 1.6);
	return body * 26.0 + noise(p * 0.035) * 9.0 + noise(p * 0.09) * 2.5;
}

void fragment() {
	vec2 p = UV * rect_size - center;
	float f = field(p);
	float h = height(p);
	vec3 normal = normalize(vec3(h - height(p + vec2(2.0, 0.0)), h - height(p + vec2(0.0, 2.0)), 2.4));
	float light = max(dot(normal, normalize(vec3(-0.5, -0.7, 0.8))), 0.0);
	float shine = pow(max(dot(normal, normalize(vec3(-0.3, -0.5, 1.0))), 0.0), 24.0);
	COLOR = vec4(clay_color * (0.35 + 0.85 * light) + shine * 0.10, smoothstep(0.96, 1.06, f));
}
