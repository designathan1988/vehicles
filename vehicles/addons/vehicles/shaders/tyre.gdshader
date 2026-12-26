shader_type spatial;
// Tyre: tread and words in relief, and a flat, bulging foot where it meets the road.
render_mode diffuse_burley, specular_schlick_ggx;
#include "vehicle.gdshaderinc"

uniform float sink = 0.0065;
uniform sampler2D normal_map : hint_normal, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D mask_map : repeat_enable, filter_linear_mipmap;

varying flat vec4 v_weather;
varying float v_height;

void vertex() {
	v_weather = pick_weather(INSTANCE_CUSTOM);
	// piece_origin.y is the hub's height, which is the tyre's radius
	mat3 turn = mat3(MODEL_MATRIX);
	vec3 axle = normalize(turn[0]);
	vec3 up = normalize(vec3(0.0, 1.0, 0.0) - axle * axle.y);
	float height = dot(turn * VERTEX, up) + piece_origin.y;
	float press = smoothstep(0.10, 0.0, height);
	float lower = max(0.0, height - sink * press);
	vec3 moved = up * (lower - height) + axle * sign(VERTEX.x) * press * press * 0.006 * step(0.03, abs(VERTEX.x));
	VERTEX += transpose(turn) * moved;
	v_height = height;
}

void fragment() {
	float dust = v_weather.x * 0.8 * texture(dirt_map, UV * 3.0).r;
	vec3 mask = texture(mask_map, UV).rgb;
	ALBEDO = mix(COLOR.rgb * mask.r, DUST, dust * (0.35 + 0.65 * (1.0 - mask.r)));
	ROUGHNESS = mix(0.88, 0.45, v_weather.y * (1.0 - dust));
	SPECULAR = 0.35;
	vec3 bent = texture(normal_map, UV).xyz * 2.0 - 1.0;
	bent.z = 1.0;
	NORMAL_MAP = normalize(bent) * 0.5 + 0.5;
	AO = COLOR.a;
}
