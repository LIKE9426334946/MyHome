extends CharacterBody3D
## Feet are the root. Eye offset and capsule height never depend on render scale.
const WALK_SPEED := 3.0
const RUN_SPEED := 5.0
const JUMP_SPEED := 4.38
const GRAVITY := 14.2
const STEP := 0.219
const MAX_PITCH := deg_to_rad(86.5)
@onready var eye: Camera3D = $Eye
var sensitivity := 0.0021
var enabled := true
var camera_offset := 0.0

func _ready() -> void:
	floor_max_angle = deg_to_rad(46)
	floor_snap_length = 0.265
	floor_constant_speed = true
	floor_stop_on_slope = true
	safe_margin = 0.002
	for pair in [["walk_forward",KEY_W],["walk_back",KEY_S],["walk_left",KEY_A],
			["walk_right",KEY_D],["sprint",KEY_SHIFT],["jump",KEY_SPACE],["interact",KEY_E]]:
		if not InputMap.has_action(pair[0]):
			InputMap.add_action(pair[0])
			var key := InputEventKey.new()
			key.physical_keycode = pair[1]
			InputMap.action_add_event(pair[0],key)

func _unhandled_input(event: InputEvent) -> void:
	if not enabled or Input.mouse_mode != Input.MOUSE_MODE_CAPTURED:
		return
	if event is InputEventMouseMotion:
		rotate_y(-event.screen_relative.x * sensitivity)
		eye.rotation.x = clampf(eye.rotation.x - event.screen_relative.y * sensitivity, -MAX_PITCH, MAX_PITCH)

func _physics_process(delta: float) -> void:
	if enabled:
		var axis := Input.get_vector("walk_left","walk_right","walk_forward","walk_back")
		var wish := global_basis * Vector3(axis.x, 0, axis.y)
		walk(wish, Input.is_action_pressed("sprint"), Input.is_action_just_pressed("jump"), delta)
	eye.position.y = 1.65 + camera_offset
	camera_offset = move_toward(camera_offset, 0.0, delta * 1.5)

func walk(wish: Vector3, running: bool, jump: bool, delta: float) -> void:
	var target := wish.limit_length() * (RUN_SPEED if running else WALK_SPEED)
	var horizontal := Vector3(velocity.x,0,velocity.z)
	var acceleration := 23.0 if is_on_floor() else 6.5
	horizontal = horizontal.move_toward(target,acceleration*delta)
	velocity.x = horizontal.x
	velocity.z = horizontal.z
	if is_on_floor():
		velocity.y = JUMP_SPEED if jump else -0.16
		if not jump and horizontal.length_squared() > 0.02:
			_step_up(horizontal*delta)
	else:
		velocity.y -= GRAVITY * delta
	var before := position.y
	var grounded := is_on_floor()
	move_and_slide()
	if grounded and is_on_floor() and not jump:
		var drop := before-position.y
		if drop > 0.084:
			camera_offset = clampf(camera_offset+drop,-STEP,STEP)

func _step_up(motion: Vector3) -> void:
	# Only short thresholds use this path. The stairs use one constant-slope collider.
	var hit := KinematicCollision3D.new()
	var reach := motion.normalized() * maxf(motion.length(),0.085)
	if not test_move(global_transform, reach, hit) or hit.get_normal().y > 0.694:
		return
	if test_move(global_transform, Vector3.UP*STEP):
		return
	var raised := global_transform.translated(Vector3.UP*STEP)
	if test_move(raised,reach):
		return
	var down := KinematicCollision3D.new()
	if not test_move(raised.translated(reach),Vector3.DOWN*(STEP+0.02),down):
		return
	if down.get_normal().y < 0.694:
		return
	var lift := STEP + down.get_travel().y
	if lift > 0.004:
		var travel := move_and_collide(Vector3.UP*lift)
		camera_offset = maxf(-STEP,camera_offset - lift + (travel.get_remainder().y if travel else 0.0))
