# Feuille de route de généralisation — P1 à P3

**27 décembre 2026 · Scènes 3D.** Le propriétaire a ouvert ce volet circonscrit. [Contrats et mesures](../tools/game-development/scene-3d/README.md) extraits des implémentations existantes, avec [témoins et recette](../tools/game-development/scene-3d/PROVENANCE.md). L’adoption avec révision figée relève du consommateur. Les cinq bundles antérieurs restent à leur place.

**26 décembre 2026 · Coiffures.** Le [fournisseur Live2D](https://github.com/goldaj/vtube-physics-lab/tree/f7e55ea8e93f312e7fdc0f799d2a8adc3617e78c) maintient l’atelier des cheveux, ses profils génériques et les lecteurs. Le [contrôle central](../skills/animation-quality-testing/SKILL.md) analyse les attaches et les écarts entre pointes par `--strands`. Aucune copie de l’atelier dans le toolkit.

**26 décembre 2026 · Extension du fournisseur Live2D.** Le [Lab sur develop](https://github.com/goldaj/vtube-physics-lab/tree/cfa0b4cf6e753e72d17584ce3836f43fb82e6b53) conserve l’éditeur, le montage des bras, les deux lecteurs et l’export de trajectoires. La [comparaison](../skills/animation-quality-testing/SKILL.md) reste locale et indépendante. Les SHA des audits ci-dessous correspondent aux lots d’origine.

Plan validé le 23 décembre 2026. Référentiel cible : Agent Toolkit. La phase 0 a fixé la gouvernance, l'inventaire et les contrats ; les lots d'extraction P1–P3 ci-dessous sont livrés. L’adoption a commencé avec Prompt Engineering Lab et Fishinggame.

**Précision du propriétaire (23 décembre 2026) :** avant les créations nouvelles, centraliser et généraliser les outils déjà disponibles. Effectuer uniquement les adaptations et tests nécessaires à la portabilité et à la non-régression. Toute idée de nouvelle capacité reste documentée dans un backlog distinct jusqu'à validation explicite.

## État de référence

- Baseline initiale : 33 skills, dont 5 bundles exécutables déjà portables. État post-P3 (v0.11.0) : 34 skills, 43 capacités (35 locales, 8 externes) ; préserver les cinq bundles, leurs chemins, tests et contrôles de qualité.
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

**Statut : cartographie, référencement et généralisation P1-C.2 réalisés ; fournisseur autonome Novel Writing Toolkit.** Décision du propriétaire : comme VTube Physics Lab, conserver son code, documentation détaillée, tests et exemples dans son propre dépôt. [Fiche fournisseur et accès local](providers/novel-writing-toolkit.md) · [Cartographie de toutes les œuvres identifiées et backlog](P1-C-LITERARY-AUDIT.md).

Sept capacités sont indexées comme externes : production/EPUB, impact de révisions, mémoire sourcée, annotation par modèle local avec validation humaine, métriques/édition, livre audio local et QA PDF. Huit scripts homonymes ont été comparés par blobs ; les anciennes variantes restent dans leurs dépôts. Ne pas déplacer Novel Writing Toolkit dans tools/writing/.

P1-C.2 a généralisé les sept scripts historiques, la chaîne audio de Résurrectés et le rendu PDF du Garçon et la libellule dans le fournisseur canonique. [Tests, limites et provenance](https://github.com/goldaj/novel-writing-toolkit/blob/91a4cf91f6738fc6d67cfa87d568a305a479c660/docs/LOCAL_EDITORIAL_MEDIA.md). Prochaines recettes : modèle Kokoro réel, prépresse et consommateurs autorisés ; les outils métier spécifiques demeurent locaux. Les manuscrits, bibliothèques privées, énigmes, textes et règles spécifiques restent dans leurs projets. Aucune suppression, migration consommateur, invocation IA réelle ou publication d'œuvre implicite.

**Critères de sortie :** références vérifiées, workflow courant testé sur fixtures neutres, aucun doublon ni fuite de données, limites et opérations restantes documentées. Validation des usages réels et adoption par consommateur séparées.

## P2 — après recette des P1

| Chantier | Orientation |
|---|---|
| P2-A — QA mobile et Android | **Contrôles statiques existants généralisés**. [Cartographie, code, tests et limites](P2-A-MOBILE-QA-AUDIT.md) ; recettes Android réelles et adoption distinctes. |
| P2-B — AR et mesure | **Six capacités existantes généralisées** : fixtures AR Jade, mesures AR Pet, suivi 2D/télémétrie Japan Architecture AR, comparaison CSV RETRO-LAB. [Cartographie, code, tests et limites](P2-B-AR-SIMULATION-AUDIT.md). Aucun moteur nouveau ni expérience ; recette native et intégration distinctes. |
| P2-C — Evaluation de modèles IA | **Neuf capacités existantes généralisées** : Jade, tutoriel Mini LLM, Prompt Engineering Lab, Inference Optimisation Lab, AR Pet et TRAME. [Cartographie, code, tests et limites](P2-C-AI-EVALUATION-AUDIT.md). Contrat de grille et contrôle de parité du pilote corrigés en v0.11.1. Intégration de chaque consommateur séparée. Aucun modèle, expérience ou campagne déclenchés. |

## P3 — après consolidation

**Sept capacités existantes généralisées** : Site Laurent (SEO/contenu), Moonrail (géométrie locale), Fishinggame (manifeste WebP), Jade (inventaire et manifeste PWA), Twitch Streamer Dashboard (contrat de pages). [Cartographie, code, tests et limites P3](P3-WEB-QA-AUDIT.md). Le site privé a été testé en parité localement ; CI synthétique et parité des sources publiques. Quai 13, Glitch Runner et autres jeux/web ont été audités, tests métier conservés. Aucun navigateur ou déploiement nouveau ; recette réelle et adoption distinctes.

## Intégration progressive aux repositories consommateurs — phase en cours

Lots P1–P3 de centralisation livrés ; le pilote exact-match est [intégré sur main](https://github.com/goldaj/prompt-engineering-lab/pull/1) avec l’évaluateur historique conservé. Fishinggame a ensuite [intégré le contrôle de manifeste WebP](https://github.com/goldaj/fishinggame/pull/35). **[Passation Codex et plan opérationnel de reprise](HANDOFF-CENTRALIZATION.md)** : preuves, vagues proposées, résultats du pilote, critères de sortie et suivi. Choisir et épingler une révision validée d'Agent Toolkit ou du fournisseur canonique, recenser le contrat et tests historiques du consommateur, préparer un adaptateur local/profil explicite, comparer la parité et les effets, intégrer via develop puis main selon les protections et autorisations locales. Ne pas toucher une application livrée ni supprimer un doublon avant validation. Maintenir les références et la remontée des évolutions génériques dans Agent Toolkit, en suivant CONTRIBUTING-TOOLKIT.md.

## Règle de livraison de chaque lot

Un lot se termine sur develop, est validé en tests et revue, publié sur main, et develop est resynchronisé à la version publiée sans écraser un changement concurrent. Mettre à jour [le catalogue](../TOOLING.md), [la contribution](CONTRIBUTING-TOOLKIT.md), les preuves et le changelog. L'adoption par chaque projet est une PR séparée, avec retour arrière, sans déploiement implicite. Ne pas cumuler une migration non testée avec la suppression de son implémentation source.

## Adoption vérifiée le 26 décembre 2026

[Première vague](HANDOFF-CENTRALIZATION.md#vague-1-terminée-le-26-décembre-2026) terminée avec cinq consommateurs et six intégrations. Moonrail a adopté le placement et l’audit des decks, Chess l’agrégation des rencontres, Bestiaire le budget des cartes. Les inventaires initiaux restent datés.

[Deuxième vague](HANDOFF-CENTRALIZATION.md#vague-2--jeux-mobile-et-web) avec onze consommateurs supplémentaires. Glitch Runner reste autonome. Consulter les restrictions actualisées en tête de passation.

[Correctif de portabilité P1-C](providers/novel-writing-toolkit.md#portabilité-du-26-décembre-2026) livré par le fournisseur. Les sept références évoluent ensemble dans le catalogue 0.11.2.

[0.11.3](P2-A-MOBILE-QA-AUDIT.md#parité-pwa-du-26-décembre-2026) corrige l’extraction JS embarquée avant adoption PWA.

**Clôture des cinq vagues et des registres.** Les [résultats du 26 décembre](HANDOFF-CENTRALIZATION.md#reprendre-ici) couvrent 25 consommateurs après [intégration de Jade](HANDOFF-CENTRALIZATION.md#jade-sur-develop), deux projets documentaires et les relevés en lecture seule. La mise en commun de séries de données, l’effacement d’outils historiques et les validations de terrain restent des décisions distinctes. Les comparaisons de provenance sont [locales et facultatives](CI-AUTONOMY.md).

**Complément de prévol de cadrage 31 décembre 2026 :** noyau autonome, détachable et sans dépendance de consommateur. L'adoption doit documenter la conversion des poses/caméras, les exclusions de volumes invisibles et les écarts avec les preuves moteur et images ; aucune porte de validation esthétique automatique.

**Complément de prévol capsule 31 décembre 2026 :** noyau autonome et
détachable, avec distances sur triangles de collision explicitement
désignés. Adoption consommateur par contrat unités/coordonnées, comparaison
avant/après et confrontation aux preuves natives, aucune gate automatique.

**Complément de prévol des éventails étroits, 31 décembre 2026 :** noyau GLB en coordonnées locales, sélection et seuils explicites, parité avant/après sur témoins et tests indépendants. Acquisition consommateur séparée, revue visuelle requise, aucune gate automatique.

**Complément de profil des finitions GLB, 31 décembre 2026 :** noyau autonome, attribution explicite des maillages et canaux, revue proche native nécessaire. Les mesures de déclaration d'un matériau ne sont pas la preuve du shader effectivement utilisé.

Extension facultative scène 3D : diagnostics d'appui local et de position des vues ajoutés aux côtés des contrôles de parcours et cadrage. Adoption consommateur par révision épinglée, comparaison des alertes et revue native distincte ; ancien workflow conservé.

**31 décembre 2026 — Extraction complémentaire 3D.** [Primitives d’ornements et plateaux](../tools/game-development/scene-3d/ORNEMENTS_PLATEAUX.md) (API facultative, deux sources historiques, parité métrique), adoption consommateur seulement après recette indépendante. Aucun déplacement de source ni modification de moteur.

**31 décembre 2026 — Topographie locale des surfaces 3D.** [Diagnostic facultatif](../tools/game-development/scene-3d/MESH_REGION_TOPOGRAPHY.md), complément des contrôles de support et de matériau ; douze tests synthétiques. Adoption par révision épinglée après recette locale, preuves visuelles et moteur indépendants, sans migration automatique.

**31 décembre 2026 — Prévol de continuité de joints 3D.** [Diagnostic facultatif](../tools/game-development/scene-3d/MESH_SEAM_CONTINUITY.md) sur géométrie locale épinglée et rayons explicites ; dix tests neutres, adoption par révision approuvée après comparaison locale et contrôle visuel natif indépendant. Aucun changement de scène ni contrainte globale.

**31 décembre 2026 - Écart vertical projeté entre surfaces 3D.** [Diagnostic facultatif](../tools/game-development/scene-3d/MESH_PROJECTED_CLEARANCE.md) complémentaire de la topographie échantillonnée ; adoption consommateur par révision approuvée après contre-vérification du ROI, des surfaces explicitement choisies et des vues natives. Pas de migration ni approbation automatique.

**31 decembre 2026 - Lot facultatif de contacts projetes 3D.** [Diagnostic](../tools/game-development/scene-3d/MESH_CONTACT_BATCH.md) reutilisant les noyaux existants; adoption consommateur par contrat explicite, revision approuvee, comparaison locale et revue native independante. Retour arriere par retrait de l'appel facultatif.
