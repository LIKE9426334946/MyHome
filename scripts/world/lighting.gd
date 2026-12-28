@tool
extends Node3D
## Room circuits own the fixtures, lamp shades and switches together.
signal changed(zone: String, active: bool)
var groups: Dictionary = {}
var states: Dictionary = {}

func bind(zone: String, obj: Node3D) -> void:
	if not groups.has(zone):
		groups[zone] = []
		states[zone] = true
	groups[zone].append(obj)

func install(records: Array) -> void:
	for entry in records:
		var lamp: Light3D
		if entry.spot > 0:
			lamp = SpotLight3D.new()
			lamp.spot_range = entry.radius
			lamp.spot_angle = entry.spot
			lamp.spot_angle_attenuation = 0.58
			lamp.rotation_degrees = Vector3(entry.pitch, entry.yaw, 0)
		else:
			lamp = OmniLight3D.new()
			lamp.omni_range = entry.radius
			lamp.omni_attenuation = 1.24
		lamp.name = str(entry.zone) + str(get_child_count())
		lamp.position = Vector3(entry.at[0], entry.at[1], entry.at[2])
		lamp.light_energy = entry.power
		lamp.light_color = Color.from_string(entry.color, Color.WHITE)
		lamp.light_size = 0.086 if entry.shadow else 0.0
		lamp.shadow_enabled = entry.shadow
		lamp.shadow_normal_bias = 0.43
		lamp.shadow_bias = 0.046
		lamp.light_bake_mode = Light3D.BAKE_DYNAMIC
		add_child(lamp)
		bind(entry.zone, lamp)

func set_zone(zone: String, enable: bool) -> void:
	if not groups.has(zone):
		return
	states[zone] = enable
	for obj in groups[zone]:
		if obj is Light3D:
			obj.visible = enable
		elif obj.has_method("set_lit"):
			obj.set_lit(enable)
	changed.emit(zone,enable)

func toggle(zone: String) -> void:
	set_zone(zone, not states[zone])
