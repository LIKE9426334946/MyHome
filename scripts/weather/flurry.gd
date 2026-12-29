extends MultiMeshInstance3D
## Static seed positions, one instanced draw. The vertex shader handles drift,
## settling and sheltering in world space. No emitters attached to the camera.
const SHADER := preload("res://scripts/weather/snowfall.gdshader")
const COUNT := 48000
var material := ShaderMaterial.new()
var seconds := 0.0

func setup(config: Dictionary, field: Texture2D) -> void:
	name = "Flurry"
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	material.shader = SHADER
	material.set_shader_parameter("yard", field)
	for key in ["ground", "span", "depth", "paver_rise"]:
		material.set_shader_parameter(key, config[key])
	var bounds := PackedVector4Array()
	var tops := Vector3()
	for i in config.shelters.size():
		var box: Array = config.shelters[i]
		bounds.append(Vector4(box[0],box[1],box[2],box[3]))
		tops[i] = box[4]
	material.set_shader_parameter("shelters",bounds)
	material.set_shader_parameter("tops",tops)
	var quad := QuadMesh.new()
	quad.material = material
	var field_mesh := MultiMesh.new()
	field_mesh.transform_format = MultiMesh.TRANSFORM_3D
	field_mesh.use_custom_data = true
	field_mesh.mesh = quad
	field_mesh.instance_count = COUNT
	var rng := RandomNumberGenerator.new()
	rng.seed = 71419
	for i in COUNT:
		var p := Vector3(rng.randf_range(-24,24),rng.randf_range(0,14),rng.randf_range(-24,24))
		field_mesh.set_instance_transform(i, Transform3D(Basis.IDENTITY,p))
		field_mesh.set_instance_custom_data(i, Color(rng.randf(),rng.randf(),rng.randf(),rng.randf()))
	field_mesh.custom_aabb = AABB(Vector3(-28,-1,-26), Vector3(56,16,52))
	multimesh = field_mesh
	visible = false

func advance(delta: float, intensity: float, cover: float) -> void:
	visible = intensity > .001
	if visible:
		seconds += delta
		material.set_shader_parameter("seconds",seconds)
		material.set_shader_parameter("intensity",intensity)
		material.set_shader_parameter("coverage",cover)
