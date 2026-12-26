class_name VehicleAppearance
extends RefCounted
## How one vehicle looks: model, paint, rims, cabin, livery, plate and dirt. Saves itself as text; the same seed always gives the same vehicle.

const SIGNS: String = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"

enum Finish { PLAIN, PEARL, MATTE }

var model: StringName = &""
var paint: Color = Color(0.300, 0.012, 0.012) ## Linear, as every colour here.
var flake: float = 0.55
var finish: Finish = Finish.PLAIN
var rim: Color = Color(0.62, 0.63, 0.65)
var cabin: int = 0
var leather: Color = Color(0.026, 0.025, 0.026)
var fabric: Color = Color(0.060, 0.062, 0.068)
var thread: Color = Color(0.34, 0.33, 0.31)
var livery: int = -1
var plate: String = "CLM4E27"
var dirt: float = 0.0
var number: int = 0


## A vehicle drawn by lot. id empty: any road vehicle of the library.
static func from_seed(library: VehicleLibrary, number_: int, id: StringName = &"") -> VehicleAppearance:
	var lot: RandomNumberGenerator = RandomNumberGenerator.new()
	lot.seed = hash(number_)
	var out: VehicleAppearance = VehicleAppearance.new()
	out.number = number_
	out.model = id if not id.is_empty() else library.road[lot.randi() % library.road.size()]
	var entry: Dictionary = library.entry(out.model)
	var paints: Array = entry.get("paints", [])
	if not paints.is_empty():
		var chosen: Dictionary = paints[lot.randi() % paints.size()]
		out.set_paint(chosen)
	out.finish = Finish.PEARL if lot.randf() < 0.08 else Finish.PLAIN
	var rims: Array = entry.get("rims", [])
	if not rims.is_empty():
		var picked: Dictionary = rims[lot.randi() % rims.size()]
		out.rim = colour_of(picked, "color", out.rim)
	var cabins: Array = entry.get("interiors", [])
	if not cabins.is_empty():
		out.set_cabin(library, lot.randi() % cabins.size())
	out.plate = ""
	for k: int in 7:
		out.plate += SIGNS[lot.randi() % 26 if k < 3 or k == 4 else 26 + lot.randi() % 10]
	out.dirt = pow(lot.randf(), 3.0) * 0.6
	return out


func set_paint(entry: Dictionary) -> void:
	paint = colour_of(entry, "color", paint)
	var share: float = entry.get("flake", 0.5)
	flake = share


func set_cabin(library: VehicleLibrary, index: int) -> void:
	var cabins: Array = library.entry(model).get("interiors", [])
	if index < 0 or index >= cabins.size():
		return
	var entry: Dictionary = cabins[index]
	cabin = index
	leather = colour_of(entry, "leather", leather)
	fabric = colour_of(entry, "fabric", fabric)
	thread = colour_of(entry, "thread", thread)


## The seven signs of the plate as numbers from 0 to 35.
func plate_numbers() -> Array[int]:
	var out: Array[int] = []
	for k: int in 7:
		out.append(maxi(0, SIGNS.find(plate[k])) if k < plate.length() else 0)
	return out


func to_text() -> String:
	return JSON.stringify({
		"model": String(model), "paint": paint.to_html(false), "paint_linear": [paint.r, paint.g, paint.b], "flake": flake, "finish": finish, "rim": [rim.r, rim.g, rim.b], "cabin": cabin,
		"leather": [leather.r, leather.g, leather.b], "fabric": [fabric.r, fabric.g, fabric.b], "thread": [thread.r, thread.g, thread.b], "livery": livery, "plate": plate, "dirt": dirt, "number": number,
	})


static func from_text(text: String) -> VehicleAppearance:
	var out: VehicleAppearance = VehicleAppearance.new()
	var read: Variant = JSON.parse_string(text)
	if not (read is Dictionary):
		push_error("A vehicle's look could not be read.")
		return out
	var d: Dictionary = read
	out.model = StringName(str(d.get("model", "")))
	out.paint = colour_of(d, "paint_linear", out.paint)
	out.rim = colour_of(d, "rim", out.rim)
	out.leather = colour_of(d, "leather", out.leather)
	out.fabric = colour_of(d, "fabric", out.fabric)
	out.thread = colour_of(d, "thread", out.thread)
	out.plate = str(d.get("plate", out.plate))
	var flake_: float = d.get("flake", out.flake)
	var dirt_: float = d.get("dirt", out.dirt)
	var finish_: int = d.get("finish", 0)
	var cabin_: int = d.get("cabin", 0)
	var livery_: int = d.get("livery", -1)
	var number_: int = d.get("number", 0)
	out.flake = flake_
	out.dirt = dirt_
	out.finish = clampi(finish_, 0, 2) as Finish
	out.cabin = cabin_
	out.livery = livery_
	out.number = number_
	return out


static func colour_of(from: Dictionary, key: String, otherwise: Color) -> Color:
	var list: Array = from.get(key, [])
	if list.size() < 3:
		return otherwise
	var r: float = list[0]
	var g: float = list[1]
	var b: float = list[2]
	return Color(r, g, b)
