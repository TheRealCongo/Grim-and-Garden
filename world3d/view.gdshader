shader_type canvas_item;
// Everything is drawn as ever. Only the cells of stage.gd are painted onto nothing, so their colours are mixed with it already
// and have to be taken out of it again.
uniform vec2 cells = vec2(1.0);  // how large that sheet is: nothing else has this size
uniform float fine = 1.0;  // pixels of it for one flat pixel
uniform bool even = false;  // Vulkan and DirectX 12 mix the edges in linear light

varying vec4 tint;

void vertex() {
	tint = COLOR;
}

vec3 screen(vec3 light) {
	return mix(light * 12.92, 1.055 * pow(light, vec3(1.0 / 2.4)) - 0.055, step(0.0031308, light));
}

vec3 linear(vec3 color) {
	return mix(color / 12.92, pow((color + 0.055) / 1.055, vec3(2.4)), step(0.04045, color));
}

void fragment() {
	if (all(lessThan(abs(TEXTURE_PIXEL_SIZE * cells - 1.0), vec2(0.0004)))) {
		vec4 color = texture(TEXTURE, UV);
		if (color.a < 0.004) {
			discard;
		}
		if (color.a < 0.999) {
			color.rgb = even ? screen(linear(color.rgb) / color.a) : color.rgb / color.a;
		}
		// a pale line just inside the ink along every upper edge, so that dark figures stand off dark soil
		vec2 one = fine / cells;
		float near = min(texture(TEXTURE, UV - vec2(0.0, 1.5) * one).a, texture(TEXTURE, UV - vec2(0.5, 1.5) * one).a);
		float far = min(texture(TEXTURE, UV - vec2(0.0, 2.8) * one).a, texture(TEXTURE, UV - vec2(0.5, 2.8) * one).a);
		color.rgb = mix(color.rgb, vec3(0.93, 0.90, 0.84), 0.28 * clamp(near - far, 0.0, 1.0) * color.a);
		COLOR = color * tint;
	}
}
