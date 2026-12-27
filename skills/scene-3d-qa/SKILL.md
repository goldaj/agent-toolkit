---
name: scene-3d-qa
description: Contrôler un export Blender GLB et ses placements MultiMesh ou comparer visuellement une scène Godot 4 en mesurant ses trames. À employer pour diagnostiquer une perte de canal, un tampon corrompu, un changement de profil graphique, de LOD, d’éclairage ou de géométrie.
---

# Vérifier un rendu 3D

Lire le [mode d’emploi](../../tools/game-development/scene-3d/README.md) et les consignes du consommateur. Fixer la révision, le moteur, le pilote, les dimensions, le FOV et les options choisis. Conserver un témoin avant d’intervenir.

## Selon le défaut

1. **Pièce manquante ou déformée**. Lancer `scene_assets.py` sur le contrat du projet. Vérifier les canaux, le nom exact du prototype, sa transformation, les unités et la plage d’octets. Isoler ensuite l’import du modèle dans le moteur. Un audit passant ne prouve ni le rendu des normales ni la qualité des silhouettes.
2. **Changement d’aspect**. Reprendre le même adaptateur, les mêmes poses et le même profil. Avec `--images=0`, regarder les paires à taille réelle au contact, en vue de joueur et au loin. Inspecter raccords, ombres de contact, transparences, transitions de détail, répétitions, animation et interférences de texture. Conserver aussi une vue qui révèle la faiblesse.
3. **Régression de coût**. Lancer séparément `--disable-vsync` et `--images=180` au minimum pour le diagnostic. Répéter à chaud, alterner les deux versions, comparer médianes et P95 avec les réglages réellement appliqués. Distinguer CPU du rendu, GPU et temps de trame complet. Refaire le trajet à vitesse de jeu pour les chargements et les à-coups. Signaler les données manquantes.
4. **Nouveau consommateur**. Exécuter le [petit projet autonome](../../tools/game-development/scene-3d/examples/demo.gd) et les tests Python. Écrire dans le projet les poses, repères, profils et règles d’acceptation. Épingler le code testé avant de remplacer l’ancienne implémentation. Si le banc est absent ou divergent, expliquer la version nécessaire au lieu de changer de révision implicitement.

## Restitution

Indiquer quel export a été contrôlé, les variantes testées, les sorties comparables, les défauts restants et la prochaine vérification. Fournir des captures du moteur sans retouche. Tenir séparées les mesures sur écran, en stéréo simulée et en casque. Garder les contenus graphiques, journaux de partie et choix de direction artistique dans leur projet.
