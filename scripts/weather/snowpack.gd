extends Node3D
## Only the outdoor instances get seasonal overrides. Restore the exact original
## materials on thaw, including any overrides installed by the property scene.
const MAP := preload("res://assets/textures/winter_yard.png")
const POWDER := preload("res://assets/textures/winter_powder.png")
const CAPS := preload("res://assets/models/winter_caps.glb")
const BLANKET_SHADER := preload("res://scripts/weather/blanket.gdshader")
const CAPS_SHADER := preload("res://scripts/weather/caps.gdshader")
const FROST_SHADER := preload("res://scripts/weather/frost.gdshader")
const Tracks := preload("res://scripts/weather/tracks.gd")
const KINDS := {"Hedge":1, "Grass":2, "Blade":3, "Leaf3":3, "Lemon":3,
	"Stem":3, "Ivory":3, "Teak":4, "Bark":5}

var blanket := MeshInstance3D.new()
var cap_model: Node3D
var powder := ShaderMaterial.new()
var caps := ShaderMaterial.new()
var frost: Dictionary = {}
var surfaces: Array[Dictionary] = []
var tracks := Tracks.new()
var field: Image
var frosted := false
var previous_cover := -1.0
var previous_cloud := -1.0

func setup(config: Dictionary, property: Node3D, player: CharacterBody3D) -> void:
	name = "Snowpack"
	field = MAP.get_image()
	tracks.setup(self, player, config.span, field)
	powder.shader = BLANKET_SHADER
	powder.set_shader_parameter("powder",POWDER)
	powder.set_shader_parameter("yard",MAP)
	powder.set_shader_parameter("prints",tracks.canvas.get_texture())
	for key in ["ground", "span", "depth", "paver_rise"]:
		powder.set_shader_parameter(key,config[key])
	var plane := PlaneMesh.new()
	plane.size = Vector2.ONE * config.span
	plane.subdivide_depth = 383
	plane.subdivide_width = 383
	blanket.name = "Yard"
	blanket.mesh = plane
	blanket.material_override = powder
	blanket.extra_cull_margin = .32
	blanket.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	blanket.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	add_child(blanket)
	cap_model = CAPS.instantiate()
	caps.shader = CAPS_SHADER
	caps.set_shader_parameter("powder",POWDER)
	for m in cap_model.find_children("*","MeshInstance3D",true,false):
		m.material_override = caps
		m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	add_child(cap_model)
	_collect(property.get_node("Garden"), -config.shelters[0][1])
	var deck := property.get_node_or_null("Building/balcony")
	if deck:
		_collect(deck, -config.shelters[0][1])
	advance(0.,0.,0.,false)

func _collect(section: Node, eave: float) -> void:
	for node in section.find_children("*","MeshInstance3D",true,false):
		var mesh := node as MeshInstance3D
		for slot in mesh.mesh.get_surface_count():
			var original := mesh.get_surface_override_material(slot) as StandardMaterial3D
			if original == null:
				continue
			var key := original.resource_name
			var index: int = 0 if key.begins_with("Crown") else KINDS.get(key,-1)
			if index < 0:
				continue
			if not frost.has(key):
				var mat := ShaderMaterial.new()
				mat.shader = FROST_SHADER
				mat.set_shader_parameter("original", original.albedo_texture)
				mat.set_shader_parameter("tint", original.albedo_color)
				mat.set_shader_parameter("scale_uv", original.uv1_scale.x)
				mat.set_shader_parameter("powder", POWDER)
				mat.set_shader_parameter("kind",index)
				mat.set_shader_parameter("eave",eave)
				frost[key] = mat
			surfaces.append({"mesh":mesh, "slot":slot, "summer":original, "winter":frost[key]})

func reset_tracks() -> void:
	tracks.clear()
	powder.set_shader_parameter("has_prints",false)

func advance(delta: float, coverage: float, cloud: float, snowing: bool) -> void:
	if coverage == 0. and previous_cover > 0.:
		reset_tracks()
	if coverage != previous_cover or cloud != previous_cloud:
		previous_cover = coverage
		previous_cloud = cloud
		blanket.visible = coverage > .0001
		cap_model.visible = coverage > .022
		powder.set_shader_parameter("coverage",coverage)
		caps.set_shader_parameter("coverage",coverage)
		var active := coverage > 0. or cloud > 0.
		if frosted != active:
			frosted = active
			for slot in surfaces:
				slot.mesh.set_surface_override_material(slot.slot,slot.winter if active else slot.summer)
		if active:
			for mat in frost.values():
				mat.set_shader_parameter("coverage", coverage)
				mat.set_shader_parameter("cloud", cloud)
	if coverage > 0. or not tracks.marks.is_empty():
		var before := tracks.marks.is_empty()
		tracks.update_tracks(delta,coverage,snowing)
		if before != tracks.marks.is_empty():
			powder.set_shader_parameter("has_prints",not tracks.marks.is_empty())
