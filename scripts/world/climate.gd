@tool
extends WorldEnvironment
## One sky and sun for the entire property. The weather system can update these.
var sun: DirectionalLight3D

func _ready() -> void:
	var sky_material := ProceduralSkyMaterial.new()
	sky_material.sky_top_color = Color("5796ce")
	sky_material.sky_horizon_color = Color("f7efe2")
	sky_material.sky_curve = 0.22
	sky_material.ground_horizon_color = Color("d9ddc5")
	sky_material.ground_bottom_color = Color("889379")
	sky_material.sun_angle_max = 12.0
	var sky := Sky.new()
	sky.sky_material = sky_material
	environment = Environment.new()
	environment.background_mode = Environment.BG_SKY
	environment.sky = sky
	environment.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	environment.ambient_light_energy = 0.72
	environment.tonemap_mode = Environment.TONE_MAPPER_ACES
	environment.tonemap_white = 5.4
	environment.tonemap_exposure = 1.0
	environment.ssao_enabled = true
	environment.ssao_radius = 0.69
	environment.ssao_intensity = 2.27
	environment.ssao_power = 1.47
	environment.ssao_detail = 0.82
	environment.sdfgi_enabled = true
	environment.sdfgi_cascades = 4
	environment.sdfgi_min_cell_size = 0.103
	environment.sdfgi_use_occlusion = true
	environment.sdfgi_energy = 0.82
	environment.fog_enabled = true
	environment.fog_density = 0.0017
	environment.fog_sky_affect = 0.08
	environment.fog_light_color = Color("efe7d6")
	sun = DirectionalLight3D.new()
	sun.name = "Afternoon"
	sun.rotation_degrees = Vector3(-37.0, 32.0, 0.0)
	sun.light_color = Color("fff0d6")
	sun.light_energy = 2.38
	sun.light_angular_distance = 1.15
	sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 49.0
	sun.directional_shadow_blend_splits = true
	sun.shadow_normal_bias = 0.72
	sun.shadow_bias = 0.028
	add_child(sun)
