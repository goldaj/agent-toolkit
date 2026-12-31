# Contrôler une scène 3D

Cette capacité réunit trois opérations indépendantes, dont un audit complémentaire de diversité et de preuves des intérieurs. La première contrôle les maillages et leurs placements après export. La seconde compare les rendus et les temps de trame de Godot ; la troisième vérifie les empreintes des meubles, les identités et preuves déclarées des intérieurs. Le [skill](../../../skills/scene-3d-qa/SKILL.md) explique quand les employer. [Historique, licences et essais comparatifs](PROVENANCE.md).

## Examiner des exports

Depuis la racine du toolkit, avec Python 3.10 ou plus récent et sa bibliothèque standard.

```sh
python -B tools/game-development/scene-3d/scene_assets.py contrat.json --root scene
python -B -m unittest discover -s tools/game-development/tests -p test_scene_3d.py -v
```

Le test crée un triangle GLB et des placements dans un dossier temporaire. Le cas minimal réel tient dans `{"schema":"scene-3d/1","glb":["triangle.glb"]}`. Un contrat avec placements ressemble à ceci.

```json
{
  "schema": "scene-3d/1",
  "glb": ["art/modules.glb", "art/decor.glb"],
  "attributes": ["POSITION", "NORMAL", "TEXCOORD_0"],
  "godot_import": true,
  "instances": {
    "index": "positions.json", "buffer": "positions.bin",
    "fields": ["model", "offset", "count"], "prefix": "Part_", "floats": 20
  }
}
```

Les chemins relatifs utilisent `/` sous la racine explicite, par défaut le répertoire du contrat. Chaque ligne de l’index, par exemple `[{"model":"Post","offset":0,"count":3}]`, doit correspondre au nom complet d’un maillage (`Part_Post`). L’offset en octets débute à zéro. Les blocs se suivent sans trou jusqu’à la fin du tampon. Leur longueur vaut `count × floats × 4` octets. L’index peut avoir des champs métier supplémentaires.

- `audit(root, profile)` renvoie les compteurs entiers `meshes`, `triangles` de base et `instances`. La CLI écrit cet objet JSON et sort avec 0 en cas de succès, 2 sur erreur de contrat.
- `transform_row(origin, basis_x, basis_y, basis_z, *channels)` ordonne les axes en colonnes d’une matrice 3 × 4 avec la translation en quatrième colonne. Chaque argument supplémentaire est un quadruplet à transmettre tel quel, par exemple couleur linéaire et données personnalisées.
- `encode_rows(sequence, floats)` convertit les lignes concaténées en flottants finis de 32 bits petit-boutistes, sans modifier la séquence. Les largeurs autorisées sont 12, 16 et 20. Configurer les indicateurs du MultiMesh avant son allocation dans le moteur.

