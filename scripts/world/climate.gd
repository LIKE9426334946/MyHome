@tool
extends WorldEnvironment
## One sky and sun for the entire property, including the transition to overcast.
var sun: DirectionalLight3D
var sky_material: ProceduralSkyMaterial
const CLOUDS := preload("res://assets/textures/winter_clouds.png")

func _ready() -> void:
	sky_material = ProceduralSkyMaterial.new()
	sky_material.sky_curve = 0.22
	var sky := Sky.new()
	sky.sky_material = sky_material
	environment = Environment.new()
	environment.background_mode = Environment.BG_SKY
	environment.sky = sky
	environment.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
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
	sun = DirectionalLight3D.new()
	sun.name = "Afternoon"
	sun.rotation_degrees = Vector3(-37.0, 32.0, 0.0)
	sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 49.0
	sun.directional_shadow_blend_splits = true
	sun.shadow_normal_bias = 0.72
	sun.shadow_bias = 0.028
	add_child(sun)
	set_cloudiness(0.)

func set_cloudiness(weight: float) -> void:
	# A cooler diffuse skylight keeps the warm indoor fixtures readable through
	# the snowfall. Never touch the player's GI or ambient occlusion preferences.
	sky_material.sky_top_color = Color("5796ce").lerp(Color("8599b6"),weight)
	sky_material.sky_horizon_color = Color("f7efe2").lerp(Color("d7e1e9"),weight)
	sky_material.ground_horizon_color = Color("d9ddc5").lerp(Color("c2d0df"),weight)
	sky_material.ground_bottom_color = Color("889379").lerp(Color("99aabd"),weight)
	sky_material.sun_angle_max = lerpf(12.,4.,weight)
	sky_material.sky_cover = CLOUDS if weight > 0. else null
	sky_material.sky_cover_modulate = Color(1.,1.,1.,weight)
	environment.ambient_light_energy = lerpf(.72,.84,weight)
	environment.fog_mode = Environment.FOG_MODE_DEPTH if weight > 0. else Environment.FOG_MODE_EXPONENTIAL
	environment.fog_depth_begin = lerpf(0.,4.6,weight)
	environment.fog_depth_end = lerpf(105.,37.,weight)
	environment.fog_depth_curve = 1.05
	environment.fog_density = lerpf(.164,.84,weight) if weight > 0. else .0017
	environment.fog_sky_affect = lerpf(.08,.26,weight)
	environment.fog_light_color = Color("efe7d6").lerp(Color("c4d2e2"),weight)
	sun.light_color = Color("fff0d6").lerp(Color("e3edff"),weight)
	sun.light_energy = lerpf(2.38,.82,weight)
	sun.light_angular_distance = lerpf(1.15,3.25,weight)
