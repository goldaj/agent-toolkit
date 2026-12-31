# Agent Toolkit
Agent Toolkit est un kit de compétences, d'outils et de pratiques réutilisables pour les agents IA, maintenu par Goldaj. Il aide à développer, auditer, tester, documenter et transmettre des projets de manière reproductible.

**Licence MIT** · 36 skills · 45 capacités (37 locales et 8 externes) · 5 bundles exécutables · Python, JavaScript et GDScript · méthodologie GOLD-R&D.

Les outils locaux fonctionnent à partir de données explicitement fournies. Les références aux projets et fournisseurs externes servent à documenter la provenance et les intégrations ; leur accès n'est pas nécessaire pour installer ou tester le toolkit seul, et n'est pas accordé par ce dépôt.

[CI autonome](docs/CI-AUTONOMY.md). Aucun clone de projet tiers requis pour installer les skills, valider le catalogue ou lancer les tests du toolkit. Les fournisseurs externes et comparaisons de provenance sont facultatifs.

Lire [AGENTS.md](AGENTS.md), puis le [guide d’intégration](docs/INTEGRATION.md). Les règles locales restent applicables.

## Démarrage rapide

1. Obtenir une copie de confiance du dépôt à une révision validée, puis ouvrir [AGENTS.md](AGENTS.md).
2. Identifier un besoin dans [TOOLING.md](TOOLING.md) et lire le `SKILL.md` correspondant. Les outils locaux ont leurs propres guides, prérequis, exemples neutres et tests.
3. Vérifier les contrats du toolkit avec Python 3.11+ et Git :

```bash
python -m pip install -r requirements-skills.txt
python scripts/validate-tool-catalog.py
python scripts/check-media-skills.py --catalog-only
python scripts/check-ci-isolation.py
python scripts/check-publication.py
```

Sous Windows, le script facultatif `scripts/install-skills.ps1` copie les compétences dans `~/.agents/skills` sans écraser celles déjà installées. Sur d'autres systèmes, copier le dossier complet de chaque skill dans le répertoire de compétences configuré par le client. Vérifier les prérequis et la découverte effective avant usage.

Les cinq bundles de production disposent d'un [guide dédié](docs/PORTABLE-SKILLS.md), y compris les dépendances Node et les tests. Les tests de domaine sont documentés dans [tools/README.md](tools/README.md). Ne pas exécuter de sources tierces ni d'instructions non vérifiées.

## Contribution et sécurité

Les contributions sont bienvenues selon [les conventions de contribution](docs/CONTRIBUTING-TOOLKIT.md). Utiliser des exemples synthétiques, documenter la provenance et préserver les contrats et tests existants. Voir [SECURITY.md](SECURITY.md) pour signaler une vulnérabilité sans divulguer de données sensibles.

Le code et la documentation éligibles de ce dépôt sont publiés sous [licence MIT](LICENSE). Les composants tiers, notices d'origine et fournisseurs externes conservent leurs licences propres ; voir [la politique de licences](docs/LICENSING.md).

