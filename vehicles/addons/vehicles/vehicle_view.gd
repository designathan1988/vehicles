class_name VehicleView
extends Node3D
## One vehicle on screen. The game says where it is, how its wheels turn and what is lit or open; nothing here simulates.

enum Lamp { LOW = 1, HIGH = 2, DRL = 4, TAIL = 8, BRAKE = 16, LEFT = 32, RIGHT = 64, REVERSE = 128, FOG = 256, CABIN = 512, BEACON = 1024 }

## Head lamps that truly light the road. Keep it for the nearest vehicles: the others get a halo and a pool of light.
var real_lamps: bool = false:
	set(value):
		real_lamps = value
		_light()

var library: VehicleLibrary
var look: VehicleAppearance
var level: int = -1

var _model: VehicleLibrary.Model
var _parts: Dictionary[StringName, Dictionary] = {}
var _nodes: Array[Node3D] = []
var _drawn: Array[MeshInstance3D] = []
var _open: Dictionary[StringName, float] = {}
var _lamps: int = 0
var _weather: Vector3 = Vector3.ZERO
var _turns: Vector3 = Vector3.ZERO
var _beams: Array[SpotLight3D] = []
var _glows: Array[MeshInstance3D] = []


func setup(from: VehicleLibrary, appearance: VehicleAppearance) -> void:
	library = from
	look = appearance
	_parts = library.parts(look.model)
	_weather.y = look.dirt
	var wanted: int = maxi(level, 0)
	level = -1
	set_level(wanted)


## root: the vehicle's place. The turn of the front and of the rear wheels, and the steering, in radians; steering above zero is to the left.
func pose(root: Transform3D, front_wheels: float, rear_wheels: float, steer: float) -> void:
	if is_inside_tree():
		global_transform = root
	else:
		transform = root
	_turns = Vector3(front_wheels, rear_wheels, steer)
	if _model == null:
		return
	if level >= 2:
		var door: float = _open.get(&"door_fr", _open.get(&"door_bus_1", 0.0))
		_tell(&"fleet_look", Vector4(front_wheels, steer, door, 0.0))
		return
	for node: StringName in _parts:
		var part: Dictionary = _parts[node]
		var at: int = _model.find(node)
		if at < 0:
			continue
		var moves: String = part["moves"]
		if moves == "wheel":
			var front: bool = part.get("steers", false)
			var roll: Basis = Basis(Vector3.RIGHT, front_wheels if front else rear_wheels)
			_nodes[at].basis = Basis(Vector3.UP, steer) * roll if front else roll
		elif moves == "steer":
			var ratio: float = part.get("ratio", 1.0)
			_nodes[at].basis = Basis(_axis(part), steer * ratio)
		elif moves == "crank":
			var gear: float = part.get("ratio", 1.0)
			_nodes[at].basis = Basis(Vector3.RIGHT, rear_wheels * gear)


## state: a sum of Lamp. LEFT + RIGHT is the hazard warning. The blinking runs on one clock inside the shaders.
func lamps(state: int) -> void:
	if state == _lamps:
		return
	_lamps = state
	for drawn: MeshInstance3D in _drawn:
		drawn.set_instance_shader_parameter(&"lamp_state", state)
	_light()


## share: 0 closed to 1 fully open. For doors, panes, hood and lids; also the needles &"needle_speed" and &"needle_rpm".
func open(part: StringName, share: float) -> void:
	_open[part] = share
	if _model == null or level >= 2:
		if part in [&"door_fr", &"door_bus_1"] and _model != null:
			_tell(&"fleet_look", Vector4(_turns.x, _turns.z, share, 0.0))
		return
	var at: int = _model.find(part)
	if at < 0 or not _parts.has(part):
		return
	var entry: Dictionary = _parts[part]
	if entry.has("leaves"):  # the doors of a bus: all their leaves at once
		var leaves: Array = entry["leaves"]
		for leaf: Variant in leaves:
			open(StringName(str(leaf)), share)
	elif entry.has("open_deg"):
		var degrees: float = entry["open_deg"]
		_nodes[at].basis = Basis(_axis(entry), deg_to_rad(degrees * share))
	elif entry.has("open_m"):
		var metres: float = entry["open_m"]
		var step: Vector3 = Vector3.ZERO
		var along: float = share
		if entry.has("first"): # a sliding door first steps out of its frame
			step = VehicleLibrary.vector_of(entry, "first", Vector3.ZERO) * minf(1.0, share / 0.14)
			along = maxf(0.0, (share - 0.06) / 0.94)
		_nodes[at].position = _model.rests[at] + _axis(entry) * metres * along + step


