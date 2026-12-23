# Catalogue machine-readable

`capabilities.json` est l'index central des capacités exécutables, externes et candidates. Le catalogue des 33 skills méthodologiques est maintenu dans [README.md](../README.md). Ne pas confondre les deux.

Schéma version 1 : `schema_version`, `as_of`, liste `capabilities`. Chaque entrée a un `id` stable (kebab-case), `domain`, `status`, `description`, `documentation` (chemin relatif existant), et peut avoir `skill` (SKILL.md existant), `entrypoints` (fichiers exécutables présents, jamais des chaînes de commandes arbitraires), `source` (repo, branche et SHA pour un fournisseur externe), `planned_path` (cible documentaire pour un candidat). Un outil disponible doit exposer au moins une entrée existante. Une entrée externe ou candidate ne déclare pas de point d'exécution local. Les liens externes ne sont pas du code à exécuter. Ne pas interpréter le statut comme une preuve de test du SHA courant.

Éditer et vérifier le catalogue lors de chaque contribution. Le contrôle `python scripts/validate-tool-catalog.py` valide les invariants et les chemins ; il ne charge ni n'exécute les programmes listés. Les tests fonctionnels restent ceux des outils.
