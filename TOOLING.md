# Catalogue des capacités Goldaj

Point d'entrée fonctionnel : partir d'un besoin, choisir une compétence ou un outil, lire sa documentation et vérifier son statut. [README](README.md) recense l'ensemble des 36 skills ; [catalog/capabilities.json](catalog/capabilities.json) indexe les outils exécutables, fournisseurs externes et candidats de migration.

## Statuts

- **available** : code et documentation présents dans le toolkit ; consulter les preuves et limites, sans supposer un test frais.
- **external** : fournisseur autonome, référencé avec une révision connue. Son installation, son accès et sa validation sont distincts.
- **planned** : capacité proposée ou chantier validé mais non livré ; aucune commande de production ni qualification fictive.

## Outils disponibles dans le toolkit

| Domaine | Capacité | Entrée de documentation |
|---|---|---|
| Graphisme / animation | Découpe d'image en calques | [image-layer-extraction](skills/image-layer-extraction/SKILL.md) |
| Graphisme / animation | Génération de PSD à calques | [layered-psd-generation](skills/layered-psd-generation/SKILL.md) |
| Physique 2D | Simulation et rejeu | [2d-physics-simulation](skills/2d-physics-simulation/SKILL.md) |
| Animation / QA | Mesures de maillage, chaînes articulées et comparaison synchronisée | [animation-quality-testing](skills/animation-quality-testing/SKILL.md) |
| IA / mesures | Benchmark de production IA | [ai-production-benchmark](skills/ai-production-benchmark/SKILL.md) |

Les cinq bundles restent autoportants dans `skills/` pour préserver leur distribution, interfaces, tests et qualité. [Preuves historiques et limites](docs/PORTABLE-SKILLS.md). Le [validateur GOLD-R&D](scripts/validate-experiment.py) et les contrôles du catalogue sont des outils transversaux de maintenance ; les lire avant usage. Les futures capacités métier indépendantes seront classées sous [tools/](tools/README.md) et reliées aux skills, sans dupliquer les implémentations.

## Outils classés sous tools/

