---
name: scene-3d-qa
description: Contrôler un export Blender GLB, ses placements MultiMesh, la diversité des modèles et preuves d’une série d’intérieurs, ou comparer les vues et mesurer le rendu Godot 4. À employer pour diagnostiquer une perte de canal, un tampon corrompu, un changement de profil graphique, de LOD, d’éclairage ou de géométrie.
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

## Collection d'intérieurs distincts

Lire le [contrat d'audit d'intérieurs](../../tools/game-development/scene-3d/README.md#vérifier-la-variété-et-les-preuves-dune-collection-dintérieurs). Fixer le témoin visuel et les seuils de diversité avant production. Déclarer les meshes primaires des meubles identitaires dans chaque GLB, et les éléments communs séparément. Ne pas accepter une nouvelle identité parce que le modèle a simplement été renommé, recoloré ou mis à l'échelle. Lancer `interior_audit.py` avec les empreintes des assets, la version et le profil moteur, les preuves de parcours et les PNG non retouchés. Vérifier en jeu la carte réellement chargée, l'entrée et le retour, puis relire chaque vue à hauteur d'œil, en sens inverse, en déplacement et au changement de lumière. Garder les constats et corrections artistiques dans le projet. Un lot ne peut être considéré validé sur le seul audit géométrique ou un rendu Blender : il faut une preuve du moteur et une revue critique des volumes, matières, mobilier et cheminements.

Pour la décision esthétique indépendante, suivre [scene-3d-art-review](../scene-3d-art-review/SKILL.md). En cas de suspicion de traversée, localiser le point en vue native et lancer `mesh_intersections.py` avec paire de lots et région explicites. Le diagnostic ne remplace ni les collisions moteur ni le verdict visuel. Le lint des littéraux d'arguments permet de relire une largeur suspecte sans exécuter la recette.

Pour un stationnement ou trajet obstrué, utiliser le [diagnostic de parcours par capsule](../../tools/game-development/scene-3d/README.md#diagnostic-de-parcours-par-capsule-facultatif) sur les triangles physiques, avec rayon/hauteur du moteur, marge et tolérance de support déclarées. Distinguer distance sous le rayon, marge seulement, transitions non échantillonnées et absence de surface dans la marge. Un témoin aide à corriger le plan ; aucun résultat ne remplace le contrôle de capsule et cheminement natif.

En cas de pointes ou triangles anormalement allongés, examiner en amont le [diagnostic des éventails étroits](../../tools/game-development/scene-3d/README.md#diagnostic-facultatif-des-éventails-géométriques-étroits). Le rapport indique les apex et seuils ; contrôler les modèles et recettes concernés. Ne pas traiter une forme intentionnelle comme erreur et ne jamais confondre absence d'alerte et qualité validée.

Pour les finitions rapprochées, établir le [profil facultatif des surfaces et matières GLB](../../tools/game-development/scene-3d/README.md#profil-facultatif-des-surfaces-et-matières-glb) des familles primaires. Relever les canaux et facteurs, l'étendue, les éventuelles dégénérescences, puis vérifier assemblages, matières, lumières et finitions du vrai rendu. Un moteur peut remplacer tous les matériaux GLB ; ne pas en déduire une roughness visuelle, UV ou normal map effective.

Pour une suspicion d'objet flottant, lancer `mesh_support_gap.py` sur le lot local exact et vérifier en macro le contact réel ou la suspension intentionnelle. Pour chaque vue jouable, lancer `view_feet_diagnostic.py` avec l'œil et les appuis physiques déclarés ; le test pied/tête/capsule ne remplace ni le FOV/cadrage, ni le test natif. Aucun outil ne crée un verdict automatique.

Pour une optimisation de géométrie secondaire sans toucher à l'objet vedette, comparer le modèle intact et sa variante avec `mesh_silhouette_lod.py`, à repère/pose/unités identiques, axes/vues et résolution explicites. Contrôler AABB, triangle-count et silhouettes sur plusieurs angles; ne pas simplifier automatiquement ni conclure à l'équivalence d'apparence. Examiner matière, raccords, détails rapprochés et mobilité dans le moteur, conserver le modèle original et la provenance. [Contrat LOD facultatif](../../tools/game-development/scene-3d/README.md#comparaison-facultative-des-silhouettes-pour-lod).

Si le support et l’objet suspect sont des occurrences indépendantes, utiliser [instance_support_gap.py](../../tools/game-development/scene-3d/INSTANCE_SUPPORT_GAP.md), transmettre leurs transformations monde exactes et déclarer les supports possibles. Ne pas déduire une incidence de la seule boîte englobante ni du centre : regarder les échantillons de semelle, écarts min/max, couverture, contacts intentionnels et le rendu proche. L’outil ne remplace ni le diagnostic intra-maillage, ni la physique native, ni la revue artistique.

En cas d'artefact sombre local à une jointure, le [diagnostic coplanaire aligné](../../tools/game-development/scene-3d/COPLANAR_AXIS_PROBE.md) peut identifier les recouvrements positifs sur un même axe local dans un maillage nommé. Aire par paires non-union, contacts de bord et surfaces opposées distingués; joints voulus possibles. Une absence de témoin ne certifie ni matériau ni rendu. Comparer les mêmes poses natives et confirmer après retouche; le contrôle inter-lots et collisions reste séparé.

Si une suspension intersecte un plafond ou une solive, établir le montage attendu, les supports et obstacles déclarés, les exceptions de contact localisées puis lancer facultativement [ceiling_mount_probe.py](../../tools/game-development/scene-3d/CEILING_MOUNT_PROBE.md). La première pose admissible sur grille est une **proposition**, pas un changement automatique ni une preuve physique. Vérifier la forme et cap au sommet, la couverture réelle, la cohérence des éclairages dépendants, puis tous diagnostics et tests natifs après modification manuelle.
