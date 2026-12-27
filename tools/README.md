# Outils génériques exécutables

Nouvelle convention (23 décembre 2026). Un outil représente une capacité métier autonome et testable, distincte du skill qui explique quand et comment l'employer. Les cinq bundles portables existants restent à leur emplacement pour ne pas casser leur distribution. Ne pas en faire une deuxième copie ici.

## Organisation

```text
tools/
  graphics-animation/
  game-development/
  writing/
  ai/
  scientific-research/
  data-measurement/
  mobile-qa/
  web-qa/
```

Les domaines sont des cibles de rangement, non des répertoires déjà peuplés. Créer un dossier seulement avec un outil identifié et utile. Forme recommandée : `tools/<domaine>/<id>/`, avec README, licence/provenance, code, dépendances reproductibles, exemples synthétiques, tests et interface documentée. Ne pas inclure les modèles de production, secrets, jeux de données privés ou caches. Les prompts restent dans [prompts/](../prompts/README.md), les procedures dans [skills/](../README.md), les règles dans `standards/`.

## Capacités rangées

- [game-development/scene-3d](game-development/scene-3d/README.md) contrôle les exports GLB et les placements, compare les vues et les temps de trame dans Godot.

- [graphics-animation/live2d](graphics-animation/live2d/README.md) : deux scripts existants généralisés depuis Jade, sans modèle ni SDK, avec provenance et parité synthétique.

- [game-development/balancing](game-development/balancing/README.md) : audit statique de cartes/decks, observations de parties et économie incrémentale. Trois outils issus de quatre jeux, sans moteur embarqué.

- [game-development/source-qa](game-development/source-qa/README.md) : contrôle syntaxique issu de Game Prototypes.
- [game-development/branching-story](game-development/branching-story/README.md) : audit des fins accessibles issu de Programming Experiments.

- [mobile-qa/android](mobile-qa/android/README.md) : quatre contrôles existants en lecture seule, extraits de quatre projets ; tests natifs et adoption à valider séparément.

- [data-measurement/ar](data-measurement/ar/README.md) : fixtures de caméra Jade, suivi et mesures vidéo Japan Architecture AR, retard et optique AR Pet, sans SDK.
- [scientific-research/reproducibility](scientific-research/reproducibility/README.md) : comparaison CSV sémantique depuis RETRO-LAB, sans relancer d'expérience.

- [ai](ai/README.md) : neuf capacités d'évaluation offline existantes (latence/tokens, retrieval, exact-match, traces d'inférence, notation humaine, corpus, Brier/AUC, CRPS et bootstrap), aucun modèle ou service appelé.

- [web-qa](web-qa/README.md) : sept contrôles existants locaux de site/build, structure et placement d'interfaces, cohérence d'assets et PWA, aucune navigation ni publication.

## Fournisseurs autonomes

[VTube Physics Lab](../TOOLING.md) et [Novel Writing Toolkit](../docs/providers/novel-writing-toolkit.md) sont maintenus dans leurs dépôts dédiés. Ne pas dupliquer les outils littéraires sous writing/ ; consulter le fournisseur canonique et fixer sa révision. Les outils audio et PDF généralisés sont disponibles chez Novel Writing Toolkit ; pas de copie locale dans Agent Toolkit.

## Contrat minimal

- But, utilisateurs, entrées, sorties, erreurs, versions supportées, dépendances et coût externe éventuel explicites.
- Par défaut, exécution locale isolée, sans appel réseau ou action externe cachée ; mode hors ligne/fixtures lorsqu'un service est nécessaire.
- Options documentées, aide ou équivalent, résultats reproductibles avec paramètres/graines si pertinents, pas d'écrasement implicite de fichiers.
- Tests historiques préservés, nouveaux tests représentatifs, comparaison des sorties et limites.
- Entrée dans le [catalogue](../catalog/capabilities.json) seulement au statut correspondant à l'état réel. Skill associé et lien vers la documentation de l'outil ; jamais deux copies concurrentes d'une implémentation.

Voir [le processus de contribution](../docs/CONTRIBUTING-TOOLKIT.md) et [la feuille de route](../docs/MIGRATION-ROADMAP.md).
