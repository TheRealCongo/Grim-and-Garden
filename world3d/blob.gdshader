shader_type spatial;
render_mode unshaded, fog_disabled, shadows_disabled, cull_disabled, depth_draw_never, blend_mix;
// The soft dark spot under whatever stands on the ground.

void fragment() {
	float near = clamp(1.25 - length(UV * 2.5 - 1.25), 0.0, 1.0);
	ALBEDO = OUTPUT_IS_SRGB ? vec3(0.09, 0.055, 0.07) : vec3(0.0086, 0.0045, 0.0060);
	ALPHA = near * near * (3.0 - 2.0 * near) * COLOR.a;
}
