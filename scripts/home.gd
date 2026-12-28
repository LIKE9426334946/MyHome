extends Node3D

func _ready() -> void:
	$Focus.setup($Property,$Player)
	$HUD.setup($Player,$Focus,$Sky)
	if OS.get_cmdline_user_args().has("--benchmark"):
		var benchmark:=Node.new()
		benchmark.set_script(load("res://tests/benchmark.gd"))
		add_child(benchmark)
		return
	if OS.get_cmdline_user_args().has("--qa"):
		return
	get_window().focus_exited.connect(_lost_focus)

func _lost_focus() -> void:
	if not get_tree().paused and DisplayServer.get_name() != "headless":
		$HUD.pause(true)

## Runtime hooks for a later save system. No disk I/O during exploration.
func snapshot() -> Dictionary:
	var leaves := {}
	for key in $Focus.doors:
		leaves[key] = $Focus.doors[key].opened
	return {"version":1,"position":$Player.position,"yaw":$Player.rotation.y,
		"pitch":$Player/Eye.rotation.x,"doors":leaves,"lights":$Property/Lighting.states.duplicate()}
