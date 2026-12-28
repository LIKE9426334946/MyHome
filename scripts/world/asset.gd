@tool
extends Node3D
## Common adapter on generated scenes. Only the emissive slots are switched.
const Finishes = preload("res://scripts/world/finishes.gd")
var emissives: Array = []

func _ready() -> void:
	for node in find_children("*", "MeshInstance3D", true, false):
		var item := node as MeshInstance3D
		if not item.mesh:
			continue
		for i in item.mesh.get_surface_count():
			var surface := item.mesh.surface_get_material(i)
			if not surface:
				continue
			var key := surface.resource_name
			var finish := Finishes.get_finish(key)
			if finish:
				item.set_surface_override_material(i, finish)
				if key=="Mirror" and not Engine.is_editor_hint() and DisplayServer.get_name()!="headless":
					var mirror=preload("res://scripts/world/mirror.gd").new()
					mirror.setup(item,i,name.begins_with("floor_mirror"))
					add_child(mirror)
				if finish.emission_enabled:
					emissives.append([item, i, key])

func set_lit(enable: bool) -> void:
	for slot in emissives:
		slot[0].set_surface_override_material(slot[1], Finishes.get_finish(slot[2], enable))
