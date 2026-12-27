extends SceneTree
## Exemple autonome à deux profils. Exécuter avec --script, sans importer d'assets.

var sun: DirectionalLight3D


func _initialize() -> void:
	_start.call_deferred()


func _start() -> void:
	var path := (
		ProjectSettings
		. globalize_path("res://demo.gd")
		. get_base_dir()
		. path_join("../bench.gd")
		. simplify_path()
	)
	var code := GDScript.new()
	code.source_code = FileAccess.get_file_as_string(path)
	if code.source_code.is_empty() or code.reload() != OK:
		printerr("Banc introuvable ou invalide")
		quit(2)
		return
	var bench = code.new()
	await bench.run(self, self)


func defaults() -> Dictionary:
	return {"profils": "0,1", "fov": "65"}


func view_file() -> String:
	return "res://vues.json"


func profiles() -> Array:
	return [0, 1]


func _box(position: Vector3, size: Vector3, tint: Color) -> void:
	var item := MeshInstance3D.new()
	var shape := BoxMesh.new()
	shape.size = size
	item.mesh = shape
	item.position = position
	var surface := StandardMaterial3D.new()
	surface.albedo_color = tint
	item.material_override = surface
	root.add_child(item)


func build_scene() -> void:
	sun = DirectionalLight3D.new()
	root.add_child(sun)
	sun.rotation_degrees = Vector3(-48, -32, 0)
	sun.light_energy = 1.4
	_box(Vector3(0, -0.1, 0), Vector3(6, 0.2, 5), Color("9bb2bf"))
	_box(Vector3(-0.5, 0.8, 0), Vector3(0.5, 1.6, 0.5), Color("e8913c"))
	_box(Vector3(0.5, 0.4, 0), Vector3(1, 0.8, 0.8), Color("4cc4c1"))


func configure_camera(camera: Camera3D) -> void:
	camera.near = 0.05
	camera.far = 25.0


func profile(id: int) -> Dictionary:
	sun.shadow_enabled = id == 1
	return {"shadows": sun.shadow_enabled}


func position_of(pose: Array, start: int) -> Vector3:
	return Vector3(pose[start], pose[start + 1], pose[start + 2])


func warmup(_id: int, _frames: int) -> int:
	return 12
