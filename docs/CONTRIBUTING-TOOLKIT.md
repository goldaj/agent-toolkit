# Gouvernance et maintenance d'Agent Toolkit

Décision validée par Jason Golda le 23 décembre 2026 : Agent Toolkit est la référence centrale des compétences, outils locaux et prompts réutilisables des projets Goldaj. VTube Physics Lab et Novel Writing Toolkit restent autonomes, référencés à une révision vérifiée. Le code de ces fournisseurs est maintenu dans leurs dépôts dédiés. Les changements de cette phase ne modifient que le référentiel central.

## Responsabilités et frontières

| Élément | Emplacement canonique | Politique |
|---|---|---|
| Skill | `skills/<id>/SKILL.md` | Procédure, choix de l'outil, garde-fous, contrôles et preuves |
| Outil métier généralisé | `tools/<domaine>/<id>/` | Une seule implémentation maintenue ; API/CLI, documentation, fixtures et tests |
| Bundles portables existants | `skills/<id>/scripts/` | Conserver leur autonomie ; migration de chemin seulement si nécessaire et compatible |
| Prompt réutilisable | `prompts/<domaine>/<id>.md` ou bundle associé | Version, contraintes, exemples et évaluation |
| Standards et modèles | `standards/`, `templates/` | Normes communes, dont GOLD-R&D |
| Capacité externe | `catalog/capabilities.json` + fiche | Lien et révision, pas de copie complète ; VTube Physics Lab et Novel Writing Toolkit |
| Données et fonctionnement métier | Dépôt consommateur | Adaptateurs et paramètres métier, secrets hors Git, données confidentielles locales |

Le catalogue annonce honnêtement le statut de chaque capacité. Un projet ne dépend que d'une révision centrale approuvée et ne récupère pas automatiquement les changements de develop. Conserver le contrat d'interface : les dépendances spécifiques au projet restent dans son adaptateur, pas dans le noyau commun.

## Périmètre de la phase de centralisation

Priorité de centralisation (précision du propriétaire, 23 décembre 2026) : généraliser, ranger et tester les outils existants avant d'inventer de nouvelles capacités. Les changements sont limités à ce qui rend l'outil portable, documenté et maintenable sans perte de qualité. Les idées nouvelles sont consignées dans un backlog distinct avec leur intérêt et leurs prérequis, sans implémentation avant décision explicite du propriétaire.

## Cycle obligatoire de contribution

1. Consulter le catalogue avant de créer un outil. Vérifier si une capacité existante convient.
2. Si un projet améliore un outil local générique, un skill ou un prompt, consigner le changement et proposer une contribution à Agent Toolkit : provenance (repo, SHA, licence), besoin générique, différence, interface, dépendances et résultats de tests. Les données privées restent dans leur projet ; utiliser des fixtures synthétiques. Ne pas publier de secrets ni importer de licence incompatible.
3. Pour une évolution d'un fournisseur autonome, proposer d'abord la modification à son dépôt canonique selon ses règles et tests ; la contribution Agent Toolkit actualise référence, contrat et documentation. Ouvrir une branche de travail depuis develop. Préserver le code existant et la qualité, comparer au témoin à la révision source, tester les cas positifs/négatifs et documenter limites et retour arrière. En R&D, appliquer [GOLD-R&D](../standards/scientific-methodology.md).
4. Actualiser README/TOOLING, catalogue machine-readable, skill/prompt, changelog, tests et preuves. Si le changement constitue un chantier de migration, actualiser la feuille de route. Ne pas prétendre qu'un test absent est passé.
5. Intégrer sur develop après revue des tests, puis publier develop sur main lorsqu'il est validé. Préserver le travail concurrent, les contrôles et la protection éventuelle de main. Une fois main publié, synchroniser develop sans force pour retrouver une base commune. Supprimer uniquement les branches de travail effectivement intégrées et non utilisées ; ne jamais supprimer une branche contenant du travail non fusionné.
6. Proposer dans le(s) consommateur(s) un changement d'usage et de SHA approuvé par PR séparée. Exécuter leurs tests historiques et le contrôle de parité. Ne retirer les copies historiques ou adaptations locales qu'après validation de compatibilité, disponibilité du rollback et autorisation. Ne pas perturber un service de production ni déclencher une livraison par défaut.

## Branches et passation

`main` : référence stable, validée et documentée. `develop` : integration des travaux terminés et tests avant promotion. Les branches temporaires ne sont pas des sources de vérité durables. Vérifier le SHA, l'état des PR et les contrôles de CI au moment de publier ; ne pas écraser une avancée concurrente. La phase de cadrage initiale est publiée sur main puis develop est créé au même SHA. Cette convention est normative ; le paramétrage effectif des protections GitHub doit être vérifié séparément.

## Critères de qualité et de clôture

- Installation documentée et exécution locale possible sans agent, avec fixtures neutres ; absence d'actions externes non déclarées.
- Contrat clairement défini, validation des entrées, erreurs, versions et dépendances ; sorties comparables.
- Tests du noyau et de ses adaptateurs, parité avec source et vérification côté consommateur ; ne pas remplacer un résultat visuel ou scientifique par un simple test syntaxique.
- Catalogue et liens cohérents, exemples, provenance, licences, limites, anciennes versions et stratégie de retour arrière.
- Aucun outil candidat présenté comme livré. État de chaque chantier actualisé après changement significatif.

Voir [l'intégration](INTEGRATION.md), [le catalogue](../TOOLING.md), [les conventions d'outils](../tools/README.md) et [la feuille de route](MIGRATION-ROADMAP.md).

## Autonomie de la CI

Suivre le [contrat d’isolation et la procédure de parité](CI-AUTONOMY.md). Les tests automatiques du toolkit n’accèdent à aucun autre dépôt de projet. Un changement du catalogue vérifie les métadonnées locales. Conserver les exemples synthétiques dans chaque domaine. Réserver les vérifications de provenance aux clones locaux explicitement autorisés.

## Contribution à la version publique

Toute contribution doit être autorisée pour redistribution sous [MIT](../LICENSE), respecter [la politique de licences](LICENSING.md) et [la politique de sécurité](../SECURITY.md). Les exemples et traces sont fictifs ou expressément autorisés pour publication. Aucun secret, identifiant de dépôt sensible, fichier d'environnement réel, donnée personnelle ou document privé ne doit être committé, même temporairement. Ne pas ajouter de permissions d’écriture ni de secret aux workflows de PR. Les sources de fournisseurs externes restent optionnelles et à accès explicite.

Avant de committer, vérifier que l’identité Git est une adresse GitHub noreply ou une identité technique autorisée, jamais une adresse personnelle. Exécuter `python scripts/check-publication.py` ; ce contrôle local s’ajoute à la revue et aux protections GitHub, sans les remplacer.