## Point d’entrée des projets
- [TOOLING.md — choisir une capacité](TOOLING.md) : outils réellement disponibles, fournisseurs externes et chantiers proposés.
- [Catalogue exploitable par machine](catalog/capabilities.json) : identifiants stables, états, entrées déclarées et provenance.
- [Cartographie des projets](docs/REPOSITORY-MAP.md) : photographie du 23 décembre 2026, niveau d’outillage et priorités.
- **[Passation Codex — reprise de l'adoption](docs/HANDOFF-CENTRALIZATION.md)** : lots livrés, preuves, ordre proposé des pilotes, critères de recette et suivi des consommateurs.
- [Plan de généralisation P1–P3](docs/MIGRATION-ROADMAP.md) : chantiers validés, état réel et critères de migration.
- [Contribution et maintenance](docs/CONTRIBUTING-TOOLKIT.md) : remontée des améliorations, compatibilité, branches, publication.
- [Outils classés](tools/README.md) et [prompts réutilisables](prompts/README.md) : conventions des nouvelles capacités.

`main` est la référence validée ; `develop` reçoit les travaux intégrés avant validation et publication. VTube Physics Lab et Novel Writing Toolkit restent des fournisseurs autonomes référencés, non absorbés. Aucune réécriture automatique des projets consommateurs.

## Catalogue
- [context-bootstrap](skills/context-bootstrap/SKILL.md) — Charger le contexte pertinent
- [agent-handoff](skills/agent-handoff/SKILL.md) — Transmettre un chantier
- [parallel-coordination](skills/parallel-coordination/SKILL.md) — Coordonner des agents
- [decision-tracking](skills/decision-tracking/SKILL.md) — Tracer les arbitrages
- [feature-development](skills/feature-development/SKILL.md) — Développer une fonctionnalité
- [bug-investigation](skills/bug-investigation/SKILL.md) — Diagnostiquer un défaut
- [refactoring](skills/refactoring/SKILL.md) — Améliorer la maintenabilité
- [architecture-review](skills/architecture-review/SKILL.md) — Examiner une architecture
- [repository-audit](skills/repository-audit/SKILL.md) — Auditer en lecture seule
- [code-review](skills/code-review/SKILL.md) — Relire indépendamment un diff
- [regression-testing](skills/regression-testing/SKILL.md) — Vérifier les non-régressions
- [security-review](skills/security-review/SKILL.md) — Contrôler les protections
- [release-management](skills/release-management/SKILL.md) — Préparer une livraison
- [requirements-analysis](skills/requirements-analysis/SKILL.md) — Clarifier un besoin
- [backlog-management](skills/backlog-management/SKILL.md) — Organiser les travaux
- [acceptance-testing](skills/acceptance-testing/SKILL.md) — Préparer la recette
- [product-discovery](skills/product-discovery/SKILL.md) — Explorer les solutions
- [research-protocol](skills/research-protocol/SKILL.md) — Concevoir une expérience
- [scientific-validation](skills/scientific-validation/SKILL.md) — Évaluer des résultats
- [benchmarking](skills/benchmarking/SKILL.md) — Comparer équitablement
- [literature-review](skills/literature-review/SKILL.md) — Analyser la littérature
- [narrative-review](skills/narrative-review/SKILL.md) — Contrôler la cohérence narrative
- [game-balancing](skills/game-balancing/SKILL.md) — Équilibrer un jeu
- [scene-3d-qa](skills/scene-3d-qa/SKILL.md) — Vérifier une scène 3D (diagnostics facultatifs de silhouettes LOD, d’appuis et de suspensions entre instances)
- [scene-3d-art-review](skills/scene-3d-art-review/SKILL.md) - Revue artistique et contrôle ciblé des traversées. [Diagnostic coplanaire aligné](tools/game-development/scene-3d/COPLANAR_AXIS_PROBE.md), facultatif. [Primitives de tressage volumétrique](tools/game-development/scene-3d/TRESSAGE_ARTISANAL.md), API de construction optionnelle. [Ornements et plateaux décoratifs](tools/game-development/scene-3d/ORNEMENTS_PLATEAUX.md), primitives métriques facultatives. [Panneaux à couleurs échantillonnées](tools/game-development/scene-3d/SAMPLED_PANEL_GRID.md), grille/UV continus.
- [asset-management](skills/asset-management/SKILL.md) — Gérer les ressources créatives

## Production graphique, animation et mesure

[Guide de prise en main et limites](docs/PORTABLE-SKILLS.md) · [Contrôles automatisés](scripts/check-media-skills.py)

- [image-layer-extraction](skills/image-layer-extraction/SKILL.md) — Séparer les régions d’un PNG transparent et vérifier leur recomposition
- [layered-psd-generation](skills/layered-psd-generation/SKILL.md) — Assembler et relire un PSD éditable à partir de calques positionnés
- [2d-physics-simulation](skills/2d-physics-simulation/SKILL.md) — Rejouer le suivi de points 2D avec inertie et amortissement
- [animation-quality-testing](skills/animation-quality-testing/SKILL.md) — Comparer des mouvements synchronisés, suivre trois articulations et contrôler un maillage
- [ai-production-benchmark](skills/ai-production-benchmark/SKILL.md) — Mesurer un lot, le cache et son coût estimé à qualité comparable

## Outils Live2D généralisés

- [live2d-runtime-tooling](skills/live2d-runtime-tooling/SKILL.md) — Réutiliser le convertisseur de mouvements et le contrôle de livraison généralisés depuis Jade. [Outils](tools/graphics-animation/live2d/README.md) · [Cartographie et backlog P1-A](docs/P1-A-LIVE2D-AUDIT.md).

## Outils d'équilibrage généralisés

- [scene-3d-qa](skills/scene-3d-qa/SKILL.md) — [Contrôler les GLB, les placements, le rendu Godot et les preuves de diversité des intérieurs](tools/game-development/scene-3d/README.md).
- [game-balancing](skills/game-balancing/SKILL.md) — [Trois outils locaux](tools/game-development/balancing/README.md) issus de Moonrail, Chess, Bestiaire et Idle Clicker. [Cartographie et backlog P1-B](docs/P1-B-GAME-BALANCING-AUDIT.md).

- [Inventaire détaillé jeux, prototypes et idées](docs/P1-B-GAME-COVERAGE.md) — contrôle syntaxique Python et audit des fins accessibles en complément.

## Production littéraire

- [Novel Writing Toolkit — fournisseur externe](docs/providers/novel-writing-toolkit.md) : assemblage, QA, EPUB 3, impact, mémoire narrative, assistance locale à validation humaine, édition, livre audio et QA PDF. [Cartographie des écrits et outils](docs/P1-C-LITERARY-AUDIT.md) · [Skill narrative-review](skills/narrative-review/SKILL.md).

## QA Android et mobile

- [Contrôles locaux P2-A](tools/mobile-qa/android/README.md) : APK, configuration Gradle/manifeste, modules WebView et JS embarqué. [Cartographie des projets mobiles](docs/P2-A-MOBILE-QA-AUDIT.md).

## AR, simulation et mesure

- [Contrôles et fixtures P2-B](tools/data-measurement/ar/README.md) : caméra/room Jade, mesures AR Pet, suivi 2D et télémétrie Japan Architecture AR.
- [Comparateur CSV de résultats scientifiques](tools/scientific-research/reproducibility/README.md) issu de RETRO-LAB. [Cartographie et limites P2-B](docs/P2-B-AR-SIMULATION-AUDIT.md).

## Évaluation IA et benchmarks

- [Outils d'évaluation IA locaux](tools/ai/README.md) : métriques de Jade et des laboratoires, notation et corpus Mini LLM, scores probabilistes TRAME et AR Pet. [Cartographie et limites P2-C](docs/P2-C-AI-EVALUATION-AUDIT.md). Aucun modèle exécuté.

## Qualité des interfaces web

- [Contrôles web locaux P3](tools/web-qa/README.md) : SEO/contenu, placement, assets, manifeste PWA et contrat statique multi-fichiers. [Cartographie et limites P3](docs/P3-WEB-QA-AUDIT.md). Recettes navigateur et consommateurs distincts.

## Références
- [Passation](templates/HANDOFF.md)
- [Coordination](docs/COORDINATION.md)
- [Convention historique](docs/CONTEXT_POLICY.md)
- [Pilotes](docs/PILOTS.md)

## GOLD-R&D
[Cadre scientifique](standards/scientific-methodology.md) · [Niveaux de preuve](standards/evidence-levels.md) · [Statistiques](standards/statistical-validation.md)
- [statistical-analysis](skills/statistical-analysis/SKILL.md) — Analyser les résultats statistiques
- [independent-replication](skills/independent-replication/SKILL.md) — Reproduire indépendamment
- [formal-proof-review](skills/formal-proof-review/SKILL.md) — Vérifier une preuve formelle
- [data-provenance-audit](skills/data-provenance-audit/SKILL.md) — Auditer la provenance des données

Validation structurelle : installer requirements-research.txt puis `python scripts/validate-experiment.py manifeste.json`. Ne lance aucune expérience.

[Topographie locale facultative de régions GLB](tools/game-development/scene-3d/MESH_REGION_TOPOGRAPHY.md) : profil mesuré et comparatif de surfaces, sans verdict artistique.

[Contrôle facultatif de continuité de joints](tools/game-development/scene-3d/MESH_SEAM_CONTINUITY.md) : rayons horizontaux finis sur régions GLB explicitement déclarées, sans verdict physique ou artistique.

[Écart vertical projeté entre surfaces triangulées](tools/game-development/scene-3d/MESH_PROJECTED_CLEARANCE.md) : extrema analytiques par recouvrement positif, ROI et faces déclarées, GLB épinglé ; aucun verdict physique ni artistique.

[Controle par lot de contacts projetes](tools/game-development/scene-3d/MESH_CONTACT_BATCH.md) : paires support/dessous ou surface visible declarees, extrema analytiques et couverture conjointe echantillonnee. Aucun verdict automatique.
