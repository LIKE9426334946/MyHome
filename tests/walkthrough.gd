extends SceneTree
## End-to-end test. No repositioning, ghost mode or navigation shortcuts.
## Run after importing assets. Use --headless --fixed-fps 60 --script res://tests/walkthrough.gd -- --qa
var home
var player
var focus
var ticks := 0
var checks := 0
var length_m := 0.0
var failed := false
var min_y := 99.0
var max_y := -99.0
var previous: Vector3
var rooms := []
var switched := {}
var opened := {}

func _initialize() -> void:
	call_deferred("_begin")

func _begin() -> void:
	home = load("res://scenes/home.tscn").instantiate()
	root.add_child(home)
	current_scene=home
	player=home.get_node("Player")
	focus=home.get_node("Focus")
	previous = player.position
	physics_frame.connect(_measure)
	await ticks_wait(10)
	if "--snow-full" in OS.get_cmdline_user_args():
		check(home.get_node("Weather").coverage == 1., "winter route starts in full snow")
	check(player.is_on_floor(), "spawn grounded")
	check(abs(player.global_position.y)<.02,"ground level")
	check(is_equal_approx(player.eye.fov,75.0),"75 degree FOV")
	check(is_equal_approx(player.eye.position.y,1.65),"eye at 1.65 m")
	check(is_equal_approx(player.get_node("Capsule").shape.height,1.75),"capsule 1.75 m")
	await visit(.12,-3.91,"foyer")
	await light("entry")
	await look(.17,-5.3,1.2)
	await push_against("closed front door",.17,-5.3,.317)
	await go(.17,-3.973)
	await door("entry",true)
	await visit(.17,-7.63,"garden")
	await go(.17,-3.93)
	await door("entry",false)
	await visit(-3.97,-4.357,"living")
	await push_against("window",-3.97,-5.2,.285)
	await go(-5.098,-4.398)
	await light("living")
	await go(-5.351,-2.753)
	await push_against("sofa",-3.972,-2.751,.386)
	await go(-5.379,-1.714)
	await push_against("coffee table",-4.341,-1.714,.724)
	await go(-5.335,.266)
	await visit(-4.418,1.37,"dining")
	await go(-1.354,1.37)
	await go(-1.225,3.916)
	await light("dining")
	await visit(1.341,3.946,"kitchen")
	await push_against("island",1.341,2.861,.834)
	await go(3.739,3.957)
	await go(5.328,3.852)
	await go(5.404,-.469)
	await light("kitchen")
	await door("washroom",true)
	await visit(5.432,-2.947,"washroom")
	await light("washroom")
	await go(5.319,-3.299)
	await go(4.537,-3.268)
	await visit(4.531,-4.383,"ground floor shower")
	await go(4.532,-3.258)
	await go(5.385,-3.223)
	await go(5.409,-.321)
	await door("washroom",false)
	await go(5.134,1.909)
	await go(4.357,1.755)
	await go(1.476,1.752)
	await go(.472,1.402)
	await go(.174,-4.344)
	await go(2.918,-4.191)
	await light("stairs")
	await stairs(true)
	await visit(2.923,2.918,"upper hall")
	await go(2.25,4.048)
	await door("terrace",true)
	await visit(2.256,6.562,"balcony")
	await push_against("glass balustrade",2.25,7.6,.30)
	await go(2.256,4.014)
	await door("terrace",false)
	await go(4.532,2.946)
	await light("hall")
	await go(5.351,2.807)
	await door("cinema",true)
	await visit(5.353,.521,"cinema")
	await light("cinema")
	await go(5.024,-.201)
	await visit(5.085,-2.683,"gaming desk")
	await go(5.057,.429)
	await go(5.354,1.035)
	await go(5.352,2.897)
	await door("cinema",false)
	await go(.224,2.646)
	await door("study",true)
	await visit(-2.215,2.719,"study")
	await light("study")
	await go(-3.339,2.674)
	await go(-5.791,2.757)
	await look(-5.37,4.572,1.189)
	check(focus.focus=="study" and not focus.is_door,"desk lamp in focus")
	await action()
	check(not focus.property.circuits.states.study,"desk lamp switches circuit off")
	await action()
	check(focus.property.circuits.states.study,"desk lamp switches circuit on")
	await go(-3.416,2.578)
	await go(-3.237,3.632)
	await go(-3.383,2.417)
	await visit(-5.364,2.515,"library")
	await go(-2.158,2.666)
	await go(.342,2.667)
	await door("study",false)
	await go(.318,-.453)
	await door("bedroom",true)
	await visit(-2.051,-.428,"master bedroom")
	await light("bedroom")
	await go(-3.058,-.476)
	await go(-3.033,-3.112)
	await go(-2.182,-3.068)
	await door("ensuite",true)
	await visit(.182,-2.978,"ensuite")
	await light("ensuite")
	await go(-.446,-3.118)
	await visit(-.44,-4.407,"ensuite shower")
	await go(-.432,-3.149)
	await go(-2.718,-3.056)
	await door("ensuite",false)
	await go(-2.975,-3.049)
	await go(-2.951,-.453)
	await go(.164,-.421)
	await door("bedroom",false)
	await go(.317,2.528)
	await go(2.888,2.278)
	await stairs(false)
	await go(2.894,-4.384)
	await go(.131,-4.101)
	await go(.061,-2.446,true)
	Input.action_press("jump")
	await ticks_wait(1)
	Input.action_release("jump")
	await ticks_wait(14)
	check(player.position.y>.46,"jump clears 46 cm")
	await ticks_wait(40)
	check(player.is_on_floor() and abs(player.position.y)<.02,"landing on first floor")
	check(opened.size()==focus.doors.size(),"all doors operated")
	check(switched.size()==home.get_node("Property/Lighting").states.size(),"all circuits operated")
	check(min_y>-.17 and max_y<3.29,"no floor fall-through")
	var saved: Dictionary=home.snapshot()
	if "--snow-full" in OS.get_cmdline_user_args():
		check(saved.weather.snowing and saved.weather.coverage == 1., "full snow maintained through route")
	check(saved.doors.values().count(false)==7,"all seven doors closed at end")
	print("ROUTE ",rooms)
	print("RESULT ", "FAIL" if failed else "PASS","  checks=",checks,"  distance_m=",snapped(length_m,.01),
		"  ticks=",ticks,"  switches=",switched.size(),"  doors=",opened.size())
	quit(1 if failed else 0)

