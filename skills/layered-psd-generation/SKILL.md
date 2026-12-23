---
name: layered-psd-generation
description: "Assembler des PNG en document Photoshop PSD éditable avec calques, noms Unicode, transparence, ordre et positions. Utiliser pour préparer une livraison graphique, convertir un manifeste de découpe ou reconstruire une feuille du Lab et vérifier les pixels après réouverture."
---

# Assembler un PSD éditable

Vérifier les droits sur les sources, les dimensions du canevas et l’ordre des calques. Conserver les originaux. Utiliser un dossier de sortie neuf dont le parent existe.

## Préparer les calques

Accepter le `layers.json` de `image-layer-extraction` ou écrire un manifeste UTF-8 à côté des PNG. Placer les calques **du fond vers le premier plan**. Exemple pour deux images indépendantes.

```json
{
  "schema": "goldaj.layers/v1",
  "size": [640, 480],
  "layers": [
    {"id": "sky", "name": "Ciel", "file": "sky.png", "rect": [0, 0, 640, 480]},
    {"id": "bird", "name": "Oiseau", "file": "bird.png", "rect": [40, 70, 32, 24]}
  ]
}
```

Utiliser un `id` unique, un `name` facultatif (par défaut l’identifiant) et un rectangle entier `[x,y,largeur,hauteur]` en pixels depuis le haut gauche. Conserver les dimensions du PNG et l’intégralité du rectangle sur le canevas. Placer les fichiers directement dans le dossier du manifeste, sans liens symboliques. Conserver les empreintes `sha256` et la référence `preview` lorsqu’elles sont fournies. Si une validation échoue, identifier le changement avant d’actualiser la référence.

## Produire et vérifier

Depuis le dossier du skill, avec Node.js 22 ou plus récent et les dépendances verrouillées du Lab, lancer les commandes suivantes.

```sh
npm ci --ignore-scripts --no-fund --no-audit
node scripts/build.mjs decoupe/layers.json livraison
```

Pour un manifeste natif v1 de [l’atelier du Lab](https://github.com/goldaj/vtube-physics-lab/blob/9e200c04ff2b81ef618a0d1ee91c34309dde8b97/tools/wardrobe/layers.mjs), choisir une seule feuille avec son identifiant `documents[].id`.

```sh
node scripts/build.mjs atelier/layers.json livraison-feuille --sheet Icons
```

Cette voie reprend les rectangles source et les PNG déjà préparés par l’atelier. Laisser au Lab la préparation des patrons, des atlas et des déformations. La reconstruction conserve les noms des pièces et ignore les coordonnées d’atlas.

1. Confirmer le code de sortie nul, `verified` et le nombre de calques. Le programme relit les octets PSD avant écriture et contrôle dimensions, positions, noms, ordre et **chaque octet RGBA des calques**.
2. Examiner `preview.png` et `report.json`. Vérifier les empreintes et l’éventuel écart de l’aperçu interne du PSD. Le composite PSD 8 bits utilise un fond blanc de calcul pour les pixels semi-transparents. La relecture avec ag-psd 30.2.0 exige un alpha exact et un écart maximal de 1,5 niveau sur 255 en couleurs prémultipliées. D’autres lecteurs arrondissent différemment en retirant ce fond. Utiliser `preview.png` pour comparer les rendus et vérifier les calques décodés pour la fidélité des sources. Le PNG de référence fourni est comparé pixel par pixel à la composition directe des calques.
3. Livrer `document.psd`, `preview.png` et le rapport autorisé. Quand la cible est un éditeur précis, y ouvrir le document, masquer les calques un par un et vérifier les bords. Indiquer si cette recette reste à faire.
4. Pour une mesure GOLD-R&D, consigner révision, environnement, commandes, données, résultats et écarts selon le protocole local.

## Limites et tests

Utiliser des PNG statiques 8 bits par canal en sRGB sans profil ICC intégré. Calques pixels visibles en fusion normale, sans texte éditable, masques Photoshop, groupes, modes de fusion personnalisés ni changement d’échelle. Limites de 30 000 pixels par côté, 32 millions par canevas, 96 millions cumulés sur les calques et 2 049 calques. Ne pas convertir silencieusement les documents hors de ce périmètre.

Lancer `npm test` pour les contrôles autonomes. Pour la comparaison optionnelle, préparer aussi les dépendances du skill voisin `image-layer-extraction` et celles de `tools/wardrobe` dans une copie de confiance du Lab à la révision `9e200c04ff2b81ef618a0d1ee91c34309dde8b97`. Passer le chemin réel du module du Lab à la commande.

```sh
node tests/compare-lab.mjs ../../../vtube-physics-lab/tools/wardrobe/layers.mjs
```

Le test compare octet pour octet l’aperçu de la chaîne portable à sa source synthétique, puis le PSD et le PNG reconstruits aux sorties natives de la même feuille. Il n’ouvre ni Photoshop ni un modèle privé.
