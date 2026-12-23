# P1-B — Inventaire complémentaire des jeux (23 décembre 2026)

L'audit initial se concentrait sur l'équilibrage ; aucun regroupement de jeux ne doit être traité comme un seul projet. Vérification des 44 noms de dépôts visibles, lecture des arbres des dépôts de jeux, de l'incubateur et des archives pédagogiques ; recoupement des index README, Notepad et knowledge. Les branches par défaut sont la photographie de référence (voir [cartographie initiale](REPOSITORY-MAP.md)). Pas d'exécution de jeu, ni exploration exhaustive de chaque branche historique, ni revendication de qualité de jeu.

## Jeux regroupés — Game Prototypes

[Révision figée](https://github.com/goldaj/game-prototypes/tree/d75504e47953871ae1871d6ec227d524d8719977), 10 entrées confirmées dans README et arbre.

| Jeu | Outillage existant repéré / décision |
|---|---|
| Poste-Slime | Items JSON et moteur métier ; contrôle Python commun ; pas de moteur générique extrait |
| Pixel Patchwork | Placement et rotation de pièces, code métier ; contrôle Python commun |
| Pong | Collisions propres au jeu ; contrôle Python commun |
| Frog Crossing | Moteur et tests spécifiques ; contrôle Python commun |
| Maze Roguelite | Labyrinthe procédural intégré, pas d'outil séparé identifié ; contrôle Python commun |
| Endless Platformer | Génération de segments intégrée ; contrôle Python commun |
| Tower Defense | Simulateur headless déjà cartographié dans P1-B ; règles, positions et stratégies du jeu, conserver ensemble |
| Eleventh Floor (ex-DeckLite) | Tests boss/sauvegarde, contrôle source et schéma de sauvegarde : conserver le schéma métier ; syntaxe générique reprise |
| Idle Clicker | Bibliothèque économique déjà centralisée ; tests et interface restent dans le jeu |
| La Septième Aube | Jeu de cartes narratif HTML autonome ; données/règles propres, aucun outil séparé repéré ; candidat audit cartes après adaptation validée |

Le vérificateur de syntaxe Python de neuf jeux, jusque-là ignoré dans le lot équilibrage, est [généralisé](../tools/game-development/source-qa/README.md) (racine et liste explicites). Le jeu HTML n'est pas couvert par ce contrôle.

## Dépôts autonomes et autres regroupements

| Projet | Outils et décision |
|---|---|
| Moonrail, Chess, Bestiaire | Trois familles de calculs déjà traitées dans [P1-B](P1-B-GAME-BALANCING-AUDIT.md) ; simulateurs métier conservés |
| Evertrail | Tests/combat, grille, exploration propres ; pas d'outil détaché repéré |
| Fishinggame | Tests progression, règles, sauvegardes et manifestes ; règles métier, futur consommateur |
| Glitch Runner | Profil de parcours, mouvement Godot et tests Godot/web liés au jeu ; conserver ; possibilité de QA après recette |
| Quai 13 / Object Inspector | Export/rendu turntables, tests de progression ; candidat graphisme/QA web, pas équilibrage |
| AR Pet | Rejeu, simulation, QA et outils de mesure ; lot P2 AR/mobile |
| Luciole de poche | QA, compilation, tests mobile ; lot P2 mobile |
| Twitch Pokémon Chat Bot | Simulateur de votes existant mais couplé à la logique de vote/émulation ; à qualifier séparément, ne pas reprendre d'intégration Twitch |
| [Programming Experiments](https://github.com/goldaj/programming-experiments/tree/bf66e7b821819f811f9b7b6dbbfb56ab273f8415) | Aventure à embranchements : moteur pur Python et audit de fins accessibles, [centralisés](../tools/game-development/branching-story/README.md), récit et GUI non copiés. |

## Registres d'idées et anciens noms

[Projects Incubator](https://github.com/goldaj/projects-incubator/tree/6425871c971b777b9c01f0731fd30ee79ceeead1/jeux) : Romance Multiverse, Chess Cosmetics, Idle: Don't Play, One Minute Empire ; concepts non démarrés dans cet index. Atelier de récits entrelacés et autoplay QA : propositions documentaires, pas de moteur livré. Apprentissage ludique de la crypto est une idée logicielle, pas un jeu implémenté ici. Notepad : Kickmeter est une idée reportée (pas d'outil). Knowledge : anciens noms DeckLite, Idle Clicker et Tilemap Exploration correspondent à des projets consolidés/renommés à vérifier avant toute adoption ; python-game-prototypes correspond au regroupement actuel. Space Invaders simple est mentionné dans l'historique mais aucun dépôt ni dossier actuel correspondant n'a été retrouvé parmi les dépôts accessibles ; état non vérifié, aucune extraction possible. Ne pas ressusciter une archive ni créer un nouveau jeu.

## État de la migration

Les trois capacités d'équilibrage du lot initial sont intactes. Deux usages existants complémentaires : contrôle syntaxique et audit de graphe narratif. Tests neutres, aucun asset ou récit et aucune sauvegarde importés. Les contrôles spécifiques et toutes les idées restent locaux ou au backlog. Les dossiers documentaires n'ont pas d'outil exécutable identifié ; la présence d'un concept ne vaut pas disponibilité de code. Les contrôles en CI et les limites sont décrits dans les README associés.
