extends CanvasLayer
## Minimal HUD. The pause layer stays interactive when simulation is stopped.
const INK := Color("183632")
const MUTED := Color("65746c")
const PAPER := Color("faf6ed")
const ACCENT := Color("fac48a")
const UI_FONT := ["Microsoft YaHei UI","Microsoft YaHei","Noto Sans CJK SC","SimHei"]
var player
var focus
var sky_node
var overlay: ColorRect
var reticle: Panel
var prompt: PanelContainer
var prompt_label: Label
var detail: Label
var menu: VBoxContainer
var settings: VBoxContainer
var full_check: CheckButton
var font := SystemFont.new()
var settings_open := false
var show_stats := false
var fullscreen := false
var test_mode := false
var prefs := ConfigFile.new()

func _box(color: Color, radius := 12, padding := 0) -> StyleBoxFlat:
	var style := StyleBoxFlat.new()
	style.bg_color = color
	style.set_corner_radius_all(radius)
	style.set_content_margin_all(padding)
	return style

func _label(text_value: String, size: int, color := INK) -> Label:
	var l := Label.new()
	l.text = text_value
	l.add_theme_font_override("font",font)
	l.add_theme_font_size_override("font_size",size)
	l.add_theme_color_override("font_color",color)
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	return l

func _button(caption: String, action: Callable, primary := false) -> Button:
	var b := Button.new()
	b.text = caption
	b.custom_minimum_size = Vector2(0,53)
	b.add_theme_font_override("font",font)
	b.add_theme_font_size_override("font_size",20)
	b.add_theme_color_override("font_color",PAPER if primary else INK)
	b.add_theme_color_override("font_hover_color",PAPER if primary else INK)
	b.add_theme_color_override("font_pressed_color",INK)
	b.add_theme_color_override("font_focus_color",PAPER if primary else INK)
	b.add_theme_stylebox_override("normal",_box(INK if primary else Color("edece1"),10))
	b.add_theme_stylebox_override("hover",_box(Color("31574d") if primary else Color("e0e5d9"),10))
	b.add_theme_stylebox_override("pressed",_box(ACCENT,10))
	var outline := _box(Color.TRANSPARENT,10)
	outline.set_border_width_all(2)
	outline.border_color = Color("cf9965")
	b.add_theme_stylebox_override("focus",outline)
	b.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	b.pressed.connect(action)
	return b

func setup(viewer: CharacterBody3D, interactor: Node, climate: WorldEnvironment) -> void:
	player = viewer
	focus = interactor
	sky_node = climate
	process_mode = Node.PROCESS_MODE_ALWAYS
	font.font_names = PackedStringArray(UI_FONT)
	test_mode = DisplayServer.get_name()=="headless" or OS.get_cmdline_user_args().has("--qa") or OS.get_cmdline_user_args().has("--benchmark")
	if not test_mode:
		prefs.load("user://preferences.cfg")
	reticle = Panel.new()
	reticle.name = "Crosshair"
	add_child(reticle)
	reticle.set_anchors_preset(Control.PRESET_CENTER)
	reticle.offset_left = -3.5
	reticle.offset_right = 3.5
	reticle.offset_top = -3.5
	reticle.offset_bottom = 3.5
	var dot := _box(Color.WHITE,8)
	dot.set_border_width_all(1)
	dot.border_color = Color(0,0,0,.49)
	reticle.add_theme_stylebox_override("panel",dot)
	var anchor := CenterContainer.new()
	add_child(anchor)
	anchor.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	anchor.offset_top = 155
	prompt = PanelContainer.new()
	anchor.add_child(prompt)
	prompt.add_theme_stylebox_override("panel",_box(Color(.049,.091,.087,.85),14,10))
	var row := HBoxContainer.new()
	prompt.add_child(row)
	row.add_theme_constant_override("separation",12)
	var key := _label("E",17)
	key.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	key.custom_minimum_size = Vector2(31,30)
	key.add_theme_stylebox_override("normal",_box(PAPER,6))
	row.add_child(key)
	prompt_label = _label("",18,PAPER)
	row.add_child(prompt_label)
	prompt.visible = false
	detail = _label("",16,PAPER)
	add_child(detail)
	detail.position = Vector2(18,18)
	detail.add_theme_stylebox_override("normal",_box(Color(.04,.08,.07,.73),7,9))
	detail.visible = false
	_create_overlay()
	if not test_mode:
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED

