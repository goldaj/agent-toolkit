# Feuille de route de généralisation — P1 à P3

Plan validé le 23 décembre 2026. Référentiel cible : Agent Toolkit. Cette phase 0 fixe la gouvernance, l'inventaire, les contrats et la trajectoire ; elle ne prétend pas livrer les nouveaux outils P1.

**Précision du propriétaire (23 décembre 2026) :** avant les créations nouvelles, centraliser et généraliser les outils déjà disponibles. Effectuer uniquement les adaptations et tests nécessaires à la portabilité et à la non-régression. Toute idée de nouvelle capacité reste documentée dans un backlog distinct jusqu'à validation explicite.

## État de référence

- 33 skills, dont 5 bundles exécutables déjà portables ; conserver leurs chemins, tests et contrôles de qualité.
- [Cartographie structurelle](REPOSITORY-MAP.md) de 44 dépôts : 26 dotés de composants d'outillage identifiés, 8 applicatifs classiques, 4 documentaires, 1 archivé, 5 non qualifiés en profondeur.
- Les sources P1 ci-dessous sont épinglées à leur SHA constaté le 23 décembre 2026 ; vérifier à nouveau les branches autorisées et les licences avant extraction. Elles ne constituent pas une autorisation de modifier les dépôts consommateurs ni leurs livraisons.
- Statuts de suivi : cadré → inventorié sur source figée → prototype → testé localement (source + cible) → intégré develop → publié main → adoption consommateur validée. Les cinq bundles disponibles ne sont pas de nouveaux chantiers.

## P1-A — Graphisme / Live2D

**Statut : lot d'extraction P1-A implémenté ; deux outils existants généralisés, cinq bundles préservés.** [Cartographie, provenance et backlog des propositions non engagées](P1-A-LIVE2D-AUDIT.md). Les autres fonctions restent dans les projets sources ; aucune nouvelle fonctionnalité de modélisation développée. Adoption consommateur à valider séparément.

