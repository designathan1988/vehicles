shader_type spatial;
// Number plate: a blank and seven signs picked from the same picture.
render_mode diffuse_burley, specular_schlick_ggx;
#include "vehicle.gdshaderinc"

uniform sampler2D picture : source_color, repeat_disable, filter_linear_mipmap_anisotropic;

varying flat vec4 v_a;
varying flat vec4 v_b;

float hash(float n) {
	return fract(sin(n) * 43758.5453);
}

void vertex() {
	v_a = plate_a;
	v_b = plate_b;
	if (piece_origin.w > 0.5) {
		float s = INSTANCE_CUSTOM.w;
		v_a = floor(vec4(hash(s) * 26.0, hash(s + 1.3) * 26.0, hash(s + 2.7) * 26.0, 26.0 + hash(s + 3.1) * 10.0));
		v_b = floor(vec4(hash(s + 4.9) * 26.0, 26.0 + hash(s + 5.3) * 10.0, 26.0 + hash(s + 6.7) * 10.0, 0.0));
	}
}

void fragment() {
	vec3 colour = textureLod(picture, vec2(UV.x, UV.y * 0.5), textureQueryLod(picture, vec2(UV.x, UV.y * 0.5)).y).rgb;
	vec2 cell = vec2((UV.x - 0.0514) / 0.1292, (UV.y - 0.303) / 0.641);
	float n = floor(cell.x);
	vec2 in_cell = vec2((cell.x - n) / 0.849, cell.y);
	if (n >= 0.0 && n < 7.0 && in_cell.x < 1.0 && in_cell.y > 0.0 && in_cell.y < 1.0) {
		float sign_number = n < 4.0 ? v_a[int(n)] : v_b[int(n) - 4];
		vec2 at = vec2(mod(sign_number, 18.0), floor(sign_number / 18.0));
		vec2 spot = vec2((at.x + 0.025 + in_cell.x * 0.95) / 18.0, 0.5 + (at.y + 0.017 + in_cell.y * 0.966) * 0.25);
		colour = textureGrad(picture, spot, dFdx(UV) * vec2(0.45, 0.35), dFdy(UV) * vec2(0.45, 0.35)).rgb;
	}
	ALBEDO = colour * COLOR.rgb;
	ROUGHNESS = 0.35;
	CLEARCOAT = 0.4;
	AO = COLOR.a;
}
