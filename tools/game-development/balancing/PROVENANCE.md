# Provenance et périmètre interne — 23 décembre 2026

> **Mise à jour de licence — 27 décembre 2026.** Les restrictions historiques ci-dessous décrivent l’autorisation initiale d’extraction. Le propriétaire a depuis autorisé la publication sous MIT des composants dont il détient les droits, inclus dans Agent Toolkit. Les droits de tiers et des dépôts sources non distribués restent inchangés. Voir la [politique de licences](../../../docs/LICENSING.md).

Extraction autorisée vers Agent Toolkit privé, pour généraliser des outils déjà présents, sans modifier les dépôts sources.

| Source figée | Blob Git | Utilisation |
|---|---|---|
| [Moonrail tools/balance_ritual.py](https://github.com/goldaj/moonrail-narrative-deckbuilder/blob/8973c9df0b96973d19445eac2bf7fecf46050c27/tools/balance_ritual.py) | bc014b40180b44179b227344b62e4d03b0f77c98 | Audit statique des cartes et decks ; profils et coûts normalisés plutôt que constantes et parsing JS spécifiques |
| [Chess tools/campaign_balance.py](https://github.com/goldaj/chess-roguelite/blob/ca0bdf3f432a42c5b9178f7be59975611203e597/tools/campaign_balance.py) | d3682def7621433e8f822db988bfc32443d4c99c | agrégation des sessions et intervalle de Wilson, dimensions déclarées dans le profil |
| [Bestiaire core/balance.py](https://github.com/goldaj/roguelite-bestiary-deckbuilder/blob/86f82726752b0d81ebbcf4b4546e884e201a2603/core/balance.py) | 76b5423c0658b747f614b2726b3ecd8bb85038d5 | uniquement les calculs théoriques BalanceFormulas de score/budget/recommandation ; pas le simulateur |
| [Game Prototypes idle-clicker/idle_economy.py](https://github.com/goldaj/game-prototypes/blob/d75504e47953871ae1871d6ec227d524d8719977/idle-clicker/idle_economy.py) | 5ab4e0a6f63faa632065ab067337d6829e26aeb1 | bibliothèque existante conservée à l'identique, interface CLI minimale |

Les quatre dépôts sont visibles publiquement, sans licence générale explicite identifiée dans les arbres audités. Le propriétaire a autorisé cette centralisation dans son dépôt privé ; aucun droit de publication, de redistribution commerciale ou sur des composants tiers n'est supposé. Aucun moteur, deck, sauvegarde, illustration, dépendance UI/scientifique ou contenu de jeu importé. Le fichier common.py est un simple auxiliaire de lecture JSON.

La suite de parité charge uniquement des scripts épinglés, vérifie les empreintes des fichiers sources, utilise des fixtures synthétiques et les compare aux sorties généralisées. Le module Bestiaire entier présente une annotation Any non importée ; on n'affirme pas que son simulateur se charge ni fonctionne, et on teste uniquement la classe pure isolée à partir de la source. Pour Chess, la fonction d'agrégation est isolée sans importer le moteur. Ces précautions ne sont pas une validation des logiciels d'origine complets.
