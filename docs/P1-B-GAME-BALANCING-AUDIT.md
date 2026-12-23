# P1-B — Centralisation des outils existants d'équilibrage

Périmètre : extraire les calculs réellement portables qui existent déjà et garder les moteurs de jeu dans leurs repositories. Aucun nouveau simulateur universel, nouveau système d'équilibrage ou règle de gameplay. Les propositions de capacités nouvelles restent au backlog séparé.

## Cartographie des sources figées

| Projet | Capacité existante | Décision |
|---|---|---|
| [Moonrail](https://github.com/goldaj/moonrail-narrative-deckbuilder/tree/8973c9df0b96973d19445eac2bf7fecf46050c27) | balance_ritual.py : grille statique, courbe de coûts, efficacité, écarts par rareté et coût | **Généralisé** dans card_audit.py ; normalisation et profil d'origine restent métier |
| Moonrail | smoke tests de combat, tutoriel, UI, sauvegarde | **Métier** : tests de son interface ; conserver |
| [Chess](https://github.com/goldaj/chess-roguelite/tree/ca0bdf3f432a42c5b9178f7be59975611203e597) | campaign_balance.py : agrégation des rencontres observées et Wilson | **Généralisé** dans session_summary.py ; rapport statique de campagne spécifique reste local |
| Chess | autoplay_balance.py : agents EASY, plateau, objectifs, ticks, victoire et routes | **Métier** : moteur et scénarios propres ; pas un estimateur de taux de victoire humain |
| [Bestiaire](https://github.com/goldaj/roguelite-bestiary-deckbuilder/tree/86f82726752b0d81ebbcf4b4546e884e201a2603) | BalanceFormulas : valeurs, coût/budget de cartes | **Généralisé** dans card_audit.py, profil distinct, calculs théoriques seulement |
| Bestiaire | CombatSimulator, statistiques de cartes, synergies, HTML et scaling d'ennemis | **Métier / à qualifier** : entités, moteur, pandas/numpy/matplotlib ; les synergies et la distribution de raretés sont incomplètes ; annotation Any non importée ; aucune reprise de ce simulateur dans la centrale |
| [Game Prototypes](https://github.com/goldaj/game-prototypes/tree/d75504e47953871ae1871d6ec227d524d8719977) | idle-clicker/idle_economy.py : prix, suggestions, payback, achat par lot exact, cap | **Centralisé** : bibliothèque pure existante conservée ; CLI minimale, conseil uniquement |
| Game Prototypes | balance_tower_defense.py : trois stratégies, vagues, règles, économie | **Métier** : import Game/TOWERS, positions, types de tours, phase et pas spécifiques ; conserver |
| Game Prototypes | validate_source.py et Eleventh Floor | **Hors périmètre** : contrôle source, pas un outil d'équilibrage portable |
| [Evertrail](https://github.com/goldaj/evertrail-exploration-roguelite/tree/eeded402fb7c380730ada31b4d8952b738162012) | moteur de jeu et tests ; aucun outil séparé d'équilibrage repéré lors de la lecture de l'arbre | Consommateur potentiel, sans adaptation ni création aujourd'hui |
| [Fishinggame](https://github.com/goldaj/fishinggame/tree/8b2b3a991bbd9315f673ecd191402c6e84910fed) | règles de progression et tests ; aucun outil séparé d'équilibrage repéré lors de la lecture de l'arbre | Consommateur potentiel, sans adaptation ni création aujourd'hui |

## Outils centralisés

[tools/game-development/balancing](../tools/game-development/balancing/README.md) : trois commandes, une bibliothèque existante réexposée et deux adaptations de calculs, profils/fixtures neutres, provenance exacte, tests et comparaison source. Le skill [game-balancing](../skills/game-balancing/SKILL.md) a été enrichi au lieu de créer un doublon. Aucun jeu source n'est modifié ; aucune adoption n'est présumée. Les rapports statiques ne permettent pas de conclure à l'équilibre réel.

## Backlog — propositions à valider ultérieurement (non développées)

- Interface commune de simulation automatisée à adaptateurs explicites (Chess, Bestiaire, Tower Defense). Vérifier que les règles et temps d'arrêt propres à chaque moteur restent intacts ; ne pas annoncer un taux de victoire réel.
- Scoring et statistiques par carte après simulations : qualifier les approximations de dégâts et de présence, la constitution de résultats, les synergies et graphes Bestiaire ; ne pas centraliser des résultats non démontrés.
- Normalisation et import automatique de fichiers de cartes par jeu : seulement après décision, schémas explicites et tests de parité ; les profils synthétiques actuels évitent toute dépendance au code métier.
- Scénarios d'économie et progression Fishinggame/Evertrail : définir les métriques et règles à partir de leurs moteurs sans inventer des mesures.
- Comparaison de distributions et rapports multijeux : définir préalablement sur quoi les mesures sont comparables, garder les données de joueurs privées et les biais visibles.
- Recette visuelle de jeu multi-projets, distincte du calcul d'équilibrage.

## Vérification du lot

Les nouveaux outils sont vérifiés sur fixtures synthétiques. Le workflow dédié récupère les quatre scripts source épinglés et compare les fonctions isolées. Les contrôles existants des cinq bundles et du lot Live2D restent pertinents ; aucun test de moteur ou playtest humain, aucun lancement d'expérience commerciale ou de développement de jeu n'est impliqué. Les paramètres des jeux ne sont pas copiés par défaut et la disponibilité d'un outil ne vaut pas adoption par un consommateur.

### Preuves du 23 décembre 2026

Révision testée : [001c62b](https://github.com/goldaj/agent-toolkit/commit/001c62b9aa35bf767228951fc4ed332d44a28949). Le [workflow dédié](https://github.com/goldaj/agent-toolkit/actions/runs/51332260084) a réussi 18 tests synthétiques, vérifié les quatre blobs Git d'origine et obtenu les comparaisons suivantes : Moonrail, 5 valeurs de cartes, 2 agrégats de decks, écart et anomalies ; Chess, 54 agrégats avec Wilson et historique vide ; Bestiaire, 18 cas de budgets théoriques sur classe isolée ; Idle Clicker, 13 cas exacts de coût, conseil et lot. Le [workflow Live2D](https://github.com/goldaj/agent-toolkit/actions/runs/51332259841) a réussi ses 15 tests, 16 exports comparés et 9 verdicts ; le [workflow Portable skills](https://github.com/goldaj/agent-toolkit/actions/runs/51332259860) a réussi 50 tests existants, catalogue de 34 skills et 9 entrées de capacités. Aucune partie réelle, moteur complet ni sauvegarde personnelle n'a été exécuté ou transféré.

## Complément de couverture

[Inventaire par jeu, dépôts regroupés et idées](P1-B-GAME-COVERAGE.md). Deux usages existants supplémentaires ont été centralisés hors calculs d'équilibrage : contrôle source Python et audit des fins narratives.
