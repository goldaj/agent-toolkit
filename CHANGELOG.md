# Changelog

## Lot facultatif de contacts projetes 3D - 31 decembre 2026

- Orchestration de paires support/dessous ou face visible explicites : noyaux analytiques et topographiques existants, bornes signees, temoins et couverture conjointe echantillonnee. Dix tests synthetiques et parite locale de seize comparaisons; aucun verdict automatique ni migration.

## Écart vertical projeté entre surfaces 3D - 31 décembre 2026

- Diagnostic facultatif par intersections positives XZ des triangles et extrema du différentiel affine, sélection locale explicite, empreintes et budgets, tests synthétiques positifs et négatifs. Aucun modèle généré, verdict physique/artistique ou migration.

## Continuité échantillonnée des joints 3D — 31 décembre 2026

- Diagnostic local GLB épinglé, rayons horizontaux finis, exclusions motivées, contrôles et budgets explicites ; dix tests synthétiques. Aucun verdict esthétique, physique ou moteur.

## Diagnostic facultatif de répétitions exactes par zones - 31 décembre 2026

- Comparaison de payloads de maillages statiques GLB au sein d'une scène, cache par accessor, zones et rôles déclarés, variantes géométriques dissociées, empreintes d'entrée et budgets. 25 tests synthétiques positifs/négatifs et CLI. Aucun verdict esthétique ni migration.

## Topographie locale des surfaces 3D — 31 décembre 2026

- Diagnostic GLB épinglé par SHA-256, ROI et tranche Y explicites, couverture, relief et comparaisons de profils ; douze tests synthétiques. Aucun score art, physique ou moteur.

## Primitives métriques d’ornements et plateaux — 31 décembre 2026

- Deux noyaux historiques de construction géométrique sont extraits sans perte de sortie valide ; validation de domaine renforcée, cinq tests synthétiques de parité, orientation, espacements et signatures, aucune migration de scène.

## Panneaux échantillonnés à couleurs continues - 31 décembre 2026

- Primitive métrique facultative à grille uniforme ou segmentée, cache des coins, UV continus, sampler pur fourni, budget et refus des axes collapsés. Huit tests synthétiques et trois parités binaires privées sur des échantillonnages directs; aucune texture ni certification artistique.

## Primitives métriques de tressage volumétrique - 31 décembre 2026

- API de construction indépendante du moteur, tubes lissés, axes elliptiques alternés, UV et palette; validation explicite des domaines et parité exacte de trois témoins V1 au même runtime et signatures quantifiées pour portabilité, cinq tests synthétiques. Pas de modification des recettes épinglées ni de décision artistique.

## Diagnostic facultatif des recouvrements coplanaires alignés - 31 décembre 2026

- Analyse intra-maillage des aires projetées positives strictement locales aux axes, budget explicite et preuves synthétiques/CLI. Six tests, contrôles de parité locaux conservés chez les consommateurs. Aucun verdict esthétique ni remplacement du diagnostic inter-lots.

## Diagnostic facultatif des suspensions - 31 décembre 2026

- Recherche bornée d’une translation horizontale de pose, appui du capuchon attesté par échantillons, support explicitement choisi et traversées strictes circonscrites à sa zone d’ancrage. Neuf tests synthétiques et 56 rejoués privés ; aucun déplacement automatique des objets.

## Diagnostic facultatif des appuis entre instances - 31 décembre 2026

- Projections de semelles de maillages rigides translatés et tournés autour de Y sur des supports déclarés. Centre indépendant, témoins, couverture et écarts signés ; neuf tests synthétiques et parité locale intégrale sur deux scènes autorisées. Aucun verdict physique ou artistique automatique.

## Diagnostic facultatif des silhouettes LOD - 31 décembre 2026

- Deux maillages triangulés statiques dans le même repère, IoU multi-angle, boîtes englobantes et compteurs, SHA256 et version raster. Dix tests synthétiques et parité locale 48/48 vues avec le prototype. Aucun LOD généré ni verdict automatique.