func _measure() -> void:
	ticks+=1
	min_y=minf(min_y,player.position.y)
	max_y=maxf(max_y,player.position.y)
	var distance: float=player.position.distance_to(previous)
	length_m+=distance
	if distance>.285:
		check(false,"discontinuous jump in position")
	previous=player.position
	if ticks>14000:
		fail("test timeout")

func ticks_wait(n: int) -> void:
	for i in n:
		await physics_frame

func fail(message: String) -> void:
	if failed:return
	failed = true
	push_error("FAIL at tick %d  %s  position %s  velocity %s  focus %s" % [ticks,message,player.position,player.velocity,focus.focus])
	quit(1)

func check(ok: bool, message: String) -> void:
	checks+=1
	if not ok:
		fail(message)

func look(x: float, y: float, h: float) -> void:
	var target := Vector3(x,player.position.y+h,-y)
	player.look_at(Vector3(target.x,player.position.y,target.z))
	var v: Vector3 = target-player.eye.global_position
	player.eye.rotation.x = atan2(v.y,Vector2(v.x,v.z).length())
	await ticks_wait(3)

func go(x: float,y: float,running := false) -> void:
	var target:=Vector2(x,-y)
	var start:=ticks
	if running:Input.action_press("sprint")
	Input.action_press("walk_forward")
	while true:
		var delta: Vector2=target-Vector2(player.position.x,player.position.z)
		var dist:=delta.length()
		var speed:= Vector2(player.velocity.x,player.velocity.z).length()
		if dist<=maxf(.038,speed*speed/46.0):
			break
		player.rotation.y=atan2(-delta.x,-delta.y)
		player.eye.rotation.x = -.082
		if ticks-start>230:
			for k in player.get_slide_collision_count():
				print("BLOCKER ",player.get_slide_collision(k).get_collider().name)
			fail("cannot reach "+str(target))
			break
		await physics_frame
	Input.action_release("walk_forward")
	Input.action_release("sprint")
	await ticks_wait(16)
	var error:=target.distance_to(Vector2(player.position.x,player.position.z))
	check(error<.213,"arrival "+str(target)+" error "+str(error))

