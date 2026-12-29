extends SceneTree
## Exercise the real F6/F7 dispatch, a full cycle at 60 Hz, and a continuous
## walk through the open front door. --qa never saves personal preferences.
var home
var weather
var player
var hud
var failures := 0
var checks := 0
var settled := 0

func _initialize() -> void:
	call_deferred("run")

func check(ok: bool, message: String) -> void:
	checks += 1
	if not ok:
		failures += 1
		push_error(message)
	else:
		print("OK ",message)

func frames(count: int) -> void:
	for i in count:
		await process_frame

func key(code: Key, echo := false) -> void:
	for pressed in [true,false]:
		var e := InputEventKey.new()
		e.keycode = code
		e.physical_keycode = code
		e.pressed = pressed
		e.echo = pressed and echo
		Input.parse_input_event(e)
		await frames(2)

func field_at(x: float, z: float) -> Color:
	var map: Image = weather.pack.field
	var uv: Vector2 = Vector2(x,z)/weather.config.span + Vector2(.5,.5)
	return map.get_pixelv(Vector2i(uv*Vector2(map.get_size())))

func verify_field() -> void:
	var dry := 0
	for x in range(-34,35):
		for z in range(-26,27):
			if field_at(.2*x,.2*z).r == 0.:
				dry += 1
	check(dry == 69*53, "dry ground below the entire interior")
	check(field_at(.18,6.2).r == 0. and field_at(3,-6.5).r == 0., "porch and under balcony protected")
	check(field_at(.17,9.44).g > .98 and field_at(.17,9.44).r > .12, "raised stepping stone collects snow")
	var covered := 0
	var low := 1.
	var high := 0.
	for i in range(-13,14):
		for side in [-1.,1.]:
			for p in [Vector2(i,10.0*side), Vector2(10.0*side,i)]:
				var c := field_at(p.x,p.y)
				if c.r > .1 and c.b < .6:
					covered += 1
				low = minf(low,c.r)
				high = maxf(high,c.r)
	check(covered == 108 and high-low > .14, "exposed yard covered along all four sides with varying height")
	var boxes: PackedVector4Array = weather.flurry.material.get_shader_parameter("shelters")
	var tops: Vector3 = weather.flurry.material.get_shader_parameter("tops")
	check(boxes.size() == 3 and boxes[0].x < -7. and boxes[0].w > 5.4 and tops.x > 6.4, "roof covers both floors")
	check(boxes[1].y < 5.4 and boxes[1].w > 7. and tops.y > 2.8, "canopy shields the front entrance")
	check(boxes[2].y < -7.5 and is_equal_approx(boxes[2].w,-5.4) and
		is_equal_approx(tops.z,3.2), "falling snow stops on top of the balcony")

func walk_out_and_back() -> void:
	player.rotation.y = PI
	player.eye.rotation.x = -.243
	await frames(7)
	check(home.get_node("Focus").focus == "entry","entry door in focus")
	Input.action_press("interact")
	await frames(2)
	Input.action_release("interact")
	await frames(48)
	check(home.get_node("Focus").doors.entry.opened,"opening the door in snow")
	var tracks = weather.pack.tracks
	Input.action_press("walk_forward")
	await frames(53)
	check(player.position.z > 6.2 and player.position.z < 7.05 and tracks.marks.is_empty(),
		"no prints inside or under the porch")
	await frames(94)
	Input.action_release("walk_forward")
	await frames(20)
	check(player.is_on_floor() and player.position.z > 11.0 and player.position.z < 12.,
		"front steps and snow passable without teleport")
	var prints: int = tracks.marks.size()
	check(prints >= 5 and prints <= 8 and weather.pack.powder.get_shader_parameter("has_prints"),
		"walk leaves tracks on the path")
	var paired := prints > 1
	for i in range(1,prints):
		paired = paired and tracks.marks[i-1].side != tracks.marks[i].side
	check(paired, "left/right footprints alternate")
	await frames(25)
	check(tracks.marks.size() == prints,"resting leaves no new tracks")
	player.rotation.y = 0.
	Input.action_press("walk_forward")
	await frames(147)
	Input.action_release("walk_forward")
	await frames(18)
	check(player.is_on_floor() and absf(player.position.z-4.04)<.19 and absf(player.position.y)<.016,
		"return from garden to foyer")
	check(tracks.marks.size() > prints,"return path also leaves tracks")
	await frames(60*49)
	check(tracks.marks.is_empty() and not weather.pack.powder.get_shader_parameter("has_prints"),
		"falling snow fills old footprints")

