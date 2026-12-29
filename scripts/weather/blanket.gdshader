shader_type spatial;

uniform sampler2D yard : filter_linear, repeat_disable;
uniform sampler2D powder : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D prints : filter_linear, repeat_disable;
uniform float span;
uniform float ground;
uniform float paver_rise;
uniform float depth;
uniform float coverage;
uniform bool has_prints = false;

varying vec2 position_xz;

float settled(vec3 field) {
	return 2. * field.r * depth * max(0., (coverage - field.b) / (1. - field.b));
}

float height_at(vec2 uv) {
	vec3 field = textureLod(yard, uv, 0.).rgb;
	float h = settled(field);
	if (has_prints) {
		h -= min(.036, .72*h) * textureLod(prints, uv, 0.).a;
	}
	return ground + field.g*paver_rise + .0025 + h;
}

void vertex() {
	position_xz = VERTEX.xz;
	vec2 uv = position_xz / span + .5;
	VERTEX.y = height_at(uv);
	// Smooth the normals over a neighbourhood about one grid cell wide.
	vec2 step_uv = vec2(.063/span, 0.);
	NORMAL = normalize(vec3(height_at(uv-step_uv.xy) - height_at(uv+step_uv.xy),
		.126, height_at(uv-step_uv.yx) - height_at(uv+step_uv.yx)));
}

void fragment() {
	vec2 uv = position_xz / span + .5;
	vec3 field = texture(yard, uv).rgb;
	vec3 fine = texture(powder, position_xz * .82).rgb;
	vec3 coarse = texture(powder, position_xz * .217).rgb;
	float crystals = (fine.b-.5)*.057;
	float amount = settled(field);
	if (field.r < .016 || coverage <= max(.0001, field.b + crystals)) {
		discard;
	}
	vec2 gradient = (fine.rg-.5)*.24 + (coarse.rg-.5)*.22;
	float track = 0.;
	if (has_prints) {
		vec2 shift = vec2(.019/span, 0.);
		float pressure = smoothstep(.003, .048, amount);
		track = texture(prints, uv).a * pressure;
		gradient += vec2(texture(prints, uv+shift.xy).a-texture(prints, uv-shift.xy).a,
			texture(prints, uv+shift.yx).a-texture(prints, uv-shift.yx).a)*.47*pressure;
	}
	NORMAL = normalize(NORMAL + mat3(VIEW_MATRIX)*vec3(gradient.x, 0., gradient.y));
	float packed = smoothstep(.001, .039, amount);
	vec3 snow = mix(vec3(.50, .615, .72), vec3(.84, .917, .974), packed);
	snow *= .91 + fine.b*.089 + coarse.b*.094;
	ALBEDO = mix(snow, vec3(.274, .414, .56), track*.83);
	ROUGHNESS = .92 - .21*track - .083*fine.b;
	SPECULAR = .24;
	AO = 1. - .32*track;
}
