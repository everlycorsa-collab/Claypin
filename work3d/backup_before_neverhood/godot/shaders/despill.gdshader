shader_type canvas_item;
// Кадры ходьбы вырезаны с зелёного экрана: убираем зелёный отсвет на туловище и рваный край.

uniform bool enabled = false;

void fragment() {
	COLOR = texture(TEXTURE, UV);
	if (enabled) {
		float limit = mix(max(COLOR.r, COLOR.b), 0.5 * (COLOR.r + COLOR.b), 0.8);
		float spill = max(COLOR.g - limit, 0.0);
		COLOR.g -= spill;
		COLOR.rb += spill * 0.35;
		COLOR.a = smoothstep(0.35, 0.8, COLOR.a);
	}
}
