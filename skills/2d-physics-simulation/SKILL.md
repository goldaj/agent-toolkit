---
name: 2d-physics-simulation
description: "Simuler une trajectoire 2D avec inertie et amortissement, rejouer des signaux horodatés, tester des réglages de ressort ou vérifier l’indépendance à la cadence de capture. Pour interfaces, sprites, points d’attache et prototypes d’animation."
---

# Suivre une trajectoire avec des ressorts

Utiliser Node.js 22 ou supérieur. Exécuter depuis ce dossier ou adapter les chemins au dossier du skill. Aucun paquet, réseau, modèle ou accès caméra requis.

## Reproduire un premier cas

Faire suivre à une poignée un geste en pixels. Choisir un fichier de sortie neuf, car la redirection du shell écrase une sortie existante. Utiliser un terminal UTF-8.

```sh
node scripts/simulate.mjs assets/example.json > trace.json
node --test
```

Vérifier 91 images de 0 à 1 800 ms, un départ en (0, 50) et un pas interne de 120 Hz. Le premier mouvement laisse observer un retard sur la cible. Une erreur de paramètres termine la commande avec le code 1. Garder la configuration avec la trace.

## Préparer une autre scène

1. Copier [l’exemple](assets/example.json). Fixer le repère, l’unité `unit` et les points suivis. Pour chaque point, donner un `id` unique et les identifiants de ses canaux `x` et `y`. Un canal sans clé maintient sa valeur par défaut. Plusieurs points peuvent partager le même canal.
2. Garder `format: spring-2d/v1`. Le champ `replay` utilise le format portable historique `vtube-physics/replay` version 1. Définir `durationMs` entre 1 et 600 000 et 1 à 64 canaux. Chaque canal porte un nom ASCII commençant par une lettre, ses bornes `min` et `max`, une valeur `default` et jusqu’à 2 048 clés `{t, v}` triées sur des millisecondes entières distinctes. Respecter les bornes. Le lecteur maintient la valeur par défaut avant la première clé, interpole linéairement entre les clés puis maintient la dernière.
3. Choisir `frequencyHz` entre 0,1 et 10 (défaut 2,4) et `dampingRatio` entre 0 et 3 (défaut 0,74). Une fréquence élevée accélère la réponse. Un faible amortissement laisse davantage d’oscillations. Garder le même geste pour comparer deux réglages.
4. Donner `intervalMs` entier strictement positif. La dernière image tombe exactement à la fin du geste. Limites de la commande : 512 000 octets en entrée, 32 points, 10 000 images et 100 000 couples point-image. Augmenter l’intervalle de capture si nécessaire.
5. Pour une intégration sans commande, importer `simulate(config)` depuis [springs.mjs](scripts/springs.mjs). La commande ajoute les empreintes SHA-256 du fichier et des entrées motrices. Préserver l’ordre des clés du rejeu et des points pour comparer les empreintes.

## Lire les résultats

Lire `motion-2d/v1` avec `pointIds`, `unit`, `simulation` et `frames`. À chaque `timeMs`, les tableaux `points` et `targets` donnent les coordonnées observées et commandées dans le même ordre. Utiliser le skill `animation-quality-testing` pour comparer les traces si disponible.

Chaque axe démarre au repos sur sa cible. L’intégrateur semi-implicite suit un pas fixe indépendant des images exportées. Une fraction de pas nécessaire à l’affichage reste sans effet sur la suite. La fréquence interne double si nécessaire pour maintenir la stabilité du ressort. Vérifier `simulation.solverHz` et distinguer un changement de cadence interne d’un changement visuel. Le modèle ignore gravité, collisions et interaction entre points. Pour un tissu réel, valider séparément maillage, coutures et rendu cible.

Dans une étude GOLD-R&D, consigner au préalable geste, hypothèse, témoin, seuils, échantillonnage et budget. Archiver révision, version de Node, commandes, empreintes et échecs. Séparer ces contrôles techniques du jugement visuel et de la confirmation indépendante.

## Maintenir la compatibilité

[physics.mjs](scripts/physics.mjs) et [replay.mjs](scripts/replay.mjs) sont conservés à l’identique depuis le [Lab, révision 9e200c0](https://github.com/goldaj/vtube-physics-lab/tree/9e200c04ff2b81ef618a0d1ee91c34309dde8b97/src), sous [licence MIT](LICENSE). Pour les signaux historiques du Lab, utiliser `simulateHemAt` avec le rejeu validé. Lors d’une mise à jour, reprendre ensemble les deux modules et leurs tests, puis comparer les valeurs figées et les positions communes à plusieurs cadences avant d’accepter la nouvelle version.
