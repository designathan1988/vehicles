shader_type spatial;
// The cheap head lamps: a pool of light laid on the road, added over it.
render_mode blend_add, unshaded, depth_draw_never, shadows_disabled, fog_disabled;

uniform float strength = 1.0; // less where the pools of many vehicles lie over each other
instance uniform vec4 beam_look : instance_index(0) = vec4(1.0, 0.94, 0.84, 1.0);

void fragment() {
	vec2 p = vec2((UV.x - 0.5) * 2.0, 1.0 - UV.y); // across, ahead
	float far = smoothstep(0.0, 0.08, p.y) * exp(-p.y * 2.6) * (1.0 - smoothstep(0.75, 1.0, p.y));
	float left = exp(-pow((p.x - 0.16) / (0.12 + p.y * 0.42), 2.0));
	float right = exp(-pow((p.x + 0.16) / (0.12 + p.y * 0.42), 2.0));
	ALBEDO = beam_look.rgb * (left + right) * far * beam_look.a * strength;
}
