shader_type spatial;
render_mode unshaded, fog_disabled, shadows_disabled;
// Whoever and whatever has a model: the light of a watercolour in four bands, pen hatching where it is dark, and round it all a
// line of ink. The same numbers as in art_source/final/gg.py, which painted the sheets this replaces. stage.gd mixes it:
// INK the line instead of the body, CASTS only how near it is to the light, AIR gas and steam, MOVES with bones, OOZE for whoever drips.
//SWITCHES

uniform sampler2D paint : filter_linear_mipmap;  // the colour, and how evenly the light falls on it
uniform sampler2D shadows : filter_nearest;  // how near to the light whatever is nearest to it
uniform sampler2D moves : filter_nearest;  // a row for every frame, three pixels for every bone

const vec3 KEY = vec3(-0.578, 0.505, 0.641);  // the light stays where it is on the screen, whichever way the view is turned
const float COARSER = 0.7;  // see stage.gd
const vec3 UP = vec3(0.0, 0.866, 0.5);
const vec3 HALF = vec3(-0.319, 0.279, 0.906);

varying vec4 look;  // how strongly it is hatched, how much it shines, how dark it gets towards the edge, whether it takes light
varying vec2 pen;
varying float inked;
varying flat vec3 foot;
varying flat float deep;
varying flat vec2 there_foot;  // his feet on the other sheet, in pixels
varying flat float hole;  // what is under the floor shows only through a hole: a round one, this wide, or -1 for the split; 0 without a floor
varying flat float large;
#ifdef AIR
varying float airy;  // how much of it hides what is behind it
#endif

// The split through which the undertaker is pulled down, as art_source/final/cleft.py tore it: its far and its near edge.
const vec2 SPLIT[25] = {vec2(-1.300, -1.298), vec2(-1.363, -1.256), vec2(-1.419, -1.233), vec2(-1.515, -1.194), vec2(-1.784, -0.979), vec2(-1.798, -0.868), vec2(-1.750, -0.966), vec2(-1.811, -1.026), vec2(-1.777, -0.889), vec2(-2.020, -0.846), vec2(-2.052, -0.837), vec2(-1.955, -0.845), vec2(-1.848, -0.848), vec2(-1.933, -0.860), vec2(-2.117, -0.860), vec2(-1.993, -0.888), vec2(-1.857, -0.893), vec2(-1.768, -1.044), vec2(-1.789, -0.885), vec2(-1.924, -0.893), vec2(-1.706, -1.006), vec2(-1.622, -1.163), vec2(-1.470, -1.277), vec2(-1.417, -1.254), vec2(-1.300, -1.298)};

#ifdef OOZE
varying flat float creep;  // how far the slime has crept: once round is the same again
varying vec3 skin;  // where on him this is, before he moves
varying float wet;  // 0 for what he wears, 0.5 for his face, 1 for the slime

// 1 on his face and his shirt, where it lies still.
float calm(float around, float high) {
	float off = abs(around);
	float face = sqrt(off * off / 0.64 + (high - 1.66) * (high - 1.66) / 0.25);
	return max(clamp((1.25 - face) * 4.0, 0.0, 1.0), clamp((0.62 - off) / 0.16, 0.0, 1.0) * clamp((high - 0.40) / 0.12, 0.0, 1.0) * clamp((1.5 - high) * 5.0, 0.0, 1.0));
}

// The bands of his slime, from -1 to 1: see swirl() in art_source/final/count.py. They sink.
float turned_by(float around, float high) {
	return 3.0 * around + 5.2 * high + creep + 0.35 * sin(2.0 * around + high * 3.0) + 0.25 * sin(7.0 * high + around);
}

float swirl(float around, float high) {
	return sin(turned_by(around, high));
}

// How far the bands lift his surface. Under the cape they stay below it, and in front they do not swallow what sticks in him, least of all at the bottom.
float ripple(float around, float high) {
	float raised = 0.060 * swirl(around, high) + 0.022 * sin(6.0 * around + 9.0 * high + creep * 2.0);
	float covered = smoothstep(0.95, 1.15, abs(around)) * smoothstep(1.46, 1.32, high);
	return mix(raised * 0.6 - mix(0.030, 0.012, smoothstep(0.25, 0.55, high)), raised * 0.2 - 0.100, covered) * (1.0 - 0.85 * calm(around, high));
}
#endif

vec3 linear(vec3 color) {
	return mix(color / 12.92, pow((color + 0.055) / 1.055, vec3(2.4)), step(0.04045, color));
}

vec3 screen(vec3 light) {
	return mix(light * 12.92, 1.055 * pow(light, vec3(1.0 / 2.4)) - 0.055, step(0.0031308, light));
}

mat4 bone(int which, int frame) {
	return transpose(mat4(texelFetch(moves, ivec2(which * 3, frame), 0), texelFetch(moves, ivec2(which * 3 + 1, frame), 0), texelFetch(moves, ivec2(which * 3 + 2, frame), 0), vec4(0.0, 0.0, 0.0, 1.0)));
}

