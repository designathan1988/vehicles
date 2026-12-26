extends Node3D
## One vehicle at a time: doors open, lamps light, people get in and out. Drag turns the camera, the wheel comes closer.
## Keys: O opens all, L next lamps, N night, R rain, D dirt, C next colour, 1 to 5 level, E someone gets in, X gets out, Tab next vehicle.
## Started with "-- --shots FOLDER" it takes its pictures and ends; "--fleet" with it: two pictures of every vehicle,
## or of those named after "--only", with commas between.

const SETS: Array[int] = [4, 5, 15, 28, 100, 128 + 8 + 512, 0]

var library: VehicleLibrary
var view: VehicleView
var people: Array[VehicleDemoPerson] = []
var world: WorldEnvironment
var camera: Camera3D
var current: int = 0
var size: Vector3 = Vector3(1.7, 1.5, 4.0)
var yaw: float = 0.65
var pitch: float = 0.18
var reach: float = 7.0
var wet: float = 0.0
var dirt: float = 0.0
var clock: float = 0.0
var opened: float = 0.0
var opening: float = 0.0
var lamp_set: int = 0
var guided: bool = false
var note: Label

var _folder: String = ""


func _ready() -> void:
	var own: Script = get_script()
	_folder = own.resource_path.get_base_dir()
	library = VehicleLibrary.new()
	world = VehicleDemoStage.build(self, _folder)
	camera = Camera3D.new()
	camera.fov = 32.0
	camera.near = 0.05
	add_child(camera)
	_show(0)
	note = Label.new()
	note.position = Vector2(20.0, 16.0)
	note.add_theme_font_size_override(&"font_size", 17)
	add_child(note)
	_write_note()
	var arguments: PackedStringArray = OS.get_cmdline_user_args()
	var at: int = arguments.find("--shots")
	if at >= 0 and at + 1 < arguments.size():
		guided = true
		if arguments.has("--fleet"):
			_fleet_pictures(arguments[at + 1])
		elif arguments.has("--street"):
			_street_picture(arguments[at + 1])
		else:
			_take_pictures(arguments[at + 1])


func _process(delta: float) -> void:
	if guided:
		return
	clock += delta
	opened = move_toward(opened, opening, delta / 1.2)
	_open_all(smoothstep(0.0, 1.0, opened))
	view.weather(wet, dirt, (1.0 - cos(clock * TAU / 1.4)) * 0.5 if wet > 0.0 else -1.0)
	view.spin(clock * 9.0)
	for person: VehicleDemoPerson in people:
		if person.clip == null:
			continue
		person.step(delta)
		if person.clock > person.length and person.entering:
			person.sit()
	_aim()


func _unhandled_input(event: InputEvent) -> void:
	var drag: InputEventMouseMotion = event as InputEventMouseMotion
	if drag != null and drag.button_mask & MOUSE_BUTTON_MASK_LEFT:
		yaw -= drag.relative.x * 0.006
		pitch = clampf(pitch + drag.relative.y * 0.005, -0.05, 1.45)
	var button: InputEventMouseButton = event as InputEventMouseButton
	if button != null and button.pressed:
		if button.button_index == MOUSE_BUTTON_WHEEL_UP:
			reach = maxf(1.2, reach * 0.9)
		elif button.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			reach = minf(900.0, reach * 1.1)
	var key: InputEventKey = event as InputEventKey
	if key == null or not key.pressed or key.echo:
		return
	match key.keycode:
		KEY_O:
			opening = 1.0 - roundf(opening)
		KEY_L:
			lamp_set = (lamp_set + 1) % SETS.size()
			view.lamps(SETS[lamp_set])
		KEY_N:
			var sun: DirectionalLight3D = get_node(^"Sun") as DirectionalLight3D
			VehicleDemoStage.dim(world, sun)
		KEY_R:
			wet = 1.0 - wet
		KEY_D:
			dirt = 0.0 if dirt > 0.5 else 0.9
		KEY_C:
			var look: VehicleAppearance = VehicleAppearance.from_seed(library, randi() % 9999, view.look.model)
			view.look = look
			view.refresh()
		KEY_E:
			_board("enter")
		KEY_X:
			_board("exit")
		KEY_TAB:
			_show((current + 1) % library.ids.size())
		KEY_1, KEY_2, KEY_3, KEY_4, KEY_5:
			view.set_level(key.keycode - KEY_1)
	_write_note()