func _create_overlay() -> void:
	overlay = ColorRect.new()
	add_child(overlay)
	overlay.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	overlay.color = Color(.049,.095,.087,.48)
	var center := CenterContainer.new()
	overlay.add_child(center)
	center.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var card := PanelContainer.new()
	center.add_child(card)
	card.custom_minimum_size.x = 408
	var bg := _box(PAPER,23,29)
	bg.shadow_color = Color(0,0,0,.23)
	bg.shadow_size = 30
	card.add_theme_stylebox_override("panel",bg)
	var column := VBoxContainer.new()
	card.add_child(column)
	column.add_theme_constant_override("separation",22)
	var brand := HBoxContainer.new()
	brand.add_theme_constant_override("separation",14)
	column.add_child(brand)
	var logo := TextureRect.new()
	logo.texture = preload("res://assets/home.svg")
	logo.custom_minimum_size = Vector2(56,56)
	logo.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	logo.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	brand.add_child(logo)
	var title := _label("MyHome",30)
	title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	brand.add_child(title)
	brand.add_child(_label("已暂停",16,MUTED))
	menu = VBoxContainer.new()
	column.add_child(menu)
	menu.add_theme_constant_override("separation",11)
	menu.add_child(_button("继续游戏",func(): pause(false),true))
	menu.add_child(_button("设置",func(): open_settings(true)))
	menu.add_child(_button("退出游戏",func(): get_tree().quit()))
	var tips := _label("WASD  移动    Shift  奔跑    Space  跳跃\nE  交互    F11  全屏    Esc  返回",15,MUTED)
	tips.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	tips.add_theme_constant_override("line_spacing",7)
	tips.custom_minimum_size.y = 66
	menu.add_child(tips)
	settings = VBoxContainer.new()
	settings.visible = false
	column.add_child(settings)
	settings.add_theme_constant_override("separation",13)
	_slider("视野角度","fov",60,100,75,func(v): player.eye.fov = v)
	_slider("鼠标灵敏度","sensitivity",1,20,10,func(v): player.sensitivity = v*.00021)
	_slider("渲染比例 %","scale",60,100,100,func(v): get_viewport().scaling_3d_scale = v/100.0)
	_toggle("全局光照","gi",true,func(v): sky_node.environment.sdfgi_enabled = v)
	_toggle("环境光遮蔽","ao",true,func(v): sky_node.environment.ssao_enabled = v)
	_toggle("显示帧率","stats",false,func(v): show_stats = v)
	full_check = _toggle("全屏  F11","fullscreen",false,_set_fullscreen)
	settings.add_child(_button("返回",func(): open_settings(false),true))
	overlay.visible = false

func _slider(caption: String, key: String, low: int, high: int, initial: int, action: Callable) -> void:
	var row := HBoxContainer.new()
	settings.add_child(row)
	var l := _label(caption,17)
	l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.add_child(l)
	var value := _label("",17,MUTED)
	row.add_child(value)
	var slider := HSlider.new()
	settings.add_child(slider)
	slider.min_value = low
	slider.max_value = high
	slider.step = 1
	slider.value = prefs.get_value("display",key,initial)
	for item in ["grabber_area","grabber_area_highlight"]:
		slider.add_theme_stylebox_override(item,_box(INK,3,3))
	slider.add_theme_stylebox_override("slider",_box(Color("dddacb"),3,3))
	var update := func(v):
		value.text = str(int(v))
		action.call(v)
		prefs.set_value("display",key,v)
	update.call(slider.value)
	slider.value_changed.connect(update)

func _toggle(caption: String,key: String,initial: bool,action: Callable) -> CheckButton:
	var row := HBoxContainer.new()
	settings.add_child(row)
	var l := _label(caption,17)
	l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.add_child(l)
	var toggle := CheckButton.new()
	toggle.button_pressed = prefs.get_value("display",key,initial)
	toggle.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	toggle.add_theme_color_override("icon_normal_color",INK)
	toggle.add_theme_color_override("icon_hover_color",MUTED)
	row.add_child(toggle)
	action.call(toggle.button_pressed)
	toggle.toggled.connect(func(on):
		action.call(on)
		prefs.set_value("display",key,on)
		_save()
	)
	return toggle

func _set_fullscreen(on: bool) -> void:
	fullscreen = on
	if DisplayServer.get_name()!="headless":
		DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_FULLSCREEN if on else DisplayServer.WINDOW_MODE_WINDOWED)

func _save() -> void:
	if not test_mode:
		prefs.save("user://preferences.cfg")

func open_settings(on: bool) -> void:
	settings_open = on
	menu.visible = not on
	settings.visible = on
	if not on:
		_save()

func pause(on: bool) -> void:
	open_settings(false)
	get_tree().paused = on
	overlay.visible = on
	reticle.visible = not on
	prompt.visible = false
	if not test_mode:
		Input.mouse_mode = Input.MOUSE_MODE_VISIBLE if on else Input.MOUSE_MODE_CAPTURED

func _input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo:
		if event.keycode == KEY_ESCAPE:
			if settings_open:
				open_settings(false)
			else:
				pause(not get_tree().paused)
			get_viewport().set_input_as_handled()
		elif event.keycode == KEY_F11:
			full_check.button_pressed = not fullscreen
			get_viewport().set_input_as_handled()
		elif event.keycode == KEY_F3:
			show_stats = not show_stats

func _process(_delta: float) -> void:
	if not focus:
		return
	prompt.visible = not get_tree().paused and not focus.prompt.is_empty()
	if prompt.visible:
		prompt_label.text = focus.prompt + " "
	detail.visible = show_stats
	if show_stats:
		detail.text = "%d FPS   ·   %d × %d" % [Engine.get_frames_per_second(),get_viewport().size.x,get_viewport().size.y]
