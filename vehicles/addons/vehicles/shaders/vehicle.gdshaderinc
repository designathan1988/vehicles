// Shared by every vehicle shader: what changes from one vehicle to the next, dirt, rain and the lamps' clock.
// A single vehicle is told through instance uniforms; one of a MultiMesh through INSTANCE_CUSTOM (see VehicleCrowd).

instance uniform vec4 paint_look : instance_index(0) = vec4(0.30, 0.012, 0.012, 0.55); // linear colour, share of metal flakes
instance uniform vec4 weather_look : instance_index(1) = vec4(0.0); // dirt, wet, finish (0 plain, 1 pearl, 2 matte), wipers at work
instance uniform int lamp_state : instance_index(2) = 0; // sum of VehicleView.Lamp
instance uniform vec4 rim_look : instance_index(3) = vec4(0.62, 0.63, 0.65, 1.0);
instance uniform vec4 leather_look : instance_index(4) = vec4(0.026, 0.025, 0.026, 1.0);
instance uniform vec4 fabric_look : instance_index(5) = vec4(0.060, 0.062, 0.068, 1.0);
instance uniform vec4 thread_look : instance_index(6) = vec4(0.34, 0.33, 0.31, 1.0);
instance uniform vec4 plate_a : instance_index(7) = vec4(2.0, 11.0, 12.0, 30.0); // seven signs of the plate, 0 to 35
instance uniform vec4 plate_b : instance_index(8) = vec4(4.0, 28.0, 33.0, 0.0);
instance uniform vec4 piece_origin : instance_index(9) = vec4(0.0); // where this node rests in the vehicle; w = 1 in a MultiMesh
instance uniform vec4 wiper_look : instance_index(10) = vec4(0.56, 0.86, -0.05, 0.985); // feet of the wipers: x, z, x, z
instance uniform vec4 cabin_middle : instance_index(12) = vec4(0.0, 0.9, -0.15, 0.0); // no dirt falls inside this box
instance uniform vec4 cabin_half : instance_index(13) = vec4(0.0);

uniform sampler2D dirt_map : repeat_enable, filter_linear_mipmap;
uniform sampler2D drops_map : repeat_enable, filter_linear_mipmap_anisotropic;

const vec3 DUST = vec3(0.135, 0.105, 0.073);
const int LAMP_LEFT = 32;
const int LAMP_RIGHT = 64;

vec3 unpack_colour(float packed) {
	float b = floor(packed / 65536.0);
	float g = floor((packed - b * 65536.0) / 256.0);
	vec3 c = vec3(packed - b * 65536.0 - g * 256.0, g, b) / 255.0;
	return c * c;
}

vec4 pick_paint(vec4 custom) {
	return piece_origin.w > 0.5 ? vec4(unpack_colour(custom.y), 0.5) : paint_look;
}

vec4 pick_weather(vec4 custom) {
	float k = mod(custom.z, 4096.0);
	return piece_origin.w > 0.5 ? vec4(mod(k, 64.0) / 63.0, floor(k / 64.0) / 63.0, 0.0, 0.0) : weather_look;
}

int pick_lamps(vec4 custom) {
	return piece_origin.w > 0.5 ? int(custom.x + 0.5) : lamp_state;
}

int pick_cabin(vec4 custom) {
	return piece_origin.w > 0.5 ? int(floor(custom.z / 4096.0)) : -1;
}

// 1.5 blinks a second, lit half of the time, one clock for the whole street
float blink() {
	return step(fract(TIME * 1.5), 0.5);
}

float dirt_at(vec3 p, float dirt) {
	vec3 q = abs(p - cabin_middle.xyz) - cabin_half.xyz;
	if (max(q.x, max(q.y, q.z)) < 0.0) {
		return 0.0;
	}
	vec3 a = texture(dirt_map, p.zy * 0.9).rgb;
	vec3 b = texture(dirt_map, p.xz * 0.8 + 0.3).rgb;
	float cloud = mix(a.r, b.r, 0.4);
	float speck = mix(a.g, b.g, 0.4);
	float low = smoothstep(0.95, 0.10, p.y);
	float base = low * 0.95 + 0.16;
	return clamp(dirt * smoothstep(0.30, 0.85, base * (0.55 + cloud) + speck * 0.18 * dirt) * 1.25, 0.0, 1.0);
}

// Beads that sit still and streaks that run down: a normal in tangent space, xy bent by the water
vec3 rain_normal(vec3 p, vec3 n, float wet) {
	vec2 q = abs(n.y) > 0.8 ? p.xz : vec2(p.x + p.z, p.y);
	vec4 d0 = texture(drops_map, q * 5.0);
	vec4 d1 = texture(drops_map, q * 2.3 + vec2(0.0, TIME * 0.05));
	vec2 bent = (d0.xy * 2.0 - 1.0) * smoothstep(0.35, 0.9, d0.a) + (d1.xy * 2.0 - 1.0) * smoothstep(0.55, 1.0, d1.a) * 0.6;
	return normalize(vec3(bent * wet * 0.75, 1.0));
}

// 1 where the wipers have just passed
float wiped(vec3 p) {
	vec2 l = p.xz - wiper_look.xy;
	vec2 r = p.xz - wiper_look.zw;
	float a = step(length(l * vec2(1.0, 1.25)), 0.63) * step(0.10, length(l)) * step(l.x, 0.06);
	float b = step(length(r * vec2(1.0, 1.25)), 0.53) * step(0.08, length(r)) * step(r.x, 0.06);
	return max(a, b);
}