## Puts one vehicle on the stage and lets go of the one before.
func _show(index: int) -> void:
	current = index
	for person: VehicleDemoPerson in people:
		person.queue_free()
	people.clear()
	if view != null:
		view.release()
		view.queue_free()
	view = VehicleView.new()
	add_child(view)
	var look: VehicleAppearance = VehicleAppearance.from_seed(library, index + 1, library.ids[index])
	if index == 0:
		look.set_paint({ "color": [0.300, 0.012, 0.012], "flake": 0.55 })
	look.dirt = 0.0
	view.setup(library, look)
	view.real_lamps = true
	view.lamps(SETS[lamp_set])
	var box: AABB = AABB()
	for piece: VehicleLibrary.Piece in library.model(look.model, 0).pieces:
		var own: AABB = piece.mesh.get_aabb()
		own.position += piece.origin
		box = own if box.size == Vector3.ZERO else box.merge(own)
	size = box.size
	reach = size.length() * 1.55
	camera.far = maxf(4000.0, reach * 6.0)


func _write_note() -> void:
	var entry: Dictionary = library.entry(view.look.model)
	var model: VehicleLibrary.Model = library.model(view.look.model, view.level)
	note.text = "%s %s   level %s   %d triangles, %d draws\nO open  L lamps  N night  R rain  D dirt  C colour  1-5 level  E get in  X get out" % [entry.get("brand", ""), entry.get("name", ""), VehicleLibrary.LEVELS[view.level], model.triangles, model.draws]


func _aim() -> void:
	var middle: Vector3 = Vector3(0.0, size.y * 0.45, 0.0)
	camera.position = middle + Vector3(sin(yaw) * cos(pitch), sin(pitch), cos(yaw) * cos(pitch)) * reach
	camera.look_at(middle)


func _open_all(share: float) -> void:
	var parts: Dictionary[StringName, Dictionary] = library.parts(view.look.model)
	for part: StringName in parts:
		var text: String = String(part)
		if str(parts[part]["moves"]) in ["hinge", "slide"] and not parts[part].has("apart") and not (text.begins_with("wiper") or text.begins_with("needle") or text.begins_with("glass")):
			if people.is_empty() or people[0].clip == null:
				view.open(part, share)


func _seat(seat: StringName, who: String, cloth: Color) -> void:
	var person: VehicleDemoPerson = VehicleDemoPerson.new()
	add_child(person)
	person.setup(view, seat, who, library.boarding(view.look.model), cloth)
	people.append(person)


func _board(way: String) -> void:
	if people.is_empty():
		_seat(&"driver", "m", Color(0.15, 0.25, 0.40))
	people[0].board(way)


func _shot(file: String, eye: Vector3, at: Vector3, fov: float = 32.0) -> void:
	camera.fov = fov
	camera.position = eye
	camera.look_at(at)
	for k: int in 4:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	var picture: Image = get_viewport().get_texture().get_image()
	if picture.save_png(file) == OK:
		print("picture ", file)


## Front and rear of every vehicle, the rear with all open.
func _fleet_pictures(into: String) -> void:
	note.visible = false
	var arguments: PackedStringArray = OS.get_cmdline_user_args()
	var only: PackedStringArray = arguments[arguments.find("--only") + 1].split(",") if arguments.has("--only") else PackedStringArray()
	for k: int in library.ids.size():
		if not only.is_empty() and not only.has(String(library.ids[k])):
			continue
		_show(k)
		view.lamps(1 + 4 + 8)
		var middle: Vector3 = Vector3(0.0, size.y * 0.45, 0.0)
		var lean: float = minf(1.0, size.x * 2.6 / size.z) * 0.9 + 0.12
		var away: float = size.length() * 1.5
		await _shot(into.path_join("%s_front.png" % library.ids[k]), middle + Vector3(0.62, 0.14, lean).normalized() * away, middle)
		_open_all(1.0)
		await _shot(into.path_join("%s_open.png" % library.ids[k]), middle + Vector3(0.62, 0.22, -lean).normalized() * away * 1.1, middle)
	print("pictures done")
	get_tree().quit()


