# Contrôler une scène 3D

Cette capacité réunit deux opérations indépendantes. La première contrôle les maillages et leurs placements après export. La seconde compare les rendus et les temps de trame de Godot. Le [skill](../../../skills/scene-3d-qa/SKILL.md) explique quand les employer. [Historique, licences et essais comparatifs](PROVENANCE.md).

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
