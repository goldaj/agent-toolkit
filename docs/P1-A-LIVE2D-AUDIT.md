# P1-A — Cartographie et extraction Live2D

Décision du 23 décembre 2026 : priorité à l'extraction de l'existant, pas à l'invention de nouvelles capacités. Les améliorations nouvelles sont enregistrées séparément ci-dessous, sans les développer dans ce lot.

Sources constatées en lecture seule : [Jade](https://github.com/goldaj/jade-vtuber/tree/37350073a1a786cb55c83d3b510af178ea65eda7), [VTube Physics Lab](https://github.com/goldaj/vtube-physics-lab/tree/3b809a09092aa3f20094a37583977233569b8b96). Les outils spécialisés restent dans leur dépôt d'origine ; aucune modification ou livraison de ces deux projets.

## Ce qui existe et où le trouver

| Famille | Origine / fonction | Décision |
|---|---|---|
| Découpe en calques, PSD, simulation 2D, métriques animation, coût production | Les cinq bundles portables d'Agent Toolkit | Conserver en l'état ; aucune duplication |
| Export de clés vers motion3 | Jade, export_r21_intent_motions.py | **Généralisé** : motion.py, même conversion et contrôles, nom/chemins génériques |
| Contrôle structurel de livraison modèle3 | Jade, validate_jade_vts_package.py | **Généralisé** : package_audit.py, profil et fichier de modèle explicites |
| Atelier de tenues, patrons, découpe, matière, préparation, rigging, export | Lab, tools/wardrobe/ | **Externe** : conserver l'atelier métier autonome, référencé depuis le toolkit |
| Simulation et rapport de qualité de vêtements | Lab, src/ et tools/run-garment-quality.mjs | **Externe + générique déjà disponible** pour les métriques/physique ; garder le benchmark métier |
| Validation et assemblage de paquet VTS | Lab, tools/wardrobe/vts_pack.py et runtime_pack.py | **Externe** : protocoles spécifiques à l'atelier, pas de copie |
| Adaptation atelier vers projet | Jade, wardrobe_adapter.py | **Métier** : lie au serializer/rig particulier ; garder dans le projet |
| Fabrication de mouvements, expressions, physique r21 | Jade, outils build_* et export du modèle | **Métier** : valeurs/identifiants et chorégraphies propres au modèle ; seul l'export générique est extrait |
| Audit atlas, géométrie native, inspection de runtime | Jade, contrôles atlas et audit runtime | **À qualifier** : archives natives, SDK, ressources et hypothèses spécifiques ; ne pas importer aujourd'hui |
| Édition CMO3, rig, reparentage, retouches, plugins Krita, automatisation de l'éditeur | Jade, modules cmo3_* et pilotes d'éditeur | **À qualifier / métier** : liaisons au modèle, format natif, environnement ou dépendances propriétaires |
| Contrôles d'assets et livraison | Jade, verify_assets.py, tests de modèle/runtime | **Métier** : manifestes, assets LFS et contrats de livraison propres au projet |

Les [deux outils extraits](../tools/graphics-animation/live2d/README.md) sont indépendants des données privées et des logiciels natifs. Le [document de provenance](../tools/graphics-animation/live2d/PROVENANCE.md) précise les droits et limites. Pas de maturité extrapolée à l'ensemble des outils de modélisation.

## Backlog séparé — propositions non engagées

| Proposition | Intérêt | Prérequis avant feu vert |
|---|---|---|
| Vérificateur motion3 structurel (segments, compteurs, bornes, cadence) | Généraliser les assertions des tests r21 en une recette d'animation indépendante | Définir formats (notamment Bezier non restreint), métriques, fixtures et comparaison avec tests historiques ; éviter le doublon avec animation-quality-testing |
| Contrôle de fermeture des références motion3/pose/userdata et profil VTS portable | Tester les packages variés et références de mouvements/hotkeys | Comparer au validateur externe du Lab, vérifier formats/profil et limites ; ne pas dupliquer l'atelier |
| Comparaison de texture/atlas et correspondance géométrique | Contrôler une modification d'atlas sur dessins neutres | Identifier le sous-noyau sans archive propriétaire/licence incertaine ni asset spécifique ; fixtures autorisées |
| Audit natif des déformations et limites géométriques | Comparer des modèles en rendu réellement natif | SDK installé séparément, droits vérifiés, test sur modèles synthétiques autorisés et environnement isolé |
| Généricisation d'un sous-ensemble des opérations de rig/reparentage | Réutiliser des opérations de construction complexes | Établir le format/contrat, provenance du code, garanties de round-trip, essais natifs et compatibilité ; ne pas copier aveuglément les scripts CMO3 |
| Contrats d'automatisation de production graphique (Krita, Cubism) | Réduire les manipulations répétitives et documenter les reprises | Choisir intégrations supportées et versions, isoler les paramètres et preuves spécifiques ; valider avec le propriétaire |

Ces propositions ne sont **pas livrées** et ne sont pas des obligations de migration : le propriétaire décidera lesquelles développer après centralisation de l'existant.

## Validation du lot

Les suites utilisent exclusivement de petits fichiers et clés synthétiques ; le workflow dédié vérifie le catalogue, les tests locaux et compare les deux modules sources épinglés sur des cas choisis. Les cinq bundles préexistants restent vérifiés par la CI Portable skills. La parité de données synthétiques n'établit pas la compatibilité de tous les modèles ni la recette native ; une adoption par un projet consommateur fera l'objet d'une PR séparée.

### Preuves du 23 décembre 2026

Révision testée : [9b616dd](https://github.com/goldaj/agent-toolkit/commit/9b616ddbf47f6e0afd11c1f5b90891be29dc9c9c). Sur develop, le [workflow Live2D extraction](https://github.com/goldaj/agent-toolkit/actions/runs/51330194087) a réussi les 15 tests synthétiques, vérifié l'empreinte Git des deux scripts sources et obtenu 16 exports motion3 identiques ainsi que 9 verdicts de package concordants. Le [workflow Portable skills](https://github.com/goldaj/agent-toolkit/actions/runs/51330193855) a validé 34 skills, 5 interfaces portables préexistantes, 9 entrées de catalogue et 50 tests historiques de ces bundles. Les comparaisons portent sur des fixtures synthétiques, non sur des modèles réels. Pas de recette Cubism/VTS native ni de modification des dépôts sources.
