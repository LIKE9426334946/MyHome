@tool
extends Node3D
## Layout and visuals share metre coordinates. Each model is a replaceable scene.
const DATA = "res://assets/layout.json"
@export var replacements: Dictionary[String, PackedScene] = {}
@export_tool_button("重读布局") var reload_layout = _rebuild
var plan: Dictionary
var packed: Dictionary = {}
var doors: Dictionary = {}
var switches: Array = []
var fixtures: Array = []
@onready var circuits = $Lighting

func _ready() -> void:
	_assemble()

func _rebuild() -> void:
	if not Engine.is_editor_hint() or not is_node_ready():
		return
	for container in get_children():
		for obj in container.get_children():
			if obj.owner==null:
				container.remove_child(obj)
				obj.queue_free()
	packed.clear()
	doors.clear()
	switches.clear()
	fixtures.clear()
	circuits.groups.clear()
	circuits.states.clear()
	_assemble()

func _assemble() -> void:
	plan = JSON.parse_string(FileAccess.get_file_as_string(DATA))
	for section in ["building", "furniture", "garden", "switches", "doors"]:
		var parent := get_node(section.capitalize())
		for record in plan[section]:
			if not packed.has(record.model):
				var override: PackedScene=replacements.get(record.model)
				packed[record.model] = override if override else load(plan.models[record.model])
			var child: Node3D = packed[record.model].instantiate()
			child.position = Vector3(record.at[0], record.at[1], record.at[2])
			child.rotation_degrees.y = record.yaw
			parent.add_child(child,true)
			if record.has("zone"):
				circuits.bind(record.zone, child)
			if record.has("control"):
				var p: Array=record.control
				fixtures.append({"body":child,"zone":record.zone,"offset":Vector3(p[0],p[1],p[2])})
			if section == "doors":
				doors[record.id] = {"body":child,"config":record}
			elif section == "switches":
				switches.append({"body":child,"zone":record.zone})
	circuits.install(plan.lights)
