extends RefCounted
## GLBs keep named PBR slots. Texture resources are shared across instances.
static var definitions: Dictionary = {}
static var cache: Dictionary = {}
static var missing: Dictionary = {}

static func get_finish(key: String, lit := true) -> StandardMaterial3D:
	if definitions.is_empty():
		definitions = JSON.parse_string(FileAccess.get_file_as_string("res://assets/materials.json"))
	if not definitions.has(key):
		if not missing.has(key):
			missing[key] = true
			push_warning("No finish named " + key)
		return null
	var spec: Dictionary = definitions[key]
	var emits: bool = spec.get("emit", 0.0) > 0.0
	var id := key + ("_off" if emits and not lit else "")
	if cache.has(id):
		return cache[id]
	var m := StandardMaterial3D.new()
	m.resource_name = key
	m.albedo_color = Color.from_string(spec.color, Color.WHITE)
	m.roughness = spec.rough
	m.metallic = spec.metal
	m.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	if spec.has("texture"):
		var path := "res://assets/textures/" + str(spec.texture)
		m.albedo_texture = load(path + ".png")
		m.uv1_scale = Vector3(spec.scale, spec.scale, 1.0)
		if not spec.get("art", false):
			m.normal_enabled = true
			m.normal_texture = load(path + "_n.png")
			m.normal_scale = spec.normal
			m.roughness_texture = load(path + "_r.png")
	if spec.get("double", false):
		m.cull_mode = BaseMaterial3D.CULL_DISABLED
	if spec.get("foliage", false):
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
		m.alpha_scissor_threshold = 0.47
		m.backlight_enabled = true
		m.backlight = Color(0.48,0.61,0.32)
	if spec.has("alpha"):
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		m.albedo_color.a = spec.alpha
		m.specular_mode = BaseMaterial3D.SPECULAR_DISABLED
		m.metallic_specular = 0.12
		m.metallic = 0.0
		m.roughness = 0.23
		m.cull_mode = BaseMaterial3D.CULL_BACK
	if emits:
		if lit:
			m.emission_enabled = true
			m.emission = m.albedo_color
			m.emission_energy_multiplier = spec.emit
			m.emission_texture = m.albedo_texture
			if spec.get("art", false):
				m.emission_operator = BaseMaterial3D.EMISSION_OP_MULTIPLY
				m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		else:
			m.albedo_color = Color("d3c9b8") if key in ["Bulb","Halo"] else Color("22292b")
			m.albedo_texture = null
	cache[id] = m
	return m
