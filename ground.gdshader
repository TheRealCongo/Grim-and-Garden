shader_type canvas_item;
// The whole land as one surface. Two small maps say how much of each kind of ground lies where; noise frays the borders.

// How elaborate the ponds are: 0 flat water, 1 their walls in fewer steps and no stones, 2 all of it. See picture.gd.
#define LEVEL 2
#if LEVEL == 2
#define STRIDE 2.0
#else
#define STRIDE 4.0
#endif

uniform sampler2D kinds_a : filter_linear;  // litter, fungal, garden, roots
uniform sampler2D kinds_b : filter_linear;  // grave, path, pond, bank
uniform sampler2D noise : repeat_enable, filter_linear;
uniform sampler2DArray paints : repeat_enable, filter_linear_mipmap;  // those seven in one: DirectX 11 takes only 16 pictures
uniform sampler2D earth : repeat_enable, filter_linear_mipmap;
uniform vec2 tiles;
uniform vec2 up;  // one pixel up on the screen, in tiles; it turns with the view
uniform float time;
uniform float storey = 0.0;  // how far one floor of a house lies above the next, in pixels: then the corners say in red how high they lie

const float DEEP = 13.0;  // how far the water lies below the ground, in pixels
const vec3 INK = vec3(0.045, 0.03, 0.04);

#if LEVEL == 2
vec3 sheet(vec2 uv, float which) {
	return textureLod(paints, vec3(uv, which), 0.0).rgb;
}
#else
// Smaller than it was painted, the leaves would crumble into dots without the smaller copies.
uniform float grain = 1.0;  // pixels of the window for one of this picture

vec3 sheet(vec2 uv, float which) {
	return textureLod(paints, vec3(uv, which), log2(grain)).rgb;
}
#endif

float wetness(vec2 at) {
	return texture(kinds_b, at / tiles).b;
}

float chance(vec2 cell) {
	return fract(sin(dot(cell, vec2(127.1, 311.7))) * 43758.5453);
}

void vertex() {
	VERTEX += up * 48.0 * storey * (COLOR.r - 0.5) * 4.0 * step(0.001, COLOR.r);
}

void fragment() {
	vec2 at = UV * tiles;
	vec2 paint = vec2((at.x - at.y) * 48.0, (at.x + at.y) * 24.0) / vec2(512.0, 256.0);
	vec3 n1 = texture(noise, at * 0.041).rgb;
	vec3 n2 = texture(noise, at * 0.19).rgb;
	vec4 a = texture(kinds_a, UV) + (vec4(n1.rgb, n1.r * 0.5 + n2.g * 0.5) - 0.5) * 0.7 + (n2.rgbr - 0.5) * 0.35;
	vec4 b = texture(kinds_b, UV);
	float graves = b.r + (n1.g * 0.5 + n2.b * 0.5 - 0.5) * 0.7 + (n2.g - 0.5) * 0.35;

	vec3 color = sheet(paint, 0.0);
	float best = a.r;
	float second = -1.0;
	if (a.g > best) { second = best; best = a.g; color = sheet(paint, 1.0); } else { second = max(second, a.g); }
	if (a.b > best) { second = best; best = a.b; color = sheet(paint, 2.0); } else { second = max(second, a.b); }
	if (a.a > best) { second = best; best = a.a; color = sheet(paint, 3.0); } else { second = max(second, a.a); }
	if (graves > best) { second = best; best = graves; color = sheet(paint, 4.0); } else { second = max(second, graves); }
	color *= mix(0.72, 1.0, smoothstep(0.0, 0.07, best - second));

	float trail = b.g + (n2.r - 0.5) * 0.5 + (n1.b - 0.5) * 0.25;
	color = mix(color, sheet(paint, 5.0), smoothstep(0.42, 0.56, trail) * 0.85);

	// Ponds follow the same outline that stops your feet: solid above 0.5.
	// The water lies a little deeper, so on the far side you see the earth it was dug into; stones lie round the rim.
	float wet = b.b;
	float line = fwidth(wet) * length(up) / max(length(dFdy(at)), 0.0001);  // how much it changes over one pixel of the picture
	if (wet > 0.5) {
#if LEVEL == 0
		color = sheet(paint, 6.0) * 1.25;
#else
		float wall = 0.0;
		vec2 rim = at;
		for (float i = 1.0; i <= DEEP; i += STRIDE) {
			rim = at + up * i;
			if (wetness(rim) < 0.5) {
				wall = i;
				break;
			}
		}
		if (wall > 0.0) {
			color = texture(earth, vec2(rim.x * 0.19 + rim.y * 0.11, 0.05 + wall / DEEP * 0.3)).rgb * mix(1.05, 0.5, wall / DEEP);
			color = mix(color, INK, smoothstep(DEEP - 4.0, DEEP - 2.0, wall) * 0.85);
		} else {
			vec2 ripple = vec2(sin(time * 0.6 + at.y * 2.0), cos(time * 0.5 + at.x * 2.0)) * 0.004;
			color = sheet(paint + ripple, 6.0) * 1.25;
			float shine = abs(texture(noise, at * 0.13 + vec2(time * 0.004, -time * 0.003)).g - 0.5);
			color = mix(color, vec3(0.5, 0.6, 0.54), 0.5 * smoothstep(0.022, 0.006, shine) * smoothstep(0.4, 0.6, n1.r));
			color = mix(color, vec3(0.5, 0.6, 0.54), 0.45 * step(wetness(at + up * (DEEP + 2.0)), 0.5) * smoothstep(0.4, 0.5, n2.g));  // it laps at the wall
		}
#endif
		color = mix(color, INK, smoothstep(3.0, 1.6, (wet - 0.5) / line) * 0.92);
	} else if (wet > 0.16) {
		color *= mix(1.0, 0.72, smoothstep(0.34, 0.48, wet));
		color = mix(color, INK, smoothstep(2.2, 0.8, (0.5 - wet) / line) * 0.92);
#if LEVEL == 2
		vec2 cell = floor(at * 3.9);
		for (float y = -1.0; y <= 1.0; y++) {
			for (float x = -1.0; x <= 1.0; x++) {
				vec2 near = cell + vec2(x, y);
				vec2 middle = (near + 0.5 + 0.5 * (vec2(chance(near), chance(near + 7.0)) - 0.5)) / 3.9;
				float there = wetness(middle);
				float big = 0.045 + 0.085 * chance(near + 3.0);
				if (there > 0.34 && there < 0.46 && chance(near + 13.0) < 0.58) {
					vec2 off = at - middle;
					float far = length(off * mix(vec2(1.0), vec2(1.35, 0.85), chance(near + 9.0))) + 0.07 * (n2.b - 0.5);
					vec3 stone = mix(vec3(0.40, 0.36, 0.38), vec3(0.58, 0.51, 0.43), chance(near + 5.0)) * (0.8 + 0.3 * n2.r + 0.5 * dot(off, up) / length(up) / big);
					color = mix(color, INK, smoothstep(big + 0.022, big + 0.012, far));
					color = mix(color, stone, smoothstep(big + 0.006, big - 0.006, far));
				}
			}
		}
#endif
	}

	color = mix(vec3(dot(color, vec3(0.3, 0.55, 0.15))), color, 0.8) * vec3(0.92, 0.91, 0.93);  // drained, so whatever lives on it stands out
	color *= 0.86 + n1.r * 0.28;
	color = mix(color, vec3(0.0), smoothstep(0.35, 0.75, b.a));
	COLOR = vec4(color, 1.0);
}
