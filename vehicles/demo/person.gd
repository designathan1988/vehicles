class_name VehicleDemoPerson
extends Node3D
## A reference person for the demonstration: sits, gets in and gets out with the movements of boarding.glb.

const SEATED: Dictionary[StringName, StringName] = { &"driver": &"carDrive", &"front": &"carRide", &"rear_l": &"carRearRide", &"rear_c": &"carRearRide", &"rear_r": &"carRearRide" }
const FILES: Dictionary[String, String] = { "m": "rider_man", "f": "rider_woman", "c": "rider_child" }

var seat: StringName = &""
var who: String = "m"
var clip: Animation
var clock: float = 0.0
var length: float = 0.0
var info: Dictionary = {}
var entering: bool = false

var _skeleton: Skeleton3D
var _own: AnimationLibrary
var _boarding: AnimationLibrary
var _view: VehicleView
var _hip: Vector3 = Vector3.ZERO


func setup(view: VehicleView, seat_: StringName, who_: String, boarding: AnimationLibrary, cloth: Color) -> void:
	_view = view
	seat = seat_
	who = who_
	_boarding = boarding
	var own: Script = get_script()
	var scene: PackedScene = load("%s/people/%s.glb" % [own.resource_path.get_base_dir(), FILES[who]]) as PackedScene
	var body: Node = scene.instantiate()
	add_child(body)
	_skeleton = body.find_children("*", "Skeleton3D", true, false)[0] as Skeleton3D
	var player: AnimationPlayer = body.find_children("*", "AnimationPlayer", true, false)[0] as AnimationPlayer
	_own = player.get_animation_library(&"")
	player.active = false
	for node: Node in body.find_children("*", "MeshInstance3D", true, false):
		var drawn: MeshInstance3D = node as MeshInstance3D
		drawn.custom_aabb = AABB(Vector3(-3.0, -1.0, -3.0), Vector3(6.0, 4.0, 6.0))
		for surface: int in drawn.mesh.get_surface_count():
			var skin: StandardMaterial3D = drawn.mesh.surface_get_material(surface) as StandardMaterial3D
			if skin != null and skin.resource_name == "cloth":
				var dyed: StandardMaterial3D = skin.duplicate() as StandardMaterial3D
				dyed.albedo_color = cloth
				drawn.set_surface_override_material(surface, dyed)
	sit()


## Sits at once, at the first picture of the riding movement.
func sit() -> void:
	clip = null
	var clips: Dictionary = _view.library.entry(_view.look.model).get("seat_clips", {})
	var named: StringName = StringName(str(clips.get("seat_" + seat, SEATED.get(seat, &"carRide"))))
	var riding: Animation = _own.get_animation(named if _own.has_animation(named) else &"carRide")
	_apply(riding, 0.0)
	_hip = _skeleton.get_bone_global_pose(_skeleton.find_bone(&"pelvis")).origin
	follow()


## way: "enter" or "exit". The vehicle's door follows by itself.
func board(way: String) -> void:
	var wanted: StringName = StringName("%s_%s_%s" % [way, seat, who])
	clip = _boarding.get_animation(wanted)
	var all: Dictionary = _view.library.entry(_view.look.model).get("boarding", {})
	info = all.get(String(wanted), {})
	length = info.get("length", clip.length)
	clock = 0.0
	entering = way == "enter"
	step(0.0)


## Moves on by delta seconds.
func step(delta: float) -> void:
	if clip == null:
		follow()
		return
	clock += delta
	transform = _view.global_transform
	_apply(clip, minf(clock, length))
	if info.has("stand_folds_at") or info.has("stand_drops_at"):
		var turns_at: float = info.get("stand_folds_at", info.get("stand_drops_at", 0.0))
		var share: float = smoothstep(0.0, 1.0, (clock - turns_at) / 0.5)
		_view.open(&"stand", 1.0 - share if entering else share)
	if not info.has("door"):
		return
	var opens: float = info["door_opens_at"]
	var closes: float = info["door_closes_at"]
	var door: StringName = StringName(str(info["door"]))
	_view.open(door, smoothstep(0.0, 1.0, (clock - opens) / 0.9) - smoothstep(0.0, 1.0, (clock - closes) / 0.9))



func follow() -> void:
	var place: Transform3D = _view.seat(StringName("seat_" + seat))
	transform = place * Transform3D(Basis.IDENTITY, -_hip)


func _apply(from: Animation, time: float) -> void:
	for track: int in from.get_track_count():
		var bone: int = _skeleton.find_bone(from.track_get_path(track).get_concatenated_subnames())
		if bone < 0:
			continue
		match from.track_get_type(track):
			Animation.TYPE_POSITION_3D:
				_skeleton.set_bone_pose_position(bone, from.position_track_interpolate(track, time))
			Animation.TYPE_ROTATION_3D:
				_skeleton.set_bone_pose_rotation(bone, from.rotation_track_interpolate(track, time))
