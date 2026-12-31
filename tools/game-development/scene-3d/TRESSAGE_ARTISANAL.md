# Primitives métriques de tressage volumétrique (API Python)

Construire des brins et montants tridimensionnels originaux sur un profil d'ellipse, y vers le haut, unités métriques, sans Blender ni moteur obligatoire. La sortie est envoyée au récepteur de faces fourni par l'appelant, pas un GLB prêt à publier. L'assemblage du panier, fonds, poignées, matériaux, niveau de détail et collisions relève de l'adaptateur de production. Pas de physique, de garantie d'intersection globale, ni de remplacement automatique des objets.

- `trame_vannerie(profil, nb_montants, nb_rangs, r_montant, r_brins, amplitude=None, segments=4)` renvoie les axes explicites `montants/rangs`, pitch/amplitude/segments. Le profil contient au moins deux triples finis hauteur/rayon X/rayon Z, hauteurs croissantes. Montants pairs 8..64, rangs 3..40, segments entiers 4..12. Alternance réelle des centres sur les normales elliptiques; pitch minimum par diamètre des rangs.
- `tige_tressee(m, points, r, ton, mat, reference=(0,1,0), n=8, fermee=False)` produit un tube lissé métrique et les normales analytiques, UV et faces de fermeture si ouvert. Référence finie et transverse aux tangentes; pas de point adjacent dupliqué. Le récepteur implémente `m.face(points, ton, mat, uv=..., normales=...)` et accepte ces paramètres optionnels. Le résultat compte anneaux, faces et longueur.
- `poser_vannerie(m, profil, ..., palette, mat, segments=4)` assemble les rangs et montants rehaussés par deux anneaux de bord; couleurs de la palette non vide et matière fournies par le consommateur. Chaque brin réel peut être contrôlé séparément. N'interpréter ni variation de couleur seule ni différence de densité comme qualité artistique supérieure.

```python
import sys
sys.path.insert(0, "tools/game-development/scene-3d")
from tressage_artisanal import poser_vannerie

class Preview:
    def __init__(self): self.faces = []
    def face(self, points, ton, mat, **attrs):
        self.faces.append((points, ton, mat, attrs))

mesh = Preview()
n = poser_vannerie(mesh, [(0., .20, .14), (.36, .28, .23)], 16, 10, .008, .006, ["cream", "wood"], "weave")
assert n == len(mesh.faces)
```

Tests hors moteur : `python -B -m unittest discover -s tools/game-development/tests -p test_tressage_artisanal.py -v`. Pas d'accès réseau ni donnée de projet. Le témoin de parité V1 compare exactement les faces historiques sur le même runtime et trois signatures quantifiées à 1e-10 en interplateforme; les tests palette/matières sont distincts. Aucune simplification ou baisse de densité appliquée à une scène existante. Différences sur paramètres valides démontrées localement. Pour le jeu, vérifier les appuis, contacts, alignements de texture, identité des poses et le rendu natif avant de remplacer une ancienne recette; conserver sa version épinglée.

This version adds input validation to the metric wicker rod/ellipse weave prototype; no valid-domain geometry algorithm is changed, no dependency on game data. Baseline code SHA-256 `2d71b44aee62b7c368a08986bf59719175978148b11397377bd3193346d093c2`; the three synthetic outputs are compared byte-for-byte as Python face data to the immutable V1 fixture on the same interpreter. Cross-platform floating point/libm differences are not byte-identical; normalized signatures round floats to 1e-10, normalize signed zero, and cover positions, normals and UV. No GLB-wide identity claim. Count parameters (including tube subdivisions) must be actual integers, not floats or bools. A reference is finite XYZ, transverse to every tangent. Adjacent duplicate points, and a duplicated closing point for a closed tube, are rejected instead of inventing a frame. Profile needs at least two finite XYZ-tuples of (height, radius X, radius Z), strictly increasing height, positive radii. Palette must not be empty. Tests assert ValueError and no faces emitted for these inputs. Original already-authored recipes embed their pinned source and are not rewritten.

See command above. Five tests, including varied invalid witnesses, three exact same-runtime and portable quantized signatures, alternating over-under crossings and welded edges/normals. Other geometric intersections still require authorship and QA; this is not structural physics.
