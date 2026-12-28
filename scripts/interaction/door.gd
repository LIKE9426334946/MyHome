extends RefCounted
## Reusable hinge. Keep the moving leaf solid and wait for obstructions to clear.
const DURATION = 0.62
var body: AnimatableBody3D
var width: float
var home_yaw: float
var sweep: float
var opened := false
var blocked := false
var fraction := 0.0

func _init(panel: AnimatableBody3D, config: Dictionary) -> void:
	body = panel
	width = config.width
	home_yaw = panel.rotation.y
	sweep = config.swing * deg_to_rad(90.0)

func toggle() -> void:
	opened = not opened
	blocked = false

func tick(delta: float, feet: Vector3) -> void:
	var next := move_toward(fraction, 1.0 if opened else 0.0, delta / DURATION)
	if is_equal_approx(next, fraction):
		return
	var theta := home_yaw + sweep*smoothstep(0.0,1.0,next)
	var local := feet-body.global_position
	if local.y > -1.75 and local.y < 2.27:
		var now := local.rotated(Vector3.UP, -body.rotation.y)
		var after := local.rotated(Vector3.UP, -theta)
		var gap := _gap(after)
		if gap < 0.334 and gap < _gap(now):
			blocked = true
			return
	blocked = false
	fraction = next
	body.rotation.y = theta

func _gap(p: Vector3) -> float:
	return Vector2(p.x-clampf(p.x,0.0,width),p.z).length()
