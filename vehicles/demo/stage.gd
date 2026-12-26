class_name VehicleDemoStage
extends RefCounted
## Sky, sun and road for the demonstration and the measuring scene.


static func build(root: Node3D, folder: String, night: bool = false) -> WorldEnvironment:
	var world: WorldEnvironment = WorldEnvironment.new()
	var air: Environment = Environment.new()
	var panorama: PanoramaSkyMaterial = PanoramaSkyMaterial.new()
	panorama.panorama = load(folder.path_join("sky/street.hdr")) as Texture2D
	var sky: Sky = Sky.new()
	sky.sky_material = panorama
	air.background_mode = Environment.BG_SKY
	air.sky = sky
	air.sky_rotation = Vector3(0.0, 2.4, 0.0)
	air.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	air.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	air.tonemap_mode = Environment.TONE_MAPPER_AGX
	air.tonemap_exposure = 1.25
	air.ssao_enabled = true
	air.glow_enabled = true
	air.glow_intensity = 0.5
	air.glow_bloom = 0.0
	air.glow_hdr_threshold = 1.4
	world.environment = air
	root.add_child(world)
	var sun: DirectionalLight3D = DirectionalLight3D.new()
	sun.name = "Sun"
	sun.light_color = Color(1.0, 0.95, 0.87)
	sun.light_energy = 1.8
	sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 60.0
	sun.rotation_degrees = Vector3(-50.0, 38.0, 0.0)
	root.add_child(sun)
	var road: MeshInstance3D = MeshInstance3D.new()
	var plane: PlaneMesh = PlaneMesh.new()
	plane.size = Vector2(600.0, 600.0)
	var tar: StandardMaterial3D = StandardMaterial3D.new()
	tar.albedo_color = Color(0.20, 0.20, 0.21)
	tar.roughness = 0.88
	var grain: FastNoiseLite = FastNoiseLite.new()
	grain.frequency = 0.35
	var noise: NoiseTexture2D = NoiseTexture2D.new()
	noise.noise = grain
	noise.seamless = true
	noise.generate_mipmaps = true
	var ramp: Gradient = Gradient.new()
	ramp.set_color(0, Color(0.80, 0.80, 0.80))
	ramp.set_color(1, Color(1.0, 1.0, 1.0))
	noise.color_ramp = ramp
	tar.albedo_texture = noise
	tar.uv1_scale = Vector3(110.0, 110.0, 110.0)
	plane.material = tar
	road.mesh = plane
	road.name = "Road"
	root.add_child(road)
	if night:
		dim(world, sun)
	return world


static func dim(world: WorldEnvironment, sun: DirectionalLight3D) -> void:
	sun.light_energy = 0.12
	sun.light_color = Color(0.6, 0.7, 1.0)
	world.environment.background_energy_multiplier = 0.10
	world.environment.glow_hdr_threshold = 1.0
	world.environment.tonemap_exposure = 1.7
