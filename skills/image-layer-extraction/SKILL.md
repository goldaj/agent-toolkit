---
name: image-layer-extraction
description: "Séparer les éléments visibles d’une planche PNG en calques transparents repositionnables. Utiliser pour extraire des icônes, sprites, motifs, pièces de personnage ou zones de couleur et contrôler la recomposition avant animation ou export PSD."
---

# Découper une planche PNG

Partir d’une source autorisée, conserver l’original et travailler localement. Identifier les éléments attendus et les régions qui se touchent. Un composant connexe est une région de pixels en contact. Il peut réunir plusieurs objets dessinés.

## Exécuter

Depuis le dossier du skill, utiliser Node.js 22 ou plus récent. Installer les dépendances une fois par copie. Choisir un dossier de sortie inexistant dont le parent existe.

```sh
npm ci --ignore-scripts --no-fund --no-audit
node scripts/extract.mjs icones.png decoupe
```

Utiliser le premier passage sans filtre pour garder les bords fins. Pour sélectionner les éléments verts d’au moins 16 pixels dans un cadre de 320 × 200 et séparer les diagonales, employer une nouvelle sortie.

```sh
node scripts/extract.mjs icones.png verts --box 0,0,320,200 --rgb 0,120,0,100,255,110 --neighbors 4 --min-pixels 16
```

- Régler `--alpha` entre 1 et 255. Le seuil inclusif vaut 1 par défaut. Il définit les pixels retenus sans modifier leur alpha.
- Décrire `--box` par gauche, haut, droite exclue, bas exclu en pixels. Donner à `--rgb` les trois minimums puis les trois maximums inclusifs.
- Choisir `--neighbors 8` pour joindre les diagonales (défaut), ou 4. Régler `--min-pixels` pour écarter les petites zones (défaut 1). Les pixels visibles écartés restent dans `remainder.png`. Une sélection vide échoue.

## Contrôler et transmettre

1. Vérifier `verified`, le nombre de régions et `remainderPixels` dans le résumé JSON. Le programme relit les PNG, refuse les recouvrements et compare l’alpha partout ainsi que chaque couleur visible à la source. Une erreur provoque un code de sortie non nul.
2. Examiner `preview.png`, les pièces et en priorité la liste `review` (plusieurs segments sur une ligne, bande d’un pixel de haut, rectangle englobant tout le canevas ou reliquat). Inspecter les contours sur fond clair et sombre. Une recomposition fidèle ne garantit pas la séparation souhaitée.
3. Conserver ensemble les PNG et `layers.json` au format `goldaj.layers/v1`. Les couches suivent l’ordre des surfaces décroissantes, puis des coordonnées. Les rectangles `[x,y,largeur,hauteur]` sont relatifs au coin supérieur gauche. Le manifeste inclut les réglages et les empreintes SHA-256. Renommer les champs `name` dans une copie si les pièces ont été identifiées. Transmettre à `layered-psd-generation` si demandé.
4. Signaler les régions ambiguës, les filtres et les contrôles réellement effectués. Pour la R&D, conserver source, paramètres, version, commande et empreintes conformément au protocole GOLD-R&D applicable.

## Portée

Traiter un PNG statique 8 bits par canal en sRGB, sans profil ICC intégré. Les métadonnées et les couleurs cachées sous un alpha nul ne sont pas garanties. Limites de calcul par entrée de 32 millions de pixels, 500 000 segments horizontaux, 2 048 composants et 96 millions de pixels pour la somme des rectangles et du canevas.

Pour un dessin opaque ou des formes jointes, proposer une plage de couleur, un masque explicite ou la source en calques. Ne pas déduire les parties occultées. Pour les coutures, réserves et patrons du Lab, garder la procédure spécialisée de [l’atelier](https://github.com/goldaj/vtube-physics-lab/blob/9e200c04ff2b81ef618a0d1ee91c34309dde8b97/tools/wardrobe/README.md). L’algorithme de parcours par segments reprend le principe de [trace_panels.py](https://github.com/goldaj/vtube-physics-lab/blob/9e200c04ff2b81ef618a0d1ee91c34309dde8b97/tools/wardrobe/trace_panels.py) en conservant chaque intervalle visible.

Lancer `npm test` pour reproduire les contrôles sur des motifs synthétiques, sans image personnelle.
