extends Node3D
## Single source of truth for the weather, independent of the player's camera.
## Ground accumulation and precipitation are separate so melt can outlast clouds.
signal changed
signal settled
const Flurry := preload("res://scripts/weather/flurry.gd")
const Snowpack := preload("res://scripts/weather/snowpack.gd")
const CONFIG := "res://assets/weather.json"
@export_range(5.0, 600.0, 1.0) var accumulation_seconds := 90.0
@export_range(5.0, 600.0, 1.0) var thaw_seconds := 36.0
var snowing := false
var coverage := 0.0
var cloud := 0.0
var intensity := 0.0
var config: Dictionary
var sky
var pack := Snowpack.new()
var flurry := Flurry.new()
var garden_lamps: Array[OmniLight3D] = []

func setup(climate: WorldEnvironment, property: Node3D, player: CharacterBody3D) -> void:
	sky = climate
	config = JSON.parse_string(FileAccess.get_file_as_string(CONFIG))
	add_child(pack)
	pack.setup(config,property,player)
	add_child(flurry)
	flurry.setup(config,pack.MAP)
	for p in config.bollards:
		_lamp(p,1.86,.78)
	for p in config.porch_lights:
		_lamp(p,2.72,.86,true)
	set_process(false)

func _lamp(at: Array, radius: float, energy: float, shadow := false) -> void:
	var lamp := OmniLight3D.new()
	lamp.position = Vector3(at[0],at[1],at[2])
	lamp.light_color = Color("ffbf78")
	lamp.omni_range = radius
	lamp.omni_attenuation = 1.27
	lamp.set_meta("peak_energy",energy)
	lamp.shadow_enabled = shadow
	lamp.light_size = .057 if shadow else 0.
	lamp.light_bake_mode = Light3D.BAKE_DISABLED
	lamp.visible = false
	add_child(lamp)
	garden_lamps.append(lamp)

func set_snowing(enabled: bool, fill := false) -> void:
	snowing = enabled
	if enabled and fill:
		coverage = 1.
		cloud = 1.
		intensity = 1.
		_apply_sky()
		pack.reset_tracks()
		pack.advance(0., coverage, cloud, true)
		flurry.advance(0., intensity, coverage)
	set_process(true)
	changed.emit()

func _apply_sky() -> void:
	sky.set_cloudiness(cloud)
	for lamp in garden_lamps:
		lamp.visible = cloud > .001
		lamp.light_energy = cloud * float(lamp.get_meta("peak_energy"))

func _process(delta: float) -> void:
	var prev_cloud := cloud
	var prev_cover := coverage
	var target := 1. if snowing else 0.
	coverage = move_toward(coverage, target, delta / (accumulation_seconds if snowing else thaw_seconds))
	intensity = move_toward(intensity,target,delta / 2.3)
	cloud = move_toward(cloud,target,delta / 5.0)
	if cloud != prev_cloud:
		_apply_sky()
	pack.advance(delta,coverage,cloud,snowing)
	flurry.advance(delta,intensity,coverage)
	if coverage != prev_cover and coverage == target:
		settled.emit()
	if not snowing and coverage == 0. and cloud == 0. and intensity == 0.:
		set_process(false)

func depth_cm() -> float:
	return config.depth * coverage * 100.

func snapshot() -> Dictionary:
	return {"snowing":snowing,"coverage":coverage,"cloud":cloud,"intensity":intensity}
