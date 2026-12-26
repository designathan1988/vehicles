shader_type spatial;
// medium.glb, far.glb and distant.glb: colours at the corners, UV2.x tells the part and UV2.y how it moves about UV.
// In a MultiMesh: INSTANCE_CUSTOM = lamps, packed paint, roll of the wheels, whole(door * 255) + (steer + 0.7) / 1.4.
render_mode diffuse_burley, specular_schlick_ggx;
#include "vehicle.gdshaderinc"

instance uniform vec4 fleet_look : instance_index(11) = vec4(0.0); // roll, steer, share of the kerb door

varying flat vec4 v_paint;
varying flat int v_lamps;
varying flat int v_part;

vec2 spun(vec2 p, float a) {
	return vec2(p.x * cos(a) - p.y * sin(a), p.x * sin(a) + p.y * cos(a));
}

void vertex() {
	v_paint = pick_paint(INSTANCE_CUSTOM);
	v_lamps = pick_lamps(INSTANCE_CUSTOM);
	vec3 move = fleet_look.xyz;
	if (piece_origin.w > 0.5) {
		move = vec3(INSTANCE_CUSTOM.z, fract(INSTANCE_CUSTOM.w) * 1.4 - 0.7, floor(INSTANCE_CUSTOM.w) / 255.0);
	}
	bool steered = UV2.y < -0.5;
	int limb = steered ? 1 : int(UV2.y + 0.5);
	v_part = steered ? 0 : int(UV2.x + 0.5);
	if (limb == 1) {
		VERTEX.yz = spun(VERTEX.yz - UV, move.x) + UV;
		NORMAL.yz = spun(NORMAL.yz, move.x);
		if (steered) {
			vec2 hub = vec2(UV2.x, UV.y);
			VERTEX.xz = spun(VERTEX.xz - hub, -move.y) + hub;
			NORMAL.xz = spun(NORMAL.xz, -move.y);
		}
	} else if (limb == 2 || limb == 3) {
		float a = radians(66.0) * move.z * sign(UV.x) * (limb == 2 ? 1.0 : -1.0);
		VERTEX.xz = spun(VERTEX.xz - UV, a) + UV;
		NORMAL.xz = spun(NORMAL.xz, a);
	}
}

void fragment() {
	vec3 colour = COLOR.rgb;
	float smooth_part = 0.0;
	if (v_part == 1 || v_part == 6) {
		colour *= v_paint.rgb;
		smooth_part = 1.0;
	}
	ALBEDO = colour;
	METALLIC = smooth_part * v_paint.a * 0.4;
	ROUGHNESS = v_part == 4 ? 0.06 : v_part == 0 ? 0.75 : 0.34;
	CLEARCOAT = smooth_part * 0.9;
	CLEARCOAT_ROUGHNESS = 0.05;
	float on = 0.0;
	vec3 light = vec3(1.0, 0.96, 0.9);
	if (v_part == 2) {
		on = (v_lamps & 3) != 0 ? 9.0 : (v_lamps & 4) != 0 ? 2.0 : 0.0;
	} else if (v_part == 3) {
		light = vec3(1.0, 0.02, 0.012);
		on = (v_lamps & 16) != 0 ? 7.0 : (v_lamps & 8) != 0 ? 1.8 : 0.0;
	} else if (v_part == 8 || v_part == 9) {
		light = vec3(1.0, 0.36, 0.02);
		on = (v_lamps & (v_part == 8 ? LAMP_LEFT : LAMP_RIGHT)) != 0 ? blink() * 9.0 : 0.0;
	} else if (v_part == 12) {
		on = (v_lamps & 128) != 0 ? 5.0 : 0.0;
	} else if (v_part == 5 || v_part == 11) {
		on = (v_lamps & 520) != 0 ? 1.2 : 0.0;
	}
	EMISSION = light * on;
}
