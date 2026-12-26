shader_type spatial;
// Panes and lamp covers: tinted light passes, the surface reflects in full. Rain gathers in beads and runs; the wipers clear their arcs.
render_mode blend_premul_alpha, depth_draw_never, cull_disabled, diffuse_burley, specular_schlick_ggx, shadows_disabled;
#include "vehicle.gdshaderinc"

uniform vec3 tint = vec3(0.86, 0.92, 0.90);
uniform float through : hint_range(0.0, 1.0) = 0.72;
uniform bool swept = false; // the windscreen

varying flat vec4 v_weather;
varying vec3 v_place;
varying vec3 v_normal;

void vertex() {
	v_weather = pick_weather(INSTANCE_CUSTOM);
	v_place = VERTEX + piece_origin.xyz;
	v_normal = NORMAL;
}

void fragment() {
	float clean = swept ? wiped(v_place) : 0.0;
	float dust = v_weather.x > 0.0 ? dirt_at(v_place, v_weather.x) * (1.0 - clean) : 0.0;
	float wet = v_weather.y * (1.0 - clean * v_weather.w * 0.92);
	vec3 bent = vec3(0.0, 0.0, 1.0);
	if (wet > 0.0) {
		bent = rain_normal(v_place, v_normal, wet);
	}
	float edge = pow(1.0 - abs(dot(NORMAL, VIEW)), 5.0);
	ALBEDO = tint * 0.02 + DUST * dust * 0.4;
	METALLIC = 0.0;
	SPECULAR = 0.5;
	ROUGHNESS = mix(0.02, 0.8, dust);
	NORMAL_MAP = bent * 0.5 + 0.5;
	ALPHA = clamp((1.0 - through) + through * (edge * 0.8 + dust * 0.55 + (1.0 - bent.z) * wet * 0.5), 0.0, 1.0);
}
