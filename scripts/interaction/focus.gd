extends Node
## Nearby handles or switches must be in view and reachable without crossing walls.
const Hinge = preload("res://scripts/interaction/door.gd")
const ROOMS = {"study":"书房","entry":"玄关","living":"客厅","dining":"餐厅","kitchen":"厨房",
	"washroom":"卫生间","stairs":"楼梯","bedroom":"主卧","ensuite":"主卫","cinema":"娱乐室","hall":"二楼起居厅"}
const DOORS = {"study":"书房门","entry":"入户门","washroom":"卫生间门","bedroom":"卧室门",
	"ensuite":"主卫门","cinema":"娱乐室门","terrace":"阳台门"}

var property
var player
var aim: Camera3D
var doors: Dictionary = {}
var focus := ""
var is_door := false
var prompt := ""

func setup(house: Node3D, viewer: CharacterBody3D) -> void:
	property = house
	player = viewer
	aim = player.get_node("Eye")
	for id in property.doors:
		var info: Dictionary = property.doors[id]
		doors[id] = Hinge.new(info.body,info.config)

func _physics_process(delta: float) -> void:
	if not player:
		return
	for door in doors.values():
		door.tick(delta,player.global_position)
	refresh()
	if player.enabled and Input.is_action_just_pressed("interact"):
		use()

func use() -> void:
	if focus.is_empty():
		return
	if is_door:
		doors[focus].toggle()
	else:
		property.circuits.toggle(focus)
	refresh()

func refresh() -> void:
	focus = ""
	prompt = ""
	is_door = false
	var best := -1.0
	for key in doors:
		var door = doors[key]
		if door.body.global_position.distance_squared_to(player.global_position) > 10.24:
			continue
		for x in [door.width*.49,door.width-.097]:
			var p: Vector3 = door.body.to_global(Vector3(x,1.354,0))
			var value := _score(p,door.body,0.735)
			if value > best:
				best = value
				focus = key
				is_door = true
	for item in property.switches:
		var p: Vector3 = item.body.to_global(Vector3(0,0,.04))
		var value := _score(p,null,.92)
		if value >= 0.0 and value+.02 > best:
			best = value+.02
			focus = item.zone
			is_door = false
	for item in property.fixtures:
		var p: Vector3 = item.body.to_global(item.offset)
		var value := _score(p,item.body,.962)
		if value>best:
			best = value
			focus = item.zone
			is_door = false
	if focus.is_empty():
		return
	if is_door:
		var door = doors[focus]
		prompt = ("关闭" if door.opened else "打开") + DOORS.get(focus,"房门")
		if door.blocked:
			prompt = "请让开门扇  ·  " + prompt
	else:
		prompt = ("关闭" if property.circuits.states[focus] else "打开") + ROOMS.get(focus,"") + "灯"

func _score(point: Vector3, target: Node3D, threshold: float) -> float:
	var dir := point-aim.global_position
	var d := dir.length()
	if d > 2.27 or d < .03:
		return -1.0
	var facing := dir.dot(-aim.global_basis.z)/d
	if facing < threshold - (0.17 if d<.86 else 0.0):
		return -1.0
	var ray := PhysicsRayQueryParameters3D.create(aim.global_position,point,1)
	var result := aim.get_world_3d().direct_space_state.intersect_ray(ray)
	if not result.is_empty() and result.collider != target:
		return -1.0
	return facing - d*.083