func run() -> void:
	home = load("res://scenes/home.tscn").instantiate()
	root.add_child(home)
	current_scene = home
	weather = home.get_node("Weather")
	hud = home.get_node("HUD")
	player = home.get_node("Player")
	var sky = home.get_node("Sky")
	var sun: float = sky.sun.light_energy
	var original_fog: float = sky.environment.fog_density
	var fixtures: int = home.get_node("Property/Lighting").states.size()
	weather.settled.connect(func(): settled += 1)
	await frames(8)
	check(not weather.snowing and not weather.is_processing() and not weather.pack.blanket.visible
		and not weather.flurry.visible and not weather.pack.frosted,"starts sunny with snow rendering off")
	verify_field()
	await key(KEY_F6)
	await key(KEY_F6,true)
	check(weather.snowing and hud.weather_notice.visible, "F6 starts snowfall and ignores repeats")
	await frames(60*10)
	var early: float = weather.coverage
	check(early > .1 and early < .12 and weather.pack.blanket.visible and weather.flurry.visible,
		"first snow accumulates gradually")
	check(weather.cloud == 1. and sky.sun.light_energy < sun and weather.garden_lamps[0].visible,
		"soft winter sun and lit outdoor path")
	check(weather.pack.frosted and weather.pack.frost.size() >= 10, "outdoor material overrides")
	await key(KEY_ESCAPE)
	var stopped: Dictionary = weather.snapshot()
	var seconds: float = weather.flurry.seconds
	await frames(112)
	check(paused and stopped == weather.snapshot() and seconds == weather.flurry.seconds,
		"pause freezes both snowfall and accumulation")
	check(absf(hud.depth_bar.value - weather.coverage)<.002 and hud.weather_panel.visible,
		"pause menu displays current depth")
	hud.weather_buttons[0].pressed.emit()
	check(not weather.snowing and weather.coverage == stopped.coverage, "clear weather preserves snow for thaw")
	hud.weather_buttons[1].pressed.emit()
	check(weather.snowing and paused and weather.coverage == stopped.coverage, "snow button resumes existing cover")
	await key(KEY_ESCAPE)
	await frames(60*35)
	check(weather.coverage > .49 and weather.coverage < .52, "half depth at 45 seconds")
	await frames(60*46)
	check(weather.coverage == 1. and is_equal_approx(weather.depth_cm(),12.) and settled == 1,
		"90-second accumulation caps at 12 cm reference depth")
	check(home.snapshot().weather.coverage == 1. and home.snapshot().weather.snowing, "weather included in snapshot")
	await walk_out_and_back()
	await key(KEY_F6)
	await frames(60*6)
	check(not weather.snowing and not weather.flurry.visible and weather.coverage > .8 and weather.coverage < .84,
		"snow stops before the yard thaws")
	check(is_equal_approx(sky.sun.light_energy,sun) and is_equal_approx(sky.environment.fog_density,original_fog)
		and not weather.garden_lamps[0].visible,"sun, fog and garden lights restored")
	await frames(60*31)
	check(weather.coverage == 0. and not weather.is_processing() and not weather.pack.cap_model.visible
		and not weather.pack.blanket.visible and settled == 2, "full thaw and no idle update loop")
	var restored := true
	for s in weather.pack.surfaces:
		if s.mesh.get_surface_override_material(s.slot) != s.summer:
			restored = false
	check(restored and not weather.pack.frosted, "all original material instances restored")
	await key(KEY_F7)
	check(weather.coverage == 1. and weather.snowing and weather.intensity == 1. and weather.flurry.visible, "F7 instant snow")
	await key(KEY_ESCAPE)
	hud.weather_buttons[0].pressed.emit()
	await key(KEY_ESCAPE)
	await frames(62)
	check(weather.coverage < 1. and weather.coverage > .95, "clear button starts melt on resume")
	await key(KEY_ESCAPE)
	hud.weather_buttons[2].pressed.emit()
	check(paused and weather.snowing and weather.coverage == 1. and hud.depth_bar.value == 1., "instant snow from menu")
	await key(KEY_ESCAPE)
	var node_count: int = weather.get_child_count()
	for i in 20:
		weather.set_snowing(false)
		await frames(5)
		weather.set_snowing(true,i%3 == 0)
		await frames(5)
	check(weather.get_child_count() == node_count and home.get_node("Property/Lighting").states.size() == fixtures,
		"repeated changes reuse geometry and keep household circuits intact")
	print("WEATHER RESULT ", "PASS" if failures == 0 else "FAIL", " checks=",checks, " failures=",failures)
	quit(0 if failures == 0 else 1)
