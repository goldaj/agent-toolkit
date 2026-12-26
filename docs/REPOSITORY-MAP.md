# Cartographie des repositories Goldaj — 23 décembre 2026

Photographie de 44 dépôts visibles sous le compte goldaj, à partir de la liste complète et de leur structure/documentation. Classement structurel, pas certification d'exécution ou de qualité. Les branches par défaut ont été utilisées, sauf précision. Les résultats restent à réactualiser à chaque migration. L'analyse n'a exécuté aucun outil ni expérimenté sur des données de production.

| Classe | Nombre | Sens |
|---|---:|---|
| A | 10 | Outillage structuré et documenté, logiciel spécialisé et tests repérés |
| B | 16 | Outillage spécialisé ou partiel repéré, potentiel de généralisation |
| C | 8 | Application/test/build classique, outil métier autonome insuffisamment identifié |
| D | 4 | Dépôt documentaire ; absence d'outil non problématique |
| E | 1 | Archivé ; reprendre seulement si justifié |
| F | 5 | Qualification limitée à la racine ou exclu (sauvegarde) |

## Inventaire

| Repository | Classe | Capacités / évolution |
|---|---|---|
| agent-toolkit | A | Point d'entrée canonique : 34 skills, 43 capacités (35 disponibles, 8 externes), 5 bundles exécutables, GOLD-R&D |
| vtube-physics-lab | A | Fournisseur autonome : atelier Live2D, simulation, QA ; P1-A, conserver son dépôt |
| jade-vtuber | A | Modèles, animations, expressions, packaging ; P1-A, mode AR Lite et fixtures P2-B, métriques IA P2-C, inventaire et manifeste PWA P3, préserver la production |
| arpet | A | Rejeu, simulation spatiale, mesure, tests ; P2 AR/mobile, mesures retard/optique et Brier/AUC extraites |
| novel-writing-toolkit | A | [Fournisseur littéraire autonome](providers/novel-writing-toolkit.md) : workflow, contrôle éditorial, mémoire, EPUB ; P1-C |
| resurrectes | A | Assemblage, métriques, qualité, audiobook ; P1-C |
| market-data-library | A | Collecte, conversion, normalisation et validation de données ; préserver provenance |
| trame-chartist-research | A | Recherche expérimentale, simulations, traçabilité, tests, calibration/bootstrap P2-C ; GOLD-R&D |
| hyperliquid-btc-pilot | A | Tests et recherche hors ligne, diagnostics ; production exclue des migrations implicites |
| tuto-mini-llm-from-scratch | A | Entraînement, benchmark et recette ; notation humaine et corpus extraits P2-C |
| moonrail-narrative-deckbuilder | B | Équilibrage et tests visuels ; P1-B et placement P3 |
| chess-roguelite | B | Équilibrage et simulation ; P1-B |
| roguelite-bestiary-deckbuilder | B | Génération d'assets et équilibrage ; P1-B |
| game-prototypes | B | Validation et équilibrage ; P1-B |
| object-inspector | B | Génération et export de rendus ; P3 web / graphisme |
| luciole-de-poche | B | QA mobile et compilation ; P2 mobile |
| japan-architecture-ar | B | Mesures vidéo, diagnostics, navigateur ; P2 AR, suivi 2D et télémétrie extraits |
| inference-optimisation-lab | B | Observation et validation expérimentale ; mesures de latence/préfixes P2-C, moteur actif non démontré |
| prompt-engineering-lab | B | Évaluateur hors ligne, [adoption P2-C](https://github.com/goldaj/prompt-engineering-lab/pull/1) avec témoin conservé |
| recherche-anciens-brevets | B | Contrôles de résultats, comparateur CSV P2-B ; GOLD-R&D |
| p-vs-np | B | Contrôles mathématiques hors ligne ; GOLD-R&D, pas de nouvelle expérience |
| btc-historical-data | B | Fabrication et vérification de jeux de données ; rapprochement Market Data Library |
| entrainement-ia-prediction-bourse-experiments | B | Recherche expérimentale historique ; valider avant réutilisation |
| le-garcon-et-la-libellule | B | Contrôles éditoriaux ; P1-C, données privées exclues |
| twitch-pokemon-chat-bot | B | Simulation de votes ; interactions communautaires |
| site_laurent | B | Contrôles de contenu, SEO, smoke tests ; P3 SEO/contenu extraits |
| fishinggame | C | Simuler économie et progression ; P1-B futur consommateur, P2 mobile, [contrôle WebP P3 intégré](https://github.com/goldaj/fishinggame/pull/35) |
| evertrail-exploration-roguelite | C | Simuler exploration/combat ; P1-B futur consommateur |
| glitch-runner | C | Validation automatique de niveaux ; futur consommateur jeux |
| mini-llm-local | C | Évaluation de réponses et recette clients ; P2 IA |
| twitch-streamer-dashboard | C | Simulation et diagnostic audiovisuel, contrat statique P3 |
| tuto-android | C | Outils pédagogiques et recette ; P2 mobile |
| tuto-angular | C | Outils pédagogiques et recette ; P3 web |
| programming-experiments | C | Lanceur et évaluateur |
| knowledge | D | Base de connaissances |
| Notepad | D | Notes et revues |
| projects-incubator | D | Incubateur de projets |
| books-prototypes | D | Documentation et prototypes littéraires |
| prototype-analyse-sentiment-marche | E | Archivé |
| satoshi | F | Structure racine seulement, pas de qualification opérationnelle |
| bitcoin-scan | F | Structure racine seulement, pas de qualification opérationnelle |
| bitcoin-transaction-history | F | Structure racine seulement, pas de qualification opérationnelle |
| wallet-autonome | F | Structure racine seulement, pas de qualification opérationnelle |
| jade-secrets-backup | F | Exclu de l'inspection compte tenu de sa fonction |

## Cibles de mutualisation

- Graphisme et animation : VTube Physics Lab (fournisseur externe), Jade, AR Pet.
- Jeux : [inventaire par sous-projet, jeux regroupés et idées](P1-B-GAME-COVERAGE.md) ; Moonrail, Bestiaire, Chess, Game Prototypes, Programming Experiments et futurs consommateurs.
- Littérature : [cartographie par œuvre et fournisseur](P1-C-LITERARY-AUDIT.md) : Résurrectés, Novel Writing Toolkit (autonome), Le garçon et la libellule, Le Président utile, Le Dernier Train et idées documentaires.
- Recherche : GOLD-R&D, TRAME, RETRO-LAB, Prompt Engineering Lab, P vs NP (validation non opérationnelle).
- Mobile : [inventaire natif Android, PWA et sous-projets](P2-A-MOBILE-QA-AUDIT.md) ; Luciole, AR Pet, Jade, Fishinggame, Tuto Android, dashboard Hyperliquid et Mini LLM Local.
- AR/simulation : [cartographie P2-B](P2-B-AR-SIMULATION-AUDIT.md), Jade AR Lite, AR Pet, Japan Architecture AR, RETRO-LAB, VTube Physics Lab et projets de recherche adjacents.
- IA : [cartographie P2-C](P2-C-AI-EVALUATION-AUDIT.md), Jade, tutoriel Mini LLM, Mini LLM Local, Inference Optimisation Lab, Prompt Engineering Lab, AR Pet, TRAME et projets adjacents.
- Web : [cartographie P3](P3-WEB-QA-AUDIT.md) : Site Laurent, Moonrail, Fishinggame, Jade, Twitch Streamer Dashboard ; Quai 13, Glitch Runner, PWA et autres consommateurs potentiels.
- Données et mesures : Market Data Library, BTC Historical Data et consommateurs de recherche.

Voir [le plan priorisé](MIGRATION-ROADMAP.md) et [la passation Codex et le suivi d'adoption](HANDOFF-CENTRALIZATION.md). Les modifications autorisées au cadrage se limitent à Agent Toolkit.

## Adoption vérifiée le 26 décembre 2026

[Première vague](HANDOFF-CENTRALIZATION.md#vague-1-terminée-le-26-décembre-2026) terminée avec cinq consommateurs et six intégrations. Moonrail a adopté le placement et l’audit des decks, Chess l’agrégation des rencontres, Bestiaire le budget des cartes. Les inventaires initiaux restent datés.

[Deuxième vague](HANDOFF-CENTRALIZATION.md#vague-2--jeux-mobile-et-web) avec onze consommateurs supplémentaires. Glitch Runner reste autonome. Consulter les restrictions actualisées en tête de passation.

La [troisième vague](HANDOFF-CENTRALIZATION.md#vague-3--écriture-ia-et-recherche) ajoute huit consommateurs. Les trois premières vagues totalisent 24 dépôts avec les pilotes. [Jade](HANDOFF-CENTRALIZATION.md#jade-sur-develop) rejoint ensuite la vague 4 avec sept contrôles locaux, soit 25 consommateurs. Books Prototypes et Projects Incubator disposent de guides documentaires distincts. Les [deux dernières vagues](HANDOFF-CENTRALIZATION.md#vagues-4-et-5) et les [registres](HANDOFF-CENTRALIZATION.md#registres) précisent les révisions examinées, les exclusions et les raisons de conserver les contrôles locaux.