void vertex() {
	vec3 out_ = CUSTOM0.xyz;
#ifdef AIR
	airy = -CUSTOM1.w;
#endif
#ifdef OOZE
	creep = COLOR.g;
	wet = CUSTOM1.w;
	skin = VERTEX;
	if (wet > 0.0) {  // the surface follows the bands
		float around = atan(-VERTEX.z, VERTEX.x);
		float raised = ripple(around, VERTEX.y);
		float steep = (ripple(around, VERTEX.y + 0.04) - raised) * 25.0 * length(VERTEX.xz);
		float turned = (ripple(around + 0.05, VERTEX.y) - raised) * 20.0;
		VERTEX.xz *= 1.0 + raised;
		out_ -= vec3(0.0, steep, 0.0) + vec3(-sin(around), 0.0, -cos(around)) * turned;
	}
#endif
#ifdef MOVES
	int frame = int(INSTANCE_CUSTOM.x + 0.5);
	mat4 held = bone(int(CUSTOM1.x + 0.5), frame) * CUSTOM1.z;
	if (CUSTOM1.z < 0.996) {
		held += bone(int(CUSTOM1.y + 0.5), frame) * (1.0 - CUSTOM1.z);
	}
	VERTEX = (held * vec4(VERTEX, 1.0)).xyz;
#ifdef INK
	out_ = mat3(held) * out_;
#else  // what is squashed flat looks more upwards, not less: the light needs it the other way round
	out_ = (cross(held[1].xyz, held[2].xyz) * out_.x + cross(held[2].xyz, held[0].xyz) * out_.y + cross(held[0].xyz, held[1].xyz) * out_.z) * (determinant(mat3(held)) < 0.0 ? -1.0 : 1.0);
#endif
#endif
	out_ = normalize(out_);
#ifdef INK
	VERTEX += out_ * CUSTOM0.w * 0.051;
#endif
#ifdef INK
	inked = CUSTOM0.w;
#endif
	foot = (MODELVIEW_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz;
	deep = INSTANCE_CUSTOM.y;
	there_foot = INSTANCE_CUSTOM.zw;
	hole = COLOR.r;
	large = length(MODEL_MATRIX[0].xyz);
#ifndef INK
#ifndef CASTS
	NORMAL = out_;
	look = CUSTOM2;
	pen = UV2;
#endif
#endif
}

float band(float from, float to, float light) {
	return smoothstep(from, to, light);
}

float stroke(float at, float thin, float thick) {
	float soft = fwidth(at) * 0.5;
	return (1.0 - smoothstep(thin - soft, thick + soft, abs(fract(at) - 0.5))) * smoothstep(0.9, 0.45, soft * 2.0);
}

#ifndef INK
#ifndef CASTS
// How much of the light gets here: four looks at the other sheet, mixed.
float lit(vec3 from_foot, float unit) {
	if (deep == 0.0) {  // a preset without shadows
		return 1.0;
	}
	vec3 across = normalize(cross(UP, KEY));
	vec2 at = there_foot + vec2(dot(from_foot, across), -dot(from_foot, cross(KEY, across))) * unit - 0.5;
	float near = dot(from_foot, KEY) * deep + 0.5;
	ivec2 cell = ivec2(floor(at));
	vec2 share = at - floor(at);
	vec4 there = vec4(texelFetch(shadows, cell, 0).r, texelFetch(shadows, cell + ivec2(1, 0), 0).r, texelFetch(shadows, cell + ivec2(0, 1), 0).r, texelFetch(shadows, cell + ivec2(1, 1), 0).r);
	vec4 free = 1.0 - smoothstep(vec4(0.0), vec4(0.012), there - near - 0.035 * deep - 0.004);
	return mix(mix(free.x, free.y, share.x), mix(free.z, free.w, share.x), share.y);
}
#endif
#endif

// Whether the floor hides it.
bool under(vec3 at) {
	float high = dot(at, UP);
	if (high > -0.035) {
		return false;
	}
	at.z -= (high + 0.035) / 0.5;  // up to the floor, straight towards us
	vec2 there = vec2(dot(at, vec3(0.0, -0.5, 0.866)), at.x);
	if (hole > 0.0) {
		return length(there) > hole;
	}
	float along = (there.y + 1.5) * 8.0;
	if (along <= 0.0 || along >= 24.0) {
		return true;
	}
	vec2 edges = mix(SPLIT[int(along)], SPLIT[int(along) + 1], fract(along));
	return there.x < edges.x || there.x > edges.y;
}

void fragment() {
#ifdef CASTS
	float near = (VERTEX.z - foot.z) * deep + 0.5;
	ALBEDO = OUTPUT_IS_SRGB ? vec3(near) : linear(vec3(near));
#else
	if (hole != 0.0 && under((VERTEX - foot) / large)) {
		discard;
	}
#ifdef INK
	if (inked < 0.004) {
		discard;
	}
	vec3 color = vec3(0.0137, 0.0070, 0.0110);
#else
	vec4 painted = texture(paint, UV);
	painted.rgb = linear(painted.rgb);
	float shine = look.y;
	float fold = 0.0;
#ifdef OOZE
	shine *= step(wet, 0.75);
	if (wet > 0.75) {
		float around = atan(-skin.z, skin.x);
		float phase = turned_by(around, skin.y);
		float falls = smoothstep(0.1, -0.1, cos(phase));  // one edge of every band is drawn with ink, the other one is ragged
		float at_ = sin(phase) + falls * (0.16 * sin(around * 34.0 + 5.0 * sin(skin.y * 23.0)) * sin(skin.y * 41.0 + 4.0 * sin(around * 9.0)) + 0.5 * (painted.g - 0.74));
		float soft = fwidth(at_) + 0.0001;
		float light_ = clamp((painted.g - 0.48) / 0.52, 0.0, 1.0);
		vec3 slime = mix(vec3(0.124, 0.216, 0.070), vec3(0.300, 0.429, 0.135), light_);
		vec3 mush = mix(vec3(0.147, 0.072, 0.041), vec3(0.361, 0.195, 0.076), light_);
		vec3 soil = mix(vec3(0.061, 0.032, 0.050), vec3(0.147, 0.078, 0.100), light_);
		float green = smoothstep(-soft, soft, at_ - 0.30);
		float dark = smoothstep(-soft, soft, -0.42 - at_);
		painted.rgb = mix(mix(mush, slime, green), soil, dark);
		shine = 0.55 * green;
		float thin = fwidth(around * length(skin.xz)) + fwidth(skin.y);
		float line_ = max(0.0, 1.0 - min(abs(at_ + 0.42) / 0.075, abs(at_ - 0.30) / 0.06));
		fold = smoothstep(0.0, 0.5, line_) * (1.0 - falls) * (1.0 - smoothstep(0.35, 0.6, calm(around, skin.y))) * step(thin, 0.2);
	}
#endif
	vec3 n = normalize(NORMAL);
	n *= n.z < -0.3 ? -1.0 : 1.0;  // the back of a leaf; a round edge may tip a little past the horizon and stays as it is
	vec3 from_foot = VERTEX - foot;
	float unit = abs(PROJECTION_MATRIX[1][1]) * 0.5 * VIEWPORT_SIZE.y;
	float free = lit(from_foot, unit * COARSER);
#ifdef OOZE  // he is so large that one sees the steps of his shadow
	vec3 aside = normalize(cross(UP, KEY)) * 0.016;
	vec3 upward = cross(KEY, aside);
	free = (free + lit(from_foot + aside, unit * COARSER) + lit(from_foot - aside, unit * COARSER) + lit(from_foot + upward, unit * COARSER) + lit(from_foot - upward, unit * COARSER)) * 0.2;
#endif
	float light = max(dot(n, KEY), 0.0) * free + painted.a - 0.75;
	vec3 shade = mix(vec3(0.48, 0.40, 0.58), vec3(0.78, 0.72, 0.82), band(0.03, 0.17, light));
	shade = mix(shade, vec3(1.04, 1.02, 0.98), band(0.44, 0.60, light));
	shade = mix(shade, vec3(1.28, 1.24, 1.12), band(0.84, 0.96, light));
	float own = clamp(look.w * 2.0 - 1.0, 0.0, 1.0);
	float even = look.w <= 0.502 ? clamp(look.w * 2.0, 0.0, 1.0) : 0.0;
	vec3 color = painted.rgb * mix(shade, vec3(1.0), even);
	float crossed = step(0.499, look.x);
	float much = (look.x - crossed * 0.5) / 0.49;
	float line = stroke(pen.x, 0.07, 0.16) * (1.0 - band(0.20, 0.42, light));
	line = max(line, crossed * stroke(pen.y, 0.05, 0.14) * (1.0 - band(0.10, 0.26, light)));
	color = mix(color, vec3(0.012, 0.006, 0.012), max(line * much, fold));
	float facing = 1.0 - max(n.z, 0.0);
	color *= mix(vec3(1.0), vec3(0.35, 0.26, 0.36), band(0.5, 0.97, facing) * look.z);
	color = mix(color, vec3(1.0, 0.93, 0.75), band(0.945, 0.990, dot(n, HALF)) * 0.65 * free * shine);
	color = mix(color, painted.rgb * 1.5, own);
#ifdef AIR
	ALPHA = airy + 0.35 * smoothstep(0.35, 0.95, 1.0 - pow(max(n.z, 0.0), 0.8));  // as gauze() in gg.py
#endif
#endif
	color = screen(color);
	ALBEDO = OUTPUT_IS_SRGB ? color : linear(color);  // OpenGL and DirectX 11 count as the screen does
#endif
}
