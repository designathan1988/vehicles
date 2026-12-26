class_name VehicleLibrary
extends RefCounted
## Reads vehicles.json and hands out meshes and materials that are ready to draw. Everything is loaded once and shared.

const LEVELS: Array[StringName] = [&"close", &"near", &"medium", &"far", &"distant"]
const LAMP_BITS: Dictionary[StringName, int] = {
	&"lamp_low": 1, &"lamp_high": 2, &"lamp_drl": 4, &"lamp_position": 8, &"lamp_tail": 8, &"lamp_brake": 16, &"lamp_turn_l": 32, &"lamp_turn_r": 64,
	&"lamp_reverse": 128, &"lamp_fog": 256, &"lamp_plate": 8, &"lamp_cabin": 512, &"lamp_beacon": 1024,
}
const BLINKING: Array[StringName] = [&"lamp_turn_l", &"lamp_turn_r", &"lamp_beacon"]
const INTERIOR: Dictionary[StringName, int] = { &"leather": 0, &"fabric": 1, &"carpet": 2 }


## One drawn part: a mesh with its materials, hung on a node of the vehicle.
class Piece:
	extends RefCounted
	var node: int = 0
	var mesh: ArrayMesh
	var origin: Vector3 = Vector3.ZERO


## One level of one vehicle.
class Model:
	extends RefCounted
	var names: Array[StringName] = []
	var parents: Array[int] = []
	var rests: Array[Vector3] = []
	var origins: Array[Vector3] = []
	var turns: Array[Basis] = []
	var pieces: Array[Piece] = []
	var triangles: int = 0
	var draws: int = 0

	func find(node_name: StringName) -> int:
		return names.find(node_name)


var folder: String = ""
var book: Dictionary = {}
var ids: Array[StringName] = [] ## Everything: road, rail, air and water.
var road: Array[StringName] = [] ## Only what drives on the road.

var _entries: Dictionary[StringName, Dictionary] = {}
var _models: Dictionary[String, Model] = {}
var _materials: Dictionary[StringName, ShaderMaterial] = {}
var _open_shaders: Dictionary[String, Shader] = {}
var _looks: Dictionary = {}
var _textures: Dictionary[String, Texture2D] = {}
var _bytes: int = 0


## root: the folder that holds vehicles.json. Left empty, it is found from where this script lies.
func _init(root: String = "") -> void:
	folder = root
	if folder.is_empty():
		var own: Script = get_script()
		folder = own.resource_path.get_base_dir().get_base_dir().get_base_dir()
	book = _read(folder.path_join("vehicles.json"))
	var looks: Dictionary = _read(folder.path_join("materials/materials.json"))
	_looks = looks
	for group: String in ["vehicles", "transport"]:
		var list: Array = book.get(group, [])
		for item: Dictionary in list:
			var id: StringName = StringName(str(item.get("id", "")))
			ids.append(id)
			_entries[id] = item
			if group == "vehicles":
				road.append(id)


## What vehicles.json tells about one vehicle.
func entry(id: StringName) -> Dictionary:
	return _entries[id] if _entries.has(id) else {}


## The parts that open or move, by node name.
func parts(id: StringName) -> Dictionary[StringName, Dictionary]:
	var out: Dictionary[StringName, Dictionary] = {}
	var list: Array = entry(id).get("parts", [])
	for part: Dictionary in list:
		out[StringName(str(part.get("node", "")))] = part
	return out


## The meshes of a level, loaded on first use. level: 0 close to 4 distant.
func model(id: StringName, level: int) -> Model:
	var key: String = "%s/%s" % [id, LEVELS[level]]
	if _models.has(key):
		return _models[key]
	var out: Model = Model.new()
	var scene: PackedScene = load(folder.path_join("models/%s.glb" % key)) as PackedScene
	if scene == null:
		push_error("Vehicle model %s could not be loaded." % key)
		return out
	var root: Node = scene.instantiate()
	_gather(root, -1, Vector3.ZERO, out, level)
	root.free()
	_models[key] = out
	return out


## The movements of getting in and out, as an AnimationLibrary with the names of the contract.
func boarding(id: StringName) -> AnimationLibrary:
	var scene: PackedScene = load(folder.path_join("models/%s/boarding.glb" % id)) as PackedScene
	if scene == null:
		return null
	var root: Node = scene.instantiate()
	var players: Array[Node] = root.find_children("*", "AnimationPlayer", true, false)
	var out: AnimationLibrary = null
	if not players.is_empty():
		var player: AnimationPlayer = players[0] as AnimationPlayer
		out = player.get_animation_library(&"").duplicate() as AnimationLibrary
	root.free()
	return out