## Diagnostics d’appui et de position des vues - 31 décembre 2026

- Deux diagnostics facultatifs géométriques : rayons sous composants locaux et pied/tête/capsule de caméras à hauteur de joueur. Douze cas synthétiques de calcul et deux cas GLB/CLI. Aucune certification physique ou artistique automatique.

## Profil des surfaces et matériaux GLB - 31 décembre 2026

- Attributs float32, aires de triangles, profils UV et matériaux déclarés par primitive et histogramme optionnel de couches explicites. Huit tests synthétiques/CLI. Pas de certification des finitions ou apparence moteur.

- Canaux COLOR_n float/UINT8/UINT16 normalisés : plages et variation par canal, huit fixtures synthétiques additionnelles.

## Diagnostic des éventails étroits - 31 décembre 2026

- Indices GLB des apex éloignés de voisins regroupés, seuils documentés, maillages sélectionnables et sortie empreintée. Neuf tests synthétiques et CLI. Aucun verdict esthétique ou physique automatique.

## Diagnostic de parcours par capsule - 31 décembre 2026

- Calcul des distances axe de capsule/triangles GLB sélectionnés et échantillonnage des chemins horizontaux, witness et marge paramétrables, transitions non testées explicites. Six tests synthétiques indépendants; aucune certification de navigation native.

## Diagnostic géométrique de cadrage - 31 décembre 2026

- Rayons déterministes sur triangles GLB placés explicitement, premier impact, dominance, proximité et cible faciale déclarée; huit tests synthétiques. Diagnostic facultatif, jamais un rendu ou verdict esthétique.

## Placement planaire sémantique - 31 décembre 2026

- Propositions de placement reproductibles et bornées par rôle, zones, réservations, rotation, proximité aux parois et marges. Six tests synthétiques ; aucune certification 3D ni esthétique.

## Diagnostic de composition planaire - 31 décembre 2026

- Préflight facultatif des vides et pans de mur nus ; indices déterministes par étage et pièce, seuils d'avis explicites, quatre tests synthétiques. Ne produit ni note esthétique ni validation automatique.

## Revue artistique et traversées entre lots - 31 décembre 2026

- Nouveau diagnostic GLB de traversées strictes, préfiltre AABB, exceptions localisées et documentées, preuves SHA-256 ; lint optionnel des arguments numériques Python. 9 + 3 tests synthétiques. Le [skill de revue indépendante](skills/scene-3d-art-review/SKILL.md) formalise la comparaison multi-angle sans verdict esthétique automatique. Voir [preuves et limites](tools/game-development/scene-3d/PROVENANCE.md). Adoption consommateur séparée.

## Audit de collections d'intérieurs - 31 décembre 2026

