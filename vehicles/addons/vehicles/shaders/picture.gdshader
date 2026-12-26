shader_type spatial;
// Instruments, screen and destination sign: a picture that glows. Out while the vehicle sleeps.
render_mode diffuse_burley, specular_schlick_ggx;
#include "vehicle.gdshaderinc"

uniform sampler2D picture : source_color, repeat_disable, filter_linear_mipmap_anisotropic;
uniform float glow = 1.6;

varying flat int v_lamps;

void vertex() {
	v_lamps = pick_lamps(INSTANCE_CUSTOM);
}

void fragment() {
	ALBEDO = vec3(0.012);
	ROUGHNESS = 0.09;
	vec3 drawn = UV2.x > 0.5 ? COLOR.rgb : texture(picture, UV).rgb; // the mark 1: an instrument drawn with coloured shapes
	EMISSION = drawn * glow * (v_lamps != 0 ? 1.0 : 0.0);
}
