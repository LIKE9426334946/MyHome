shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, skip_vertex_transform, shadows_disabled;

// One bounded, world-space flurry. Its clock comes from the scene, so Esc also
// freezes the wind. Each instance keeps its trajectory as the viewpoint moves.
uniform float seconds;
uniform float intensity;
uniform float coverage;
uniform float span;
uniform float ground;
uniform float depth;
uniform float paver_rise;
uniform sampler2D yard : filter_linear, repeat_disable;
uniform vec4 shelters[3]; // min x,z and max x,z in metres
uniform vec3 tops;

varying float opacity;
varying float brightness;
varying float phase;

float exposure(vec3 p, vec4 rect, float top) {
	vec2 gaps = max(rect.xy - p.xz, p.xz - rect.zw);
	return smoothstep(.024, .16, max(max(gaps.x, gaps.y), p.y - top));
}

void vertex() {
	vec4 seed = INSTANCE_CUSTOM;
	phase = seed.g * TAU;
	float speed = mix(.62, 1.42, seed.r);
	float travel = seconds * speed;
	float flutter = phase + seconds * (.94 + seed.r * 1.37);
	vec3 p = MODEL_MATRIX[3].xyz;
	// The drift resets only above the field, where the flake has faded away.
	float drop = mod(travel + p.y, 14.0);
	p.y = 13.85 - drop;
	p.x += .37*(drop-7.0) + .21*sin(flutter) + .52*sin(seconds*.42 + p.z*.13);
	p.z += .17*cos(flutter*1.23) + .36*sin(seconds*.53 + p.x*.19 + seed.g);
	float visible = 1.0 - smoothstep(11.8, 13.8, p.y);
	for (int i=0; i<3; i++) {
		visible *= exposure(p, shelters[i], tops[i] + coverage*.108);
	}
	vec2 coord = p.xz / span + .5;
	vec2 base = textureLod(yard, coord, 0.).rg;
	float bottom = ground + base.g*paver_rise + 2.*depth*coverage*base.r;
	visible *= smoothstep(bottom, bottom+.075, p.y);
	vec3 view = (VIEW_MATRIX * vec4(p, 1.)).xyz;
	float dist = length(view);
	visible *= smoothstep(.16, .61, dist) * (1. - smoothstep(15., 26., dist));
	// Avoid a uniform fade across the whole sky at the start of a shower.
	opacity = visible * smoothstep(seed.a*.83, seed.a*.83+.17, intensity);
	float size = mix(.014, .047, seed.b*seed.b) * (1. + min(dist, 16.)*.054);
	size *= .89 + .11 * sin(2.*flutter);
	brightness = .69 + .47*seed.b + .075*cos(flutter);
	vec2 flake = VERTEX.xy * vec2(.92 + .16*sin(flutter), 1.12);
	flake.x += flake.y * (-.16 + .25*sin(flutter));
	VERTEX = view + vec3(flake * size * min(1., 8.*opacity), 0.);
}

void fragment() {
	vec2 p = 2.*UV-1.;
	float r = length(p);
	// Soft, irregular ice crystals. Only the nearest ones resolve the edges.
	float lobes = .07*cos(6.*atan(p.y, p.x+.00001) + phase);
	float soft = 1. - smoothstep(.18, .96 + lobes, r);
	ALBEDO = vec3(.90, .965, 1.) * brightness * 1.24;
	ALPHA = soft * opacity * .97;
}
