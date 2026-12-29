extends Node
## Deterministic camera paths and actual frame times. Use a release build with vsync off.
const VIEWS = [
	["foyer",Vector3(.12,1.65,4.15),Vector3(-1.03,1.31,-3.7)],
	["living",Vector3(-3.66,1.65,-1.073),Vector3(-4.79,1.03,2.268)],
	["kitchen",Vector3(-1.073,1.65,-.225),Vector3(3.971,1.064,-3.411)],
	["stairs",Vector3(2.895,2.903,1.725),Vector3(2.876,4.854,-3.187)],
	["study",Vector3(-2.221,4.85,-2.253),Vector3(-4.682,4.373,-4.367)],
	["library",Vector3(-3.592,4.85,-3.869),Vector3(-4.555,4.506,-1.631)],
	["bedroom",Vector3(-2.305,4.85,.16),Vector3(-5.42,4.157,2.616)],
	["cinema",Vector3(5.27,4.85,-1.047),Vector3(5.672,4.221,2.313)],
	["bathroom",Vector3(4.861,1.65,2.733),Vector3(6.671,1.56,3.112)],
	["mirror",Vector3(-1.076,1.65,3.428),Vector3(-1.11,1.386,5.155)],
	["balcony",Vector3(.34,4.85,-6.186),Vector3(5.167,4.17,-6.842)],
	["garden",Vector3(.416,1.55,12.904),Vector3(0,2.926,0)]
]
var seconds:=5.0
var warmup:=2.0
var cam: Camera3D
var report: Dictionary
var all: Array[float]=[]

func _ready() -> void:
	call_deferred("run")

func summary(data: Array[float]) -> Dictionary:
	data.sort()
	var total:=0.0
	var slow:=0
	for t in data:
		total+=t
		if t>16.667:slow+=1
	return {"frames":data.size(),"average_fps":snapped(data.size()*1000.0/total,.01),
			"median_ms":snapped(data[data.size()/2],.01),
			"p95_ms":snapped(data[int(data.size()*.95)],.01),
			"p99_ms":snapped(data[int(data.size()*.99)],.01),
			"peak_ms":snapped(data[-1],.01),
			"within_16_67ms_percent":snapped((1.0-float(slow)/data.size())*100.0,.01)}

func run() -> void:
	var cfg:=OS.get_cmdline_user_args()
	var viewport:=get_viewport()
	var world:=get_parent()
	var env: Environment=world.get_node("Sky").environment
	var out_dir:="user://"
	if OS.has_environment("MYHOME_QA"):
		out_dir=OS.get_environment("MYHOME_QA").path_join("")
	if "--brief" in cfg:
		seconds=1.85
		warmup=.88
	if "--long" in cfg:
		seconds=12.0
	if "--no-gi" in cfg:
		env.sdfgi_enabled=false
	if "--no-ao" in cfg:
		env.ssao_enabled=false
	if "--no-shadows" in cfg:
		for l in world.get_node("Property/Lighting").get_children():l.shadow_enabled=false
	if "--no-trees" in cfg:world.get_node("Property/Garden").visible=false
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Engine.max_fps=0
	# Request a native-size offscreen framebuffer even if Windows clamps the client area.
	var window:=get_window()
	window.content_scale_mode=Window.CONTENT_SCALE_MODE_VIEWPORT
	window.content_scale_aspect=Window.CONTENT_SCALE_ASPECT_KEEP
	window.content_scale_size=Vector2i(2560,1440)
	cam=Camera3D.new()
	cam.fov=75
	cam.near=.042
	cam.far=124
	add_child(cam)
	cam.current=true
	world.get_node("Player").enabled=false
	world.get_node("HUD").visible=false
	RenderingServer.viewport_set_measure_render_time(viewport.get_viewport_rid(),true)
	await RenderingServer.frame_post_draw
	var actual:=viewport.get_texture().get_image().get_size()
	if actual!=Vector2i(2560,1440):
		push_error("Unexpected render target "+str(actual))
		get_tree().quit(1)
		return
	report={"device":RenderingServer.get_video_adapter_name(),"os":OS.get_name(),
		"driver":RenderingServer.get_current_rendering_driver_name(),"method":RenderingServer.get_current_rendering_method(),
		"resolution":str(actual),"window":str(window.size),"scale":viewport.scaling_3d_scale,"engine":Engine.get_version_info().string,
		"warmup_s":warmup,"sample_s":seconds,"gi":env.sdfgi_enabled,"ao":env.ssao_enabled,
		"version":ProjectSettings.get_setting("application/config/version"),
		"weather_start":world.get_node("Weather").snapshot(),"views":{}}
	print("BENCH ",report)
	var views := VIEWS.duplicate()
	var player = world.get_node("Player")
	if "--snow-full" in cfg:
		views.append(["snow_walk",Vector3(.17,1.55,7.5),Vector3(.17,.12,5.)])
	for view in views:
		var walking: bool = view[0] == "snow_walk"
		if walking:
			# Start a final pass on the path. Use the actual walker and its
			# ground contact so frame times include stamp-atlas redraws.
			player.position = Vector3(.17,0.,7.5)
			player.velocity = Vector3.ZERO
			player.rotation = Vector3.ZERO
			player.reset_physics_interpolation()
			player.enabled = true
			Input.action_press("walk_back")
		cam.position=view[1]
		cam.look_at(view[2])
		var bearing:=cam.rotation
		cam.reset_physics_interpolation()
		await RenderingServer.frame_post_draw
		var start:=Time.get_ticks_usec()
		var prev:=start
		var samples: Array[float]=[]
		var gpu:=0.0
		var cpu:=0.0
		while true:
			await RenderingServer.frame_post_draw
			var now:=Time.get_ticks_usec()
			var t:=(now-start)/1000000.0
			if t>warmup:
				samples.append((now-prev)/1000.0)
				gpu+=RenderingServer.viewport_get_measured_render_time_gpu(viewport.get_viewport_rid())
				cpu+=RenderingServer.viewport_get_measured_render_time_cpu(viewport.get_viewport_rid())
			prev=now
			if t>=seconds+warmup and samples.size()>4:break
			if walking:
				if player.position.z >= 12.82:
					Input.action_release("walk_back")
					Input.action_press("walk_forward")
				elif player.position.z <= 7.45:
					Input.action_release("walk_forward")
					Input.action_press("walk_back")
				cam.position = player.eye.global_position
			cam.rotation=bearing+Vector3(.035*sin(t*1.26),.357*sin(t*1.52),0)
		all.append_array(samples)
		var data:=summary(samples)
		data["mean_gpu_ms"]=snapped(gpu/samples.size(),.01)
		data["mean_cpu_ms"]=snapped(cpu/samples.size(),.01)
		data["draw_calls"]=Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)
		data["primitives"]=Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)
		if walking:
			Input.action_release("walk_forward")
			Input.action_release("walk_back")
			data["footprints"] = world.get_node("Weather").pack.tracks.marks.size()
			if data.footprints < 3:
				push_error("Walking pass did not produce tracks")
				get_tree().quit(1)
				return
		report.views[view[0]]=data
		print("SAMPLE ",view[0]," ",data)
	report["overall"]=summary(all)
	report["weather_end"]=world.get_node("Weather").snapshot()
	print("TOTAL ",report.overall)
	var filename := "benchmark_snow.json" if "--snow-full" in cfg else "benchmark.json"
	var file:=FileAccess.open(out_dir.path_join(filename),FileAccess.WRITE)
	if file:
		file.store_string(JSON.stringify(report,"  "))
		file.close()
	await get_tree().process_frame
	get_tree().quit()