## A shared material by its name in the contract. From close by the backs of thin pieces are drawn too: the inside of a pipe, the rim of a panel.
func material(material_name: StringName, both_sides: bool = false) -> ShaderMaterial:
	var key: StringName = StringName(material_name + "|both") if both_sides else material_name
	if _materials.has(key):
		return _materials[key]
	var table: Dictionary = _looks.get("materials", {})
	var look: Dictionary = table.get(String(material_name), {})
	var made: ShaderMaterial = ShaderMaterial.new()
	made.resource_name = String(material_name)
	var kind: String = _kind(material_name)
	made.shader = _both_sides(kind) if both_sides else load("%s/shaders/%s.gdshader" % [_here(), kind]) as Shader
	var shared: Dictionary = _looks.get("textures", {})
	made.set_shader_parameter(&"dirt_map", texture(str(shared.get("dirt", ""))))
	made.set_shader_parameter(&"drops_map", texture(str(shared.get("drops", ""))))
	made.set_shader_parameter(&"roughness", _number(look, "roughness", 0.6))
	match kind:
		"paint":
			made.set_shader_parameter(&"flakes_map", texture(str(shared.get("flakes", ""))))
			made.set_shader_parameter(&"coat_roughness", _number(look, "coat_roughness", 0.03))
		"solid":
			made.set_shader_parameter(&"metallic", _number(look, "metallic", 0.0))
			made.set_shader_parameter(&"coat", _number(look, "coat", 0.0))
			made.set_shader_parameter(&"is_rim", material_name == &"rim")
			_detail(made, look)
		"interior":
			made.set_shader_parameter(&"kind", INTERIOR[material_name])
			made.set_shader_parameter(&"palette", _palette(String(material_name)))
			_detail(made, look)
		"glass":
			made.set_shader_parameter(&"tint", vector_of(look, "tint", Vector3.ONE))
			made.set_shader_parameter(&"through", _number(look, "through", 0.7))
			made.set_shader_parameter(&"swept", material_name == &"glass_front")
			made.render_priority = 0 if material_name == &"glass_lamp" else 1
		"lamp":
			made.set_shader_parameter(&"bit", LAMP_BITS.get(material_name, 0))
			made.set_shader_parameter(&"blinks", BLINKING.has(material_name))
			var light: Vector3 = vector_of(look, "emission", Vector3.ONE)
			made.set_shader_parameter(&"light", Color(light.x, light.y, light.z).linear_to_srgb())
			made.set_shader_parameter(&"power", _number(look, "power", 8.0) * 0.5)
		"tyre":
			made.set_shader_parameter(&"normal_map", texture(str(look.get("normal", ""))))
			made.set_shader_parameter(&"mask_map", texture(str(look.get("mask", ""))))
		"picture":
			made.set_shader_parameter(&"picture", texture(str(look.get("picture", ""))))
			made.set_shader_parameter(&"glow", _number(look, "glow", 1.5))
		"plate", "livery":
			made.set_shader_parameter(&"picture", texture(str(look.get("picture", ""))))
	_materials[key] = made
	return made


## The same shader without the culling of backs. Glass has it already.
func _both_sides(kind: String) -> Shader:
	if not _open_shaders.has(kind):
		var own: Shader = load("%s/shaders/%s.gdshader" % [_here(), kind]) as Shader
		if not own.code.contains("cull_disabled"):
			var made: Shader = Shader.new()
			made.code = own.code.replace("render_mode ", "render_mode cull_disabled, ").replace('#include "', '#include "%s/shaders/' % _here())
			own = made
		_open_shaders[kind] = own
	return _open_shaders[kind]


## The pool on the road ("beam") and the halo of the cheap head lamps.
func glow_material(shader: String, strength: float = 1.0) -> ShaderMaterial:
	var key: StringName = StringName("glow_%s_%.3f" % [shader, strength])
	if not _materials.has(key):
		var made: ShaderMaterial = ShaderMaterial.new()
		made.shader = load("%s/shaders/%s.gdshader" % [_here(), shader]) as Shader
		made.set_shader_parameter(&"strength", strength)
		_materials[key] = made
	return _materials[key]


