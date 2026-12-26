shader_type spatial;
// Leather, fabric and carpet. A ribbon with UV2.x = 1 is a seam: the shader sews it.
render_mode diffuse_burley, specular_schlick_ggx;
#include "vehicle.gdshaderinc"

uniform int kind = 0; // 0 leather, 1 fabric, 2 carpet
uniform float roughness : hint_range(0.0, 1.0) = 0.5;
uniform float tile = 0.28;
uniform vec3 palette[8]; // cabins of a MultiMesh, by number
uniform sampler2D detail_map : repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D normal_map : hint_normal, repeat_enable, filter_linear_mipmap_anisotropic;

varying flat vec3 v_colour;

void vertex() {
	int cabin = pick_cabin(INSTANCE_CUSTOM);
	v_colour = kind == 2 ? vec3(1.0) : cabin >= 0 ? palette[clamp(cabin, 0, 7)] : kind == 0 ? leather_look.rgb : fabric_look.rgb;
}

void fragment() {
	vec2 d = texture(detail_map, UV / tile).rg;
	vec3 colour = COLOR.rgb * v_colour * d.r * 2.0;
	vec3 bent = texture(normal_map, UV / tile).xyz * 2.0 - 1.0;
	bent.xy *= 0.9;
	bent.z = 1.0;
	if (UV2.x > 0.5) {
		float along = fract(UV.x / 0.0075);
		float stitch = step(along, 0.66) * step(abs(UV.y - 0.5), 0.24);
		colour = mix(COLOR.rgb * v_colour * 0.55, thread_look.rgb, stitch);
		bent = vec3(0.0, (UV.y - 0.5) * 1.6 * stitch, 1.0);
	}
	ALBEDO = colour;
	ROUGHNESS = clamp(roughness * d.g * 2.0, 0.05, 1.0);
	NORMAL_MAP = normalize(bent) * 0.5 + 0.5;
	AO = COLOR.a;
}
