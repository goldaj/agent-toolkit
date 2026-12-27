extends RefCounted
## Banc externe. MIT, copyright (c) 2026 goldaj. Provenance et limites dans PROVENANCE.md.
## L'adaptateur construit la scène et choisit ses paramètres et repères.

var tree: SceneTree
var root: Window
var adapter: Object
var reglages: Dictionary
var camera: Camera3D
var destination := ""
var materiel := {}
var vues: Dictionary
var nombre := 0
var journal: FileAccess
var disponibles: Array = []
var montre: RID


func run(scene: SceneTree, source: Object) -> void:
	tree = scene
	root = tree.root
	adapter = source
	for methode in [
		"defaults",
		"view_file",
		"profiles",
		"build_scene",
		"configure_camera",
		"profile",
		"position_of",
		"warmup"
	]:
		if not adapter.has_method(methode):
			return _erreur("Adaptateur incomplet — " + methode)
	var args := {
		"images": "0", "sortie": "", "serie": "", "fov": "77", "vues": "tout", "profils": "0"
	}
	args.merge(adapter.defaults(), true)
	var connus: Array = adapter.profiles()
	var fournis: Array[String] = []
	for a in OS.get_cmdline_user_args():
		var champs := a.trim_prefix("--").split("=", true, 1)
		if champs.size() != 2 or not args.has(champs[0]) or champs[0] in fournis:
			return _erreur("Argument inconnu ou répété " + a)
		fournis.append(champs[0])
		args[champs[0]] = champs[1]
	var fichier := str(args.serie)
	if fichier.is_empty():
		fichier = adapter.view_file()
	var donnees = JSON.parse_string(FileAccess.get_file_as_string(fichier))
	if typeof(donnees) != TYPE_DICTIONARY or donnees.is_empty():
		return _erreur("Série de vues illisible")
	vues = donnees
	var liste: PackedStringArray = args.vues.split(",")
	if args.vues == "tout":
		liste = PackedStringArray(vues.keys())
	for nom in liste:
		if (
			not vues.has(nom)
			or not nom.is_valid_identifier()
			or not vues[nom] is Array
			or vues[nom].size() != 6
			or nom in disponibles
		):
			return _erreur("Vue absente, invalide ou dupliquée — " + nom)
		for valeur in vues[nom]:
			if typeof(valeur) not in [TYPE_INT, TYPE_FLOAT] or not is_finite(float(valeur)):
				return _erreur("Coordonnée à corriger — " + nom)
		disponibles.append(nom)
	var profils: Array[int] = []
	for p in args.profils.split(","):
		if not p.is_valid_int() or str(int(p)) != p or int(p) not in connus or int(p) in profils:
			return _erreur("Choisir des profils distincts parmi " + str(connus))
		profils.append(int(p))
	if profils.is_empty() or disponibles.is_empty():
		return _erreur("Il faut un profil et une vue au minimum.")
	nombre = int(args.images)
	if not args.images.is_valid_int() or (nombre != 0 and (nombre < 10 or nombre > 3600)):
		return _erreur("Choisir 0 pour les captures ou 10 à 3 600 images par mesure.")
	if not args.fov.is_valid_int() or int(args.fov) < 55 or int(args.fov) > 110:
		return _erreur("Champ de vision entre 55 et 110 degrés.")
	if (
		DisplayServer.get_name() == "headless"
		or RenderingServer.get_current_rendering_method() != "forward_plus"
	):
		return _erreur("La comparaison nécessite un rendu Forward+ avec écran.")
	destination = str(args.sortie).simplify_path()
	if (
		not destination.is_absolute_path()
		or "://" in str(args.sortie)
		or DirAccess.dir_exists_absolute(destination)
		or "://" in destination
	):
		return _erreur("Fournir --sortie avec un nouveau dossier absolu.")
	if DirAccess.make_dir_recursive_absolute(destination) != OK:
		return _erreur("Écriture impossible")
	journal = FileAccess.open(destination.path_join("mesures.jsonl"), FileAccess.WRITE)
	if not journal:
		return _erreur("Journal inaccessible")
	var debut := Time.get_ticks_msec()
	adapter.build_scene()
	camera = Camera3D.new()
	root.add_child(camera)
	camera.current = true
	camera.fov = int(args.fov)
	adapter.configure_camera(camera)
	montre = root.get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(montre, true)
	materiel = {
		"gpu": RenderingServer.get_video_adapter_name(),
		"moteur": Engine.get_version_info().string,
		"taille": [root.size.x, root.size.y],
		"fov": camera.fov,
		"construction_ms": Time.get_ticks_msec() - debut,
		"mode": "mesures" if nombre > 0 else "images",
		"images": nombre
	}
	for p in profils:
		reglages = adapter.profile(p)
		if nombre:
			Engine.max_fps = 0
		for nom in disponibles:
			if not await _vue(nom, p):
				return _erreur("Échec du rendu — " + nom)
	journal.close()
	tree.quit()


