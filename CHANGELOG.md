# Changelog

## Profil des surfaces et matÃ©riaux GLB - 31 dÃ©cembre 2026

- Attributs float32, aires de triangles, profils UV et matÃ©riaux dÃ©clarÃ©s par primitive et histogramme optionnel de couches explicites. Huit tests synthÃ©tiques/CLI. Pas de certification des finitions ou apparence moteur.

- Canaux COLOR_n float/UINT8/UINT16 normalisÃ©s : plages et variation par canal, sept fixtures synthÃ©tiques additionnelles.

## Diagnostic des Ã©ventails Ã©troits - 31 dÃ©cembre 2026

- Indices GLB des apex Ã©loignÃ©s de voisins regroupÃ©s, seuils documentÃ©s, maillages sÃ©lectionnables et sortie empreintÃ©e. Neuf tests synthÃ©tiques et CLI. Aucun verdict esthÃ©tique ou physique automatique.

## Diagnostic de parcours par capsule - 31 dÃ©cembre 2026

- Calcul des distances axe de capsule/triangles GLB sÃ©lectionnÃ©s et Ã©chantillonnage des chemins horizontaux, witness et marge paramÃ©trables, transitions non testÃ©es explicites. Six tests synthÃ©tiques indÃ©pendants; aucune certification de navigation native.

## Diagnostic gÃ©omÃ©trique de cadrage - 31 dÃ©cembre 2026

- Rayons dÃ©terministes sur triangles GLB placÃ©s explicitement, premier impact, dominance, proximitÃ© et cible faciale dÃ©clarÃ©e; huit tests synthÃ©tiques. Diagnostic facultatif, jamais un rendu ou verdict esthÃ©tique.

## Placement planaire sÃ©mantique - 31 dÃ©cembre 2026

- Propositions de placement reproductibles et bornÃ©es par rÃ´le, zones, rÃ©servations, rotation, proximitÃ© aux parois et marges. Six tests synthÃ©tiques ; aucune certification 3D ni esthÃ©tique.

## Diagnostic de composition planaire - 31 dÃ©cembre 2026

- PrÃ©flight facultatif des vides et pans de mur nus ; indices dÃ©terministes par Ã©tage et piÃ¨ce, seuils d'avis explicites, quatre tests synthÃ©tiques. Ne produit ni note esthÃ©tique ni validation automatique.

## Revue artistique et traversÃ©es entre lots - 31 dÃ©cembre 2026

- Nouveau diagnostic GLB de traversÃ©es strictes, prÃ©filtre AABB, exceptions localisÃ©es et documentÃ©es, preuves SHA-256 ; lint optionnel des arguments numÃ©riques Python. 9 + 3 tests synthÃ©tiques. Le [skill de revue indÃ©pendante](skills/scene-3d-art-review/SKILL.md) formalise la comparaison multi-angle sans verdict esthÃ©tique automatique. Voir [preuves et limites](tools/game-development/scene-3d/PROVENANCE.md). Adoption consommateur sÃ©parÃ©e.

## Audit de collections d'intÃ©rieurs - 31 dÃ©cembre 2026

