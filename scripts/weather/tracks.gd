extends Node2D
## A small, fixed-size stamp atlas. Alpha is compressed snow, not a screen decal.
## Its viewport redraws only at a footfall or when recent tracks need to fade.
const SOLE := preload("res://assets/textures/winter_sole.png")
const RESOLUTION := 2048
const MAX_MARKS := 128
const FILL_SECONDS := 48.0
const STRIDE := .651

var canvas: SubViewport
var field: Image
var metres: float
var walker: CharacterBody3D
var marks: Array[Dictionary] = []
var last := Vector3.INF
var distance := 0.0
var side := 1.0
var time := 0.0
var next_fade := 0.0

func setup(parent: Node, player: CharacterBody3D, extent: float, map: Image) -> void:
	walker = player
	metres = extent
	field = map
	canvas = SubViewport.new()
	canvas.name = "Tracks"
	canvas.size = Vector2i(RESOLUTION, RESOLUTION)
	canvas.disable_3d = true
	canvas.transparent_bg = true
	canvas.gui_disable_input = true
	canvas.render_target_update_mode = SubViewport.UPDATE_ONCE
	parent.add_child(canvas)
	canvas.add_child(self)

func _refresh() -> void:
	queue_redraw()
	canvas.render_target_update_mode = SubViewport.UPDATE_ONCE

func clear() -> void:
	if not marks.is_empty():
		marks.clear()
		_refresh()
	distance = 0.
	last = Vector3.INF
	time = 0.
	next_fade = 0.

func _draw() -> void:
	var pixels := RESOLUTION / metres
	for m in marks:
		var pressure := 1.0 - smoothstep(2., FILL_SECONDS, time - float(m.at))
		draw_set_transform(m.center, m.angle, Vector2(m.side, 1.0) * pixels)
		draw_texture_rect(SOLE, Rect2(-.087, -.174, .174, .348), false, Color(1,1,1,pressure))

func update_tracks(delta: float, coverage: float, falling: bool) -> void:
	if coverage <= .001:
		clear()
		return
	# Snow continues to settle in old tracks even after the depth limit.
	if falling:
		time += delta
	if not marks.is_empty() and time > next_fade:
		while not marks.is_empty() and time - float(marks.front().at) > FILL_SECONDS:
			marks.pop_front()
		next_fade = time + .4
		_refresh()
	var p := walker.global_position
	var motion := Vector2(p.x-last.x, p.z-last.z)
	last = p
	if not walker.is_on_floor() or p.y > .21 or motion.length_squared() > .42:
		distance = 0.
		return
	distance += motion.length()
	if distance < STRIDE or motion.length_squared() < .000001:
		return
	distance -= STRIDE
	var direction := motion.normalized()
	var across := Vector2(-direction.y, direction.x)
	var center := Vector2(p.x,p.z) + across * .096 * side - direction*distance
	var uv := center / metres + Vector2(.5,.5)
	if not Rect2(0,0,1,1).has_point(uv):
		return
	var snow := field.get_pixelv(Vector2i(uv * Vector2(field.get_size())))
	if snow.r <= .05 or coverage < snow.b + .009:
		return
	marks.append({"center":uv*RESOLUTION, "angle":direction.angle()+PI*.5+side*.07,
		"side":side, "at":time})
	if marks.size() > MAX_MARKS:
		marks.pop_front()
	side *= -1.
	_refresh()