## A shared texture of materials/. Null when the file is not there.
func texture(file: String) -> Texture2D:
	if file.is_empty():
		return null
	if not _textures.has(file):
		var path: String = folder.path_join("materials/" + file)
		_textures[file] = load(path) as Texture2D if ResourceLoader.exists(path) else null
	return _textures[file]


## Bytes of vertices and indices loaded so far, for the measuring scene.
func mesh_bytes() -> int:
	return _bytes


func _gather(node: Node, parent: int, at: Vector3, out: Model, level: int) -> void:
	var fleet: bool = level >= 2
	var here: int = parent
	var origin: Vector3 = at
	var place: Node3D = node as Node3D
	if place != null and not (node is Skeleton3D):
		here = out.names.size()
		origin = at + place.position
		out.names.append(StringName(node.name))
		out.parents.append(parent)
		out.rests.append(place.position)
		out.origins.append(origin)
		out.turns.append(place.basis)
	var drawn: MeshInstance3D = node as MeshInstance3D
	if drawn != null and drawn.mesh is ArrayMesh:
		var piece: Piece = Piece.new()
		piece.node = here
		piece.origin = origin
		piece.mesh = drawn.mesh as ArrayMesh
		for surface: int in piece.mesh.get_surface_count():
			var own: Material = piece.mesh.surface_get_material(surface)
			var material_name: StringName = StringName(own.resource_name) if own != null else &""
			if material_name.is_empty():
				material_name = StringName(piece.mesh.surface_get_name(surface))
			piece.mesh.surface_set_material(surface, material(&"fleet" if fleet else material_name, level == 0))
			var corners: int = piece.mesh.surface_get_array_len(surface)
			var indices: int = piece.mesh.surface_get_array_index_len(surface)
			out.triangles += floori(indices / 3.0)
			out.draws += 1
			_bytes += corners * (24 if fleet else 28) + indices * (2 if corners < 65536 else 4)
		out.pieces.append(piece)
	for child: Node in node.get_children():
		_gather(child, here, origin, out, level)


func _kind(material_name: StringName) -> String:
	var text: String = String(material_name)
	if material_name == &"fleet":
		return "fleet"
	if text.begins_with("paint"):
		return "paint"
	if text.begins_with("glass"):
		return "glass"
	if text.begins_with("lamp_"):
		return "lamp"
	if INTERIOR.has(material_name):
		return "interior"
	if text in ["dash", "screen", "sign"]:
		return "picture"
	if text in ["plate", "tyre", "livery"]:
		return text
	return "solid"


func _detail(made: ShaderMaterial, look: Dictionary) -> void:
	if not look.has("detail"):
		return
	made.set_shader_parameter(&"tile", _number(look, "tile", 0.3))
	made.set_shader_parameter(&"detail_map", texture(str(look.get("detail", ""))))
	made.set_shader_parameter(&"normal_map", texture(str(look.get("normal", ""))))


## The colours of leather or fabric in the cabins of the first vehicle that has any: eight at most.
func _palette(what: String) -> PackedVector3Array:
	var out: Array[Vector3] = []
	for id: StringName in ids:
		var cabins: Array = entry(id).get("interiors", [])
		for cabin: Dictionary in cabins:
			if out.size() < 8:
				out.append(vector_of(cabin, what, Vector3(0.05, 0.05, 0.05)))
		if not out.is_empty():
			break
	while out.size() < 8:
		out.append(Vector3(0.05, 0.05, 0.05))
	return PackedVector3Array(out)


func _here() -> String:
	var own: Script = get_script()
	return own.resource_path.get_base_dir()


static func _read(path: String) -> Dictionary:
	var text: String = FileAccess.get_file_as_string(path)
	var read: Variant = JSON.parse_string(text)
	if read is Dictionary:
		var out: Dictionary = read
		return out
	push_error("%s could not be read." % path)
	return {}


static func _number(from: Dictionary, key: String, otherwise: float) -> float:
	var value: float = from.get(key, otherwise)
	return value


static func vector_of(from: Dictionary, key: String, otherwise: Vector3) -> Vector3:
	var list: Array = from.get(key, [])
	if list.size() < 3:
		return otherwise
	var x: float = list[0]
	var y: float = list[1]
	var z: float = list[2]
	return Vector3(x, y, z)
