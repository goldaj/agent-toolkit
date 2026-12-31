# Contrôle syntaxique des sources Python

Extraction du [contrôle existant de Game Prototypes](https://github.com/goldaj/game-prototypes/blob/d75504e47953871ae1871d6ec227d524d8719977/tools/validate_source.py) (blob `d7559ca6c8cfc319835d7055a2b5a5716fdb83d2`). La liste fixe de neuf entrées est remplacée par une racine et des fichiers explicites ; les erreurs de lecture sont aussi signalées. Python 3.11+, bibliothèque standard. Ne charge ni Pygame ni le code des jeux.

```sh
python tools/game-development/source-qa/validate_source.py --root /chemin/jeu main.py rules.py
```

Entrées locales choisies par l'opérateur (pas de découverte automatique). Code 0 = tous les fichiers se parsèrent, 1 = fichier manquant, illisible ou syntaxe invalide ; 2 = mauvais arguments. Ne vérifie ni les imports, ni le comportement, ni la sauvegarde, ni les sources HTML/JS. Le contrôle spécifique du schéma de sauvegarde Eleventh Floor reste local. [Audit exhaustif des sous-projets](../../../docs/P1-B-GAME-COVERAGE.md). Aucune migration consommateur automatique.

Provenance : code Goldaj existant, usage interne autorisé par le propriétaire ; aucune déclaration de licence publique ajoutée.

## Diagnostic des littéraux d'arguments

`literal_argument_lint.py` repère les valeurs numériques manifestement suspectes qu'une API pourrait interpréter dans des unités inattendues. Exemple neutre : un sixième argument positionnel (ou le mot-clé `width`) désigne une largeur en mètres, et non un nombre de subdivisions.

```sh
python -B tools/game-development/source-qa/literal_argument_lint.py --call beam --position 6 --keyword width --at-least 2 modele.py
```

Le nom final de l'appel, l'indice positionnel (base 1), le mot-clé et le seuil en valeur absolue sont fournis par le consommateur après lecture de la signature réelle. Le résultat JSON contient les lignes/colonnes et valeurs à relire. Le code 0 est un résultat d'analyse et les avertissements ne sont pas des erreurs de recette; une grande largeur peut être justifiée. Le code 2 signale un argument invalide ou un fichier illisible/inanalysable. Ni exécution, ni résolution de symboles, ni évaluation des expressions, ni dépliage des arguments dynamiques. Peut manquer un alias ou signaler un homonyme. Vérifier le contrat réel, le modèle et le rendu. Le contrôle syntaxique historique reste inchangé.