[scene-3d-art-review](skills/scene-3d-art-review/SKILL.md) - Rendu multi-angle, revue indépendante et [diagnostic ciblé des traversées inter-lots](tools/game-development/scene-3d/README.md#diagnostic-de-traversées-entre-lots). [Lint optionnel de littéraux](tools/game-development/source-qa/README.md#diagnostic-des-littéraux-darguments). [Indices de composition planaire](tools/game-development/scene-3d/README.md#diagnostic-de-composition-planaire-préflight-facultatif). [Proposition de placement planaire](tools/game-development/scene-3d/README.md#proposition-de-placement-planaire-sémantique-facultative). [Diagnostic de cadrage géométrique](tools/game-development/scene-3d/README.md#diagnostic-géométrique-de-cadrage-facultatif). Pas de verdict automatisé.

Graphisme / Live2D : [live2d-generic-tooling](tools/graphics-animation/live2d/README.md) — deux outils existants de Jade généralisés (export motion3 + validation structurelle modèle3), code Python autonome et profil neutre. [Skill](skills/live2d-runtime-tooling/SKILL.md) · [Provenance](tools/graphics-animation/live2d/PROVENANCE.md) · [cartographie et idées à valider ultérieurement](docs/P1-A-LIVE2D-AUDIT.md).

[scene-3d-qa](skills/scene-3d-qa/SKILL.md) — [Contrôler les GLB, les placements, le rendu Godot et les preuves de diversité des intérieurs](tools/game-development/scene-3d/README.md). Prises de vue et mesures séparées, tests Python sans moteur. [Origine et comparaisons](tools/game-development/scene-3d/PROVENANCE.md). Comparaison facultative de silhouettes sur géométrie secondaire LOD (`mesh_silhouette_lod.py`, Pillow) et diagnostic d’appui entre instances explicites (`instance_support_gap.py`) et recherche bornée de déplacement horizontal d’une suspension (`ceiling_mount_probe.py`), et [répétitions exactes par zones](tools/game-development/scene-3d/MESH_VARIATION.md) (`mesh_variation.py`), sans verdict automatique.

Jeux : [game-balance-tooling](tools/game-development/balancing/README.md) — audit de cartes et decks, agrégation de parties et économie incrémentale, généralisés à partir de quatre jeux. [Skill](skills/game-balancing/SKILL.md) · [Provenance](tools/game-development/balancing/PROVENANCE.md) · [cartographie et backlog P1-B](docs/P1-B-GAME-BALANCING-AUDIT.md).

Jeux — complément de couverture : [contrôle source Python](tools/game-development/source-qa/README.md) et [audit de récits à embranchements](tools/game-development/branching-story/README.md). [Inventaire de tous les sous-projets et idées identifiés](docs/P1-B-GAME-COVERAGE.md).

Mobile : [quatre contrôles statiques locaux](tools/mobile-qa/android/README.md) issus de Luciole de poche, AR Pet, Jade et Mini LLM Local : QA APK, Gradle/manifeste, WebView et scripts PWA. [Cartographie P2-A](docs/P2-A-MOBILE-QA-AUDIT.md). Pas de contrôle SDK réel, d'installation ou de publication implicite.

AR et simulation : [mesures et fixtures](tools/data-measurement/ar/README.md) — Jade, AR Pet et Japan Architecture AR : caméra synthétique, suivi de bloc, télémétrie et mesures optiques/retard. [Comparaison CSV](tools/scientific-research/reproducibility/README.md) depuis RETRO-LAB, sans nouvelle simulation. [Inventaire P2-B](docs/P2-B-AR-SIMULATION-AUDIT.md). Les moteurs et traces métier restent locaux.

IA / évaluation : [neuf capacités d'évaluation hors ligne](tools/ai/README.md) — Jade (latence/usage, retrieval), [Prompt Engineering Lab](tools/ai/paired-evaluation/README.md) (exact-match sur grille commune), Inference Optimisation Lab (latence/préfixes), tutoriel Mini LLM (notation et corpus), AR Pet et TRAME (scores probabilistes). [Cartographie P2-C](docs/P2-C-AI-EVALUATION-AUDIT.md). Le bundle ai-production-benchmark existant est conservé sans duplication.

Web : [sept contrôles existants de QA locale](tools/web-qa/README.md) — Site Laurent (SEO, contenu), Moonrail (géométrie), Fishinggame (manifestes WebP), Jade (inventaire assets, contrat PWA/PNG) et Twitch Streamer Dashboard (contrat statique multi-fichiers). [Cartographie P3](docs/P3-WEB-QA-AUDIT.md). Pas de crawler, navigateur, campagne ni déploiement ; réutiliser aussi le contrôle WebView P2-A.

## Fournisseurs autonomes

[VTube Physics Lab](https://github.com/goldaj/vtube-physics-lab/tree/f7e55ea8e93f312e7fdc0f799d2a8adc3617e78c) — atelier spécialisé Live2D, patrons, rigging, simulations et recherche. Le [parcours de coiffure](skills/live2d-runtime-tooling/SKILL.md#coiffures-et-accessoires) relie `hair_lab.py --trace` à `inspect.mjs --strands`. Le [parcours de gestuelle](skills/live2d-runtime-tooling/SKILL.md#gestuelle-bras-et-manches) relie `gesture_lab.py trace` à `inspect.mjs --chain`. Le Lab reste dans son propre dépôt ; on référence ses outils et on extrait seulement des composants réellement génériques, autorisés et indépendants, lorsque leur qualité peut être préservée. La documentation de parité des cinq bundles déjà extraits reste la référence. Aucun modèle, asset privé, configuration ou SDK n'est importé par ce catalogue.

[Novel Writing Toolkit](docs/providers/novel-writing-toolkit.md) — fournisseur littéraire autonome à `e5f8ca1` (correctif Windows), 7 capacités externes : workflow/EPUB, impact des révisions, mémoire narrative, annotation locale avec validation humaine, métriques/édition, livre audio et QA PDF. Le code reste dans son dépôt ; la fiche donne les commandes, la révision, les preuves, les modes historiques et les limites de portabilité. [Cartographie des écrits](docs/P1-C-LITERARY-AUDIT.md).

## Lots P1 livrés

| Identifiant | Emplacement | Situation |
|---|---|---|
| live2d-generic-tooling | `tools/graphics-animation/live2d/` | **Deux outils existants généralisés** ; les nouvelles idées restent au backlog |
| game-balance-tooling | `tools/game-development/balancing/` | **Trois outils existants généralisés** ; moteurs de jeu laissés locaux |
| manuscript-tooling | Novel Writing Toolkit (externe) | Fournisseur référencé et outils historiques/audio/PDF généralisés ; recettes réelles séparées |

Voir [les étapes, sources et critères de validation](docs/MIGRATION-ROADMAP.md). Les sept capacités littéraires sont disponibles chez le fournisseur, pas sous tools/ ; les tests synthétiques audio/PDF sont réalisés, modèle réel et prépresse à recetter.

## Trouver, utiliser, contribuer

- [Cartographie par dépôt](docs/REPOSITORY-MAP.md)
- [Intégration dans un projet](docs/INTEGRATION.md)
- [Règles de classification et de maintenance](docs/CONTRIBUTING-TOOLKIT.md)
- [Prompts d'agents](prompts/README.md)

Contrôle de cohérence local (Python 3.11+, bibliothèque standard) : `python scripts/validate-tool-catalog.py`. Ce contrôle ne lance aucun outil métier et ne prouve pas sa qualité fonctionnelle.

[Diagnostic de parcours par capsule](tools/game-development/scene-3d/README.md#diagnostic-de-parcours-par-capsule-facultatif) : prévol des surfaces de collision, stations et segments horizontaux (pas de navigation simulée).

[Diagnostic des éventails géométriques étroits](tools/game-development/scene-3d/README.md#diagnostic-facultatif-des-éventails-géométriques-étroits) : prévol facultatif des apex éloignés de voisins regroupés (pas de verdict de qualité).

[Profil des surfaces et matières GLB](tools/game-development/scene-3d/README.md#profil-facultatif-des-surfaces-et-matières-glb) : géométrie locale, attributs, matériaux déclarés et couche entière explicite uniquement si le projet la définit. Pas de certification.

[Diagnostics facultatifs d'appui et de position des vues](tools/game-development/scene-3d/README.md#diagnostics-facultatifs-dappui-des-objets-et-de-position-des-vues) : écarts locaux entre composants et contrôle indépendant pied/tête/capsule de l'œil de caméra.

[Diagnostic facultatif des recouvrements coplanaires alignés](tools/game-development/scene-3d/COPLANAR_AXIS_PROBE.md) : aire projetée positive par paires, jointures et artefacts à vérifier en rendu. Pas de gate automatique.

[Primitives métriques de tressage volumétrique](tools/game-development/scene-3d/TRESSAGE_ARTISANAL.md) : API de construction de tubes et d'axes variés, récepteur de faces fourni; pas de simulation physique ni QA.

[Panneaux à couleurs échantillonnées](tools/game-development/scene-3d/SAMPLED_PANEL_GRID.md) : primitive Python de construction d’un panneau plan, grille segmentée et cache des couleurs de coins, sampler et récepteur fournis. Rendu, support, motif et intégration restent au consommateur.

[Primitives métriques d’ornements et de plateaux](tools/game-development/scene-3d/ORNEMENTS_PLATEAUX.md) : API de construction facultative de reliefs, palets et joints géométriques, distincte des outils QA.

[Topographie locale des régions GLB](tools/game-development/scene-3d/MESH_REGION_TOPOGRAPHY.md) : tranche verticale explicite, couverture et relief, diagnostic borné sur un GLB épinglé.

[Continuité échantillonnée des joints 3D](tools/game-development/scene-3d/MESH_SEAM_CONTINUITY.md) : diagnostic borné de rayons horizontaux au droit de joints déclarés et exclusions motivées.

[Écart vertical projeté entre surfaces triangulées](tools/game-development/scene-3d/MESH_PROJECTED_CLEARANCE.md) : extrema analytiques par recouvrement positif, ROI et faces déclarées, GLB épinglé ; aucun verdict physique ni artistique.

[Controle par lot de contacts projetes](tools/game-development/scene-3d/MESH_CONTACT_BATCH.md) : paires support/dessous ou surface visible declarees, extrema analytiques et couverture conjointe echantillonnee. Aucun verdict automatique.