## Turns propellers, rotors, fans and radars: every part that `spin`s, by this many radians since it stood still.
func spin(angle: float) -> void:
	if _model == null or level >= 2:
		return
	for node: StringName in _parts:
		var part: Dictionary = _parts[node]
		var at: int = _model.find(node)
		if at >= 0 and str(part["moves"]) == "spin":
			var ratio: float = part.get("ratio", 1.0)
			_nodes[at].basis = Basis(_axis(part), angle * ratio)


## wet and dirt: 0 to 1. wipers: where the blades are, 0 at rest to 1 at the far end; below zero they are off.
func weather(wet: float, dirt: float, wipers: float) -> void:
	_weather = Vector3(wet, dirt, wipers)
	_tell(&"weather_look", Vector4(dirt, wet, float(look.finish), 1.0 if wipers >= 0.0 else 0.0))
	open(&"wiper_l", maxf(wipers, 0.0))
	open(&"wiper_r", maxf(wipers, 0.0))


## Where the hips of whoever sits there go, in the world. &"seat_driver", &"seat_front" and so on; &"enter_driver" for the feet outside.
func seat(seat_name: StringName) -> Transform3D:
	var close: VehicleLibrary.Model = library.model(look.model, 0)
	var at: int = close.find(seat_name)
	var here: Transform3D = global_transform if is_inside_tree() else transform
	return here if at < 0 else here * Transform3D(close.turns[at], close.origins[at])


## 0 close, 1 near, 2 medium, 3 far, 4 distant.
func set_level(wanted: int) -> void:
	if wanted == level or library == null:
		return
	level = wanted
	_clear()
	_model = library.model(look.model, level)
	for k: int in _model.names.size():
		var node: Node3D = Node3D.new()
		node.name = String(_model.names[k])
		_nodes.append(node)
		var parent: int = _model.parents[k]
		if parent < 0:
			add_child(node)
		else:
			_nodes[parent].add_child(node)
		node.transform = Transform3D(_model.turns[k], _model.rests[k])
	for piece: VehicleLibrary.Piece in _model.pieces:
		var drawn: MeshInstance3D = MeshInstance3D.new()
		drawn.mesh = piece.mesh
		_nodes[piece.node].add_child(drawn)
		_drawn.append(drawn)
		drawn.set_instance_shader_parameter(&"piece_origin", Vector4(piece.origin.x, piece.origin.y, piece.origin.z, 0.0))
		if level >= 2:
			drawn.extra_cull_margin = 0.3
	_dress()
	for part: StringName in _open.duplicate():
		open(part, _open[part])
	weather(_weather.x, _weather.y, _weather.z)
	pose(global_transform if is_inside_tree() else transform, _turns.x, _turns.y, _turns.z)
	var state: int = _lamps
	_lamps = -1
	lamps(state)


## Shows a changed look without loading anything.
func refresh() -> void:
	_dress()
	weather(_weather.x, _weather.y, _weather.z)


## Lets go of everything; the node may then be freed or set up again.
func release() -> void:
	_clear()
	_model = null
	library = null
	level = -1