- [ContrÃ´le complÃ©mentaire](tools/game-development/scene-3d/README.md#vÃ©rifier-la-variÃ©tÃ©-et-les-preuves-dune-collection-dintÃ©rieurs) : empreintes de triangles locaux, recouvrement des meubles primaires, identitÃ© dÃ©clarÃ©e de carte et porte, captures PNG et journaux d'essai empreintÃ©s. Le contrÃ´le gÃ©omÃ©trique ne prouve ni variÃ©tÃ© visuelle, ni qualitÃ©, ni chargement de carte.
- Nouveau module MIT indÃ©pendant ; onze tests synthÃ©tiques et neuf tests du module historique. Lire les limites et [preuves](tools/game-development/scene-3d/PROVENANCE.md#extension-audit-dintÃ©rieurs--31-dÃ©cembre-2026). Pas de modification du moteur ou de dÃ©ploiement, adoption consommateur sÃ©parÃ©e.


## ContrÃ´le des scÃ¨nes 3D â€” 27 dÃ©cembre 2026

Extraction de [deux outils](tools/game-development/scene-3d/README.md) et ajout du [guide dâ€™usage](skills/scene-3d-qa/SKILL.md). VÃ©rification des exports et de leur tampon MultiMesh, captures et mesures Godot. Neuf tests synthÃ©tiques, exemple graphique autonome et [preuves de paritÃ©](tools/game-development/scene-3d/PROVENANCE.md). Les contenus et rÃ¨gles de chaque jeu restent locaux. Le catalogue atteint 35 skills et 44 capacitÃ©s, dont 36 locales.

## PrÃ©paration de la publication MIT â€” 27 dÃ©cembre 2026

- Autorisation de publication sous MIT des composants dont le propriÃ©taire dÃ©tient les droits ; notices dâ€™origine conservÃ©es et pÃ©rimÃ¨tre des fournisseurs externes inchangÃ©.
- README, contribution et sÃ©curitÃ© adaptÃ©s au partage public. RÃ¨gles dâ€™identitÃ© de commit privÃ©e, documentation minimisÃ©e, garde local de publication et tests associÃ©s. Aucun changement de comportement des outils existants.

## Comparer la souplesse des mÃ¨ches â€” 26 dÃ©cembre 2026

- `animation-quality-testing` peut analyser les paires `.root` et `.tip` du format `motion-2d/v1`. La commande `--strands` distingue dÃ©placement du support, glissement et dispersion des pointes. Sans cette option, le contrat prÃ©cÃ©dent est conservÃ©.
- Le [parcours de coiffure](skills/live2d-runtime-tooling/SKILL.md#coiffures-et-accessoires) renvoie au [Lab autonome](https://github.com/goldaj/vtube-physics-lab/tree/f7e55ea8e93f312e7fdc0f799d2a8adc3617e78c), sous licence MIT. Extension locale du comparateur Ã  partir de `7105641`. Aucun code du fournisseur ni modÃ¨le importÃ©.
- Node 24, 23 tests de lâ€™analyse dont quatre sur donnÃ©es synthÃ©tiques de mÃ¨ches. Lecture sÃ©parÃ©e dâ€™une trace locale du consommateur. Les mesures dÃ©pendent des cibles et de la cadence. Elles ne jugent ni la coiffure ni lâ€™animation. Pour revenir Ã  la rÃ©fÃ©rence prÃ©cÃ©dente, omettre `--strands` et reprendre le fournisseur Ã  `cfa0b4cf6e753e72d17584ce3836f43fb82e6b53`.

## Comparer les chaÃ®nes articulÃ©es â€” 26 dÃ©cembre 2026

- `animation-quality-testing` ajoute `--chain racine,articulation,extrÃ©mitÃ©` aux traces horodatÃ©es de points. La vue HTML relie les trois points dans les deux versions. Le contrat sans option est conservÃ©.
- Le [parcours Live2D](skills/live2d-runtime-tooling/SKILL.md) sâ€™appuie sur [VTube Physics Lab](https://github.com/goldaj/vtube-physics-lab/tree/cfa0b4cf6e753e72d17584ce3836f43fb82e6b53), fournisseur autonome MIT. Il produit les traces et reste propriÃ©taire du montage et des lecteurs. Extension locale originale du comparateur Ã  partir de `e24e970`, sans copie de code du fournisseur ni nouvelle dÃ©pendance.
- VÃ©rification sous Node 24, 19 tests de la compÃ©tence dâ€™analyse, contrÃ´les des mÃ©dias portables, catalogue et isolation des CI. Essai local dâ€™une paire fournie par le Lab et de sa vue hors ligne. Les tests intÃ©grÃ©s utilisent des donnÃ©es synthÃ©tiques. Pour revenir au rapport dâ€™origine, omettre `--chain`. Ancien repÃ¨re du fournisseur pour les extractions historiques, `3b809a09092aa3f20094a37583977233569b8b96`.

## Jade sur develop â€” 2026-12-26

[Sept comparaisons locales](docs/HANDOFF-CENTRALIZATION.md#jade-sur-develop) portent le suivi Ã  25 consommateurs. Les deux CI restent autonomes. La version 0.11.3 et les 43 entrÃ©es du catalogue sont inchangÃ©es.

## ClÃ´ture documentaire de lâ€™adoption â€” 2026-12-26

[Passation des cinq vagues et des registres](docs/HANDOFF-CENTRALIZATION.md). Vingt-quatre consommateurs avec contrÃ´les facultatifs, deux guides documentaires supplÃ©mentaires et relevÃ©s des projets spÃ©cifiques. La [procÃ©dure de paritÃ©](docs/CI-AUTONOMY.md) distingue les tests automatiques autonomes des comparaisons de provenance. Aucun changement de version.

## 0.11.3 â€” 2026-12-26

[Correction PWA](docs/P2-A-MOBILE-QA-AUDIT.md#paritÃ©-pwa-du-26-dÃ©cembre-2026). Le script externe fermÃ© ne compte plus comme une deuxiÃ¨me fermeture du bloc intÃ©grÃ©.

## 0.11.2 â€” 2026-12-26

[Novel Writing Toolkit](docs/providers/novel-writing-toolkit.md#portabilitÃ©-du-26-dÃ©cembre-2026) passe Ã  `e5f8ca1` pour les sept rÃ©fÃ©rences externes et le guide local. Titres CRLF et libÃ©ration des PDF en cas dâ€™erreur corrigÃ©s en amont.

## CI autonome â€” 2026-12-26

[ContrÃ´les par domaine](docs/CI-AUTONOMY.md), catalogue local et vÃ©rifications de provenance explicites. Aucun checkout de dÃ©pÃ´t tiers dans les workflows du toolkit.

## Adoption du 26 dÃ©cembre 2026

[DeuxiÃ¨me vague](docs/HANDOFF-CENTRALIZATION.md#vague-2--jeux-mobile-et-web). Onze intÃ©grations supplÃ©mentaires. Exception de production du site Laurent consignÃ©e. Catalogue inchangÃ©.

[PremiÃ¨re vague terminÃ©e](docs/HANDOFF-CENTRALIZATION.md#vague-1-terminÃ©e-le-26-dÃ©cembre-2026). Deux intÃ©grations Moonrail, une Chess et une Bestiaire, sans changement de code central ni de version.

## Adoption des consommateurs â€” 2026-12-23

[Suivi des adoptions](docs/HANDOFF-CENTRALIZATION.md#suivi-et-critÃ¨res-de-fin). Prompt Engineering Lab a intÃ©grÃ© le pilote hors ligne de la v0.11.1, avec neuf comparaisons synthÃ©tiques identiques et conservation de lâ€™Ã©valuateur original. Fishinggame a intÃ©grÃ© le contrÃ´le WebP facultatif. Les deux commandes concordent sur 504 cartes. Les deux builds de candidat non signÃ© ont rÃ©ussi.

## 0.11.1 â€” 2026-12-23

- Lâ€™Ã©valuateur appariÃ© rejette une grille de variantes incohÃ©rente. Les exÃ©cutions partielles sur grille complÃ¨te restent valides et les formules ne changent pas. Le contrÃ´le de provenance et les six comparaisons fonctionnent aussi en Python optimisÃ©. [Preuves P2-C](docs/P2-C-AI-EVALUATION-AUDIT.md#contrÃ´le-avant-adoption--0111).
- Le test de contrat de pages utilise une jonction si Windows refuse le lien symbolique de fichier. Aucun changement de lâ€™outil web.
- RÃ©fÃ©rences P1 et [index des Ã©changes](docs/CHATGPT_PROJECT_HISTORY.md) actualisÃ©s. Aucune capacitÃ© ajoutÃ©e.

## Documentation de passation â€” 2026-12-23

Passation Codex post-P3 : synthÃ¨se des lots et preuves des neuf pipelines sur main, suivi d'adoption par vagues couvrant les 44 dÃ©pÃ´ts, pilote hors ligne recommandÃ©, procÃ©dure de paritÃ©, rollback, protection des productions, remontÃ©e des Ã©volutions et liens depuis AGENTS.md, README, feuille de route et guide d'intÃ©gration. Aucun nouvel outil, aucune modification des consommateurs, aucune hausse de version des capacitÃ©s.

## 0.11.0 â€” 2026-12-23

P3 : sept capacitÃ©s web existantes gÃ©nÃ©ralisÃ©es sous tools/web-qa ; sources Site Laurent, Moonrail, Fishinggame, Jade et Twitch Streamer Dashboard. 41 tests locaux, 72 comparaisons sur sept sources Ã©pinglÃ©es (13 paritÃ©s privÃ©es Site Laurent locales ; 59 paritÃ©s publiques en CI). Inventaire complet par marqueurs, documentation et suivi adoption. Aucun navigateur, site visitÃ©, nouvelle expÃ©rience, ressource mÃ©tier, compte ou dÃ©ploiement ; aucun consommateur modifiÃ©.

## 0.10.0 â€” 2026-12-23

P2-C : neuf capacitÃ©s d'Ã©valuation existantes gÃ©nÃ©ralisÃ©es sous tools/ai ; sources Jade, tutoriel Mini LLM, Prompt Engineering Lab, Inference Optimisation Lab, TRAME et AR Pet. 51 tests locaux et comparaison des rÃ©sultats synthÃ©tiques sur 12 fichiers sources figÃ©s ; documentation des limites et backlog, bundle de production IA prÃ©servÃ©. Aucun modÃ¨le entraÃ®nÃ© ou exÃ©cutÃ©, campagne, donnÃ©es de production, API ni dÃ©pÃ´t consommateur modifiÃ©.

## 0.9.0 â€” 2026-12-23

P2-B : six capacitÃ©s existantes gÃ©nÃ©ralisÃ©es dans data-measurement/ar et scientific-research/reproducibility, depuis Jade AR Lite, AR Pet, Japan Architecture AR et RETRO-LAB. 20 tests locaux et comparaison ciblÃ©e des sorties sur sept sources Ã©pinglÃ©es ; cartographie Ã©largie Ã  TRAME et simulations adjacentes. Aucun nouveau moteur, trace rÃ©elle, SDK ou expÃ©rience ; aucun consommateur modifiÃ©.

## 0.8.0 â€” 2026-12-23

P2-A : inventaire dÃ©taillÃ© Android/mobile et quatre contrÃ´les existants gÃ©nÃ©ralisÃ©s dans tools/mobile-qa/android. VÃ©rification statique APK, fragments Gradle/manifeste, modules WebView et AST PWA. Fixtures ZIP/Node, SDK simulÃ© et comparaison metadata source AR Pet. Aucune compilation ou recette rÃ©elle, aucun changement des consommateurs et aucun mÃ©canisme de modification d'APK ou publication.

## 0.7.1 â€” 2026-12-23

P1-C.2 : rÃ©fÃ©rence Novel Writing Toolkit actualisÃ©e aprÃ¨s gÃ©nÃ©ralisation des sept scripts Ã©ditoriaux, reprise des outils audio et PDF existants. Trois capacitÃ©s externes supplÃ©mentaires, 94 tests du fournisseur dont intÃ©gration native synthÃ©tique ; modÃ¨le Kokoro rÃ©el et recette visuelle non testÃ©s. Aucun nouvel outil dupliquÃ© dans Agent Toolkit, aucun dÃ©pÃ´t consommateur modifiÃ©.

## 0.7.0 â€” 2026-12-23

P1-C : dÃ©cision du propriÃ©taire, Novel Writing Toolkit reste autonome Ã  l'instar de VTube Physics Lab ; quatre capacitÃ©s gÃ©nÃ©riques indexÃ©es en externe, une fiche de prise en main, cartographie des Å“uvres et backlog de gÃ©nÃ©ralisation des outils existants (historiques, audio et PDF). Aucune duplication de code ou transfert de textes, aucun changement des consommateurs. Skill narrative-review enrichi, gouvernance des fournisseurs canoniques prÃ©cisÃ©e.

## 0.6.1 â€” 2026-12-23

P1-B complÃ©ment : inventaire dÃ©taillÃ© des jeux regroupÃ©s, des dÃ©pÃ´ts autonomes et des idÃ©es ; extraction du contrÃ´le syntaxique et du moteur/audit de rÃ©cits Ã  embranchements existants. Aucun nouveau jeu ni nouveau moteur ; sources intactes.

## 0.6.0 â€” 2026-12-23

P1-B : trois outils existants gÃ©nÃ©ralisÃ©s depuis quatre projets (Moonrail, Bestiaire : audit cartes/decks et budget ; Chess : agrÃ©gation des rencontres ; Idle Clicker : Ã©conomie pure). Profils explicites, fixtures et tests de paritÃ© source, skill game-balancing enrichi, une entrÃ©e de catalogue passÃ©e Ã  disponible. Moteurs et simulateurs spÃ©cifiques maintenus dans les projets ; aucun moteur neuf, aucune modification des jeux ou sauvegardes. Backlog sÃ©parÃ© des idÃ©es nouvelles.

## 0.5.0 â€” 2026-12-23

P1-A : gÃ©nÃ©ralisation ciblÃ©e des deux scripts existants de Jade (export de clÃ©s motion3 et contrÃ´le de package modÃ¨le3) dans tools/graphics-animation/live2d, avec profil gÃ©nÃ©rique, tests synthÃ©tiques, comparaison des fonctions sources Ã  un SHA figÃ© et skill live2d-runtime-tooling (34 skills). Cartographie de VTube Physics Lab fournisseur autonome, backlog sÃ©parÃ© des nouvelles capacitÃ©s proposÃ©es, aucune nouvelle fonctionnalitÃ© de modÃ©lisation dÃ©veloppÃ©e. Aucun dÃ©pÃ´t mÃ©tier, asset ou livraison modifiÃ©.

## 0.4.0 â€” 2026-12-23

DÃ©cision du propriÃ©taire : Agent Toolkit devient le point dâ€™entrÃ©e central des projets Goldaj. Ajout du catalogue des capacitÃ©s, de la cartographie de 44 dÃ©pÃ´ts (audit structurel), de la feuille de route P1â€“P3, des conventions de rangement, de contribution et des contrÃ´les de cohÃ©rence du catalogue. Les cinq skills portables existants et GOLD-R&D sont prÃ©servÃ©s. VTube Physics Lab reste autonome. Aucun outil P1 nouveau extrait, aucun dÃ©pÃ´t mÃ©tier modifiÃ© et aucune expÃ©rience lancÃ©e pendant cette phase de cadrage.

## 0.3.0 â€” 2026-12-23

Demande du propriÃ©taire rÃ©sumÃ©e. Rendre gÃ©nÃ©riques cinq usages de VTube Physics Lab, conserver la qualitÃ© des outils et appliquer GOLD-R&D sur la branche de travail du Lab.

RÃ©alisation. Ajout de cinq [skills portables](docs/PORTABLE-SKILLS.md), de leurs interfaces, de tests et dâ€™un contrÃ´le du catalogue. Total de 33 skills. Lâ€™atelier spÃ©cialisÃ© reste autonome. Les tests de paritÃ©, les limites des lecteurs PSD et le suivi de la [migration](docs/GOLD-RD-ROLLOUT.md) sont documentÃ©s. Aucune installation automatique chez les utilisateurs.

## 0.1.0 â€” 2026-12-19
Initialisation : instructions communes, 24 skills, modÃ¨les et protocoles pilotes. Pilotes non exÃ©cutÃ©s.

## 0.2.0 â€” 2026-12-19
GOLD-R&D, 4 skills enrichis et 4 nouveaux, modÃ¨les et validation structurelle. Aucune expÃ©rience lancÃ©e.
