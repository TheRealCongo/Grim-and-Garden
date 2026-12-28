shader_type canvas_item;
// Turns the finished picture into a page of a creepy storybook: ink shadows with pen hatching, drained colours that
// spare the warm ones, drifting fog, paper grain and a ragged black border.

// How elaborate it is: 0 only the colours and the border, 1 everything but the fog, 2 all of it. See picture.gd.
#define LEVEL 2

uniform sampler2D screen : hint_screen_texture, filter_linear;
uniform sampler2D noise : repeat_enable, filter_linear;
uniform float time;
uniform float bright = 1.0;  // as the settings have it
uniform float grain = 1.0;  // pixels of the window for one of this picture
uniform float fog_much = 0.42;
uniform float dead;  // 1 while the player lies still

void fragment() {
	vec2 size = 1.0 / SCREEN_PIXEL_SIZE;
	vec2 at = SCREEN_UV * size * grain;
	vec3 color = texture(screen, SCREEN_UV).rgb;
	float light = dot(color, vec3(0.3, 0.55, 0.15));

	// Only the warm colours keep their strength.
	float warm = smoothstep(0.16, 0.46, color.r - max(color.g * 0.8, color.b));
	color = mix(vec3(light), color, mix(0.76, 1.0, warm) * (1.0 - dead * 0.5));

	// Ink in the shadows, bone in the light.
	color *= mix(vec3(1.02, 1.0, 1.16), vec3(1.12, 1.07, 0.94), smoothstep(0.04, 0.5, light));
	color = mix(color, color * color * 2.1, 0.14);
	color *= 1.0 + dead * 0.35;
	if (bright != 1.0) {
		color = pow(max(color, vec3(0.0)), vec3(1.0 / bright));
	}

#if LEVEL > 0

	// Pen strokes, redrawn a few times a second like a hand-drawn film.
	float redraw = floor(time * 5.0);
	vec2 shake = texture(noise, at / 420.0 + vec2(redraw * 0.37, redraw * 0.61)).rg - 0.5;
	vec2 pen = at + shake * 5.0;
	float one = smoothstep(0.55, 0.95, sin((pen.x + pen.y * 0.8) * 0.95));
	float two = smoothstep(0.6, 0.95, sin((pen.x * 0.9 - pen.y) * 0.9));
	float gaps = texture(noise, at / 170.0).b;
	color *= 1.0 - one * 0.28 * smoothstep(0.24, 0.07, light) * smoothstep(0.35, 0.6, gaps);
	color *= 1.0 - two * 0.26 * smoothstep(0.13, 0.03, light) * smoothstep(0.62, 0.4, gaps);

#if LEVEL > 1
	// Low fog that crawls past.
	float fog = texture(noise, at / vec2(5200.0, 2400.0) + vec2(time * 0.004, time * 0.001)).r
		* texture(noise, at / vec2(3300.0, 1500.0) - vec2(time * 0.005, 0.0)).g;
	color += vec3(0.30, 0.33, 0.40) * smoothstep(0.16, 0.55, fog) * fog_much * smoothstep(0.7, 0.2, light);
#endif

	color *= 0.95 + texture(noise, at / 60.0).r * 0.1;
#else
	vec2 shake = vec2(0.0);
	float one = 0.0;
#endif

	// The border: darkness with frayed, scratched edges.
	vec2 far = (SCREEN_UV - 0.5) * vec2(1.0, 0.92);
	float edge = length(far) * 1.42 + (texture(noise, at / 260.0 + shake * 0.01).g - 0.5) * 0.24 + one * 0.03;
	color *= 1.0 - smoothstep(0.72 - dead * 0.18, 1.12 - dead * 0.14, edge) * 0.9;
	COLOR = vec4(color, 1.0);
}
