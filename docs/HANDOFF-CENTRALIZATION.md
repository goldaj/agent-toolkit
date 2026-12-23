# Passation Codex — centralisation des outils Goldaj

Date attestée : 23 décembre 2026. Destinataires : Codex, ChatGPT et tout agent reprenant ce chantier.

## Reprendre ici

**L’adoption P1–P3 a commencé.** Le [suivi des consommateurs](#suivi-et-critères-de-fin) fait foi pour la reprise. Prompt Engineering Lab et Fishinggame utilisent la révision 0.11.1. La suite proposée de la vague 1 est Moonrail, puis Chess et Bestiaire, un projet à la fois.

## État historique à la fin de la centralisation

La centralisation P1–P3 est livrée. Le présent document est le point de reprise opérationnel, pas une autorisation supplémentaire de modifier ou publier un projet. Ne pas refaire les extractions déjà validées. Aucun lot d'adoption des outils P1–P3 n'a été exécuté dans cette phase. Les anciennes intégrations de skills et GOLD-R&D éventuelles doivent être préservées et contrôlées, pas écrasées.

- Dépôt de référence : `goldaj/agent-toolkit`, privé, v0.11.0.
- Baseline de code testée et livrée : [`86a5a46c683301e79f273f3e14405aed867bcc7b`](https://github.com/goldaj/agent-toolkit/commit/86a5a46c683301e79f273f3e14405aed867bcc7b). À cette révision, `main` et `develop` étaient identiques. La passation qui suit est documentaire ; vérifier les têtes actuelles avant intervention.
- 34 skills, 43 entrées catalogue (35 disponibles en local, 8 externes), 5 bundles portables historiques conservés. [Catalogue](../catalog/capabilities.json), [TOOLING](../TOOLING.md), [arborescence](../tools/README.md).
- 44 dépôts cartographiés, y compris répertoires de jeux/prototypes et ouvrages dans les dépôts génériques ; qualification partielle pour cinq dépôts dont la sauvegarde exclue. [Inventaire](REPOSITORY-MAP.md).
- Les outils spécifiques, ressources, paramètres et données métier restent dans leurs projets. Les changements de centralisation P1–P3 ont été concentrés dans Agent Toolkit, sauf la généralisation P1-C.2 effectuée dans son fournisseur canonique Novel Writing Toolkit ; aucun dépôt **consommateur** migré ni produit déployé.
- Les deux fournisseurs autonomes restent les sources de vérité de leur code : VTube Physics Lab (`3b809a09092aa3f20094a37583977233569b8b96`) et [Novel Writing Toolkit](providers/novel-writing-toolkit.md) (`91a4cf91f6738fc6d67cfa87d568a305a479c660`). Références historiques à revérifier, jamais de copie intégrale dans le toolkit.
- Consigne propriétaire : généraliser l'existant, conserver sa qualité. Les idées nouvelles sont au backlog des audits ; ne pas les développer sans décision explicite. Favoriser les tests locaux reproductibles et les contrôles CI existants plutôt que des invocations de modèles ou des campagnes coûteuses.

## Ce qui a été fait (preuves, pas promesses)

| Lot | Résultat et emplacement | Validation et limites |
|---|---|---|
| P1-A — Live2D | Deux outils Jade : export motion3, contrôle modèle3 ; cinq bundles historiques préservés. [Audit](P1-A-LIVE2D-AUDIT.md) · [Outils](../tools/graphics-animation/live2d/README.md) | 15 tests, 16 exports et 9 verdicts de parité ; 50 tests des bundles historiques ; pas de recette native Cubism/VTS. |
| P1-B — Jeux | Audit cartes/decks, agrégation des rencontres, économie incrémentale ; contrôle syntaxique et audit de récits à embranchements en complément. [Audit](P1-B-GAME-BALANCING-AUDIT.md) · [Couverture jeux](P1-B-GAME-COVERAGE.md) | 18 tests du lot initial et parité sur quatre sources ; suite Game coverage distincte. Pas de playtest réel, pas de nouveau moteur. |
| P1-C — Littérature | Sept capacités externes ; généralisation des scripts historiques, audio et rendu PDF dans le fournisseur autonome. [Audit](P1-C-LITERARY-AUDIT.md) · [Fournisseur](providers/novel-writing-toolkit.md) | 94 tests dans le fournisseur sur fixtures neutres ; Kokoro réel, prépresse et usages d'œuvres non recettés. |
| P2-A — Mobile | Quatre contrôles existants APK, Gradle/manifeste, WebView et JS PWA. [Audit](P2-A-MOBILE-QA-AUDIT.md) · [Outils](../tools/mobile-qa/android/README.md) | 12 tests, trois parités AR Pet ; outils SDK simulés, aucune compilation ou recette native. |
| P2-B — AR, simulation, mesure | Six capacités extraites (Jade AR Lite, AR Pet, Japan Architecture AR, RETRO-LAB). [Audit](P2-B-AR-SIMULATION-AUDIT.md) · [AR](../tools/data-measurement/ar/README.md) · [CSV](../tools/scientific-research/reproducibility/README.md) | 20 tests et parités ciblées de sept blobs ; aucune vraie caméra, ARCore, GPU, expérience scientifique ou capteur. |
| P2-C — IA | Neuf capacités de métriques, évaluation de corpus, latence, notation et scores. [Audit](P2-C-AI-EVALUATION-AUDIT.md) · [Outils](../tools/ai/README.md) | 51 tests, parité sur douze blobs ; pas d'appel IA, modèle exécuté, campagne ni donnée de production. |
| P3 — Web | Sept capacités SEO/contenu, layout, WebP, inventaire de ressources, PWA et contrat statique. [Audit](P3-WEB-QA-AUDIT.md) · [Outils](../tools/web-qa/README.md) | 41 tests et 72 comparaisons : 59 publiques en CI, 13 du Site Laurent privé localement. Pas de recette réelle de site/navigateur ni de déploiement. |

Les tests ci-dessus ne s'additionnent pas comme un unique indicateur de couverture ; consulter les audits pour les commandes, SHAs/blobs, cas, écarts et limites. Les neuf workflows ci-dessous ont réussi lors de la publication de la baseline sur main ; `Portable skills` a également réussi sur develop après l'ajout de la preuve P3.

| Workflow | Exécution sur main | Conclusion |
|---|---|---|
| Mobile QA extraction | [51348236643](https://github.com/goldaj/agent-toolkit/actions/runs/51348236643) | success |
| Live2D extraction | [51348236637](https://github.com/goldaj/agent-toolkit/actions/runs/51348236637) | success |
| Game coverage extraction | [51348236488](https://github.com/goldaj/agent-toolkit/actions/runs/51348236488) | success |
| AR and simulation extraction | [51348236490](https://github.com/goldaj/agent-toolkit/actions/runs/51348236490) | success |
| Web QA extraction | [51348236511](https://github.com/goldaj/agent-toolkit/actions/runs/51348236511) | success |
| Portable skills | [51348236510](https://github.com/goldaj/agent-toolkit/actions/runs/51348236510) | success |
| Literary provider reference | [51348236523](https://github.com/goldaj/agent-toolkit/actions/runs/51348236523) | success |
| Game balancing extraction | [51348236658](https://github.com/goldaj/agent-toolkit/actions/runs/51348236658) | success |
| AI evaluation extraction | [51348236518](https://github.com/goldaj/agent-toolkit/actions/runs/51348236518) | success |

## Vérification préalable du 23 décembre 2026

À la reprise, `main` et `develop` pointaient sur `38991ef630b15768c265343d2314bb670b9120f9`, avec sept fichiers documentaires modifiés depuis la baseline. Les deux fournisseurs restent accessibles aux SHA ci-dessus, identiques à leurs branches main et develop. Les 43 entrées et les 34 skills sont présents. La [correction 0.11.1](P2-C-AI-EVALUATION-AUDIT.md#contrôle-avant-adoption--0111) préserve les calculs historiques sur les six cas synthétiques. Les deux premiers projets ont épinglé la révision validée contenant le correctif. Les modifications ultérieures de la passation sont documentaires.

## Étape suivante — feuille de route d'adoption

Ordre **proposé** par l'agent de passation, à adapter aux priorités et autorisations de Jason. Les associations sont des pistes à vérifier au SHA actuel de chaque projet ; elles ne certifient pas une dépendance déjà migrée. Aucun déploiement ou changement de comportement métier implicite.

| Vague | Projets / périmètre | Première action |
|---|---|---|
| 0 — préparer | agent-toolkit, vtube-physics-lab, novel-writing-toolkit | Vérifier baseline, accès aux fournisseurs, catalogue et guides ; référencer les fournisseurs sans les absorber. |
| 1 — pilote hors ligne | prompt-engineering-lab | **Pilote initial, désormais intégré** : comparer uniquement les sorties enregistrées/synthétiques de son évaluateur exact-match à `paired-exact-match-evaluation` (P2-C). Aucune requête à un modèle, aucun lancement d'expérience ; conserver son script historique. |
| 1 — jeux/web simples | fishinggame, moonrail-narrative-deckbuilder, chess-roguelite, roguelite-bestiary-deckbuilder | WebP, layout et équilibre ; comparer les résultats locaux neutralisés ; ne pas toucher aux mécaniques ni assets. |
| 2 — jeux et projets regroupés | game-prototypes, programming-experiments, evertrail-exploration-roguelite, glitch-runner, object-inspector | Ouvrir la couverture P1-B/P3 ; inventorier par sous-projet, adapter les formats, garder les règles de gameplay. |
| 2 — QA mobile / AR / web | luciole-de-poche, arpet, japan-architecture-ar, tuto-android, tuto-angular, site_laurent, twitch-streamer-dashboard | Commencer par contrôles locaux sans build de livraison ; préserver les fixtures et tests natifs, garder l'accès Site Laurent privé. |
| 3 — écrits | resurrectes, le-garcon-et-la-libellule, books-prototypes | Référencer Novel Writing Toolkit, vérifier chaque ouvrage et profil ; comparer avec les scripts historiques sans transférer manuscrit, énigmes, voix ou autre contenu privé ; dossiers d'idées = documentation seulement. |
| 3 — IA et recherche | tuto-mini-llm-from-scratch, mini-llm-local, inference-optimisation-lab, recherche-anciens-brevets, trame-chartist-research, entrainement-ia-prediction-bourse-experiments | Contrôles sur résultats/fixtures existants, GOLD-R&D, sans nouvelles expériences, invocation de modèles ou données de production. Ne pas spécialiser le tutoriel Mini LLM pour Jade. |
| 4 — cas sensibles et spécifiques | jade-vtuber, hyperliquid-btc-pilot, p-vs-np, twitch-pokemon-chat-bot | Audit documentaire en premier ; toute modification nécessite le périmètre autorisé. Jade : préserver la production depuis develop, mobile, mode AR et Live2D, aucune relivraison. Hyperliquid : préserver protections et branche réellement en production, aucun changement de trading. P vs NP : aucune réservation/soumission ; pas de nouvelle recherche. Twitch bot : ne pas interagir avec des comptes réels. |
| 5 — rapprocher si besoin identifié | market-data-library, btc-historical-data | Cartographier en lecture seule : provenance, versions, formats. Toute mutualisation non livrée déjà reste proposition au backlog. |
| Documentaires / registres | knowledge, Notepad, projects-incubator | Références de compétences et inventaire par projet/œuvre ; pas d'outillage imposé aux idées sans code. |
| Hors périmètre | prototype-analyse-sentiment-marche, satoshi, bitcoin-scan, bitcoin-transaction-history, wallet-autonome, jade-secrets-backup | Archivé, qualification limitée ou sauvegarde exclue ; ne rien réactiver, ne pas inspecter la sauvegarde. Toute nouvelle qualification demande un périmètre spécifique. |

## Procédure par consommateur (pas de migration globale)

1. Lire [AGENTS.md](../AGENTS.md), consignes locales, [INTEGRATION](INTEGRATION.md), [CONTRIBUTING-TOOLKIT](CONTRIBUTING-TOOLKIT.md), et l'audit du lot. Vérifier autorisation, état Git, branche effectivement utilisée, protection, CI et travail concurrent ; relever SHA de départ et tests actuels. Ne pas exécuter un workflow lié à un déploiement, service externe, compte ou expérimentation.
2. Choisir la capacité par **identifiant** du catalogue, examiner ses entrées/prérequis, figer SHA du toolkit validé (et du fournisseur pour `external`). Vérifier disponibilité locale et accès privé ; ne pas distribuer de secrets, ajouter de jeton CI inter-dépôts ni utiliser de branche mouvante. Si l'accès est absent, consigner le blocage, garder le contrôle local.
3. Vérifier la baseline du consommateur avec ses tests existants et fixtures neutres. Identifier les appels et sorties attendus, tolérances, formats, écarts intentionnels ; distinguer partie générique et partie métier. Un simple passage de syntaxe n'est pas une parité métier.
4. Si l'intégration est autorisée : sur une branche de travail, ajouter un profil/adaptateur minimal et le point d'entrée explicite vers la révision centrale ; compléter [PROJECT_TOOLKIT.md](../templates/PROJECT_TOOLKIT.md) et les instructions locales sans les remplacer. Garder la copie historique disponible ; ne pas ajouter de nouvelles capacités.
5. Exécuter tests unitaires, contrats et parité source/cible, cas invalides, tests consommateur et contrôles historiques pertinents. Consigner commandes, environnement, résultats, écarts, tests non exécutés et risques. Pour mobile/AR, visuel ou éditorial, ne pas confondre fixtures et recette réelle ; demander recette manuelle ciblée si elle demeure nécessaire.
6. Préparer une PR consommateur distincte avec retour arrière (SHA et ancienne implémentation utilisable), revue et périmètre. Intégrer develop puis main uniquement selon règles locales, autorisations, absence d'effet de livraison non autorisé, et contrôles verts. Ne pas contourner de protection ; supprimer une branche temporaire seulement une fois son travail intégré et non utilisé. Si les branches ont bougé, inspecter et rebaser proprement, jamais forcer.
7. Le retrait d'un doublon est une **décision séparée** après preuve d'équivalence et validation explicite. En cas d'échec, garder le témoin et consigner le blocage. Sans recette native/réelle requise, marquer la parité synthétique comme telle.
8. Pour toute évolution générique de code, skill ou prompt, contribuer au fournisseur canonique puis à Agent Toolkit (origine, tests, licence/contrat, catalogue, version et documentation). Les changements métier restent locaux. Actualiser le tableau de suivi et la passation centrale par PR, puis la révision épinglée chez le consommateur après validation ; pas de synchronisation automatique.

## Suivi et critères de fin

Point de départ historique : `non commencé` pour l'intégration P1–P3, sauf fournisseur/référentiel déjà livrés ; pas une conclusion sur l'existence de précédentes intégrations GOLD-R&D. Tenir une ligne de suivi par repo et par capacité (et sous-projet si utile), compléter sans réécrire l'historique.

### Adoption au 23 décembre 2026

**Deux consommateurs ont intégré chacun une capacité P1–P3.** Les commandes locales restent facultatives et les deux témoins autonomes sont conservés. Les deux projets ont épinglé [Agent Toolkit 0.11.1](https://github.com/goldaj/agent-toolkit/commit/523e0e49f1f8b31658f267d4bbf9733318e4a02c) après [PR #1](https://github.com/goldaj/agent-toolkit/pull/1). Neuf workflows réussis sur develop et main, dont [IA](https://github.com/goldaj/agent-toolkit/actions/runs/51351886777), [web](https://github.com/goldaj/agent-toolkit/actions/runs/51351886739) et [bundles](https://github.com/goldaj/agent-toolkit/actions/runs/51351886861).

| Repo / sous-projet | Capacité | Baseline / SHA cible | Statut | Tests / preuve | PR / décision / prochaine action |
|---|---|---|---|---|---|
| prompt-engineering-lab | paired-exact-match-evaluation | [b200b1a](https://github.com/goldaj/prompt-engineering-lab/commit/b200b1a994ec183aea024cd6df666e7045a67377) → toolkit `523e0e49f1f8b31658f267d4bbf9733318e4a02c` | **adopté** sur main | [Protocole, commandes, écarts et retour arrière](https://github.com/goldaj/prompt-engineering-lab/blob/dc3d44b2792c2b5b5ea1590742328a0d4b8ed7c5/PROJECT_TOOLKIT.md) · 7 tests, 9 égalités, 4 rejets | [PR #1](https://github.com/goldaj/prompt-engineering-lab/pull/1) intégrée en [dc3d44b](https://github.com/goldaj/prompt-engineering-lab/commit/dc3d44b2792c2b5b5ea1590742328a0d4b8ed7c5). Garder le témoin. |
| fishinggame | webp-asset-manifest-qa | [8b2b3a9](https://github.com/goldaj/fishinggame/commit/8b2b3a991bbd9315f673ecd191402c6e84910fed) → toolkit `523e0e49f1f8b31658f267d4bbf9733318e4a02c` | **adopté** sur main | [Profil, tests et retour arrière](https://github.com/goldaj/fishinggame/blob/d3509a5a7d1edc1c9d573ccb24cfad4c8d3e2d12/PROJECT_TOOLKIT.md) · 504/504, 0 en attente | [PR #35](https://github.com/goldaj/fishinggame/pull/35) intégrée en [d3509a5](https://github.com/goldaj/fishinggame/commit/d3509a5a7d1edc1c9d573ccb24cfad4c8d3e2d12). Garder le témoin. |
| Autres | Voir vagues ci-dessus et [cartographie](REPOSITORY-MAP.md) | À relever | À qualifier | — | Reclasser au fil des recettes |

**Recette du pilote.** Branche principale unique, aucun workflow GitHub Actions et aucune livraison repérée. Windows, Python 3.11.1 et Git 2.33.0. Les deux tests historiques passent avant intégration. Après intégration, `python -B -m unittest discover -s tests -v` donne quatre succès publics et trois tests privés ignorés sans accès. Avec `AGENT_TOOLKIT_DIR` sur un clone local, sept succès avant et après fusion. Un essai séparé a aussi réussi sur un clone sans extraction de fichiers et avec un HEAD différent. Comparaison exacte des rapports JSON PE02 et PE03 sur exemple enregistré, sorties complètes, partielles, vides et multigroupes. Relecture séparée et égalité octet par octet sur l’exemple PE02. Validation centrale plus stricte des entrées invalides, messages d’erreur distincts. Aucune campagne, donnée de production ou mesure de performance. Retour immédiat par `tools/evaluate.py` conservé, ou réversion de la PR. Aucun jeton CI partagé.

**Recette de Fishinggame.** Sur Windows, Node.js 24.22.3 et Git 2.33.0, les 26 tests historiques et les 37 contrôles de syntaxe réussissent avant et après ajout du profil. Six tests centraux et dix verdicts synthétiques concordants avec le blob source `486d31cbf887af8323773559bbacd6f7072b9289`. Dans le jeu, `node --test tests/card-art-toolkit.test.cjs` avec `AGENT_TOOLKIT_DIR` donne trois succès, dont l’égalité des compteurs et trois rejets en mémoire. Sans clone, un succès et deux tests ignorés. Relecture distincte sur les 504 cartes et six cas invalides. Le module local doit correspondre au commit épinglé. Pour reproduire la parité, lancer `node tools/web-qa/asset-manifest/tests/compare_source.cjs CHEMIN_FISHINGGAME` depuis le toolkit avec les octets Git originaux du test historique. Le contrôle central vérifie en plus les identifiants du catalogue et les fichiers ordinaires. Aucun changement de mécanique ou de ressource. Revenir au seul `node tests/card-art-manifest.test.js` à tout moment.

Le propriétaire a autorisé les deux builds CI de cette PR et la fusion sous condition de succès. [Cartes](https://github.com/goldaj/fishinggame/actions/runs/51353740081), [APK de la PR](https://github.com/goldaj/fishinggame/actions/runs/51353740039) et [APK de main](https://github.com/goldaj/fishinggame/actions/runs/51354055166) réussis. Candidats non signés, aucune distribution. Cette autorisation reste limitée à ces deux builds. Les deux journaux signalent des avertissements de maintenance sur Gradle 8.11.1 et `actions/upload-artifact@v4`. Aucun changement de chaîne Android dans ce lot. Pas de décodage des pixels, de recalcul des empreintes, de recette visuelle ou sur appareil.

Statuts : `à qualifier` → `audit terminé` → `adaptateur préparé` → `parité validée` → `PR revue` → `adopté`, ou `bloqué` / `non pertinent` (raison et prochaine décision). Retrait de doublon et recette réelle ont leur propre preuve ; un fournisseur autonome a l'état `référencé`. Mesurer les tests conservés, écarts, révisions et nombre de consommateurs effectivement adoptants, jamais simplement le nombre de liens ajoutés. Passer à un autre projet seulement après sauvegarde de ces informations.

**Commande de reprise à donner à Codex :** « Lire AGENTS.md et docs/HANDOFF-CENTRALIZATION.md dans goldaj/agent-toolkit. Reprendre à la phase d'adoption P1–P3 ; consulter le suivi, puis qualifier moonrail-narrative-deckbuilder pour web-layout-snapshot-qa et game-balance-tooling, ou la priorité que je précise. Préparer une intégration sans perte de qualité et sans déplacement de données métier ; respecter les autorisations, les protections et l'absence de déploiement implicite. Ne pas recréer les outils existants. Mettre à jour la passation centrale. »
