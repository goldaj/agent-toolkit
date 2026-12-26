---
name: animation-quality-testing
description: "Détecter glissements, inversions et étirements d’un maillage 2D, mesurer des mèches et une chaîne articulée et ses erreurs de suivi, contrôler une régression ou comparer deux animations synchronisées dans une vue hors ligne. Accepte les trajectoires de points et grilles rectangulaires horodatées."
---

# Mesurer et comparer des animations 2D

Utiliser Node.js 22 ou supérieur depuis ce dossier, sans dépendance externe. Travailler sur les coordonnées du moteur ou sur des points déjà suivis dans les images. Pour une vidéo seule, relever les points ou obtenir les traces du moteur avant de calculer les métriques.

## Vérifier l’outil

```sh
node scripts/inspect.mjs assets/example.json --gates assets/gates.json
node --test
```

Retrouver deux triangles, zéro inversion et une vitesse maximale de 10 px/s. [Les limites](assets/gates.json) portent uniquement sur [cette petite grille](assets/example.json).

## Choisir les données

- **Points.** Utiliser `motion-2d/v1`, produit entre autres par `2d-physics-simulation`. Fournir un identifiant unique et stable par point. Le tableau optionnel `targets` doit être présent sur chaque image ou absent partout. Exemple autonome :

```json
{
  "format":"motion-2d/v1", "unit":"px", "pointIds":["tip"],
  "frames":[
    {"timeMs":0, "points":[{"x":0,"y":0}], "targets":[{"x":0,"y":0}]},
    {"timeMs":100, "points":[{"x":3,"y":4}], "targets":[{"x":4,"y":4}]}
  ]
}
```

- **Grille.** Partir de `mesh-2d/v1` dans l’exemple. Utiliser une `reference` au repos, indépendante et non dégénérée. Chaque `mesh` utilise 1 à 128 colonnes et lignes de cellules, avec `rows+1` rangées de `columns+1` sommets. Conserver les mêmes coordonnées de texture `u,v` entre 0 et 1 à 1e-12 près. Les deux `anchors` optionnelles désignent les positions attendues des coins supérieur gauche et droit, dans cet ordre. Chaque cellule est divisée selon la diagonale haut droit vers bas gauche.
- **Commun.** Aligner repère, unité, geste, durée et cadence. Fournir 1 à 10 000 images de temps strictement croissants et positifs ou nuls, 20 000 points au plus par image de trajectoire et 64 Mio au plus par fichier. Garder les données et le rapport localement si le mouvement est privé.

## Comparer deux variantes

```sh
node scripts/inspect.mjs candidate.json --compare reference.json --view paire.html > rapport.json
```

Choisir des chemins neufs. La redirection shell remplace un rapport existant. L’outil refuse d’écraser la page HTML. La comparaison exige les mêmes instants, unités, identifiants, géométries au repos et cibles ou attaches. Si `driverSha256` est fourni, exiger la même empreinte sur les deux traces. Sinon vérifier soi-même la provenance du geste. Si les cadences diffèrent, réexporter les deux versions aux mêmes instants et documenter ce choix.

