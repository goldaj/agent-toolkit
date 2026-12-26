# Équilibrage — extraction ciblée P1-B

Trois outils locaux issus de capacités déjà présentes dans quatre projets Goldaj. Aucun moteur de jeu, deck réel, sauvegarde, asset ou UI n'est embarqué. Python 3.11+, bibliothèque standard. [Provenance](PROVENANCE.md) · [Cartographie et backlog](../../../docs/P1-B-GAME-BALANCING-AUDIT.md).

## 1. Audit de cartes et decks — Moonrail / Bestiaire

`card_audit.py` préserve les calculs statiques de [Moonrail](https://github.com/goldaj/moonrail-narrative-deckbuilder/blob/8973c9df0b96973d19445eac2bf7fecf46050c27/tools/balance_ritual.py) : valeur pondérée, moyenne de valeur/coût/efficacité, courbe de coûts, écart d'efficacité des decks et écarts aux moyennes par rareté/coût. La fonction de budget de [Bestiaire](https://github.com/goldaj/roguelite-bestiary-deckbuilder/blob/86f82726752b0d81ebbcf4b4546e884e201a2603/core/balance.py) est généralisée dans le même scorer : poids, offsets, valeur de mots-clés, coût négatif, budget de rareté, tolérance et recommandation.

```sh
python card_audit.py decks examples/deck.json
python card_audit.py budgets examples/budget.json
```

Entrée JSON : `cards` (identifiant unique, nom facultatif, coût entier non négatif explicite, rareté et rôle éventuels, champs numériques déclarés dans le profil), `profile` et, en mode decks, `pools` (identifiants, répétitions autorisées). Le profil renseigne les poids `stat_weights`, offsets facultatifs `stat_offsets`, `modifier_field`, valeurs `modifier_weights`, valeur par défaut des modificateurs inconnus et pénalité de coût facultative. Le mode decks exige `spread_limit`, `outlier_threshold` et `min_bucket_size`, et accepte `excluded_roles`. Le mode budgets exige `budgets`, `default_budget`, `tolerance`. Voir les fixtures synthétiques. Le projet fournit sa propre normalisation de coûts (lumen/blood/bones pour Moonrail, énergie pour Bestiaire) ; ce n'est pas une nouvelle règle universelle.

Les seuils, scores et rapports sont heuristiques, **pas** des taux de victoire, ni une preuve de qualité de jeu. Aucun score n'impose de modification d'une carte. Les résultats en JSON reprennent les calculs, pas le rapport texte originel. La conversion numérique est vérifiée à la tolérance documentée sur les formules sources.

## 2. Agrégation locale des parties — Chess Roguelite

```sh
python session_summary.py examples/history.json examples/history-profile.json
```

Fournir explicitement un historique JSON local et un profil : `history_key`, `group_fields` (nom du champ et valeurs autorisées du même type), `result_field`, `victory`, `defeat`. Le même calcul que `summarise_played_sessions` groupe les observations valides et renvoie effectif, victoires, taux observé et intervalle de Wilson 95 % arrondis à quatre décimales. Comme l'original, les lignes invalides, abandons ou résultats non reconnus ne sont pas comptés. Ne pas traiter des parties corrélées et une sélection locale comme un échantillon représentatif. Aucune découverte de sauvegarde ou écriture automatique ; ne pas versionner de données de joueurs.

## 3. Économie incrémentale — Idle Clicker

La bibliothèque [idle_economy.py](https://github.com/goldaj/game-prototypes/blob/d75504e47953871ae1871d6ec227d524d8719977/idle-clicker/idle_economy.py) était déjà générique et pure : code métier conservé, seule une entrée CLI a été ajoutée pour consulter les fonctions existantes.

```sh
python idle_economy.py recommend examples/idle-recommend.json
python idle_economy.py bulk examples/idle-bulk.json
```

`cost` accepte base_cost, growth, owned ; `recommend` accepte upgrades (nom, coût de base, facteur, gain par seconde), owned, gold, cps, prestige_multiplier facultatif ; `bulk` accepte base_cost, growth, owned, gold et max_units facultatif. Retour JSON. Coût arrondi pour chaque unité comme dans le jeu, amortissement hypothétique à production constante, plafonnement du travail. Le module reste importable avec ses fonctions originales. **Le programme ne joue ni n'achète jamais automatiquement.**

## Validation locale et comparaison

```sh
python -m unittest discover -s tests -p "test_*.py" -v
```

Tests de paramètres, bordures et CLI sur fixtures neutres. Pour comparer à l'original, `tests/compare_source.py` accepte quatre chemins de clones de confiance aux révisions épinglées dans [PROVENANCE](PROVENANCE.md). En local, vérifier les quatre empreintes selon [le protocole de provenance](../../../docs/CI-AUTONOMY.md). Ensuite, les deux fonctions/méthodes dépendantes des moteurs sont évaluées isolément (AST du code inspecté, types synthétiques), sans importer les jeux. Ce ne sont pas des tests de moteur, d'interface ou de playtest ; aucun benchmark de performance ou nouvelle expérience de jeu n'est revendiqué. Les simulations intégrées à Chess, Tower Defense et Bestiaire restent dans leurs dépôts.

Les commandes sont en lecture seule et émettent le résultat sur stdout. Code 0 pour calcul effectué (même si un garde-fou d'équilibrage est mauvais), code 1 pour entrée ou calcul invalide. Les projets consommateurs devront être adaptés et testés séparément ; aucune suppression des implémentations sources.