func _dress() -> void:
	var numbers: Array[int] = look.plate_numbers()
	_tell(&"paint_look", Vector4(look.paint.r, look.paint.g, look.paint.b, look.flake))
	_tell(&"rim_look", _four(look.rim))
	_tell(&"leather_look", _four(look.leather))
	_tell(&"fabric_look", _four(look.fabric))
	_tell(&"thread_look", _four(look.thread))
	_tell(&"plate_a", Vector4(numbers[0], numbers[1], numbers[2], numbers[3]))
	_tell(&"plate_b", Vector4(numbers[4], numbers[5], numbers[6], 0.0))
	var box: Dictionary = library.entry(look.model).get("cabin_box", {})
	var middle: Vector3 = VehicleLibrary.vector_of(box, "middle", Vector3.ZERO)
	var half: Vector3 = VehicleLibrary.vector_of(box, "half", Vector3.ZERO)
	_tell(&"cabin_middle", Vector4(middle.x, middle.y, middle.z, 0.0))
	_tell(&"cabin_half", Vector4(half.x, half.y, half.z, 0.0))
	var l: int = _model.find(&"wiper_l")
	var r: int = _model.find(&"wiper_r")
	if l >= 0 and r >= 0:
		_tell(&"wiper_look", Vector4(_model.origins[l].x, _model.origins[l].z, _model.origins[r].x, _model.origins[r].z))


func _tell(what: StringName, value: Variant) -> void:
	for drawn: MeshInstance3D in _drawn:
		drawn.set_instance_shader_parameter(what, value)


func _clear() -> void:
	for child: Node in get_children():
		child.queue_free()
		remove_child(child)
	_nodes.clear()
	_drawn.clear()
	_beams.clear()
	_glows.clear()


## Lights for the nearest, halos and a pool on the road for the rest.
func _light() -> void:
	if _model == null:
		return
	var ahead: int = 0
	if _lamps & Lamp.LOW:
		ahead += 1
	if _lamps & Lamp.HIGH:
		ahead += 2
	var truly: bool = real_lamps and ahead > 0
	var spots: Array[Vector3] = []
	if ahead > 0:
		spots = _lamp_places()
	if truly and _beams.is_empty():
		for spot: Vector3 in spots:
			var lamp: SpotLight3D = SpotLight3D.new()
			lamp.light_color = Color(1.0, 0.95, 0.86)
			lamp.spot_range = 45.0
			lamp.spot_angle = 30.0
			lamp.spot_angle_attenuation = 1.3
			lamp.spot_attenuation = 0.9
			lamp.shadow_enabled = false
			add_child(lamp)
			lamp.position = spot + Vector3(0.0, 0.0, 0.12)
			_beams.append(lamp)
	for lamp: SpotLight3D in _beams:
		lamp.visible = truly
		lamp.light_energy = 3.2 if ahead == 1 else 7.0
		lamp.rotation = Vector3(deg_to_rad(-1.0 if ahead > 1 else -3.5), PI, 0.0)
	var cheap: bool = ahead > 0 and not real_lamps
	if cheap and _glows.is_empty() and not spots.is_empty():
		_glows.append(_quad("beam", Vector2(9.0, 16.0), Vector3(0.0, 0.03, spots[0].z + 8.1), Vector3(-PI / 2.0, PI, 0.0)))
		for spot: Vector3 in spots:
			_glows.append(_quad("halo", Vector2(0.9, 0.9), spot + Vector3(0.0, 0.0, 0.10), Vector3.ZERO))
	for glow: MeshInstance3D in _glows:
		glow.visible = cheap


## Where the head lamps sit: two on a car, one on a motorcycle, none on what has no such point.
func _lamp_places() -> Array[Vector3]:
	var out: Array[Vector3] = []
	var close: VehicleLibrary.Model = library.model(look.model, 0)
	for place: StringName in [&"light_low_l", &"light_low_r", &"light_low"]:
		var at: int = close.find(place)
		if at >= 0:
			out.append(close.origins[at])
	return out


func _quad(shader: String, size: Vector2, at: Vector3, turn: Vector3) -> MeshInstance3D:
	var made: MeshInstance3D = MeshInstance3D.new()
	var quad: QuadMesh = QuadMesh.new()
	quad.size = Vector2.ONE if shader == "halo" else size
	quad.material = library.glow_material(shader)
	made.mesh = quad
	made.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(made)
	made.position = at
	made.rotation = turn
	if shader == "halo":
		made.scale = Vector3.ONE * size.x
	return made


static func _axis(part: Dictionary) -> Vector3:
	return VehicleLibrary.vector_of(part, "axis", Vector3.UP).normalized()


static func _four(colour: Color) -> Vector4:
	return Vector4(colour.r, colour.g, colour.b, 1.0)