func visit(x: float,y: float,label: String) -> void:
	await go(x,y)
	check(player.is_on_floor(),label+" grounded")
	rooms.append(label)
	print("ENTER ",label," ",player.position)

func push_against(label: String,x: float,y: float,expected: float) -> void:
	await look(x,y,1.22)
	var start: Vector3=player.position
	Input.action_press("walk_forward")
	await ticks_wait(32)
	Input.action_release("walk_forward")
	await ticks_wait(12)
	var d:=Vector2(x,-y).distance_to(Vector2(player.position.x,player.position.z))
	check(absf(d-expected)<.08 and player.position.distance_to(start)<1.394,label+" stops capsule at expected surface, gap "+str(d))
	print("COLLISION ",label," stopped at ",player.position)

func action() -> void:
	Input.action_press("interact")
	await ticks_wait(2)
	Input.action_release("interact")
	await ticks_wait(3)

func door(id: String,state: bool) -> void:
	var leaf=focus.doors[id]
	var p: Vector3=leaf.body.to_global(Vector3(.67*leaf.width,1.27,0))
	await look(p.x,-p.z,1.25)
	check(focus.focus==id and focus.is_door,id+" door in focus")
	await action()
	await ticks_wait(44)
	if id=="ensuite" and state:
		check(leaf.blocked and leaf.fraction<1,"door waits for player clearance")
		await go(-2.738,-3.063)
		await ticks_wait(40)
		check(not leaf.blocked,"door resumes after obstruction")
	check(leaf.opened==state and is_equal_approx(leaf.fraction,1.0 if state else 0.0),id+" hinge sweep")
	opened[id]=true
	print("DOOR ",id," ",state)

func light(zone: String) -> void:
	var best:=INF
	var p:=Vector3.ZERO
	for item in focus.property.switches:
		if item.zone==zone:
			var d: float=item.body.global_position.distance_to(player.eye.global_position)
			if d<best:
				best=d
				p=item.body.global_position
	await look(p.x,-p.z,p.y-player.position.y)
	check(focus.focus==zone and not focus.is_door,"switch in focus "+zone)
	for state in [false,true]:
		await action()
		check(focus.property.circuits.states[zone]==state,"switch "+zone+" state "+str(state))
		for node in focus.property.circuits.groups[zone]:
			if node is Light3D:check(node.visible==state,zone+" emitted light")
	switched[zone]=true
	print("SWITCH ",zone)

func stairs(up: bool) -> void:
	var begin:=ticks
	var wrong:=0
	var air:=0
	var largest:=0.0
	var direction:=1.0 if up else -1.0
	player.rotation.y = 0 if up else PI
	var z_end:= -2.26 if up else 4.13
	Input.action_press("walk_forward")
	while (player.position.z-z_end)*direction>0:
		var prev: float=player.position.y
		await physics_frame
		var step: float=direction*(player.position.y-prev)
		if step<-.013:wrong+=1
		if not player.is_on_floor():air+=1
		largest=maxf(largest,absf(step))
		if ticks-begin>246:
			for k in player.get_slide_collision_count():
				print("BLOCKER ",player.get_slide_collision(k).get_collider().name)
			fail("stuck on stairs")
			break
	Input.action_release("walk_forward")
	await ticks_wait(15)
	print("STAIRS up=",up," end=",player.position," max_step=",largest," reverse=",wrong," air_ticks=",air)
	check(absf(player.position.y-(3.2 if up else 0.0))<.026,"stairs complete")
	check(wrong<3 and air<5 and largest<.232,"continuous stairs")
