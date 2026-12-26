# P2-A — QA Android, mobiles et interfaces web mobiles

Photographie du 23 décembre 2026 : 44 dépôts visibles, arbres récursifs inspectés pour 42 (branche par défaut, pas toutes les archives). Une sauvegarde de secrets exclue sans lecture ; TRAME : arbre récursif indisponible, racine, tools, research et workflows inspectés par index, aucune piste mobile identifiée à ce niveau. Scan des marqueurs de structure et scripts pertinents, pas preuve d'absence exhaustive de code mobile. [Cartographie générale](REPOSITORY-MAP.md).

| Projet / source | Outils et usages identifiés | Décision |
|---|---|---|
| [Luciole de poche](https://github.com/goldaj/luciole-de-poche/tree/1be8b649570548ed0f2882e9c7f7936c0a69c55b) | tools/qa.py : ordre JS, syntaxe Node, fragments Gradle/manifeste, assets SVG/OGG, zoom, gameplay et règles store/dev | **Extraction des contrôles statiques génériques**. Règles de facturation, tests gameplay, build spécifique de téléphone et pont de test restent locaux ; aucun mécanisme de modification binaire/signature centralisé. |
| [AR Pet](https://github.com/goldaj/arpet/tree/28cdce01f837a0b5ef5c11ad6e0e07ed6ab05e27) | tools/check-package.py : version/signataire, ZIP, digest, alignement, permissions, mise à jour ; check-android.py : scénarios d'émulateur métier ; outils de replay/simulation | **Extraction du contrôle APK neutre.** Les vérifications de données et de configuration spécifiques restent locales. Les tests instrumentés propres aux activités et modes restent locaux ; rejeu AR relève de P2-B. |
| [Jade](https://github.com/goldaj/jade-vtuber/tree/37350073a1a786cb55c83d3b510af178ea65eda7) | android/jade/check_delivery.py : cohérence version/package, intégrité d'assets embarqués ; build et native_build, tests mobiles JS/browser | **Intégrité de membre APK** mutualisée avec AR Pet. Les SDK, modèle Live2D, packaging, gateway, publication et tests UI métier restent locaux. main/develop constatés identiques ; aucun déploiement. |
| [Fishinggame](https://github.com/goldaj/fishinggame/tree/8b2b3a991bbd9315f673ecd191402c6e84910fed) | Android Gradle CI, variantes et tests JS de progression/sauvegarde | Consommateur du contrôle APK/sources/WebView. Pas d'outil autonome détaché supplémentaire repéré ; conserver les règles du jeu. |
| [Tutoriel Android](https://github.com/goldaj/tuto-android/tree/6641de7e2baa806b3e607fb0abbe7b0a1cad63c7) | Gradle wrapper, compilation debug et tests de domaine/CI | Référencer les contrôles communs ; ne pas réimplémenter Gradle ni déplacer le tutoriel. |
| [Hyperliquid BTC Pilot (dashboard Android)](https://github.com/goldaj/hyperliquid-btc-pilot/tree/ebdf0794f556386a54f0a53debfc274dd7cfc3c7/android/dashboard) | Android/Gradle, build release, tests d'accès à l'artefact et hash local | Consommateur futur de QA statique APK ; garder la compilation/signature propres, tests d'autorisation et politique de mise à disposition dans le projet. Aucun accès, ordre, paramètre ni déploiement trading. |
| [Mini LLM Local](https://github.com/goldaj/mini-llm-local/tree/c413697e95ffb0f8c19b328c7cbc48b7feb1d958) | PWA mobile dans mobile/ et archives v0.1/v0.2 ; tests serveur, frontend, backup ; syntaxe JS embarquée | **Extraction du test syntaxique AST/Node**, sans récupérer de conversation, serveur ou sauvegarde. Recette web fonctionnelle P3, évaluation IA P2-C. |
| Japan Architecture AR | Interface navigateur et archives d'expérimentations AR | P2-B pour mesure/simulation ; P3 pour web, pas d'APK identifié. |
| Quai 13, Glitch Runner, site Laurent, autres produits web | Web jouable ou responsive, build web | P3 ; ne pas les confondre avec des APK natifs. |
| Autres dépôts génériques (game-prototypes, projects-incubator, programming-experiments, books-prototypes, Notepad, knowledge) | Jeux et idées déjà cartographiés ; aucun build Android ou outil mobile natif détaché repéré par les marqueurs | Pas de code mobile à extraire dans le lot ; les concepts non implémentés restent des idées. |

## Livraison

[Quatre contrôles existants généralisés](../tools/mobile-qa/android/README.md) : APK en lecture seule, Gradle/manifeste, modules WebView, PWA JS embarquée. Aucun nouveau système de compilation, agent autonome de test ou scanner d'appareil. Les pipelines Gradle/SDK standard et contrats d'application ne doivent pas être recopiés dans la centrale. Les règles déclarées de release sont des contrôles de conformité de l'artefact local autorisé, pas une procédure de publication. Les configurations de signature, identifiants sensibles, ressources privées et secrets ne sont pas transférés.

Vérifications : tests positifs/négatifs sur ZIP, sources, profils et syntaxe Node ; métadonnées/signature et alignement simulés, comparaison ciblée avec AR Pet. [Provenance](../tools/mobile-qa/android/PROVENANCE.md). Compilation native, SDK Android réel, simulateur et recette physique non testés, à réaliser projet par projet. Les protections/licences/prérequis propres au projet restent prioritaires.

## Backlog — uniquement propositions, non implémentées

- Recette native locale sur appareil de test explicitement autorisé et artefacts d'essai : définir scénarios de projet et preuves, sans automatiser des accès externes ni appareils de production.
- Matrice de compatibilité OS/ABI et politiques de version par projet, à convenir avant test.
- Rapprocher les guides de compilation standard Gradle et tests de replay AR ; ne pas créer un moteur de build générique.
- Tests visuels et accessibilité complète (P3), benchmarks AR (P2-B).

Adoption des outils par les consommateurs et retrait des copies uniquement après tests de leur contrat et autorisation. Aucune modification des dépôts sources.

## Preuves CI du 23 décembre 2026

- Commit contrôlé : [143f43a](https://github.com/goldaj/agent-toolkit/commit/143f43a50c0b46b6ee6cf0a7d7a4551d5da509ad).
- [Mobile QA extraction](https://github.com/goldaj/agent-toolkit/actions/runs/51340227281) : 12 tests unitaires réussis, Node exécuté réellement, ZIP synthétiques et 3 cas de parité de métadonnées AR Pet. Sorties des outils SDK simulées ; pas de recette native réelle.
- Catalogue : 21 capacités, validation des métadonnées réussie. Les cinq pipelines existants (Live2D, Portable skills, Literary provider reference, Game balancing, Game coverage) ont aussi réussi sur le même commit.

## Parité PWA du 26 décembre 2026

À la révision 0.11.2, le contrôle natif de Mini LLM Local (main `c413697`) accepte une référence externe suivie du bloc intégré. Le vérificateur central refusait ce cas en comptant toutes les fermetures. 0.11.3 distingue ces deux éléments avec HTMLParser, sans import de l’application ni chargement de la référence. Les scripts intégrés multiples, une fermeture manquante ou surnuméraire et un corps non vide avec src sont refusés. Valider séparément le fichier externe et garder le témoin natif. 14 tests centraux réussis et passage local sur le fichier de l’application. Les cas de CI sont synthétiques. Retour à 0.11.2 possible en conservant le faux rejet connu.
