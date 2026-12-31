# Primitives métriques d'ornements et de plateaux décoratifs

API Python originale, sans dépendance Blender/moteur, Y vertical, coordonnées locales métriques. Pour composer des reliefs, ornements, pions, mosaïques ou plateaux de démonstration abstraits dans une scène. Aucun sceau ni logo réel, aucune règle de jeu, mise d'argent ou mécanique jouable. L'auteur crée le dessin et la silhouette finale; ne pas dupliquer automatiquement des modèles complets.

- `disque_medaillon(r,h,lobes=5,irreg=.04,phase=0,n=64,galbe=.15)` : cinq anneaux, deux centres, faces orientées fermées. Rayon 0..1 m excluant zéro, épaisseur >0..0.3 m, 3..14 lobes, perturbation 0..0.12, galbe 0..0.3, résolution 24..128 multiple de quatre. Un galbe non nul peut déplacer légèrement la base; pour une pose plane stricte, galbe=0.
- `palets_origines(r,h,lobes=3,phase=0,n=48)` : quatre anneaux avec variation radiale bornée, caps, rayon .015.. .20 m, hauteur .006.. .20 m, lobes 3..9, résolution multiple de quatre 24..96.
- `grille_hexagonale(r,anneaux,jeu)` : coordonnées axiales, centres X/Z et contours à six sommets. Rayon .02.. .5 m, anneaux entiers 1..5, jeu strictement positif inférieur au quart du rayon. Le compte est 1+3*n*(n+1), la distance entre centres voisins sqrt(3)*r+jeu, l'espace entre bords adjacents vaut jeu.
- `poser_medaillon(m,origin,r,h,ton,mat,**kw)` / `ajouter_palet(m,o,r,h,ton,mat,**kw)` envoient les faces au récepteur fourni via `m.face(positions,couleur,matière)`. Origine XYZ finie; les matériaux sont transmis sans modification. Ne fournit ni normales lissées ni UV ni GLB; application choisit textures, normales et subdivisions complémentaires. Travailler en coordonnées locales raisonnables pour préserver la précision d'export.

Paramètres scalaires sont int/float Python finis, pas bool; les comptes doivent être des entiers réels (pas 4.0). Invalidité refusée (ValueError), aucun fallback ni face émise pour origine invalide. Les deux algorithmes historiques restent exacts sur leur domaine admissible.

```python
from ornements_plateaux import disque_medaillon, grille_hexagonale
v, f = disque_medaillon(.12, .028, lobes=7, phase=.6, n=64, galbe=0)
cases = grille_hexagonale(.06, 3, .003)
```

## Parité et limites

Deux fixtures sources **tests uniquement**, MIT, correspondent aux primitives locales déjà utilisées dans deux recettes originales. Les tests comparent les trois familles de sortie (positions/indices, coordonnées/contours, faces envoyées avec matières) à leur V1 sur le **même interpréteur** ; chaînes de caractères et données de face byte-à-byte équivalentes. Les signatures quantifiées à 1e-10 (zéro signé normalisé) donnent un témoin interplateforme, pas une égalité GLB ni de moteur. Les tests couvrent trois variantes par famille, orientation des arêtes/volume signé positif/aires de triangles, espacement des hexagones voisins, domaines invalides, absence de faces émises en cas d'erreur et signatures distinctes. Commande :

`python -B -m unittest discover -s tools/game-development/tests -p test_ornements_plateaux.py -v`

L'origine des fixtures et SHA sont dans [PROVENANCE](PROVENANCE.md). Aucune migration d'asset ni suppression de source historique. Les anciennes recettes embarquent leur version exacte. Toujours vérifier supports, contacts, intersections, matériaux, lisibilité du métier et jeu natif avant publication du consommateur. Cette API ne propose pas de procédés physiques, ne certifie pas les surfaces cachées et ne remplace ni QA ni conception.