Sources : [vtube-physics-lab (main)](https://github.com/goldaj/vtube-physics-lab/tree/3b809a09092aa3f20094a37583977233569b8b96) (main et develop étaient au même SHA), [jade-vtuber (main)](https://github.com/goldaj/jade-vtuber/tree/37350073a1a786cb55c83d3b510af178ea65eda7). Le Lab reste un projet R&D autonome ; ne pas déplacer son atelier ni ses expériences spécifiques. Jade reste un consommateur métier ; aucun changement de production implicite.

1. Cartographier les fonctions communes déjà couvertes (découpe, PSD, simulation, QA animation, mesure de production) et leurs preuves de parité [existantes](PORTABLE-SKILLS.md).
2. Inventorier les composants Live2D supplémentaires et distinguer noyaux portables, adaptateurs d'atelier, dépendance à Cubism/VTS, modèles/ressources, historique et contraintes de licence.
3. Extraction ciblée : [export motion3 et contrôle modèle3](../tools/graphics-animation/live2d/README.md), à partir des outils Jade existants, sans inventer d'autres outils dans ce lot. Fixtures synthétiques et contrôle croisé source. Les idées nouvelles sont documentées et en attente d'une décision du propriétaire. Une recette visuelle/native reste distincte.
4. Relier les skills et le fournisseur autonome au catalogue ; documenter les incompatibilités. La modification éventuelle de Jade et du Lab fera l'objet d'une intégration séparée.

**Critères de sortie :** aucun écart de qualité non expliqué, tests de parité et suites actuelles préservées, source et licence vérifiées, outils indépendants des avatars et ressources privées, documentation d'usage local et limites.

## P1-B — Équilibrage des jeux

**Statut : lot d'extraction P1-B implémenté ; trois outils généralisés depuis quatre jeux, skill game-balancing enrichi.** [Cartographie, provenance et backlog](P1-B-GAME-BALANCING-AUDIT.md). Complément : [inventaire des jeux regroupés et idées](P1-B-GAME-COVERAGE.md), contrôle syntaxique et audit des fins narratives extraits. Pas de création de moteur commun ou simulation nouvelle ; adaptation des consommateurs à valider séparément.

Sources : [moonrail-narrative-deckbuilder (main)](https://github.com/goldaj/moonrail-narrative-deckbuilder/tree/8973c9df0b96973d19445eac2bf7fecf46050c27), [chess-roguelite (develop)](https://github.com/goldaj/chess-roguelite/tree/ca0bdf3f432a42c5b9178f7be59975611203e597), [roguelite-bestiary-deckbuilder (develop)](https://github.com/goldaj/roguelite-bestiary-deckbuilder/tree/86f82726752b0d81ebbcf4b4546e884e201a2603), [game-prototypes (main)](https://github.com/goldaj/game-prototypes/tree/d75504e47953871ae1871d6ec227d524d8719977). Futurs consommateurs à étudier : [evertrail-exploration-roguelite (develop)](https://github.com/goldaj/evertrail-exploration-roguelite/tree/eeded402fb7c380730ada31b4d8952b738162012), [fishinggame (main)](https://github.com/goldaj/fishinggame/tree/8b2b3a991bbd9315f673ecd191402c6e84910fed) et autres jeux de la cartographie.

1. Comparer les simulateurs et métriques existants, les formats, les graines, le coût d'exécution et les tests.
2. Extraire uniquement les capacités déjà existantes à interface portable : cartes/decks, agrégation de parties, économie incrémentale. Définir les profils explicites et la normalisation minimale nécessaires ; les simulateurs spécifiques restent locaux.
3. [Centraliser les trois outils](../tools/game-development/balancing/README.md), sans importer d'assets ni modifier les jeux. Les nouvelles idées, dont un moteur commun, sont documentées et restent en attente d'une décision.
4. Enrichir le skill existant et les fixtures. Comparer les sorties aux scripts originaux, conserver les cas défavorables, distinguer simulation et playtest.

**Critères de sortie :** résultats déterministes lorsque possible, métriques comparables et limites explicites, parité sur fixtures représentatives d'au moins deux jeux, tests et documentation de l'ajout d'un adaptateur tiers.

## P1-C — Production littéraire

**Statut : cadré ; Novel Writing Toolkit est un fournisseur historique à inventorier, pas encore migré.**

Sources : [resurrectes (main)](https://github.com/goldaj/resurrectes/tree/2ddc81b71e8e8298dc4c478d4cbd31704350db07), [novel-writing-toolkit (main)](https://github.com/goldaj/novel-writing-toolkit/tree/44500d443f333291cd869608aa695f38dc56f86b), puis [le-garcon-et-la-libellule (main)](https://github.com/goldaj/le-garcon-et-la-libellule/tree/f3a0fde51bce3324b8264407800fadf50ae9d002) pour les seuls contrôles éditoriaux admissibles, sans données privées.

L'audit a relevé huit noms de scripts communs à Résurrectés et Novel Writing Toolkit : assemble_manuscript.py, extract_chatgpt_shares.py, extract_docx_corpus.py, final_manuscript_qa.py, manuscript_metrics.py, prepare_manuscript_sections.py, prose_style_metrics.py, reflow_narrative_paragraphs.py. Homonymie ne signifie pas identité du code ni équivalence des sorties.

1. Comparer les variantes, interfaces, dépendances et licences ; inventorier les fonctions génériques, les formats et les conventions spécifiques (chemins de l'auteur, données et sources confidentielles).
2. Extraire une implémentation canonique de chaque capacité utile sous `tools/writing/manuscript/` : assemblage, qualité, métriques, mémoire/chronologie, import/export selon validation. Ne jamais transférer de manuscrit ou données privées ; tests avec textes synthétiques.
3. Préserver les comportements et vérifier les divergences par tests d'or. Documenter les incompatibilités et enrichir `narrative-review` ou le skill pertinent.
4. Référencer les anciennes implémentations et les adaptateurs ; ne supprimer aucune copie source avant recette et autorisation. Planifier l'adoption progressive des projets.

**Critères de sortie :** aucune fuite de données, parité fonctionnelle démontrée sur textes neutres, pipeline reproductible, sorties et erreurs documentées, usages spécifiques conservés.

## P2 — après recette des P1

| Chantier | Orientation |
|---|---|
| QA mobile et Android | Validation des builds et recettes locales ; Luciole de poche, Fishinggame, AR Pet et tutos |
| AR et mesure | Rejeu, simulation, métriques reproductibles ; AR Pet, Japan Architecture AR |
| Evaluation de modèles IA | Métriques, fixtures, benchmarks ; Inference Optimisation Lab, Mini LLM, Prompt Engineering Lab, Jade |

## P3 — après consolidation

Contrôles qualité web réutilisables : contenu, SEO, smoke tests, validation de contrats, maintenance ; site Laurent, Quai 13 et autres applications web. Préserver les contraintes spécifiques.

## Règle de livraison de chaque lot

Un lot se termine sur develop, est validé en tests et revue, publié sur main, et develop est resynchronisé à la version publiée sans écraser un changement concurrent. Mettre à jour [le catalogue](../TOOLING.md), [la contribution](CONTRIBUTING-TOOLKIT.md), les preuves et le changelog. L'adoption par chaque projet est une PR séparée, avec retour arrière, sans déploiement implicite. Ne pas cumuler une migration non testée avec la suppression de son implémentation source.
