shader_type spatial;
render_mode cull_disabled;

// Outdoor surfaces only. All texture coordinates and tints are taken from
// the corresponding GLB slot. Indoor plants sharing that slot stay untouched.
uniform sampler2D original : source_color, filter_linear_mipmap_anisotropic, repeat_enable, hint_default_white;
uniform sampler2D powder : filter_linear_mipmap, repeat_enable;
uniform vec4 tint : source_color;
uniform float scale_uv = 1.;
uniform float coverage;
uniform float cloud;
uniform float eave;
uniform int kind; // 0 leaves, 1 hedge, 2 lawn, 3 grasses, 4 balcony timber, 5 bark
varying vec3 pos;
varying float up;
varying float local_height;

void vertex() {
	pos = (MODEL_MATRIX * vec4(VERTEX, 1.)).xyz;
	up = (MODEL_NORMAL_MATRIX * NORMAL).y;
	local_height = VERTEX.y;
	if (kind == 1) {
		VERTEX.y += .091 * coverage * smoothstep(.06, .84, up);
	}
}

void fragment() {
	vec4 pixel = texture(original, UV*scale_uv);
	ALPHA = kind == 0 ? pixel.a : 1.;
	ALPHA_SCISSOR_THRESHOLD = .47;
	vec3 base = pixel.rgb * tint.rgb;
	vec2 st = pos.xz + pos.y*vec2(.526, .82);
	float flecks = texture(powder, st * .71).b;
	float patches = texture(powder, st * .17).b;
	float grain = .76*patches + .24*flecks;
	float frost = 0.;
	float winter = max(smoothstep(.0, .36, coverage), cloud*.53);
	float amount = sqrt(coverage);
	vec3 snow = vec3(.807, .888, .971)*(.78 + .31*grain);
	if (kind == 0) {
		// Branch tips gather more than the shaded undersides.
		float exposed = .36*abs(up) + .28*clamp(pos.y/7., 0., 1.) + .73*grain;
		frost = smoothstep(1.27-.84*amount, 1.61-.84*amount, exposed);
		base = mix(base, vec3(.028,.063,.071) + base*vec3(.37,.37,.66), winter);
		snow *= .37+.81*pixel.g;
		BACKLIGHT = mix(vec3(.48,.61,.32), vec3(.34,.42,.5), winter);
	} else if (kind == 1) {
		frost = smoothstep(1.03-.93*amount, 1.25-.93*amount, up + .59*(grain-.5));
		base = mix(base, vec3(.039,.066,.072) + base*vec3(.41,.37,.68), winter);
	} else if (kind == 2) {
		// Beyond the garden wall the distant ground needs no displacement.
		frost = step(14.22, max(abs(pos.x), abs(pos.z))) * smoothstep(.15, .48, coverage+.22*(grain-.5));
		float muted = dot(base,vec3(.245,.665,.09));
		base = mix(base, vec3(.47,.54,.57)*muted + vec3(.038,.041,.045), winter);
	} else if (kind == 3) {
		frost = smoothstep(.89-.58*amount, 1.2-.58*amount, local_height+.36*grain);
		base = mix(base, vec3(.134,.116,.081)+base*.15, winter);
	} else if (kind == 4) {
		float edge = smoothstep(eave, eave+.61, -pos.z+.23*(grain-.5));
		frost = smoothstep(.54, .92, up) * edge * smoothstep(.26, .78, amount+.4*(grain-.53));
	} else {
		frost = smoothstep(1.21-.88*amount, 1.52-.88*amount, up+.55*(grain-.5));
		base = mix(base, vec3(.035,.032,.031)+base*.63, winter);
	}
	ALBEDO = mix(base, snow, frost);
	SPECULAR = .24;
	ROUGHNESS = .85;
}
