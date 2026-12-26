extends Node3D
## Measures on this machine what the contract asks: one vehicle close with its doors open, 60 near, 3,000 of the farther levels, and the memory of all models.
## Run the scene and wait: the table shows on screen and is saved as user://vehicles_measure.txt.


var library: VehicleLibrary
var camera: Camera3D
var table: Label
var lines: Array[String] = []
var world: WorldEnvironment
var warm: int = 60
var frames: int = 240


func _ready() -> void:
	var own: Script = get_script()
	library = VehicleLibrary.new()
	world = VehicleDemoStage.build(self, own.resource_path.get_base_dir())
	camera = Camera3D.new()
	camera.fov = 50.0
	camera.far = 1200.0
	add_child(camera)
	table = Label.new()
	table.position = Vector2(20.0, 16.0)
	add_child(table)
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	RenderingServer.viewport_set_measure_render_time(get_viewport().get_viewport_rid(), true)
	_say("%s, %s, %d x %d" % [RenderingServer.get_video_adapter_name(), RenderingServer.get_current_rendering_method(), get_viewport().get_visible_rect().size.x, get_viewport().get_visible_rect().size.y])
	if OS.get_cmdline_user_args().has("--brief"): # only to see that the scene works
		warm = 1
		frames = 2
	_run()


func _run() -> void:
	camera.position = Vector3(3.4, 1.6, 4.4)
	camera.look_at(Vector3(0.0, 0.7, 0.0))
	var empty: Vector2 = await _time()
	_say("empty road: %.2f ms on the card, %.2f ms on the processor" % [empty.x, empty.y])
	var one: VehicleView = VehicleView.new()
	add_child(one)
	one.setup(library, VehicleAppearance.from_seed(library, 1))
	one.lamps(1 + 4 + 8)
	for part: StringName in library.parts(one.look.model):
		if String(part).begins_with("door"):
			one.open(part, 1.0)
	_report("1 close, doors open (goal 0.6 ms)", await _time() - empty)
	one.release()
	one.queue_free()
	camera.position = Vector3(9.0, 5.0, 26.0)
	camera.look_at(Vector3(0.0, 0.5, -12.0))
	empty = await _time()
	var near: VehicleCrowd = _crowd(1, 60, 6, 4.2, 7.0)
	_report("60 near (goal 1.5 ms)", await _time() - empty)
	near.release()
	near.queue_free()
	camera.position = Vector3(0.0, 60.0, 260.0)
	camera.look_at(Vector3(0.0, 0.0, -80.0))
	empty = await _time()
	var crowds: Array[VehicleCrowd] = [_crowd(2, 1000, 25, 6.0, 8.0), _crowd(3, 1000, 25, 6.0, 8.0, -330.0), _crowd(4, 1000, 25, 6.0, 8.0, -660.0)]
	_report("3,000 medium to distant (goal 1.0 ms)", await _time() - empty)
	for crowd: VehicleCrowd in crowds:
		crowd.release()
		crowd.queue_free()
	for id: StringName in library.ids:
		for level: int in 5:
			var model: VehicleLibrary.Model = library.model(id, level)
			_say("%s %s: %d triangles, %d draws" % [id, VehicleLibrary.LEVELS[level], model.triangles, model.draws])
	_say("meshes of all models: about %.1f MB; textures in use by the whole scene: %.1f MB (goal 350 MB for all models)" % [library.mesh_bytes() / 1048576.0, RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TEXTURE_MEM_USED) / 1048576.0])
	var file: FileAccess = FileAccess.open("user://vehicles_measure.txt", FileAccess.WRITE)
	var kept: bool = file.store_string("\n".join(lines))
	file.close()
	_say(("saved: " if kept else "not saved: ") + ProjectSettings.globalize_path("user://vehicles_measure.txt"))
	if OS.get_cmdline_user_args().has("--quit"):
		get_tree().quit()


func _crowd(level: int, size: int, across: int, wide: float, long: float, ahead: float = 0.0) -> VehicleCrowd:
	var made: VehicleCrowd = VehicleCrowd.new()
	add_child(made)
	made.setup(library, library.ids[0], level, size)
	for k: int in size:
		var column: int = k % across
		var row: int = floori(k / float(across))
		var turn: Basis = Basis(Vector3.UP, 0.0 if column * 2 < across else PI)
		var at: Vector3 = Vector3((column - across * 0.5 + 0.5) * wide, 0.0, ahead + 14.0 - row * long)
		made.tell(k, Transform3D(turn, at), VehicleAppearance.from_seed(library, k + 7, library.ids[0]), 1 + 4 + 8, 0.3 * k, 0.3 * k, 0.0)
	made.show_all()
	return made


func _time() -> Vector2:
	var sum: Vector2 = Vector2.ZERO
	var port: RID = get_viewport().get_viewport_rid()
	for k: int in warm + frames:
		await get_tree().process_frame
		if k >= warm:
			sum += Vector2(RenderingServer.viewport_get_measured_render_time_gpu(port), RenderingServer.viewport_get_measured_render_time_cpu(port))
	return sum / frames


func _report(what: String, cost: Vector2) -> void:
	_say("%s: %.2f ms on the card, %.2f ms on the processor" % [what, cost.x, cost.y])


func _say(line: String) -> void:
	lines.append(line)
	table.text = "\n".join(lines)
	print(line)