Ouvrir la page autonome dans un navigateur. Les deux panneaux partagent le même temps et la même échelle, avec l’axe Y vers le bas. Pour 32 points au plus, le trait montre les 300 dernières millisecondes, dans la limite de 80 intervalles. L’ordre des panneaux est tiré au sort à chaque ouverture. Noter la préférence, l’égalité éventuelle et l’instant du défaut avant de révéler les noms. La page contient les coordonnées et ne conserve aucun vote. Ce contrôle géométrique ne mesure ni les textures ni les occultations. Pour comparer des rendus vidéo, le [lecteur spécialisé du Lab](https://github.com/goldaj/vtube-physics-lab/blob/9e200c04ff2b81ef618a0d1ee91c34309dde8b97/experiments/hiver-v57/README.md) requiert une planche vidéo synchronisée au format de l’étude.

## Interpréter le rapport

### Comparer un bras ou une jambe

Choisir trois identifiants de `motion-2d/v1` dans l’ordre racine, articulation, extrémité. Utiliser une pose initiale dont les deux segments sont visibles. Échantillonner aux mêmes instants dans le même espace. La vue relie les trois points choisis dans les deux panneaux.

```sh
node scripts/inspect.mjs apres.json --compare avant.json --chain R.shoulder,R.elbow,R.wrist --view bras.html
```

Le bloc facultatif `chain` contient `candidate` et `baseline`. Pour `root`, `joint`, `tip`, lire la distance parcourue, la vitesse maximale en unités/s, le milieu de son premier intervalle en ms et le pic d’accélération en unités/s². La vitesse utilise le déplacement entre deux images. L’accélération tient compte des changements de direction et du temps entre milieux d’intervalles. Une articulation immobile n’a pas d’instant de pic. Avec deux images l’accélération reste inconnue.

Pour `proximal` et `distal`, lire les longueurs projetées par rapport à la première image et le premier instant du minimum. Une main qui vient vers la caméra raccourcit normalement la projection. Examiner au ralenti le passage au raccourci maximal, les poses de contact et le retour. Les mesures dépendent de la cadence et du repère choisis. Elles n’évaluent ni l’anatomie ni les vêtements. Sans `--chain`, le rapport conserve son contrat précédent.

## Mesurer un ensemble de mèches

```sh
node scripts/inspect.mjs trace.json --strands
```

Utiliser une trace `motion-2d/v1`. Chaque paire `nom.root` et `nom.tip` représente une attache et une pointe, dans un ordre quelconque. Fournir dans `targets` leurs positions **sur le parent déjà animé, avant la flexion**. Conserver la projection et l’horloge identiques pour les deux versions si `--compare` est utilisé. Le fournisseur spécialisé VTube Physics Lab, référencé dans le catalogue par `vtube-physics-lab`, exporte ce format.

Lire `strands.candidate` et éventuellement `strands.baseline`. Chaque image a le même poids. Pour chaque brin, retirer le déplacement de la racine du déplacement de la pointe par rapport à leurs deux cibles.

- `maxRootSlip` mesure la plus grande distance entre une racine et son ancrage.
- `maxRelativeTipTravel` et `rmsRelativeTipTravel` donnent le maximum et la moyenne quadratique de la flexion ainsi isolée.
- `rmsSpread` mesure la dispersion quadratique des vecteurs de flexion autour de leur moyenne à chaque image. Elle vaut zéro pour un déplacement commun, même ample. Elle est indéfinie (`null`) pour un brin unique.

Ces mesures utilisent l’unité des positions. Elles servent à repérer une coupe qui bouge en bloc ou glisse. Un écart élevé peut aussi provenir d’un brin isolé. Vérifier la coiffure en mouvement, le contact avec la tête et la visibilité des yeux. Les seuils de `--gates` restent indépendants de ce rapport.

Lire `metrics` pour la candidate, `referenceMetrics` pour l’autre version et `delta` pour les écarts. Examiner `samples` à l’instant du maximum et sur les images adjacentes.

| Mesure | Interprétation |
|---|---|
| `maxPositionDelta`, `rmsPositionDelta` | Distance maximale et racine de la moyenne des distances au carré entre points homologues. Chaque couple point-image a le même poids. |
| `maxTargetError`, `maxAnchorSlip` | Plus grande distance à une cible ou à une attache, dans l’unité indiquée. |
| `maxVertexSpeedPerSec` | Vitesse maximale entre deux échantillons, mouvement voulu inclus. Indisponible sur une image seule. |
| `invertedTriangles`, `collapsedTriangles` | Pics par image des inversions et des aplatissements. Le seuil de double aire absolue 1e-12 dépend de l’échelle. |
| `minAreaRatio`, `maxAreaRatio`, `minEdgeStretch`, `maxEdgeStretch` | Rapports extrêmes d’aire et de longueur par rapport au repos. Une valeur de 1 conserve la grandeur. |

Ajouter `--gates limites.json` pour imposer un objet JSON de seuils explicites, par exemple `{"maxPositionDelta":0.2}` si le projet tolère 0,2 unité. Les seuils s’appliquent à la candidate et aux écarts. Les minima sont des bornes inférieures, les autres des plafonds. Le code 0 indique un calcul descriptif ou des seuils respectés, 1 une erreur ou une métrique demandée indisponible, 2 un dépassement avec rapport conservé. Sans seuil, `evaluation` vaut `null`.

Pour GOLD-R&D, fixer à l’avance métrique primaire, tolérances, origine des données et cas réservés. Consigner empreintes, version, commandes et résultats négatifs. Séparer le diagnostic numérique de l’acceptation humaine et de la réplication indépendante.

Le [module géométrique](scripts/garment-quality.mjs) est repris à l’identique du [Lab, révision 9e200c0](https://github.com/goldaj/vtube-physics-lab/tree/9e200c04ff2b81ef618a0d1ee91c34309dde8b97/src), sous [licence MIT](LICENSE). En cas de mise à jour, comparer aussi les métriques par image et rejouer les témoins négatifs du dossier de tests.
