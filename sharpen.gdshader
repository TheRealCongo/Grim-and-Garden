shader_type canvas_item;
// A small picture, stretched over the window: a smooth curve through the pixels around each spot instead of a straight
// line, so that nothing gets stairs, and the edges get back some of what the stretching took. Never brighter or darker
// than what is around it, so that ink lines get no halo.

uniform float strength = 0.35;

void fragment() {
	vec2 one = TEXTURE_PIXEL_SIZE;
	vec2 at = UV / one;
	vec2 middle = floor(at - 0.5) + 0.5;
	vec2 f = at - middle;
	// Catmull-Rom. The two middle columns and rows are fetched in one go, between them.
	vec2 w0 = f * (-0.5 + f * (1.0 - 0.5 * f));
	vec2 w1 = 1.0 + f * f * (-2.5 + 1.5 * f);
	vec2 w2 = f * (0.5 + f * (2.0 - 1.5 * f));
	vec2 w3 = f * f * (-0.5 + 0.5 * f);
	vec2 w12 = w1 + w2;
	vec2 p0 = (middle - 1.0) * one;
	vec2 p12 = (middle + w2 / w12) * one;
	vec2 p3 = (middle + 2.0) * one;
	vec3 here = texture(TEXTURE, p12).rgb;
	vec3 up = texture(TEXTURE, vec2(p12.x, p0.y)).rgb;
	vec3 down = texture(TEXTURE, vec2(p12.x, p3.y)).rgb;
	vec3 left = texture(TEXTURE, vec2(p0.x, p12.y)).rgb;
	vec3 right = texture(TEXTURE, vec2(p3.x, p12.y)).rgb;
	vec4 around = vec4(w12.x * w0.y, w12.x * w3.y, w0.x * w12.y, w3.x * w12.y);
	float all = w12.x * w12.y + around.x + around.y + around.z + around.w;
	vec3 smooth_one = (here * w12.x * w12.y + up * around.x + down * around.y + left * around.z + right * around.w) / all;
	vec3 sharp = smooth_one + (here * 4.0 - up - down - left - right) * 0.25 * strength;
	vec3 least = min(here, min(min(up, down), min(left, right)));
	vec3 most = max(here, max(max(up, down), max(left, right)));
	COLOR = vec4(clamp(sharp, least, most), 1.0);
}