- [Contrôle complémentaire](tools/game-development/scene-3d/README.md#vérifier-la-variété-et-les-preuves-dune-collection-dintérieurs) : empreintes de triangles locaux, recouvrement des meubles primaires, identité déclarée de carte et porte, captures PNG et journaux d'essai empreintés. Le contrôle géométrique ne prouve ni variété visuelle, ni qualité, ni chargement de carte.
- Nouveau module MIT indépendant ; onze tests synthétiques et neuf tests du module historique. Lire les limites et [preuves](tools/game-development/scene-3d/PROVENANCE.md#extension-audit-dintérieurs--31-décembre-2026). Pas de modification du moteur ou de déploiement, adoption consommateur séparée.


## Contrôle des scènes 3D — 27 décembre 2026

Extraction de [deux outils](tools/game-development/scene-3d/README.md) et ajout du [guide d’usage](skills/scene-3d-qa/SKILL.md). Vérification des exports et de leur tampon MultiMesh, captures et mesures Godot. Neuf tests synthétiques, exemple graphique autonome et [preuves de parité](tools/game-development/scene-3d/PROVENANCE.md). Les contenus et règles de chaque jeu restent locaux. Le catalogue atteint 35 skills et 44 capacités, dont 36 locales.

## Préparation de la publication MIT — 27 décembre 2026

- Autorisation de publication sous MIT des composants dont le propriétaire détient les droits ; notices d’origine conservées et périmètre des fournisseurs externes inchangé.
- README, contribution et sécurité adaptés au partage public. Règles d’identité de commit privée, documentation minimisée, garde local de publication et tests associés. Aucun changement de comportement des outils existants.

## Comparer la souplesse des mèches — 26 décembre 2026

- `animation-quality-testing` peut analyser les paires `.root` et `.tip` du format `motion-2d/v1`. La commande `--strands` distingue déplacement du support, glissement et dispersion des pointes. Sans cette option, le contrat précédent est conservé.
- Le [parcours de coiffure](skills/live2d-runtime-tooling/SKILL.md#coiffures-et-accessoires) renvoie au [Lab autonome](https://github.com/goldaj/vtube-physics-lab/tree/f7e55ea8e93f312e7fdc0f799d2a8adc3617e78c), sous licence MIT. Extension locale du comparateur à partir de `7105641`. Aucun code du fournisseur ni modèle importé.
- Node 24, 23 tests de l’analyse dont quatre sur données synthétiques de mèches. Lecture séparée d’une trace locale du consommateur. Les mesures dépendent des cibles et de la cadence. Elles ne jugent ni la coiffure ni l’animation. Pour revenir à la référence précédente, omettre `--strands` et reprendre le fournisseur à `cfa0b4cf6e753e72d17584ce3836f43fb82e6b53`.

## Comparer les chaînes articulées — 26 décembre 2026

- `animation-quality-testing` ajoute `--chain racine,articulation,extrémité` aux traces horodatées de points. La vue HTML relie les trois points dans les deux versions. Le contrat sans option est conservé.
- Le [parcours Live2D](skills/live2d-runtime-tooling/SKILL.md) s’appuie sur [VTube Physics Lab](https://github.com/goldaj/vtube-physics-lab/tree/cfa0b4cf6e753e72d17584ce3836f43fb82e6b53), fournisseur autonome MIT. Il produit les traces et reste propriétaire du montage et des lecteurs. Extension locale originale du comparateur à partir de `e24e970`, sans copie de code du fournisseur ni nouvelle dépendance.
- Vérification sous Node 24, 19 tests de la compétence d’analyse, contrôles des médias portables, catalogue et isolation des CI. Essai local d’une paire fournie par le Lab et de sa vue hors ligne. Les tests intégrés utilisent des données synthétiques. Pour revenir au rapport d’origine, omettre `--chain`. Ancien repère du fournisseur pour les extractions historiques, `3b809a09092aa3f20094a37583977233569b8b96`.

## Jade sur develop — 2026-12-26

[Sept comparaisons locales](docs/HANDOFF-CENTRALIZATION.md#jade-sur-develop) portent le suivi à 25 consommateurs. Les deux CI restent autonomes. La version 0.11.3 et les 43 entrées du catalogue sont inchangées.

## Clôture documentaire de l’adoption — 2026-12-26

[Passation des cinq vagues et des registres](docs/HANDOFF-CENTRALIZATION.md). Vingt-quatre consommateurs avec contrôles facultatifs, deux guides documentaires supplémentaires et relevés des projets spécifiques. La [procédure de parité](docs/CI-AUTONOMY.md) distingue les tests automatiques autonomes des comparaisons de provenance. Aucun changement de version.

## 0.11.3 — 2026-12-26

[Correction PWA](docs/P2-A-MOBILE-QA-AUDIT.md#parité-pwa-du-26-décembre-2026). Le script externe fermé ne compte plus comme une deuxième fermeture du bloc intégré.

## 0.11.2 — 2026-12-26

[Novel Writing Toolkit](docs/providers/novel-writing-toolkit.md#portabilité-du-26-décembre-2026) passe à `e5f8ca1` pour les sept références externes et le guide local. Titres CRLF et libération des PDF en cas d’erreur corrigés en amont.

## CI autonome — 2026-12-26

[Contrôles par domaine](docs/CI-AUTONOMY.md), catalogue local et vérifications de provenance explicites. Aucun checkout de dépôt tiers dans les workflows du toolkit.

## Adoption du 26 décembre 2026

[Deuxième vague](docs/HANDOFF-CENTRALIZATION.md#vague-2--jeux-mobile-et-web). Onze intégrations supplémentaires. Exception de production du site Laurent consignée. Catalogue inchangé.

[Première vague terminée](docs/HANDOFF-CENTRALIZATION.md#vague-1-terminée-le-26-décembre-2026). Deux intégrations Moonrail, une Chess et une Bestiaire, sans changement de code central ni de version.

## Adoption des consommateurs — 2026-12-23

[Suivi des adoptions](docs/HANDOFF-CENTRALIZATION.md#suivi-et-critères-de-fin). Prompt Engineering Lab a intégré le pilote hors ligne de la v0.11.1, avec neuf comparaisons synthétiques identiques et conservation de l’évaluateur original. Fishinggame a intégré le contrôle WebP facultatif. Les deux commandes concordent sur 504 cartes. Les deux builds de candidat non signé ont réussi.

## 0.11.1 — 2026-12-23

- L’évaluateur apparié rejette une grille de variantes incohérente. Les exécutions partielles sur grille complète restent valides et les formules ne changent pas. Le contrôle de provenance et les six comparaisons fonctionnent aussi en Python optimisé. [Preuves P2-C](docs/P2-C-AI-EVALUATION-AUDIT.md#contrôle-avant-adoption--0111).
- Le test de contrat de pages utilise une jonction si Windows refuse le lien symbolique de fichier. Aucun changement de l’outil web.
- Références P1 et [index des échanges](docs/CHATGPT_PROJECT_HISTORY.md) actualisés. Aucune capacité ajoutée.

## Documentation de passation — 2026-12-23

Passation Codex post-P3 : synthèse des lots et preuves des neuf pipelines sur main, suivi d'adoption par vagues couvrant les 44 dépôts, pilote hors ligne recommandé, procédure de parité, rollback, protection des productions, remontée des évolutions et liens depuis AGENTS.md, README, feuille de route et guide d'intégration. Aucun nouvel outil, aucune modification des consommateurs, aucune hausse de version des capacités.

## 0.11.0 — 2026-12-23

P3 : sept capacités web existantes généralisées sous tools/web-qa ; sources Site Laurent, Moonrail, Fishinggame, Jade et Twitch Streamer Dashboard. 41 tests locaux, 72 comparaisons sur sept sources épinglées (13 parités privées Site Laurent locales ; 59 parités publiques en CI). Inventaire complet par marqueurs, documentation et suivi adoption. Aucun navigateur, site visité, nouvelle expérience, ressource métier, compte ou déploiement ; aucun consommateur modifié.

## 0.10.0 — 2026-12-23

P2-C : neuf capacités d'évaluation existantes généralisées sous tools/ai ; sources Jade, tutoriel Mini LLM, Prompt Engineering Lab, Inference Optimisation Lab, TRAME et AR Pet. 51 tests locaux et comparaison des résultats synthétiques sur 12 fichiers sources figés ; documentation des limites et backlog, bundle de production IA préservé. Aucun modèle entraîné ou exécuté, campagne, données de production, API ni dépôt consommateur modifié.

## 0.9.0 — 2026-12-23

P2-B : six capacités existantes généralisées dans data-measurement/ar et scientific-research/reproducibility, depuis Jade AR Lite, AR Pet, Japan Architecture AR et RETRO-LAB. 20 tests locaux et comparaison ciblée des sorties sur sept sources épinglées ; cartographie élargie à TRAME et simulations adjacentes. Aucun nouveau moteur, trace réelle, SDK ou expérience ; aucun consommateur modifié.

## 0.8.0 — 2026-12-23

P2-A : inventaire détaillé Android/mobile et quatre contrôles existants généralisés dans tools/mobile-qa/android. Vérification statique APK, fragments Gradle/manifeste, modules WebView et AST PWA. Fixtures ZIP/Node, SDK simulé et comparaison metadata source AR Pet. Aucune compilation ou recette réelle, aucun changement des consommateurs et aucun mécanisme de modification d'APK ou publication.

## 0.7.1 — 2026-12-23

P1-C.2 : référence Novel Writing Toolkit actualisée après généralisation des sept scripts éditoriaux, reprise des outils audio et PDF existants. Trois capacités externes supplémentaires, 94 tests du fournisseur dont intégration native synthétique ; modèle Kokoro réel et recette visuelle non testés. Aucun nouvel outil dupliqué dans Agent Toolkit, aucun dépôt consommateur modifié.

## 0.7.0 — 2026-12-23

P1-C : décision du propriétaire, Novel Writing Toolkit reste autonome à l'instar de VTube Physics Lab ; quatre capacités génériques indexées en externe, une fiche de prise en main, cartographie des œuvres et backlog de généralisation des outils existants (historiques, audio et PDF). Aucune duplication de code ou transfert de textes, aucun changement des consommateurs. Skill narrative-review enrichi, gouvernance des fournisseurs canoniques précisée.

## 0.6.1 — 2026-12-23

P1-B complément : inventaire détaillé des jeux regroupés, des dépôts autonomes et des idées ; extraction du contrôle syntaxique et du moteur/audit de récits à embranchements existants. Aucun nouveau jeu ni nouveau moteur ; sources intactes.

## 0.6.0 — 2026-12-23

P1-B : trois outils existants généralisés depuis quatre projets (Moonrail, Bestiaire : audit cartes/decks et budget ; Chess : agrégation des rencontres ; Idle Clicker : économie pure). Profils explicites, fixtures et tests de parité source, skill game-balancing enrichi, une entrée de catalogue passée à disponible. Moteurs et simulateurs spécifiques maintenus dans les projets ; aucun moteur neuf, aucune modification des jeux ou sauvegardes. Backlog séparé des idées nouvelles.

## 0.5.0 — 2026-12-23

P1-A : généralisation ciblée des deux scripts existants de Jade (export de clés motion3 et contrôle de package modèle3) dans tools/graphics-animation/live2d, avec profil générique, tests synthétiques, comparaison des fonctions sources à un SHA figé et skill live2d-runtime-tooling (34 skills). Cartographie de VTube Physics Lab fournisseur autonome, backlog séparé des nouvelles capacités proposées, aucune nouvelle fonctionnalité de modélisation développée. Aucun dépôt métier, asset ou livraison modifié.

## 0.4.0 — 2026-12-23

Décision du propriétaire : Agent Toolkit devient le point d’entrée central des projets Goldaj. Ajout du catalogue des capacités, de la cartographie de 44 dépôts (audit structurel), de la feuille de route P1–P3, des conventions de rangement, de contribution et des contrôles de cohérence du catalogue. Les cinq skills portables existants et GOLD-R&D sont préservés. VTube Physics Lab reste autonome. Aucun outil P1 nouveau extrait, aucun dépôt métier modifié et aucune expérience lancée pendant cette phase de cadrage.

## 0.3.0 — 2026-12-23

Demande du propriétaire résumée. Rendre génériques cinq usages de VTube Physics Lab, conserver la qualité des outils et appliquer GOLD-R&D sur la branche de travail du Lab.

Réalisation. Ajout de cinq [skills portables](docs/PORTABLE-SKILLS.md), de leurs interfaces, de tests et d’un contrôle du catalogue. Total de 33 skills. L’atelier spécialisé reste autonome. Les tests de parité, les limites des lecteurs PSD et le suivi de la [migration](docs/GOLD-RD-ROLLOUT.md) sont documentés. Aucune installation automatique chez les utilisateurs.

## 0.1.0 — 2026-12-19
Initialisation : instructions communes, 24 skills, modèles et protocoles pilotes. Pilotes non exécutés.

## 0.2.0 — 2026-12-19
GOLD-R&D, 4 skills enrichis et 4 nouveaux, modèles et validation structurelle. Aucune expérience lancée.
