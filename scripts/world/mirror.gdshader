shader_type spatial;
render_mode unshaded, fog_disabled, shadows_disabled;
uniform sampler2D reflected : source_color, filter_linear, repeat_disable;
uniform vec2 extent;
uniform vec2 center;
varying vec2 mirror_uv;

void vertex() {
	mirror_uv = vec2(0.5) - (VERTEX.xy - center) / extent;
}
void fragment() {
	ALBEDO = texture(reflected, mirror_uv).rgb * vec3(.91, .93, .92);
}
