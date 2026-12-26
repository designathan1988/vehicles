shader_type spatial;
// One function of light: a lens that is fair to see unlit and glows when its bit is set.
render_mode diffuse_burley, specular_schlick_ggx;
#include "vehicle.gdshaderinc"

uniform int bit = 1; // of VehicleView.Lamp
uniform bool blinks = false;
uniform vec3 light : source_color = vec3(1.0);
uniform float power = 10.0;

varying flat float v_lit;

void vertex() {
	int state = pick_lamps(INSTANCE_CUSTOM);
	v_lit = (state & bit) != 0 ? (blinks ? blink() : 1.0) : 0.0;
}

void fragment() {
	float facing = clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	ALBEDO = COLOR.rgb;
	ROUGHNESS = 0.12;
	CLEARCOAT = 1.0;
	CLEARCOAT_ROUGHNESS = 0.02;
	// ribs inside the light guide
	vec3 bent = vec3(sin(UV.x * 1400.0) * 0.22, sin(UV.y * 1400.0) * 0.22, 1.0);
	NORMAL_MAP = normalize(bent) * 0.5 + 0.5;
	// a white lamp behind a coloured lens, or a lens whose corners carry the mark 1, glows in the colour of its lens:
	// the navigation lamps of ships and aircraft
	vec3 hue = COLOR.rgb / max(max(COLOR.r, max(COLOR.g, COLOR.b)), 0.001);
	bool tinted = UV2.x > 0.5 || min(light.r, min(light.g, light.b)) > 0.3 && min(hue.r, min(hue.g, hue.b)) < 0.3;
	EMISSION = (tinted ? hue : light) * power * v_lit * mix(0.55, 1.0, facing);
}
