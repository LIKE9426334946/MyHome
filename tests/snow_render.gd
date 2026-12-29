extends SceneTree
## GPU checks. Isolate the real flurry in black, depth-limited camera frusta.
## Run with a graphical renderer and --fixed-fps 60 --script ... -- --qa
var failures := 0
var lens: Camera3D
var weather

func _initialize() -> void:
	call_deferred("run")

func frames(n: int) -> void:
	for i in n:
		await RenderingServer.frame_post_draw

func check(ok: bool, what: String) -> void:
	if not ok:
		failures += 1
		push_error(what)
	else:
		print("OK ",what)

func capture(label: String) -> void:
	if OS.has_environment("MYHOME_QA"):
		root.get_texture().get_image().save_png(OS.get_environment("MYHOME_QA").path_join(label+".png"))

func probe(label: String, at: Vector3, reach: float, angle: float, exposed: bool) -> void:
	lens.position = at
	lens.far = reach
	lens.fov = angle
	lens.look_at(at+Vector3.LEFT)
	lens.reset_physics_interpolation()
	await frames(4)
	var count := 0
	for i in 5:
		await frames(12)
		var image := root.get_texture().get_image()
		image.resize(384,216,Image.INTERPOLATE_BILINEAR)
		image.convert(Image.FORMAT_L8)
		for light in image.get_data():
			if light > 14:
				count += 1
	check(count > 0 if exposed else count == 0, "%s visible samples=%d" % [label,count])

func run() -> void:
	if DisplayServer.get_name() == "headless":
		push_error("Snow rendering test requires the GPU")
		quit(1)
		return
	var home = load("res://scenes/home.tscn").instantiate()
	root.add_child(home)
	current_scene = home
	weather = home.get_node("Weather")
	var player = home.get_node("Player")
	var hud = home.get_node("HUD")
	player.rotation.y = PI
	player.eye.rotation.x = -.24
	await frames(36)
	weather.set_snowing(true,true)
	Input.action_press("interact")
	await frames(3)
	Input.action_release("interact")
	await frames(59)
	check(home.get_node("Focus").doors.entry.opened, "open front door with full snow")
	hud.visible = false
	Input.action_press("walk_forward")
	await frames(148)
	Input.action_release("walk_forward")
	await frames(19)
	player.rotation.y = 0.
	player.eye.rotation.x = -.63
	await frames(36)
	capture("footprints")
	var tracks = weather.pack.tracks
	var stamp := (tracks.canvas.get_texture() as ViewportTexture).get_image()
	var painted := 0
	for mark in tracks.marks:
		if stamp.get_pixelv(Vector2i(mark.center)).a > .16:
			painted += 1
	check(painted >= 5 and painted == tracks.marks.size(), "actual GPU footprint stamps=%d" % painted)
	check(player.position.z > 11. and player.is_on_floor(), "walk from indoors to snowy yard")
	lens = Camera3D.new()
	lens.cull_mask = 4
	weather.flurry.layers = 4
	lens.environment = Environment.new()
	lens.environment.background_mode = Environment.BG_COLOR
	lens.environment.background_color = Color.BLACK
	root.use_taa = false
	root.use_occlusion_culling = false
	root.add_child(lens)
	lens.current = true
	await probe("open yard",Vector3(3,1.52,10),5,32,true)
	await probe("ground floor",Vector3(3,1.52,1),5,32,false)
	await probe("upper floor",Vector3(3,4.78,1),5,32,false)
	await probe("sheltered entry",Vector3(1.71,1.55,6.2),2.98,14,false)
	await probe("beneath balcony",Vector3(6.8,1.53,-6.62),6.18,8,false)
	await probe("above decking",Vector3(6.8,4.8,-6.62),6.18,8,true)
	weather.set_snowing(false)
	await frames(152)
	await probe("precipitation stopped",Vector3(3,1.52,10),5,32,false)
	print("SNOW RENDER RESULT ", "PASS" if failures == 0 else "FAIL", " failures=",failures)
	quit(0 if failures == 0 else 1)
