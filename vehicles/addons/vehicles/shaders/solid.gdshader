shader_type spatial;
// Trim outside and mechanics: gloss black, chrome, plastic, rubber, metal, rims, brakes, mirrors. The piece's colour is in its corners.
render_mode diffuse_burley, specular_schlick_ggx;
#include "vehicle.gdshaderinc"

uniform float roughness : hint_range(0.0, 1.0) = 0.6;
uniform float metallic : hint_range(0.0, 1.0) = 0.0;
uniform float coat : hint_range(0.0, 1.0) = 0.0;
uniform float tile = 0.0; // metres, 0 without texture
uniform bool is_rim = false;
uniform sampler2D detail_map : repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D normal_map : hint_normal, repeat_enable, filter_linear_mipmap_anisotropic;

varying flat vec4 v_weather;
varying vec3 v_place;
varying vec3 v_normal;

void vertex() {
	v_weather = pick_weather(INSTANCE_CUSTOM);
	v_place = VERTEX + piece_origin.xyz;
	v_normal = NORMAL;
}

void fragment() {
	float dust = v_weather.x > 0.0 ? dirt_at(v_place, v_weather.x) : 0.0;
	vec3 colour = COLOR.rgb;
	if (is_rim) {
		colour *= rim_look.rgb;
	}
	float rough = roughness;
	vec3 bent = vec3(0.0, 0.0, 1.0);
	if (tile > 0.0) {
		vec2 d = texture(detail_map, UV / tile).rg;
		colour *= d.r * 2.0;
		rough = clamp(rough * d.g * 2.0, 0.0, 1.0);
		bent = texture(normal_map, UV / tile).xyz * 2.0 - 1.0;
		bent.z = 1.0;
		bent.xy *= 0.8;
	}
	if (v_weather.y > 0.0 && tile == 0.0) {
		bent.xy += rain_normal(v_place, v_normal, v_weather.y * (1.0 - dust)).xy * 0.6;
	}
	ALBEDO = mix(colour, DUST, dust * 0.85);
	METALLIC = metallic * (1.0 - dust);
	ROUGHNESS = mix(rough, 0.95, dust);
	CLEARCOAT = coat * (1.0 - dust);
	CLEARCOAT_ROUGHNESS = 0.03;
	NORMAL_MAP = normalize(bent) * 0.5 + 0.5;
	AO = COLOR.a;
}
