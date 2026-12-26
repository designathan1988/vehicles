shader_type spatial;
// A soft halo that always faces the eye, for lamps too far to deserve a light.
render_mode blend_add, unshaded, depth_draw_never, shadows_disabled, cull_disabled, fog_disabled;

uniform float strength = 1.0;
instance uniform vec4 halo_look : instance_index(0) = vec4(1.0, 0.95, 0.86, 1.0);

varying float v_facing;

void vertex() {
	vec3 ahead = normalize(mat3(MODEL_MATRIX) * vec3(0.0, 0.0, 1.0));
	vec3 at = MODEL_MATRIX[3].xyz;
	v_facing = clamp(dot(ahead, normalize(CAMERA_POSITION_WORLD - at)), 0.0, 1.0);
	float size = length(MODEL_MATRIX[0].xyz);
	MODELVIEW_MATRIX = VIEW_MATRIX * mat4(INV_VIEW_MATRIX[0] * size, INV_VIEW_MATRIX[1] * size, INV_VIEW_MATRIX[2] * size, vec4(at, 1.0));
}

void fragment() {
	float r = length(UV - 0.5) * 2.0;
	float glow = pow(max(0.0, 1.0 - r), 3.0) + 0.35 * pow(max(0.0, 1.0 - r), 12.0);
	ALBEDO = COLOR.rgb * halo_look.rgb * glow * halo_look.a * v_facing * v_facing * strength;
}
