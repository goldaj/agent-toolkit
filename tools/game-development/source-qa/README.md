# Contrôle syntaxique des sources Python

Extraction du [contrôle existant de Game Prototypes](https://github.com/goldaj/game-prototypes/blob/d75504e47953871ae1871d6ec227d524d8719977/tools/validate_source.py) (blob `d7559ca6c8cfc319835d7055a2b5a5716fdb83d2`). La liste fixe de neuf entrées est remplacée par une racine et des fichiers explicites ; les erreurs de lecture sont aussi signalées. Python 3.11+, bibliothèque standard. Ne charge ni Pygame ni le code des jeux.

```sh
python tools/game-development/source-qa/validate_source.py --root /chemin/jeu main.py rules.py
```

Entrées locales choisies par l'opérateur (pas de découverte automatique). Code 0 = tous les fichiers se parsèrent, 1 = fichier manquant, illisible ou syntaxe invalide ; 2 = mauvais arguments. Ne vérifie ni les imports, ni le comportement, ni la sauvegarde, ni les sources HTML/JS. Le contrôle spécifique du schéma de sauvegarde Eleventh Floor reste local. [Audit exhaustif des sous-projets](../../../docs/P1-B-GAME-COVERAGE.md). Aucune migration consommateur automatique.

Provenance : code Goldaj existant, usage interne autorisé par le propriétaire ; aucune déclaration de licence publique ajoutée.
