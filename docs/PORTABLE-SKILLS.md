# Cinq skills pour la production et les essais 2D

Choisir le dossier utile et suivre son `SKILL.md`. Chaque dossier contient les instructions, les métadonnées de découverte, le programme et ses tests. Les commandes fonctionnent localement, sans avatar, compte, SDK ou accès à un autre dépôt. Les deux outils graphiques nécessitent une installation npm initiale.

| Demande | Skill et entrée | Sortie ou limite |
|---|---|---|
| « Sépare ces icônes et garde les contours translucides » | [image-layer-extraction](../skills/image-layer-extraction/SKILL.md) · PNG statique 8 bits | PNG positionnés, reliquat, aperçu et manifeste. Des objets qui se touchent peuvent rester groupés. |
| « Prépare un PSD dont je peux masquer les pièces » | [layered-psd-generation](../skills/layered-psd-generation/SKILL.md) · manifeste et PNG, ou feuille de l’atelier | PSD à calques pixels vérifiés, aperçu et rapport. Pas de reconstitution de texte ou de zones cachées. |
| « Simule un indicateur qui suit mon pointeur » | [2d-physics-simulation](../skills/2d-physics-simulation/SKILL.md) · geste et paramètres de ressort | Positions et cibles horodatées. Points indépendants sans collision. |
| « Compare les deux réglages aux mêmes instants » | [animation-quality-testing](../skills/animation-quality-testing/SKILL.md) · traces ou grilles maillées | Mesures par instant, écarts, seuils facultatifs et vue HTML hors ligne. Le jugement visuel reste distinct. |
| « Calcule la durée, les jetons et le coût de ce lot » | [ai-production-benchmark](../skills/ai-production-benchmark/SKILL.md) · compteurs cumulés et barème facultatif | Durée, cache, coûts estimés et comparaison conditionnée par la qualité. Un poste inconnu reste inconnu. |

## Utiliser un seul skill

Depuis une révision vérifiée, copier son dossier complet depuis `skills/` dans le répertoire de skills configuré, sans remplacer une version locale modifiée. Ne pas transférer `node_modules`, les caches ou les données de travail. Pour les deux skills graphiques, lancer `npm ci --ignore-scripts --no-fund --no-audit` dans chaque dossier copié. Tester ensuite la commande du guide depuis ce dossier. Le [guide d’intégration](INTEGRATION.md) décrit le chargement selon le client. Le script PowerShell historique installe tout le catalogue et préserve les dossiers déjà présents.

## Tester le catalogue et les parcours

Depuis la racine du toolkit, utiliser Node 22+ et Python 3.11+ dans un environnement isolé. Le contrôle du catalogue utilise PyYAML. Les cinq commandes métier restent indépendantes de cet outil de validation.

```sh
python -m pip install -r requirements-skills.txt
npm ci --prefix skills/image-layer-extraction --ignore-scripts --no-fund --no-audit
npm ci --prefix skills/layered-psd-generation --ignore-scripts --no-fund --no-audit
python scripts/check-media-skills.py
```

Le [contrôle](../scripts/check-media-skills.py) vérifie les noms et descriptions du catalogue, les cinq interfaces, les liens locaux, les trois modules préservés, les suites de chaque skill et [deux parcours complets](../tests/portable-media.test.mjs). Le [workflow](../.github/workflows/media-skills.yml) reprend ces vérifications sur les PR et sur `main`.

### Enchaîner la découpe et le PSD

Placer une planche autorisée `icones.png` dans un espace de travail. Adapter les chemins et choisir des destinations neuves.

```sh
node skills/image-layer-extraction/scripts/extract.mjs icones.png decoupe
node skills/layered-psd-generation/scripts/build.mjs decoupe/layers.json livraison
```

Vérifier la liste de pièces à revoir, la présence du reliquat et la transparence sur fonds clair et sombre. Une recomposition exacte ne prouve pas que deux pièces jointes ont le sens attendu. Ouvrir `livraison/document.psd` dans le logiciel de livraison et masquer les couches si une recette dans cet éditeur est demandée.

### Comparer deux mouvements

Copier [le geste](../skills/2d-physics-simulation/assets/example.json) vers `reglage.json` et y changer seulement `dampingRatio` de 0,74 à 0,41 (écrire `0.41` en JSON). Utiliser un terminal qui redirige en UTF-8 et des noms de sortie neufs.

```sh
node skills/2d-physics-simulation/scripts/simulate.mjs skills/2d-physics-simulation/assets/example.json > reference.json
node skills/2d-physics-simulation/scripts/simulate.mjs reglage.json > candidat.json
node skills/animation-quality-testing/scripts/inspect.mjs candidat.json --compare reference.json --view paire.html > mesures.json
```

