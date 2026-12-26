shader_type spatial;
// Paint: base coat, fine metal flakes, clear coat. The colour is told per vehicle, no texture is swapped.
render_mode diffuse_burley, specular_schlick_ggx;
#include "vehicle.gdshaderinc"

uniform sampler2D flakes_map : hint_normal, repeat_enable, filter_linear_mipmap_anisotropic;
uniform float roughness : hint_range(0.0, 1.0) = 0.34;
uniform float coat_roughness : hint_range(0.0, 1.0) = 0.03;

varying flat vec4 v_paint;
varying flat vec4 v_weather;
varying vec3 v_place;
varying vec3 v_normal;

void vertex() {
	v_paint = pick_paint(INSTANCE_CUSTOM);
	v_weather = pick_weather(INSTANCE_CUSTOM);
	v_place = VERTEX + piece_origin.xyz;
	v_normal = NORMAL;
}

void fragment() {
	float dust = v_weather.x > 0.0 ? dirt_at(v_place, v_weather.x) : 0.0;
	float wet = v_weather.y * (1.0 - dust);
	float matte = step(1.5, v_weather.z);
	float pearl = step(0.5, v_weather.z) * (1.0 - matte);
	float facing = clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	vec3 base = COLOR.rgb * v_paint.rgb;
	base = mix(base, base * mix(vec3(1.25, 0.85, 1.15), vec3(0.8, 1.05, 1.3), facing), pearl * 0.6);
	ALBEDO = mix(base, DUST, dust * 0.85);
	METALLIC = v_paint.a * 0.75 * (1.0 - dust);
	ROUGHNESS = mix(mix(roughness, 0.52, matte), 0.95, dust);
	vec3 flake = texture(flakes_map, UV * 28.0).xyz * 2.0 - 1.0;
	float near = smoothstep(9.0, 2.0, length(VERTEX));
	vec3 bent = vec3(flake.xy * v_paint.a * 0.42 * near, 1.0);
	if (wet > 0.0) {
		bent.xy += rain_normal(v_place, v_normal, wet).xy;
		ROUGHNESS *= mix(1.0, 0.6, wet);
	}
	NORMAL_MAP = normalize(bent) * 0.5 + 0.5;
	CLEARCOAT = (1.0 - matte) * (1.0 - dust);
	CLEARCOAT_ROUGHNESS = coat_roughness;
	AO = COLOR.a;
}
