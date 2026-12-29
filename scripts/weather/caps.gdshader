shader_type spatial;
render_mode cull_disabled;

uniform sampler2D powder : filter_linear_mipmap, repeat_enable;
uniform float coverage;
varying vec2 coords;

void vertex() {
	// UV.x is the local rise stored by modeling/winter.py.
	VERTEX.y -= (1.-coverage)*max(UV.x, 0.);
	coords = VERTEX.xz;
}

void fragment() {
	vec3 detail = texture(powder, coords*.66).rgb;
	ALBEDO = vec3(.81, .897, .97)*(.921 + .15*detail.b);
	ROUGHNESS = .87;
	SPECULAR = .25;
	NORMAL = normalize(NORMAL + mat3(VIEW_MATRIX)*vec3(detail.r-.5, 0., detail.g-.5)*.23);
}