## Sixty at the near level, in one crowd, by day and by night.
func _street_picture(into: String) -> void:
	note.visible = false
	view.visible = false
	var crowd: VehicleCrowd = VehicleCrowd.new()
	add_child(crowd)
	crowd.setup(library, library.ids[0], 1, 60)
	for k: int in 2:
		if k == 1:
			var sun: DirectionalLight3D = get_node(^"Sun") as DirectionalLight3D
			VehicleDemoStage.dim(world, sun)
		for n: int in 60:
			var lane: int = n % 6
			var row: int = floori(n / 6.0)
			var away: bool = lane >= 3
			var x: float = [-10.6, -7.2, -3.6, 0.2, 3.8, 7.2][lane]
			var z: float = 9.0 - row * 6.8 - fposmod(lane * 3.7, 3.1)
			var lit: int = VehicleView.Lamp.DRL if k == 0 else VehicleView.Lamp.LOW + VehicleView.Lamp.TAIL
			if away and row % 3 == 0:
				lit += VehicleView.Lamp.BRAKE
			var place: Transform3D = Transform3D(Basis(Vector3.UP, PI if away else 0.0), Vector3(x, 0.0, z))
			crowd.tell(n, place, VehicleAppearance.from_seed(library, n + 11, library.ids[0]), lit, 0.4 * n, 0.4 * n, 0.0)
		crowd.show_all()
		await _shot(into.path_join("street_night.png" if k == 1 else "street.png"), Vector3(-5.0, 6.0, 21.0), Vector3(-1.6, 0.0, -4.0), 48.0)
	get_tree().quit()


func _take_pictures(into: String) -> void:
	note.visible = false
	view.lamps(4 + 1)
	await _shot(into.path_join("front.png"), Vector3(4.3, 1.4, 5.6), Vector3(0.0, 0.62, 0.1))
	await _shot(into.path_join("rear.png"), Vector3(4.3, 1.6, -5.6), Vector3(0.0, 0.66, -0.1))
	var hip: Vector3 = view.seat(&"seat_driver").origin
	await _shot(into.path_join("cockpit.png"), hip + Vector3(0.0, 0.68, -0.10), hip + Vector3(-0.12, 0.50, 0.9), 62.0)
	_seat(&"driver", "m", Color(0.15, 0.25, 0.40))
	_seat(&"front", "f", Color(0.45, 0.14, 0.10))
	_open_all(1.0)
	await _shot(into.path_join("open.png"), Vector3(4.6, 2.3, 5.4), Vector3(0.0, 0.75, 0.0))
	_open_all(0.0)
	people[0].board("exit")
	people[0].step(2.5)
	await _shot(into.path_join("exit.png"), Vector3(4.6, 1.6, 1.4), Vector3(0.6, 0.75, 0.0))
	people[0].sit()
	view.open(&"door_fl", 0.0)
	view.weather(1.0, 0.0, 0.5)
	await _shot(into.path_join("rain.png"), Vector3(1.9, 1.35, 3.5), Vector3(0.35, 0.75, 1.2))
	view.weather(0.0, 0.9, -1.0)
	await _shot(into.path_join("dirt.png"), Vector3(4.3, 1.4, 5.6), Vector3(0.0, 0.62, 0.1))
	view.weather(0.0, 0.0, -1.0)
	var sun: DirectionalLight3D = get_node(^"Sun") as DirectionalLight3D
	VehicleDemoStage.dim(world, sun)
	view.lamps(1 + 4 + 8 + 16 + 512)
	await _shot(into.path_join("night_rear.png"), Vector3(4.0, 1.5, -5.2), Vector3(0.0, 0.66, 0.2))
	await _shot(into.path_join("night_front.png"), Vector3(4.6, 1.5, 6.4), Vector3(0.0, 0.62, 0.6))
	print("pictures done")
	get_tree().quit()
