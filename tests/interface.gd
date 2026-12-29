extends SceneTree
## Uses the actual HUD and input dispatch. --qa prevents writing personal settings.
var house
var hud
var player
var graphical:=false
var failures:=0

func _initialize() -> void:
	call_deferred("run")

func check(condition: bool, label: String) -> void:
	if not condition:
		failures+=1
		push_error(label)
	else:
		print("OK ",label)

func frames(n:=4) -> void:
	for i in n:await process_frame

func key(code: Key) -> void:
	for held in [true,false]:
		var event:=InputEventKey.new()
		event.keycode=code
		event.physical_keycode=code
		event.pressed=held
		Input.parse_input_event(event)
		await frames(3)

func capture(file: String) -> void:
	if graphical and OS.has_environment("MYHOME_QA"):
		await frames(12)
		root.get_texture().get_image().save_png(OS.get_environment("MYHOME_QA").path_join(file+".png"))

func click_button(button: Button) -> void:
	for down in [true,false]:
		var event := InputEventMouseButton.new()
		event.button_index = MOUSE_BUTTON_LEFT
		event.pressed = down
		event.position = button.get_global_rect().get_center()
		root.push_input(event,true)
		await frames(3)

func run() -> void:
	graphical=DisplayServer.get_name()!="headless"
	house=load("res://scenes/home.tscn").instantiate()
	root.add_child(house)
	current_scene=house
	hud=house.get_node("HUD")
	player=house.get_node("Player")
	await frames(42)
	check(not paused and hud.reticle.visible,"reticle on spawn")
	await capture("spawn")
	if graphical:
		Input.mouse_mode=Input.MOUSE_MODE_CAPTURED
		var delta:=InputEventMouseMotion.new()
		delta.screen_relative=Vector2(51,18)
		var yaw: float=player.rotation.y
		var pitch: float=player.eye.rotation.x
		Input.parse_input_event(delta)
		await frames()
		check(player.rotation.y<yaw and player.eye.rotation.x<pitch,"relative mouse look")
		Input.mouse_mode=Input.MOUSE_MODE_VISIBLE
	player.rotation.y=PI
	player.eye.rotation.x=-.22
	await frames(30)
	check(hud.prompt.visible and house.get_node("Focus").is_door,"action cue")
	await capture("action")
	await key(KEY_ESCAPE)
	check(paused and not hud.reticle.visible and hud.overlay.visible,"escape pause")
	await capture("pause")
	var weather = house.get_node("Weather")
	await click_button(hud.weather_buttons[1])
	check(weather.snowing and paused and weather.coverage==0., "choose snow while paused")
	await click_button(hud.weather_buttons[2])
	check(weather.coverage==1. and hud.depth_bar.value==1., "fill yard from weather panel")
	await capture("pause_snow")
	await click_button(hud.weather_buttons[0])
	check(not weather.snowing and weather.coverage==1., "choose sunny while paused")
	var pos: Vector3=player.position
	Input.action_press("walk_forward")
	await frames(16)
	Input.action_release("walk_forward")
	check(pos.is_equal_approx(player.position),"pause freezes movement")
	hud.menu.get_child(1).pressed.emit()
	await frames()
	check(hud.settings.visible and not hud.menu.visible,"settings button")
	await capture("options")
	hud.settings.get_child(1).value=89.0
	hud.settings.get_child(3).value=13.0
	await frames()
	check(is_equal_approx(player.eye.fov,89.0),"FOV control")
	check(is_equal_approx(player.sensitivity,.00273),"mouse sensitivity control")
	await key(KEY_ESCAPE)
	check(paused and hud.menu.visible and not hud.settings.visible,"back from settings")
	hud.menu.get_child(0).pressed.emit()
	await frames()
	check(not paused and hud.reticle.visible and not hud.overlay.visible,"resume button")
	await key(KEY_F6)
	check(weather.snowing and hud.weather_notice.visible, "F6 and notification")
	await capture("snow_notice")
	await key(KEY_F7)
	check(weather.snowing and weather.coverage==1., "F7 deep snow")
	await key(KEY_F11)
	await frames(18)
	check(hud.fullscreen and (not graphical or DisplayServer.window_get_mode()==DisplayServer.WINDOW_MODE_FULLSCREEN),"F11 fullscreen")
	await key(KEY_F11)
	await frames(16)
	check(not hud.fullscreen and (not graphical or DisplayServer.window_get_mode()==DisplayServer.WINDOW_MODE_WINDOWED),"F11 restore")
	await key(KEY_ESCAPE)
	print("UI RESULT ", "PASS" if failures==0 else "FAIL"," graphical=",graphical)
	if failures==0:
		hud.menu.get_child(2).pressed.emit()
	else:
		quit(1)