Les maillages doivent être nommés, distincts et triangulés. `POSITION` est obligatoire. Le contrôle porte sur l’en-tête GLB 2, la longueur des blocs, les compteurs déclarés des canaux requis et les liaisons de l’index. Il ne décode ni les sommets ni les valeurs des indices. `godot_import` contrôle uniquement la présence du fichier compagnon. Pour établir la conformité complète, utiliser le [validateur glTF](https://github.com/KhronosGroup/glTF-Validator) puis importer et regarder la scène.

## Mesurer un projet Godot

Le dossier [examples](examples) est autonome dans le dépôt. Il dessine trois boîtes sous deux angles, sans ressources externes. Utiliser Godot 4.8 avec Forward+, un écran et deux destinations absolues encore absentes. Exemples PowerShell depuis la racine du toolkit sur un poste disposant de Godot dans son PATH.

```powershell
$demo = (Resolve-Path tools/game-development/scene-3d/examples).Path
$script = Join-Path $demo 'demo.gd'
$images = Join-Path $env:TEMP ('images-' + [guid]::NewGuid())
$mesures = Join-Path $env:TEMP ('mesures-' + [guid]::NewGuid())
godot --path $demo --script $script --resolution 1280x720 --xr-mode off --audio-driver Dummy -- --sortie=$images --vues=tout --profils=0,1 --images=0
godot --path $demo --script $script --resolution 1280x720 --xr-mode off --audio-driver Dummy --disable-vsync -- --sortie=$mesures --vues=face --profils=0,1 --images=180
```

`--vues` accepte `tout` ou des identifiants séparés par des virgules. `--serie=chemin` remplace le JSON de l’adaptateur. Chaque valeur contient les six coordonnées réelles finies de la caméra puis de sa cible, avec une direction horizontale non nulle. `--fov` règle l’angle vertical de 55 à 110 degrés. Les profils sont des entiers choisis par le projet. Un paramètre inconnu, une vue dupliquée ou un dossier existant interrompt le lancement avec le code 2.

Chaque paire donne une ligne de `mesures.jsonl`. Avec `--images=0`, regarder les fichiers `profil-vue.png`. Avec 10 à 3 600 images, la caméra oscille légèrement après stabilisation. La boucle ne lit et n’écrit aucun fichier. Les intervalles en millisecondes donnent les images par seconde, la médiane supérieure et le P95 au rang supérieur. Les durées CPU et GPU concernent le rendu du viewport. Une valeur nulle peut signifier un compteur indisponible. Les compteurs de primitives, appels et mémoire sont des instantanés en début de vue. Les mesures dépendent du pilote, des autres fenêtres, de la fréquence et des caches.

## Brancher le banc sur un autre projet

Conserver un adaptateur local `extends SceneTree`, hors du jeu exporté. Partir de [demo.gd](examples/demo.gd) et charger le module du checkout de confiance après comparaison avec son empreinte épinglée. Chaque exécution crée une nouvelle instance de `bench.gd` puis appelle `await bench.run(self, self)`. Ne charger aucun script indiqué par les données de cadrage.

| Méthode de l’adaptateur | Responsabilité du projet |
|---|---|
| `defaults()`, `view_file()`, `profiles()` | Valeurs CLI par défaut, chemin des poses, liste des indices autorisés. |
| `build_scene()` | Construire la scène sans lire ni sauvegarder les réglages personnels. |
| `configure_camera(camera)` | Plans de coupe et paramètres optiques hors angle de champ. |
| `profile(id)` | Appliquer les options et renvoyer le dictionnaire des réglages effectifs sérialisables. |
| `position_of(pose, start)` | Convertir en `Vector3` les coordonnées à partir de 0 ou 3 selon le repère du projet. |
| `warmup(id, frames)` | Définir une attente positive en trames pour les ombres ou la lumière indirecte. |

La CI exécute les tests Python avec le seul dépôt. Les prises de vue et la mesure GPU requièrent un essai graphique séparé. Pour un comparatif reproductible, conserver les versions du projet, du banc et du moteur avec les mesures. Une mesure sur écran laisse ouverte la validation en réalité virtuelle.

## Références techniques

[Conteneur glTF 2.0](https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html#glb-file-format-specification), [MultiMesh](https://docs.godotengine.org/en/stable/classes/class_multimesh.html), [chargement de Script](https://docs.godotengine.org/en/stable/classes/class_script.html), [mesures de RenderingServer](https://docs.godotengine.org/en/stable/classes/class_renderingserver.html#class-renderingserver-method-viewport-set-measure-render-time).

## Vérifier la variété et les preuves d'une collection d'intérieurs

L'audit complémentaire `interior_audit.py` est indépendant du moteur et du format de la carte. Il ne remplace ni les validations GLB existantes, ni la visite, ni l'appréciation artistique. Il sert à détecter une maison dupliquée sous un nom différent, une preuve périmée ou un dossier incomplet avant intégration.

```sh
python -B tools/game-development/scene-3d/interior_audit.py manifeste.json --asset-root projet --evidence-root essais
python -B -m unittest discover -s tools/game-development/tests -p test_interior_audit.py -v
```

Utiliser une racine d'assets explicite et une autre racine locale pour les preuves (journaux, PNG). Les chemins relatifs POSIX sont vérifiés dans la racine concernée, y compris les liens symboliques. Le manifeste ne contient pas de secrets. Garder les captures et journaux hors du dépôt public si les règles du projet l'exigent.

Exemple de structure (les chaînes SHA doivent être remplacées par les vraies empreintes SHA-256 ; la fixture synthétique exécutable est dans les tests) :

```json
{
  "schema": "interior-audit/1",
  "revision": "révision testée du projet",
  "engine": "moteur + version, profil graphique effectif",
  "min_primary_shapes": 2,
  "max_primary_overlap": 0.6,
  "max_reported_pairs": 1000,
  "required_views": ["entry", "reverse"],
  "required_checks": ["walk", "collision", "lighting", "art-review"],
  "interiors": [{
    "id": "room-001", "map_id": "room-map-001", "door_id": "door-001",
    "use": "atelier d'artisan", "layout": "comptoir latéral et établi profond",
    "palette": ["#7a4231", "#c5b080"], "atmosphere": "lumière chaude de côté",
    "provenance": "création originale et références documentées dans le projet",
    "asset_sha256": {"rooms/atelier.glb": "<SHA-256>"},
    "furniture": [
      {"asset": "rooms/atelier.glb", "mesh": "Counter", "role": "primary"},
      {"asset": "rooms/atelier.glb", "mesh": "Workbench", "role": "primary"},
      {"asset": "rooms/atelier.glb", "mesh": "Mug", "role": "shared"}
    ],
    "views": [
      {"role": "entry", "path": "001-entry.png", "sha256": "<SHA-256>"},
      {"role": "reverse", "path": "001-reverse.png", "sha256": "<SHA-256>"}
    ],
    "checks": [
      {"name": "walk", "status": "pass", "notes": "Entrée, trajet et sortie par le moteur", "path": "001-walk.log", "sha256": "<SHA-256>"},
      {"name": "collision", "status": "pass", "notes": "Appuis, portes, zones étroites", "path": "001-walk.log", "sha256": "<SHA-256>"},
      {"name": "lighting", "status": "pass", "notes": "Jour, soirée, contrechamp", "path": "001-review.md", "sha256": "<SHA-256>"},
      {"name": "art-review", "status": "pass", "notes": "Comparaison critique au témoin avec défauts et corrections", "path": "001-review.md", "sha256": "<SHA-256>"}
    ]
  }]
}
```

### Contrat de mesure

- Les identifiants de carte et de porte déclarés doivent être distincts. **Ce n'est pas un test de changement de scène ni une mesure de collision** : le moteur et l'adaptateur consommateur doivent vérifier le chargement, l'aller/retour, les appuis et les identifiants effectifs. Les validations de parcours et de direction artistique sont attestées par les journaux fournis et relus, jamais calculées par cet outil.
- Chaque meuble identitaire est désigné par son nom de mesh dans un GLB ; l'empreinte du fichier entier est comparée à celle déclarée avant le contrôle. Le calcul décode les primitives triangulées statiques, les positions flottantes et les indices GLB embarqués ; l'empreinte canonique trie faces et sommets quantifiés à 1e-5 de l'étendue maximale. La translation, l'échelle uniforme, l'ordre, le sens de parcours des faces, les noms et la couleur ne changent pas la signature, à la précision de stockage et aux limites des cases de quantification près. Une géométrie identique exportée avec un autre ordre de sommets ou simplement recolorée ne compte donc pas comme nouveau mobilier primaire. Les mesures de dimensions locales et le nombre de triangles sont également conservés.
- Les formes primaires distinctes sont comparées par Jaccard (intersection / union). Un index inversé des signatures ne visite que les paires ayant une intersection non vide ; les paires disjointes sont dénombrées implicitement. Les totaux, le maximum et les violations sont exacts. `pairwise` et `violation_samples` conservent au plus `max_reported_pairs` lignes chacun (1 000 par défaut), avec indicateurs de troncature : aucune ligne n'est créée pour une paire sans recouvrement. Le coût reste quadratique au pire si une même forme primaire est répétée dans presque tous les intérieurs. Utiliser des lots si nécessaire et conserver les résultats du contrôle inter-lots. Les props réellement communs peuvent être déclarés `shared`, mais cette sélection doit être relue avec les fichiers et les vues. Fixer `min_primary_shapes` et `max_primary_overlap` **avant** les mesures, en accord avec l'ambition du projet. Le code 1 signale un nombre de formes insuffisant, trop de recouvrement, une vue requise absente, une capture identique, ou un contrôle non passé. Le code 2 signale un contrat ou fichier invalide ; 0 signifie la conformité au contrat seulement. Sortie JSON déterministe.
- La signature n'est pas une distance perceptuelle ni une preuve d'originalité : retriangulation, transformation non uniforme, rotation de la géométrie, symétries, bruit ou retouches minimes peuvent changer la signature. Les transformations des nœuds, textures, matériaux, UV, animation, et formes compressées/sparse ne sont pas interprétés. L'audit refuse les accesseurs POSITION/indices non pris en charge au lieu de les ignorer. Des modèles différents peuvent aussi paraître identiques à l'œil. Un audit passant ne démontre ni l'absence de répétition visible, ni la richesse du décor.
- Les captures doivent être des PNG distincts, non retouchés et pris par le moteur dans le profil réellement testé. Le contrôle automatique ne lit que l'en-tête IHDR (dimensions) et valide les empreintes des fichiers. Les preuves peuvent être des journaux ou notes de revue ; leur contenu est à relire. Le test doit démontrer l'accessibilité du décor depuis le vrai point d'entrée ; une scène isolée peut servir de diagnostic mais ne remplace pas le trajet complet.
- La structure du plan, le style, les critères minimaux de qualité par pièce, le cadrage et la reprise de la caméra relèvent du consommateur. Confronter entrée, contrechamp, regard latéral (au minimum deux vues obligatoires), lumière fixe et en mouvement. Contrôler silhouette et vides, matières, détails au contact, ombres cohérentes, densité des objets et mobilier propre à l'usage, voies de déplacement. Garder les jugements de composition et les anomalies à corriger séparés des scores géométriques. Tester de nouveau après correction, conserver les échecs avant de déclarer la maison livrée.

### Reproductibilité et limites

Le noyau est une extension originale du module `scene-3d`, sans modification de l'API historique de `scene_assets.py` ni de `bench.gd`. Protocole : deux fixtures géométriques indépendantes, une copie renommée/recolorée/agrandie/déplacée et réindexée comme cas négatif, même enveloppe pour deux triangles différents comme cas positif, preuves et identifiants volontairement altérés. Attendus fixés : copie détectée, deux formes différentes distinguées, entrée invalide refusée. Les tests ne dépendent d'aucun autre dépôt. Voir le [registre de preuve](PROVENANCE.md#extension-audit-dintérieurs--31-décembre-2026). Un consommateur qui adopte l'outil doit épingler une révision vérifiée, sans mise à jour implicite ; retirer l'appel complémentaire suffit au retour à l'ancien mode.

## Diagnostic de traversées entre lots

`mesh_intersections.py` cherche des surfaces de triangles qui se traversent strictement, par exemple un meuble entrant dans une poutre. Il ne rend pas les scènes et ne donne aucun verdict esthétique. Le GLB doit contenir une occurrence racine unique par lot, avec transformation incorporée aux sommets et primitives statiques; les nœuds animés, instanciés, transformés ou imbriqués ne sont pas interprétés.

```sh
python -B tools/game-development/scene-3d/mesh_intersections.py modele.glb contrat.json
```

Contrat synthétique :

```json
{
  "schema": "mesh-intersections/1",
  "weld": 0.00001,
  "max_samples": 100,
  "pairs": [{
    "a": "Furniture",
    "b": "Structure",
    "region": [[0, 0, 0], [5, 3, 5]],
    "allowed": [{"region": [[1, 0, 1], [1.5, 0.2, 1.5]], "reason": "Ancrage volontaire documenté"}]
  }]
}
```

Les unités sont celles des positions exportées (mètres si le projet les utilise). Les paires et éventuelles régions doivent être fixées selon le contrat du projet. Les régions sont des AABB fermées dans le repère commun. Une soudure quantifiée identifie les composants connexes par case de coordonnées mais les triangles originaux ne sont pas déformés. Un préfiltre AABB sur les composants, puis un arbre AABB de triangles, évitent la comparaison directe de toutes les faces. Le test segment-triangle non coplanaire examine les deux directions avec tolérance relative; chaque paire traversante est comptée une fois. Les contacts d'arête ou de sommet, les faces coplanaires, la contenance sans traversée et les petits écarts de quantification ne sont pas certifiés. La liste de points témoins est bornée, les totaux ne sont pas tronqués. Dans une région, seules les traversées détectées dans cette région sont prises en compte. Une paire est classée autorisée seulement si tous ses points témoins détectés dans la région appartiennent à une ou plusieurs exceptions déclarées; les raisons et comptes restent dans le rapport. Une exclusion est un jugement documenté, pas une preuve d'absence de contact.

Codes : 0 = aucune traversée inexpliquée détectée dans le périmètre, 1 = traversée à examiner, 2 = contrat/fichier non pris en charge ou invalide. Un code 1 peut signaler une fixation, un emboîtement voulu ou une interaction visuellement invisible; examiner les coordonnées, le modèle et une vue du moteur avant arbitrage. Un code 0 ne prouve ni absence d'intersection globale, ni collisions du moteur, ni qualité artistique. En cas d'ambiguïté utiliser une coupe, une mesure de distance, des tests moteur et une revue indépendante. Épingler la révision du noyau et enregistrer le SHA-256 du GLB et du contrat. Pour revenir en arrière supprimer l'appel optionnel, sans modifier la fabrication.

Voir aussi le [skill de revue artistique 3D](../../../skills/scene-3d-art-review/SKILL.md) et le [lint source par argument](../source-qa/README.md#diagnostic-des-littéraux-darguments).

## Diagnostic de composition planaire (préflight facultatif)

`composition_diagnostic.py` donne des indices reproductibles de manque de mobilier
ou de longs segments de mur sans élément **avant** de lancer le moteur. Il ne rend
pas les scènes, ne certifie pas les collisions, et ne juge jamais la beauté.
Le consommateur convertit son plan explicite (pièces, mobilier, décor mural,
ouvertures) dans le repère horizontal commun et lui donne les boîtes de chaque étage.
Ne pas confondre murs, objets purement structurels et mobilier ; documenter les
exclusions de circulation voulues, et les ouvertures ou pans volontairement nus.

```sh
python -B tools/game-development/scene-3d/composition_diagnostic.py contrat.json
```

```json
{
  "schema": "composition-diagnostic/1",
  "grid_step": 0.5,
  "far_distance": 2.0,
  "wall_near": 0.25,
  "warn_far_fraction": 0.45,
  "warn_wall_run": 3.0,
  "levels": [{
    "id": "level-0",
    "rooms": [{"id": "living", "purpose": "domestic", "bounds": [[0,0,10,5]],
               "exclude": [[4.5,0,5.5,5]]}],
    "walls": [{"id": "south", "segment": [0,0,10,0]}],
    "objects": [
      {"role": "furniture", "bounds": [1,1,3,2]},
      {"role": "wall-decor", "bounds": [6,0,8,0.1]},
      {"role": "opening", "bounds": [4.5,0,5.5,0.1]}
    ]
  }]
}
```

Les rectangles ont l'ordre min-x, min-z, max-x, max-z et des dimensions
strictement positives. Les segments de mur doivent être parallèles à X ou Z.
Une pièce peut être une union de rectangles avec zones à exclure (échantillons
hors sol, vides, circulation). La grille est ancrée à l'origine mondiale aux
centres de cellules ; doublons de grille éliminés pour chaque pièce. Le coût des
échantillons candidats est plafonné par `max_grid_samples` (200 000 par défaut).
Le plus proche rectangle de mobilier du niveau donne fraction occupée, fraction
de points au-delà de `far_distance`, 95e percentile et maximum de distance.
Sans mobilier, la fraction lointaine vaut 1 et les distances restent nulles.
Ce calcul traverse éventuellement murs ou obstacles ; aucune garantie de chemin.

Pour un mur, on projette sur son axe les boîtes adjacentes à moins de
`wall_near` unités (distance orthogonale à la ligne), on tronque les
intervalles à la longueur déclarée et on calcule une union sans double compte.
Le rapport conserve séparément mobilier, décor mural, ouvertures et longueur
du plus long intervalle non couvert. Les fractions des catégories peuvent se
recouvrir : ne pas les additionner. Ce n'est pas une surface visuelle : une
boîte englobante peut masquer un espace, l'élévation, les matières, la
géométrie creuse et le cadrage ne sont pas représentés.

Les seuils d'avis sont facultatifs, fixés avant mesure et par type de pièce
dans le contrat du projet (les valeurs d'exemple ne sont pas des normes).
Le statut 0 signifie diagnostic calculé, même si des avertissements existent.
Le statut 2 signifie contrat invalide. Les avis n'interdisent ni ne permettent
une livraison ; une grande nef, un corridor ou un atelier de danse peuvent
légitimement être vides. Les mesures ne distinguent pas un beau décor d'objets
jetés aléatoirement. Confronter les avertissements aux vues engine jour/soir,
au témoin artistique et à la revue indépendante ; regarder aussi les pièces
dont les indicateurs sont faibles. Conserver les faux négatifs et corriger
la sélection des boîtes si elle ne représente pas ce qui est visible.
La révision du noyau et le SHA-256 du contrat rendent la mesure reproductible.
Retirer cet appel optionnel suffit pour revenir au workflow précédent.


## Proposition de placement planaire sémantique (facultative)

`semantic_layout.py` génère un **projet de placement** de modules à partir
de boîtes englobantes déclarées, affectées à des zones fonctionnelles. Il ne
modélise pas les meubles, ne prouve pas qu'un joueur peut circuler et ne décide
pas de la qualité artistique. Les dimensions réelles et les empreintes des
maillages doivent être vérifiées séparément avec les outils de scène.
La graine modifie les variantes et la disposition, pas les couleurs seules.

```sh
python -B tools/game-development/scene-3d/semantic_layout.py contrat.json --seed 13
```

Contrat "semantic-layout/1" : `room` rectangle [xmin,zmin,xmax,zmax],
`reserved` rectangles à garder libres (portes, volées, circulation),
`zones` dictionnaire de rectangles, `modules` liste d'objets
avec id, role, zone et variants (chacun mesh, footprint [largeur,profondeur],
orientations optionnelles parmi 0,1,2,3 quarts de tour entiers distincts,
geometry_sha256 facultatif mais complet et distinct au sein des variantes
lorsqu'il est déclaré). `wall:true` exige une proximité à la paroi
`wall_max_distance` (0,60 unité par défaut ou clearance si plus grande)
et une orientation tournée vers l'intérieur depuis la paroi la plus proche.
Déclarer clearance (0,15 par défaut), grid_step (0,50),
et adapter ces valeurs à l'unité du projet. Les zones et réservations
doivent rester dans la pièce. Les sorties coordonnées et rotation ne
remplacent pas l'adaptateur de scène.

Le calcul énumère la grille et orientations (budget total 150 000 candidats,
128 modules maximum), filtre par limites et distances, puis classe à proximité
du centre de zone avec perturbation déterministe de la graine et garde 225
candidats par module. La recherche par retour arrière est limitée à 30 000
visites ; un échec signifie uniquement « aucune proposition trouvée dans
ces limites », pas une preuve d'impossibilité. Des variantes peuvent rester
non choisies. Code 0 = proposition produite, 2 = entrée invalide ou recherche
sans solution. Rapport JSON avec empreinte SHA du contrat, paramètres,
visites, placement et signature déterministe. Une signature différente ne
prouve pas une différence perceptuelle. Aucun export de modèle, rendu, test
de collision 3D ou cheminement. Vérifier les dimensions et les témoins
géométriques indépendamment des chaînes déclarées, puis tester le moteur,
inspecter les vues jour/soir et relire le décor.

## Diagnostic géométrique de cadrage (facultatif)

`camera_diagnostic.py` échantillonne des rayons dans le champ d'une caméra
sur les triangles GLB explicitement placés. Un arbre AABB par maillage
réutilisé permet de tester les occurrences rigides sans dupliquer les
triangles de chaque exemplaire. Ce contrôle ne remplace ni rendu ni revue.

```sh
python -B tools/game-development/scene-3d/camera_diagnostic.py salle.glb vues.json
```

Contrat `camera-diagnostic/1` :

```json
{
  "schema": "camera-diagnostic/1",
  "grid": [33, 19], "near": 0.05, "far": 100, "close_distance": 0.60,
  "objects": [
    {"id": "mur", "mesh": "Wall", "role": "architecture"},
    {"id": "table", "mesh": "Table", "role": "mobilier",
     "translation": [0, 0, -3], "yaw": 0,
     "front": {"point": [0, 1, 0], "normal": [0, 0, 1]}}
  ],
  "excluded_meshes": [
    {"mesh": "Collision", "reason": "Volume physique invisible dans le moteur"}
  ],
  "views": [
    {"id": "entree", "eye": [0, 1.65, 0], "target": [0, 1, -3],
     "fov_vertical_deg": 68, "aspect": 1.7777778, "focus_ids": ["table"]}
  ]
}
```

Toutes les occurrences ont un identifiant unique; chaque maillage GLB
doit être placé ou exclu explicitement avec une raison (notamment les
volumes de collision invisibles, qui faussent gravement les occultations).
Ne pas omettre silencieusement les fenêtres, décors ou accessoires.
Position et axe vertical du moteur doivent être adaptés par le projet.
Le noyau suppose `+Y` vertical, regard cible, FOV vertical et rotation
rigide en radians autour de +Y, sens main droite; la pose avance
x'=c*x+s*z, z'=-s*x+c*z. Aucun parent transformé, skin, animation,
mise à l'échelle, caméra orthographique, shader dynamique ou matériau
transparent simulé. `up` facultatif vaut [0,1,0]. `front` facultatif
déclare une ancre et normale locales, pas une face inférée.
Les dimensions impaires 3..81 incluent le rayon central, le budget
occurrences × vues × rayons est plafonné à 50 millions. Les distances
utilisent les unités d'entrée; la portée est mesurée le long des rayons,
pas une réplique exacte du clipping du moteur.

Le rapport décrit les fractions de rayons par objet, rôle, index de
matériau GLB, fraction proche, distance centre/minimum/médiane des impacts,
objet dominant, une grille des premiers objets touchés, fraction de
rayons frappant une cible déclarée et cosinus d'orientation vers une face
explicitement déclarée. Toutes les fractions ont pour dénominateur
le nombre total de rayons. Les rayons sans impact restent visibles;
les égalités sont départagées par identifiant puis ordre géométrique.
Une normale déclarée permet une mesure avant/arrière mais ne certifie
ni la visibilité de cette face ni la validité de l'ancre.

Utiliser à paramètres identiques pour comparer des vues réellement
prévues avant/après correction, détecter les surfaces proches ou
dominantes, et cibler la revue d'un grand pan nu ou d'un objet masqué.
Les regroupements de maillages peuvent fusionner des objets visuels,
les catégories sont fournies par le projet; les couleurs de sommets,
textures, transparence, culling, lumière, UI, overrides et effets du
moteur ne sont pas analysés. De petits détails peuvent échapper à la
grille. Une caméra proche peut être un gros plan voulu; un fort taux
d'architecture peut être pertinent dans un corridor. Un objet visible
ne prouve pas qu'il montre sa face utile. Aucune valeur n'est un seuil
esthétique universel. Le statut 0 signifie diagnostic calculé seulement,
2 contrat invalide; les empreintes des fichiers permettent une reprise.
Comparer aux images réelles, noter les faux positifs/négatifs et ne
jamais en faire un verdict automatique. Retirer cet appel facultatif
suffit pour revenir au workflow précédent.

## Diagnostic de parcours par capsule (facultatif)

`capsule_route.py` calcule la distance entre l'axe vertical d'une
capsule et les triangles d'un ou plusieurs maillages physiques explicites,
sans démarrer le moteur. Utile avant import pour localiser un dégagement
insuffisant près d'un meuble, d'une cloison ou d'un garde-corps.

```sh
python -B tools/game-development/scene-3d/capsule_route.py scene.glb parcours.json
```

Contrat `capsule-route-diagnostic/1` (coordonnées XYZ des pieds, +Y vertical,
unités cohérentes avec le GLB et le moteur) :

```json
{
  "schema": "capsule-route-diagnostic/1",
  "collision_meshes": ["Collision"],
  "radius": 0.31, "height": 1.79, "probe_radius": 0.34,
  "step": 0.05, "grid_cell": 0.55, "support_tolerance": 0.025,
  "stations": [{"id":"table", "foot":[0,0,-2]}],
  "route": [[0,0,0], [0,0,-2], [0,1,-2]]
}
```

Les maillages doivent être des triangles GLB statiques avec une seule
occurrence racine et transformation identité, comme pour le diagnostic
inter-lots. Sélectionner les **volumes de collision réellement utilisés**,
pas nécessairement la géométrie visible. Le rayon et la hauteur totale
sont obligatoires (hauteur >= 2 rayon). La colonne de capsule va de
pied+rayon à pied+hauteur-rayon. `probe_radius` est une marge facultative
>= rayon (par défaut rayon), `step` le pas maximal d'échantillonnage
horizontal (défaut rayon/6), `grid_cell` la cellule spatiale (défaut deux
fois la marge). `support_tolerance` (défaut zéro) exclut explicitement
les triangles dont le sommet le plus haut est au niveau du pied plus
cette tolérance ; le rapport compte les candidats de support ignorés.
Ce choix peut masquer un petit obstacle et doit correspondre à la
politique du moteur. Ne jamais ignorer une rampe complète silencieusement.

Le noyau détermine par intersection segment/triangle, distances des
extrémités au triangle et distances segment/arêtes la plus petite
distance à une surface, avec cas dégénérés et préfiltre AABB sur grille
XZ. Les stations et sommets de parcours sont sondés. Les segments de
même hauteur sont échantillonnés avec leurs extrémités ; les transitions
de hauteur sont signalées non testées, jamais rabattues à plat.
Les budgets sont 100 000 échantillons et 2 millions de références
de grille, au-delà le contrat est refusé pour éviter un calcul démesuré.

`within_capsule_radius` signale une surface strictement dans le rayon ;
`at_radius_or_probe_margin` distingue contact limite/marge ;
`no_surface_within_probe` signifie qu'aucune surface sélectionnée n'a
été mesurée dans la marge (distance `null`, pas distance infinie ou
valeur inventée). Le rapport fournit le triangle et point témoin pour
chaque proximité, les paramètres, compteurs, et empreintes des fichiers.
L'égalité au rayon est un contact possible, pas une preuve de passage.
La sortie 0 signifie diagnostic effectué, 2 contrat invalide.

Ce diagnostic ne prouve pas l'absence de pénétration dans un solid fermé
si l'axe est déjà entièrement à l'intérieur sans surface proche ; il
ignore les sollicitations dynamiques, glissement, appuis mobiles,
escaliers, routage automatique, et les contacts entre échantillons.
Une marche ou un appui voulu peut déclencher un signalement près d'une
transition. Montrer les écarts, ne pas convertir les valeurs en verdict
automatique. Conserver les tests natifs d'occupation de capsule,
de cheminement et de retour, et la revue graphique. L'adaptateur du
consommateur convertit les coordonnées, paramètres et collisions ; supprimer
cet appel facultatif revient à l'ancien protocole sans changement de jeu.

## Diagnostic facultatif des éventails géométriques étroits

```sh
python -B tools/game-development/scene-3d/spike_fans.py art.glb --mesh shop_jewels --out spikes.json
python -B -m unittest discover -s tools/game-development/tests -p test_spike_fans.py -v
```

L'outil relève des sommets incident à au moins quatre triangles et quatre voisins soudés, dont chaque arête est longue par rapport au diamètre des voisins et dont les voisins occupent une bande mince transversalement à l'axe. Il détecte notamment une erreur de hauteur absolue injectée dans une série de petits objets. Les seuils (`--weld`, `--min-faces`, `--min-length`, `--diameter-ratio`, `--max-axial-ratio`) sont explicitement paramétrables dans les unités du maillage : 1e-5, 4, .18, 4, .30. Par défaut tous les maillages ; répéter `--mesh` pour sélectionner des noms exacts. La sortie JSON rapporte SHA-256 du GLB, seuils effectifs, sélection, base/apex, distances, ratios, incidence, nombre d'alertes ; aucun score esthétique, pas de verdict. Les faces topologiquement dupliquées après soudure sont ignorées et l'ordre des triangles n'influence pas les résultats. Un filament, une pointe décorative ou une forme conique intentionnelle peuvent déclencher une alerte ; les fautes hors de ce motif peuvent échapper. L'analyse est locale ; le décodeur strict exige une occurrence racine unique de chaque maillage sélectionné dans la scène active et une transformation identité (sans champs de transformation, peau, poids ni extensions). Une instance multiple, un nœud enfant ou un nœud transformé est refusé, pas silencieusement traité comme identité. L'outil ne remplace ni contrôle de rendu ni contrôle physique. La comparaison de diamètre peut être quadratique au voisinage d'un apex de degré extrême. Un résultat positif est une invitation à inspecter la recette ; zéro ne certifie pas la géométrie.

## Profil facultatif des surfaces et matières GLB

```sh
python -B tools/game-development/scene-3d/mesh_finish_profile.py art.glb --mesh furniture --out finish.json
python -B -m unittest discover -s tools/game-development/tests -p test_mesh_finish_profile.py -v
```

Sélectionner des noms de maillages exacts (répéter `--mesh`, défaut tous), triangled embedded GLB statique. Le rapport SHA-256 détaille par primitive : dimensions, surface et distribution d'aires locales, triangles à aire nulle et petite aire positive relative à l'étendue maximale (`--relative-area`, défaut 1e-10), présence/count/type des attributs, longueurs de normales et tangentes float32 (écart à l'unité >.01), triangles UV nuls et distribution racine aire UV/aire locale, facteurs PBR et textures déclarés, présence du jeu UV associé. Les UV normalisées/entières, sparse et compressées ne sont pas décodées par ces diagnostics de valeurs. Les canaux COLOR_n VEC3/VEC4 float32 ou UINT8/UINT16 normalisés intégrés sont décodés : plages/quantiles, nombre de valeurs distinctes et valeurs hors [0,1] par canal; les données sparse/externes/compressées restent explicitement non évaluées. La variation de valeurs ne prouve ni richesse de couleur ni rendu correct. Les positions et indices statiques non comprimés restent requis. Une UV répétée, des faces minuscules, un modèle peu segmenté, une roughness uniforme ou un canal absent peuvent être des choix intentionnels. Aucun seuil de qualité ni certification. Les nœuds, rotations, répétitions, texture pixels, cartes de normales et transformations de texture ne sont pas évalués ; le rapport n'affirme pas le matériau rendu par un shader personnalisé ou un override moteur.

Si (et seulement si) le contrat du projet utilise un canal UV comme ID de couche entier dans x, indiquer `--layer-uv TEXCOORD_1` ou le nom réel. Le rapport donne l'histogramme de triangles dont les trois coins ont même entier à 1e-4 près et compte les triangles mixtes/non entiers. Il n'attribue aucun nom/sémantique à ces codes. Les données de texture transformées ou normalisées non décodées restent explicites. Le profil est un complément à la revue rapprochée ; ne pas présenter facteur du GLB comme valeur effective dans le moteur ni un profil comme mesure de chanfrein ou beauté.

## Diagnostics facultatifs d'appui des objets et de position des vues

`mesh_support_gap.py` signale de petits écarts verticaux entre composantes soudées d'un même maillage (objet et étagère ou plateau). Lancer `python mesh_support_gap.py modèle.glb --mesh Meuble --out rapport.json`. Les rayons sous des sommets et centroïdes proches du bas interpolent exactement les triangles voisins en projection et rapportent les enveloppes des composantes sous-jacentes, couverture et distances min/médiane/max. Sélection et paramètres explicites, par défaut unités locales : soudure 1e-5, bande de base .002, intervalle écart (.005,.08], dimension minimale .035 sur chaque axe, 24 points maximum et couverture .5. Les tolérances métriques supposent une échelle en mètres vérifiée. Un composant peut n'être qu'un segment d'un assemblage ; suspension, relief, joints et appuis légitimes peuvent alerter. Le diagnostic ne teste ni la stabilité, ni tous les contacts externes, ni les écarts hors intervalle, ni l'art. Une absence d'alerte ne prouve pas l'appui. Rejouer même configuration sur deux GLB exacts ; ne pas déplacer automatiquement les objets.

`instance_support_gap.py` complète ce diagnostic lorsque les objets et leurs supports sont des **instances distinctes** (ex. coupe posée sur un comptoir indépendant). Contrat explicite des maillages et occurrences, translation + yaw autour de +Y, compatible avec les transforms de `camera_diagnostic/1`, cibles et supports sélectionnés, centre témoin indépendant et échantillons de semelle. Rapporte couverture, écarts signés et triangles sous-jacents ; il réutilise le noyau de `mesh_support_gap.py` sans supposer de support implicite ni délivrer un verdict physique. Voir [contrat et limites](INSTANCE_SUPPORT_GAP.md) et `python -B -m unittest discover -s tools/game-development/tests -p test_instance_support_gap.py -v`.

`view_feet_diagnostic.py` contrôle l'espace au pied et à la tête des poses de caméra à hauteur de joueur, indépendamment du FOV, des cibles et du cadrage. `python view_feet_diagnostic.py modèle.glb contrat.json --out rapport.json`. Exemple de contrat synthétique (adapter les valeurs au moteur, unités locales Y vertical) :

```json
{"schema":"view-feet-diagnostic/1","collision_meshes":["SolEtObstacles"],"radius":0.31,"height":1.79,"eye_height":1.67,"eye_support_tolerance":0.23,"foot_ray_half":0.128,"head_ray":0.133,"max_downward":30,"minimum_eye_normal_y":0.75,"minimum_foot_normal_y":0.661,"capsule_lift":0.023,"grid_cell":0.55,"views":[{"id":"face","eye":[0,1.67,0]}]}
```

Chaque vue (ID unique, vecteur œil) donne la surface sous l'œil, l'écart de hauteur, le sol autour du pied calculé, la tête, et une surface entrant dans le rayon de la capsule via la distance axe-triangle. Les normales sont mesurées en valeur absolue pour cette intersection géométrique double face ; les égalités de profondeur à un bord sont conservatrices. La pente applique le terme rayon × (1/n_y − 1) au décalage explicite de la capsule. Aucun drapeau vue surélevée ne contourne ces vérifications : une caméra libre peut être légitime mais reste distincte d'une vue jouable. Appuis à plusieurs niveaux testés par le rayon au niveau exact, pas une projection planaire. Les deux outils utilisent le décodeur GLB racine identité, surfaces explicites dans le repère local, pas d'animation ou de transformation cachée. Ils sont des alertes complémentaires aux contrôles de parcours (`capsule_route.py`) et de cadrage ; pas de collision native, de containment volumique, d'accessibilité, de preuve de contact, de certification de qualité ou de rendu. Corriger le plan sur témoin, puis refaire le même test natif et la revue visuelle.

## Comparaison facultative des silhouettes pour LOD

Avant une réduction de géométrie d'un objet **secondaire**, conserver le modèle source et exporter les deux géométries triangulées statiques, dans le même repère, unité, origine et pose, sans recentrage ni alignement automatique. Un JSON par maillage : `{"vertices":[[0,0,0],[1,0,0],[0,1,1]],"triangles":[[0,1,2]]}`. Les indices sont entiers, base zéro; aucun sommet inutilisé. Aucune texture, transformation, instance, peau ou animation n'est interprétée. L'adaptateur doit les appliquer explicitement avant export. Le JSON ne doit contenir que les données autorisées.

```sh
python -m pip install -r tools/game-development/scene-3d/requirements-silhouette.txt
python -B tools/game-development/scene-3d/mesh_silhouette_lod.py reference.json candidate.json --up z --out silhouettes.json
python -B -m unittest discover -s tools/game-development/tests -p test_mesh_silhouette_lod.py -v
```

Axe vertical `--up y` (comme glTF) ou `--up z` (comme Blender) obligatoire; adapter le repère du consommateur. Seize vues orthographiques par défaut (8 azimuts × 2 élévations 0/25°), remplacer par des `--view AZ,EL` explicites en degrés (jusqu'à 64), même résolution `--size` 320 et marge `--margin` .05 si l'on compare les rapports. La boîte commune projetée fixe l'échelle et l'origine; le raster Pillow binaire double face conserve trous dans silhouette et union de triangles, sans profondeur ni anticrénelage. AABB signé et delta absolu, nombre de triangles et réduction (peut être négative), triangles exactement dégénérés exclus des masques mais comptés, IoU = intersection/union des masques, aires en pixels, SHA256 bruts des entrées, paramètres et version Pillow. Une vue sans aire projetable est signalée non évaluée; la rasterisation peut créditer 1 pixel à une ligne. Pixels, vues et seuils doivent rester comparables. Les fichiers de sortie existants ne sont jamais écrasés; 0 = diagnostic exécuté, 2 = entrée invalide. Budgets bornés (500 000 sommets/triangles par forme, 8 millions de triangles-vues, taille 32–1024 pixels).

**Aucun seuil automatique.** Une silhouette identique peut masquer une cavité bouchée, mauvais assemblage, UV, normales, ombrage, occultation, déformation ou détails plus fins que le pixel. Aucun LOD généré, aucune simplification d'objet vedette par cet outil. Les relevés réels à angles et distances normales et rapprochées, les changements de lumière et la revue indépendante demeurent nécessaires, et le modèle source doit rester disponible. Un désaccord de silhouette invite à revoir la réduction plutôt qu'à changer le seuil. Garder les rapports du projet dans le projet.

## Diagnostic facultatif des recouvrements coplanaires alignés

[coplanar_axis_probe.py](COPLANAR_AXIS_PROBE.md) examine, dans un maillage sélectionné, des triangles presque situés sur un même plan d'axe local avec aire projetée commune positive. Il complète le diagnostic strict inter-lots, notamment sur des joints superposés et des artefacts sombres. Le total est **une somme par paires, non une union**. Les normales opposées restent signalées, les contacts de bord d'aire nulle non. Les jointures voulues sont légitimes; un budget dépassé refuse le diagnostic plutôt que de tronquer. Pas d'analyse des transformations d'instances, des rotations arbitraires ou du contexte shader; zéro alerte ne certifie pas l'absence de z-fighting ni la qualité. Contrôler le rendu natif, les coordonnées et le contact avant correction.

```sh
python -B tools/game-development/scene-3d/coplanar_axis_probe.py modele.glb --mesh meuble --out rapport-neuf.json
```

## Primitives facultatives de tressage métrique

[API du tressage volumétrique](TRESSAGE_ARTISANAL.md) : axes elliptiques, brins alternés et sections lissées, faces et UV via récepteur Python. Outil de construction (pas un diagnostic QA), sans Blender obligatoire. Les fonds, contacts, silhouettes, éclairage, collisions, LOD et la revue esthétique restent à la charge de l'auteur et du consommateur.

## Recherche facultative de pose de suspension

`ceiling_mount_probe.py` propose un petit décalage horizontal d’une occurrence rigide de suspension au plafond, sur grille bornée, depuis les triangles GLB et les poses déclarées. Appui du vrai sommet du maillage sur un support désigné dans une bande d’enfoncement, contacts autorisés seulement dans la zone cap explicite et zéro traversée stricte hors raccord. Réutilise les noyaux de projection et intersection, ne déplace rien. [Contrat et limites](CEILING_MOUNT_PROBE.md) ; tests `python -B -m unittest discover -s tools/game-development/tests -p test_ceiling_mount_probe.py -v`.

## Panneaux à couleurs échantillonnées

[API facultative `sampled_panel_grid.py`](SAMPLED_PANEL_GRID.md) : grille plane métrique, axes uniformes ou segmentés, UV et couleurs de coins continues. Le cache évite de répéter les appels d’un sampler pur, centre conservé, ordre exact des faces. Le motif, le récepteur, la matière, la résolution, le cadre et le rendu restent à la charge du consommateur. Tests indépendants sans moteur. Aucun asset ni diagnostic artistique.

## Primitives facultatives d’ornements et plateaux

[API métrique](ORNEMENTS_PLATEAUX.md) : reliefs fermés, jetons décoratifs, grille hexagonale et joints paramétrés. Adaptateur de faces, pas de GLB prêt à publier, ni mécanique jouable, ni qualité certifiée.

## Répétitions exactes de maillages par zones (facultatif)

[Contrat `mesh_variation.py`](MESH_VARIATION.md) : compare les payloads GLB exacts d'occurrences déclarées, en distinguant réutilisation architecturale ou de stock intentionnellement déclarée, collections privées/objets vedettes à relire, et changements d'attributs à coordonnées/indices identiques. Aucun seuil de beauté, aucune inférence de symétrie ni de visibilité. Le diagnostic n'examine pas les composants dupliqués déjà fusionnés dans un même maillage. Il complète l'audit inter-intérieurs sans le remplacer. Tests synthétiques locaux, aucune migration.

## Profil topographique de régions explicites

[Diagnostic facultatif de topographie](MESH_REGION_TOPOGRAPHY.md) : mesurer la plus haute intersection dans une tranche Y déclarée sur une grille XZ de centres de cellules, comparer la couverture, le relief et les hauteurs normalisées de régions nommées. Contrat et asset épinglés par SHA-256, aucune transformation implicite. Ne pas traiter une absence de hit comme un trou sans attendu documenté et preuve visuelle ; pas de gate artistique ou physique. Contrôles natifs et preuve rapprochée séparés.

## Continuité échantillonnée de joints explicites

[Diagnostic facultatif](MESH_SEAM_CONTINUITY.md) : rayons horizontaux finis sur chemin, normale, hauteurs et maillages explicitement déclarés ; exclusions motivées jamais comptées comme hits. Source/contrat épinglés par SHA-256. Un manque demande inspection, un hit n’établit ni continuité complète ni approbation visuelle. Contrôles natifs séparés.

## Écart vertical projeté entre deux surfaces déclarées

[Diagnostic facultatif](MESH_PROJECTED_CLEARANCE.md) : extrema du différentiel affine sur les polygones d’intersection XZ des triangles et aire cumulée par paires. Contrat local Y-up, support/face du dessus ou dessous et ROI explicites, sans modification de modèle. Complète la topographie échantillonnée et les appuis. Une absence de recouvrement n’est pas une réussite ; examiner les omissions, la couverture et les images natives.