Sur 91 instants, l’écart maximal vaut environ 16,7352 px. Le rapport indique les images à examiner. La page locale masque les identités jusqu’à leur révélation. Elle contient les trajectoires. Ne pas la partager avec des données confidentielles. Une différence mesurée ne suffit pas pour décider du réglage préféré.

### Comparer deux productions

```sh
python skills/ai-production-benchmark/scripts/benchmark.py skills/ai-production-benchmark/examples/run.json --baseline skills/ai-production-benchmark/examples/baseline.json
```

Sur les lots fictifs, la différence de durée vaut −60 s et celle des frais déclarés, jetons compris, −0,014 €. Ne pas convertir des points de quota en argent. Vérifier les bornes du relevé et le périmètre, particulièrement quand les compteurs sont partagés.

## Préserver la qualité lors des évolutions

La [révision source](https://github.com/goldaj/vtube-physics-lab/tree/9e200c04ff2b81ef618a0d1ee91c34309dde8b97) fixe les références. Les fichiers de simulation, de rejeu et de métriques géométriques sont conservés à l’identique sous licence MIT. Le découpage reprend le parcours des régions visibles. Le générateur PSD accepte les feuilles préparées par le Lab. L’atelier conserve ses propres opérations sur les patrons, les déformations et l’export natif. Aucun modèle et aucune configuration privée n’ont été copiés.

Pour comparer les deux dépôts, utiliser une copie de confiance de [la migration du Lab](https://github.com/goldaj/vtube-physics-lab/commit/25095fb903e7f97584839d2e79718103409355dd) à côté du toolkit. Les deux premiers contrôles ci-dessous installent les dépendances réservées aux tests de parité. Les commandes suivantes exécutent du code des deux dépôts.

```sh
python -m pip install -r requirements-research.txt -r ../vtube-physics-lab/tools/wardrobe/requirements.txt
npm ci --prefix ../vtube-physics-lab/tools/wardrobe --ignore-scripts --no-fund --no-audit
python scripts/check-media-skills.py --lab ../vtube-physics-lab
```

À chaque changement de source, décrire l’écart, conserver les cas défavorables, comparer l’ancienne et la nouvelle sortie et relire le résultat avant de modifier les empreintes. En recherche, utiliser [GOLD-R&D](../standards/scientific-methodology.md) et les protocoles locaux. Fixer la question, les critères qualité, le témoin et le budget avant observation. Les tests de compatibilité ci-dessous ne font pas office de confirmation scientifique.

## Vérification du 23 décembre 2026

Les tests locaux utilisent Linux x86_64, Node 24.24.0, Python 3.12.16 et les dépendances verrouillées. Les cinq suites comptent respectivement 4, 4, 11, 16 et 13 tests. Deux scénarios d’intégration les complètent, soit **50 tests** dans le toolkit. Les contrôles croisés facultatifs ajoutent les observations suivantes.

- [Feuille de référence](../skills/layered-psd-generation/tests/compare-lab.mjs) avec transparence et ouvertures. Même PSD et même aperçu que ceux produits par l’atelier sur le cas testé.
- [Seconde lecture](../tests/psd-reader.py) avec psd-tools 1.28.0 sur [quatre icônes à cinq calques](../tests/icon-sheet.cjs). Les 95 436 octets RGBA des calques concordent. `preview.png` restitue tous les pixels source. Les arrondis de l’aperçu aplati intégré dépendent du lecteur. Sur ce motif, l’erreur maximale en couleurs prémultipliées est de 1,98 niveau sur 255 avec psd-tools, contre 0,98 en recalculant à partir des calques. L’alpha reste exact. La recette Photoshop reste ouverte.
- [Comparaison des trajectoires](../tests/compare-motion-lab.mjs) sur deux grilles et deux cadences. Les métriques et leurs 68 échantillons concordent. Le comparateur a aussi été ouvert dans Chromium 141, avec contrôle du pas image par image, de la lecture, de la pause, du ralenti et de la révélation en affichages large et étroit. Aucun test de téléphone physique.
- Les calculs retrouvent les deux séries agrégées [v57 et v59](https://github.com/goldaj/vtube-physics-lab/blob/9e200c04ff2b81ef618a0d1ee91c34309dde8b97/docs/auto-clothing/06-MESURES-FABRICATION.md). Une vérification séparée a révélé une attribution possible de compteurs entièrement hors créneau. Après correction, le calcul conserve les durées, retire les mesures concernées et indique le motif. Les cas avant, après et au contact d’une borne font partie des tests.

Ces contrôles de maintenance n’établissent ni le rendu dans Cubism ou VTS, ni la rentabilité d’une prestation. Les modèles, données et compteurs de production n’ont pas été sollicités.
