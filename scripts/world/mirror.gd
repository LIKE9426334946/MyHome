extends Node
## Off-axis mirror rendering. A camera behind the plane sees only the part
## visible through the frame. Distant or back-facing mirrors use the PBR fallback.
const MATERIAL = preload("res://scripts/world/mirror.gdshader")
var surface: MeshInstance3D
var slot: int
var base: Material
var center: Vector3
var extent: Vector2
var reflection: ShaderMaterial
var panel: SubViewport
var lens: Camera3D
var last_frame := 0
var previous := Vector3.INF

func setup(item: MeshInstance3D, index: int, full_length: bool) -> void:
	surface=item
	surface.layers=2
	slot=index
	base=surface.get_surface_override_material(index)
	center=Vector3(0,1.19,.073) if full_length else Vector3(0,1.659,-.206)
	extent=Vector2(.753,2.141) if full_length else Vector2(.965,.965)

func _prepare() -> void:
	panel=SubViewport.new()
	panel.size=Vector2i(roundi(704*extent.x/extent.y),704)
	panel.render_target_update_mode=SubViewport.UPDATE_DISABLED
	panel.gui_disable_input=true
	panel.positional_shadow_atlas_size=1024
	add_child(panel)
	lens=Camera3D.new()
	lens.cull_mask=1
	lens.keep_aspect=Camera3D.KEEP_HEIGHT
	panel.add_child(lens)
	var env:=surface.get_world_3d().environment
	if env:
		lens.environment=env.duplicate()
		lens.environment.sdfgi_enabled=false
		lens.environment.ssao_enabled=false
		lens.environment.ambient_light_energy=.22
		lens.environment.tonemap_exposure=.82
	reflection=ShaderMaterial.new()
	reflection.shader=MATERIAL
	reflection.set_shader_parameter("extent",extent)
	reflection.set_shader_parameter("center",Vector2(center.x,center.y))
	reflection.set_shader_parameter("reflected",panel.get_texture())

func _process(_delta: float) -> void:
	var camera:=get_viewport().get_camera_3d()
	if not camera or not surface:
		return
	var p:=surface.to_local(camera.global_position)-center
	var distance:=p.length()
	var facing:=(camera.global_position-surface.to_global(center)).dot(camera.global_basis.z)
	if distance>3.7 or p.z<.07 or facing<distance*.28 or absf(p.y)>1.89:
		if previous.is_finite():
			surface.set_surface_override_material(slot,base)
			previous=Vector3.INF
		return
	var now:=Time.get_ticks_msec()
	if previous.is_finite() and now-last_frame<34:
		return
	if previous.is_finite() and previous.distance_to(p)<.001 and now-last_frame<214:
		return
	if not panel:
		_prepare()
	if not previous.is_finite():
		surface.set_surface_override_material(slot,reflection)
	last_frame=now
	previous=p
	# Share weather changes without enabling expensive GI in the reflection.
	var outside := surface.get_world_3d().environment
	if lens.environment and outside:
		lens.environment.fog_mode = outside.fog_mode
		lens.environment.fog_density = outside.fog_density
		lens.environment.fog_depth_begin = outside.fog_depth_begin
		lens.environment.fog_depth_end = outside.fog_depth_end
		lens.environment.fog_depth_curve = outside.fog_depth_curve
		lens.environment.fog_light_color = outside.fog_light_color
		lens.environment.fog_sky_affect = outside.fog_sky_affect
	lens.global_position=surface.to_global(center+Vector3(p.x,p.y,-p.z))
	lens.global_basis=surface.global_basis.rotated(Vector3.UP,PI)
	var near_clip:=p.z+.015
	lens.set_frustum(extent.y*near_clip/p.z,Vector2(p.x,-p.y)*near_clip/p.z,near_clip,70)
	panel.render_target_update_mode=SubViewport.UPDATE_ONCE
