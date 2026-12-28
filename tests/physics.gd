extends SceneTree
## Independent fixture tests. Each lane resets the capsule at its own start.
var scene
var player
var space: PhysicsDirectSpaceState3D
var failures:=0
var assertions:=0
var max_step:=0.0

func _initialize() -> void:
	call_deferred("run")

func expect(ok: bool, label: String) -> void:
	assertions+=1
	if not ok:
		failures+=1
		push_error(label)

func wait_frames(n: int) -> void:
	for i in n:
		await physics_frame

func cast(a: Vector3,b: Vector3) -> Dictionary:
	return space.intersect_ray(PhysicsRayQueryParameters3D.create(a,b,1))

func reset_player(at: Vector3, yaw:=0.0) -> void:
	for command in ["walk_forward","sprint","jump"]:
		Input.action_release(command)
	player.global_position=at
	player.rotation.y=yaw
	player.velocity=Vector3.ZERO
	player.reset_physics_interpolation()
	await wait_frames(10)

func run() -> void:
	scene=load("res://scenes/home.tscn").instantiate()
	root.add_child(scene)
	current_scene=scene
	player=scene.get_node("Player")
	space=player.get_world_3d().direct_space_state
	await wait_frames(6)
	var focus=scene.get_node("Focus")
	var circuits=scene.get_node("Property/Lighting")
	for target in focus.property.switches:
		var panel: Node3D=target.body
		var near_eye:=panel.to_global(Vector3(0,.25,.734))
		var point:=panel.to_global(Vector3(0,0,.036))
		expect(cast(near_eye,point).is_empty(),"accessible switch "+target.zone)
	expect(focus.property.fixtures.size()>=12,"lamp controls present")
	for id in focus.doors:
		var door=focus.doors[id]
		for h in [.24,1.24,2.15]:
			var hit:=cast(door.body.to_global(Vector3(door.width*.52,h,.215)),
				door.body.to_global(Vector3(door.width*.52,h,-.215)))
			expect(not hit.is_empty() and hit.collider==door.body,id+" closed panel at "+str(h))
	# Sample every side of the perimeter on both floors.
	for storey in [0,1]:
		for h in [.41,1.68,2.62]:
			var y: float=3.2*storey+h
			for s in [-1,1]:
				for i in 35:
					var x:float=(i-17)*.385
					expect(not cast(Vector3(x,y,s*4.98),Vector3(x,y,s*5.58)).is_empty(),"front/back envelope "+str([x,y,s]))
				for i in 27:
					var z:float=(i-13)*.379
					expect(not cast(Vector3(6.611*s,y,z),Vector3(7.15*s,y,z)).is_empty(),"side envelope "+str([z,y,s]))
	for ix in range(-13,14):
		for iz in range(-10,11):
			var x:=ix*.5+.006
			var z:=iz*.5+.012
			expect(not cast(Vector3(x,.17,z),Vector3(x,-.19,z)).is_empty(),"slab 0")
			var stair_hole:=x>2.0 and x<3.8 and z>-1.31 and z<3.47
			if not stair_hole:
				expect(not cast(Vector3(x,3.3,z),Vector3(x,3.05,z)).is_empty(),"slab 1")
			expect(not cast(Vector3(x,6.09,z),Vector3(x,6.48,z)).is_empty(),"roof")
	for zone in circuits.groups:
		circuits.set_zone(zone,false)
		for fixture in circuits.groups[zone]:
			if fixture.has_method("set_lit"):
				for slot in fixture.emissives:
					expect(not slot[0].get_surface_override_material(slot[1]).emission_enabled,"off "+zone)
		circuits.set_zone(zone,true)
		for fixture in circuits.groups[zone]:
			if fixture.has_method("set_lit"):
				for slot in fixture.emissives:
					expect(slot[0].get_surface_override_material(slot[1]).emission_enabled,"on "+zone)
	var finishes=load("res://scripts/world/finishes.gd")
	expect(finishes.missing.is_empty(),"material slots have definitions")
	for name in finishes.definitions:
		var m: StandardMaterial3D=finishes.get_finish(name)
		if m.normal_enabled:
			expect(m.normal_texture!=null and m.roughness_texture!=null and m.albedo_texture!=null,"PBR set "+name)
	for running in [false,true]:
		await reset_player(Vector3(.196,.02,3.973))
		if running:Input.action_press("sprint")
		Input.action_press("walk_forward")
		await wait_frames(18)
		var start_z:float=player.position.z
		await wait_frames(18)
		var speed:float=(start_z-player.position.z)/.3
		expect(absf(speed-(5.0 if running else 3.0))<.03,"measured speed "+str(speed))
		print("SPEED ",speed)
		Input.action_release("walk_forward")
		Input.action_release("sprint")
		for x in [2.497,2.896,3.295]:
			await cross_lane(x,true,running)
			await cross_lane(x,false,running)
	await reset_player(Vector3(2.892,.01,4.204))
	Input.action_press("walk_forward")
	await wait_frames(65)
	Input.action_release("walk_forward")
	await wait_frames(17)
	var held: Vector3=player.position
	await wait_frames(90)
	expect(player.position.distance_to(held)<.01,"stable rest on slope")
	await reset_player(Vector3(2.237,3.217,-6.333))
	Input.action_press("jump")
	Input.action_press("sprint")
	Input.action_press("walk_forward")
	await wait_frames(43)
	expect(player.position.z> -7.372 and player.position.y>3.16,"balcony retains jumping capsule")
	print("PHYSICS RESULT ", "PASS" if failures==0 else "FAIL"," checks=",assertions,
		" failures=",failures," lanes=12 peak_step=",max_step)
	quit(0 if failures==0 else 1)

func cross_lane(x: float,up: bool,running: bool) -> void:
	await reset_player(Vector3(x,.027,4.31) if up else Vector3(x,3.234,-2.396),0.0 if up else PI)
	var air:=0
	var backslide:=0
	if running:Input.action_press("sprint")
	Input.action_press("walk_forward")
	var end: float=-1.984 if up else 4.014
	var sign_z:=1.0 if up else -1.0
	for step in 203:
		var y: float=player.position.y
		await physics_frame
		max_step=maxf(max_step,absf(player.position.y-y))
		if (player.position.y-y)*sign_z<-.012:backslide+=1
		if not player.is_on_floor():air+=1
		if (player.position.z-end)*sign_z<=0:break
	Input.action_release("walk_forward")
	Input.action_release("sprint")
	await wait_frames(20)
	var label:=str([x,up,running,player.position])
	expect(air<4 and backslide==0,"smooth contact "+label)
	expect(absf(player.position.y-(3.2 if up else 0.0))<.02,"lane traversal "+label)
	expect(absf(player.position.x-x)<.04,"no lateral drift "+label)
	expect(max_step<.07,"no vertical spikes "+label)
	print("LANE ",label," airborne_ticks=",air," backslide=",backslide)
