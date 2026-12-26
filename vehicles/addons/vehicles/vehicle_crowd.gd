class_name VehicleCrowd
extends Node3D
## Many vehicles of one model and one level in a handful of draws: one MultiMesh for each part. For near.glb and the levels beyond it.

var library: VehicleLibrary
var model_id: StringName = &""
var level: int = 1
var count: int = 0

var _model: VehicleLibrary.Model
var _parts: Dictionary[StringName, Dictionary] = {}
var _meshes: Array[MultiMesh] = []
var _buffers: Array[PackedFloat32Array] = []
var _dirty: bool = false
var _beams: MultiMesh
var _halos: MultiMesh
var _spots: Array[Vector3] = []


func setup(from: VehicleLibrary, id: StringName, level_: int, size: int) -> void:
	release()
	library = from
	model_id = id
	level = level_
	count = size
	_model = library.model(id, level)
	_parts = library.parts(id)
	for piece: VehicleLibrary.Piece in _model.pieces:
		var many: MultiMesh = MultiMesh.new()
		many.transform_format = MultiMesh.TRANSFORM_3D
		many.use_custom_data = true
		many.mesh = piece.mesh
		many.instance_count = count
		var drawn: MultiMeshInstance3D = MultiMeshInstance3D.new()
		drawn.multimesh = many
		drawn.set_instance_shader_parameter(&"piece_origin", Vector4(piece.origin.x, piece.origin.y, piece.origin.z, 1.0))
		var box: Dictionary = library.entry(id).get("cabin_box", {})
		var middle: Vector3 = VehicleLibrary.vector_of(box, "middle", Vector3.ZERO)
		var half: Vector3 = VehicleLibrary.vector_of(box, "half", Vector3.ZERO)
		drawn.set_instance_shader_parameter(&"cabin_middle", Vector4(middle.x, middle.y, middle.z, 0.0))
		drawn.set_instance_shader_parameter(&"cabin_half", Vector4(half.x, half.y, half.z, 0.0))
		add_child(drawn)
		_meshes.append(many)
		var buffer: PackedFloat32Array = PackedFloat32Array()
		if buffer.resize(count * 16) == OK:
			_buffers.append(buffer)
	var close: VehicleLibrary.Model = library.model(id, 0)
	for place: StringName in [&"light_low_l", &"light_low_r", &"light_low"]:
		var at: int = close.find(place)
		if at >= 0:
			_spots.append(close.origins[at] + Vector3(0.0, 0.0, 0.10))
	_beams = _glow("beam", Vector2(9.0, 16.0), count, 0.10)
	_halos = _glow("halo", Vector2.ONE, count * _spots.size(), 0.7)


## Tells one vehicle. door: share of the kerb side's front door. Call show_all() once after the last one.
func tell(index: int, root: Transform3D, look: VehicleAppearance, lamps: int, front_wheels: float, rear_wheels: float, steer: float, door: float = 0.0, wet: float = 0.0) -> void:
	var paint: float = _byte(look.paint.r) + _byte(look.paint.g) * 256.0 + _byte(look.paint.b) * 65536.0
	var third: float = roundf(look.dirt * 63.0) + roundf(wet * 63.0) * 64.0 + float(look.cabin) * 4096.0
	var custom: Vector4 = Vector4(float(lamps), paint, third, float(look.number % 4096))
	if level >= 2:
		custom.z = fposmod(front_wheels, TAU)
		custom.w = roundf(door * 255.0) + clampf((steer + 0.7) / 1.4, 0.0, 0.998)
	for k: int in _model.pieces.size():
		var piece: VehicleLibrary.Piece = _model.pieces[k]
		var place: Transform3D = root
		if level < 2:
			place = root * _placed(piece.node, front_wheels, rear_wheels, steer, door)
		_write(_buffers[k], index * 16, place, custom)
	var lit: bool = (lamps & 3) != 0
	var gone: Transform3D = Transform3D(Basis.from_scale(Vector3.ONE * 0.0001), root.origin)
	var pool: Transform3D = Transform3D(Basis.from_euler(Vector3(-PI / 2.0, PI, 0.0)), Vector3(0.0, 0.03, 10.0))
	_beams.set_instance_transform(index, root * pool if lit else gone)
	for n: int in _spots.size():
		_halos.set_instance_transform(index * _spots.size() + n, root * Transform3D(Basis.from_scale(Vector3.ONE * 0.6), _spots[n]) if lit else gone)
	_dirty = true


## Hands the whole crowd to the graphics card.
func show_all() -> void:
	if not _dirty:
		return
	_dirty = false
	for k: int in _meshes.size():
		_meshes[k].buffer = _buffers[k]


func release() -> void:
	for child: Node in get_children():
		remove_child(child)
		child.queue_free()
	_meshes.clear()
	_buffers.clear()
	_spots.clear()
	_beams = null
	_halos = null
	_model = null


func _placed(node: int, front_wheels: float, rear_wheels: float, steer: float, door: float) -> Transform3D:
	var out: Transform3D = Transform3D(_model.turns[node], _model.rests[node])
	var node_name: StringName = _model.names[node]
	if _parts.has(node_name):
		var part: Dictionary = _parts[node_name]
		var moves: String = part["moves"]
		if moves == "wheel":
			var front: bool = part.get("steers", false)
			var roll: Basis = Basis(Vector3.RIGHT, front_wheels if front else rear_wheels)
			out.basis = Basis(Vector3.UP, steer) * roll if front else roll
		elif moves == "steer":
			var ratio: float = part.get("ratio", 1.0)
			out.basis = Basis(VehicleLibrary.vector_of(part, "axis", Vector3.UP).normalized(), steer * ratio)
		elif door > 0.0 and (node_name == &"door_fr" or String(node_name).begins_with("door_bus_1_")):
			var degrees: float = part["open_deg"]
			out.basis = Basis(VehicleLibrary.vector_of(part, "axis", Vector3.UP).normalized(), deg_to_rad(degrees * door))
	var parent: int = _model.parents[node]
	return out if parent < 0 else _placed(parent, front_wheels, rear_wheels, steer, door) * out


func _glow(shader: String, size: Vector2, many: int, strength: float) -> MultiMesh:
	var quad: QuadMesh = QuadMesh.new()
	quad.size = size
	quad.material = library.glow_material(shader, strength)
	var made: MultiMesh = MultiMesh.new()
	made.transform_format = MultiMesh.TRANSFORM_3D
	made.mesh = quad
	made.instance_count = many
	var drawn: MultiMeshInstance3D = MultiMeshInstance3D.new()
	drawn.multimesh = made
	drawn.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(drawn)
	return made


static func _byte(value: float) -> float:
	return roundf(sqrt(clampf(value, 0.0, 1.0)) * 255.0)


static func _write(into: PackedFloat32Array, at: int, place: Transform3D, custom: Vector4) -> void:
	var b: Basis = place.basis
	var o: Vector3 = place.origin
	into[at] = b.x.x
	into[at + 1] = b.y.x
	into[at + 2] = b.z.x
	into[at + 3] = o.x
	into[at + 4] = b.x.y
	into[at + 5] = b.y.y
	into[at + 6] = b.z.y
	into[at + 7] = o.y
	into[at + 8] = b.x.z
	into[at + 9] = b.y.z
	into[at + 10] = b.z.z
	into[at + 11] = o.z
	into[at + 12] = custom.x
	into[at + 13] = custom.y
	into[at + 14] = custom.z
	into[at + 15] = custom.w