func _vue(nom: String, p: int) -> bool:
	var a: Vector3 = adapter.position_of(vues[nom], 0)
	var b: Vector3 = adapter.position_of(vues[nom], 3)
	if not a.is_finite() or not b.is_finite() or Vector2(a.x - b.x, a.z - b.z).length() < .001:
		return false
	camera.position = a
	camera.look_at(b)
	var attente: int = adapter.warmup(p, nombre)
	if attente < 1:
		return false
	for i in attente:
		await tree.process_frame
	await RenderingServer.frame_post_draw
	var etat: Dictionary = materiel.duplicate()
	etat.merge(
		{
			"vue": nom,
			"profil": p,
			"stabilisation": attente,
			"reglages": reglages.duplicate(true),
			"pose": vues[nom],
			"appels": int(Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)),
			"primitives":
			int(Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)),
			"vram_mio":
			snappedf(Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576., .1)
		}
	)
	if nombre > 0:
		etat.merge(await _mesurer(a, b))
		print(
			(
				"Q%d %s · %.1f i/s · P95 %.2f ms · GPU %.2f ms · %d appels"
				% [p, nom, etat.fps, etat.p95_ms, etat.gpu_ms, etat.appels]
			)
		)
	else:
		var photo := root.get_texture().get_image()
		var fichier := "%d-%s.png" % [p, nom]
		if not photo or photo.is_empty() or photo.save_png(destination.path_join(fichier)) != OK:
			return false
		etat["photo"] = fichier
		print("Q%d %s · %d primitives · %d appels" % [p, nom, etat.primitives, etat.appels])
	journal.store_line(JSON.stringify(etat))
	journal.flush()
	return journal.get_error() == OK


func _mesurer(a: Vector3, b: Vector3) -> Dictionary:
	# La phase de mesure ne contient ni capture, ni compression, ni lecture de fichier.
	var debut := Time.get_ticks_usec()
	var precedent := debut
	var gpu: Array[float] = []
	var cpu: Array[float] = []
	var intervalles: Array[float] = []
	for k in nombre:
		camera.position = a + Vector3(.36 * sin(k * .039), 0., 0.)
		camera.look_at(b + Vector3(.32 * cos(k * .04), 0., 0.))
		await tree.process_frame
		await RenderingServer.frame_post_draw
		var fin := Time.get_ticks_usec()
		gpu.append(RenderingServer.viewport_get_measured_render_time_gpu(montre))
		cpu.append(RenderingServer.viewport_get_measured_render_time_cpu(montre))
		intervalles.append((fin - precedent) * .001)
		precedent = fin
	intervalles.sort()
	cpu.sort()
	gpu.sort()
	var milieu := floori(nombre * .5)
	var haut := ceili(nombre * .95) - 1
	return {
		"fps": snappedf(nombre * 1e6 / (precedent - debut), .1),
		"p50_ms": snappedf(intervalles[milieu], .01),
		"p95_ms": snappedf(intervalles[haut], .01),
		"gpu_ms": snappedf(gpu[milieu], .01),
		"gpu_p95_ms": snappedf(gpu[haut], .01),
		"cpu_ms": snappedf(cpu[milieu], .01)
	}


func _erreur(message: String) -> void:
	printerr(message)
	if journal:
		journal.close()
	tree.quit(2)
