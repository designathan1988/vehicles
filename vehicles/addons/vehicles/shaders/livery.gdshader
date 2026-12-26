shader_type spatial;
// Stickers and stripes of a fleet: a picture with holes, coloured by the corners. Lies just above the paint.
render_mode diffuse_burley, specular_schlick_ggx;
#include "vehicle.gdshaderinc"

uniform sampler2D picture : source_color, repeat_disable, filter_linear_mipmap_anisotropic;
uniform float roughness : hint_range(0.0, 1.0) = 0.35;

varying flat vec4 v_weather;
varying vec3 v_place;

void vertex() {
	v_weather = pick_weather(INSTANCE_CUSTOM);
	v_place = VERTEX + piece_origin.xyz;
}

void fragment() {
	vec4 drawn = texture(picture, UV);
	float dust = v_weather.x > 0.0 ? dirt_at(v_place, v_weather.x) : 0.0;
	ALBEDO = mix(drawn.rgb * COLOR.rgb, DUST, dust * 0.85);
	ALPHA = drawn.a;
	ALPHA_SCISSOR_THRESHOLD = 0.5;
	ROUGHNESS = mix(roughness, 0.95, dust);
	CLEARCOAT = 0.6 * (1.0 - dust);
	CLEARCOAT_ROUGHNESS = 0.05;
	AO = COLOR.a;
}
