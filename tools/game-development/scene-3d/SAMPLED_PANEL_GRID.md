# Générer des panneaux à couleurs échantillonnées

`sampled_panel_grid.py` est une primitive **facultative de construction** en Python standard, sans Blender, destinée à un panneau plan dont la couleur RGB est fournie par une fonction pure et déterministe. Aucun tableau, texture, opération de rendu ou importation d'actifs n'est fourni. Le consommateur choisit le motif, la matière, la topologie périphérique, les couleurs, la résolution, et valide la scène finale. Le code n'est pas un diagnostic ni une certification visuelle.

## Contrat métrique

Utiliser `uniform_axis(n)` (n intervalles réguliers) ou `segmented_axis([(a,b,n),...])` (de −1 à +1, plages contiguës et croissantes, entiers positifs). Les valeurs retournées peuvent aussi être transmises sous forme de liste/tuple strictement croissant commençant à −1 et finissant à +1. `emit_panel(receiver, sampler, xs, ys, width=..., height=..., base=0, z=0, slope=0, uv_scale=1, material=..., max_cells=200000)` émet des quads Y-up dont la normale regarde +Z. Unités libres homogènes, dimensions positives finies, pente absolue ≤16. Le point `(x, base+y, z-slope*y)` a x dans `[−width/2,width/2]` et y dans `[0,height]`. UV continu métrique `(x/uv_scale,y/uv_scale)`, normale `normalize((0,slope,1))`. Les contours et l'assemblage (dos, épaisseur, cadres, jonctions, support) restent à créer dans le consommateur.

Le sampler reçoit deux coordonnées normalisées dans [−1,+1], retourne une chaîne RGB hexadécimale six caractères sans `#`. Il doit être pur (aucun temps, état ou hasard externe non fixé). Chaque coin est calculé une fois et réutilisé dans les quads voisins. Chaque centre est aussi calculé, car certains récepteurs utilisent ce paramètre séparé. Le récepteur possède cette forme : `receiver(points, teinte, material, uv=[...], tons=[...], normales=[...])`; il doit gérer ses propres réponses d'orientation, couleur, transformation et export. `tons` fournit quatre coins dans l'ordre des points. Échantillon de centre conservé dans `teinte`. Le cache n'implique pas que les sommets seront fusionnés par le récepteur ou l'exportateur.

Exemple sans dépendance :

```python
from sampled_panel_grid import uniform_axis, segmented_axis, emit_panel
faces = []
def receive(*args, **kwargs):
    faces.append((args, kwargs))
def sample(x, y):
    return f'{round(127+100*x):02x}{round(127+100*y):02x}87'
x = segmented_axis([(-1, -.4, 8), (-.4, .4, 32), (.4, 1, 8)])
y = uniform_axis(48)
report = emit_panel(receive, sample, x, y, width=.9, height=1.2,
                    slope=.1, uv_scale=.84, material='canvas')
```

Retour : nombre d'intervalles, faces, échantillons coins/centres/total. Une entrée malformée, non finie, axe local/monde-Y/UV/normalisé collapsé en flottants, coordonnées dérivées non finies, sortie sampler invalide ou budget dépassé refuse l'émission avant l'appel récepteur. Si le sampler ou le récepteur lui-même lève une exception, celle-ci est propagée ; le récepteur peut toutefois avoir déjà consommé des faces si lui-même échoue. Budget par défaut 200 000 cellules, jamais plus (listes d'axes limitées aussi). Les coins et centres sont stockés en mémoire avant émission, coût O(nx*ny), aucune garantie de temps ou RAM du récepteur. Le nombre théorique d'appels vaut `(nx+1)*(ny+1)+nx*ny` contre `5*nx*ny` dans la version directe, pour le contrat centre+quatre coins. Une fonction sampler impure ne présente pas de parité garantie.

## Vérification

`python -B -m unittest discover -s tools/game-development/tests -p test_sampled_panel_grid.py -v` : huit tests synthétiques (axes, budget, cache, continuité, orientation, UV métrique, parité directe, entrées/couleurs invalides, pas d'émission partielle sur erreur sampler). La fixture de parité reproduit la méthode directe avec une fonction synthétique, sans exporter un vrai motif. Rejeux privés autorisés : trois formes de grille (une centrale adaptative et deux uniformes), parité binaire des faces (positions, normales, UV, couleurs et ordre), tailles 7020/4032/840 faces, appels sampler 35100→14209, 20160→8193, 4200→1739. Temps observés de 2.08× à 2.40× dans deux microbenchmarks locaux avant/après durcissement, médianes de trois passages chacun, empreintes et compteurs identiques ; ne constitue ni une promesse de gain Blender/global, ni une réduction de taille GLB (le cache préserve les faces). Le choix de résolution peut réduire les faces, mais risque de perdre traits/couleurs et doit être vérifié par rendus contrôlés ; aucun choix automatique de grille ni score esthétique. Les motifs, fichiers, images, identités et rapports bruts restent chez le consommateur.

Exemple de compromis mesuré (comparaison privée autorisée, non auditable publiquement) : deux grands panneaux à motif identique, densité uniforme 114×114 (12996 quads chacun), grille segmentée 78×90 (7020), résolution centrale équivalente et périphérie moins dense. Plan, caméra, lumière et motif inchangés. Ensemble GLB 26 146 024→23 779 524 octets (−9,05%), triangles uniques 262838→238934 (−9,09%), occurrences triangulées rendables avant culling 294464→270560 (−8,12%). Le cache seul ne produit pas cette économie : c’est la grille choisie. Le rendu CPU rapproché 560×315 n’est **pas identique** : erreur moyenne absolue canal 0.386/255 plein cadre, 1.36/255 zone toile et 1.79/255 zone centrale du visage (ROI explicitement fixées pour le témoin local). Vue CPU à distance normale, même conditions : MAE 0.064/255 plein cadre et 0.785/255 panneau. La revue rapprochée indépendante aveugle ne distingue pas de préférence nette : petites nuances de texture/contours, aucun détail essentiel manifestement perdu, compromis acceptable pour ce seul témoin. Indicateurs descriptifs, pas seuils ni validation du renderer. Le choix reste à confirmer par une revue aveugle et des images natives, pour chaque motif ; aucun motif, maillage ou image de test du consommateur n’est publié.
