# Provenance et contrôles de compatibilité

Le propriétaire a demandé le 27 décembre 2026 la centralisation des capacités 3D existantes. L’autorisation concerne les outils communs. Les ressources et les décisions artistiques restent chez le consommateur.

Les sources [ressources.py](https://github.com/goldaj/aincrad/blob/31fce5857d04ac26748a00c58a00967068b459fa/outils/horunka/ressources.py), [instances.py](https://github.com/goldaj/aincrad/blob/31fce5857d04ac26748a00c58a00967068b459fa/outils/horunka/instances.py) et [comparer.gd](https://github.com/goldaj/aincrad/blob/31fce5857d04ac26748a00c58a00967068b459fa/outils/horunka/comparer.gd) appartiennent à [Aincrad au commit 31fce5857d04ac26748a00c58a00967068b459fa](https://github.com/goldaj/aincrad/tree/31fce5857d04ac26748a00c58a00967068b459fa). [Licence MIT et avis de 2026](https://github.com/goldaj/aincrad/blob/31fce5857d04ac26748a00c58a00967068b459fa/LICENSE) identiques à [l’avis du dépôt](../../../LICENSE). Extraction depuis la base Toolkit `5162b543abb6336f280a310a72b36fcbdb436581`. Aucun modèle, niveau, texture, son, profil matériel ou capture du jeu n’est inclus.

## Critères retenus avant la confrontation

- Relire sur les mêmes exports les nombres de maillages, de triangles de base et d’instances. Égalité entière obligatoire. Réencoder les enregistrements à 20 flottants sans écart binaire sur le témoin. Une perte de canal demandé, un doublon de nom, un renvoi orphelin et un décalage d’octets doivent tous être rejetés.
- Comparer les vues nommées d’une même scène, aux mêmes dimensions et au même angle de vue. Vérifier par égalité les noms de fichier, le profil, les poses, la taille et la phase de stabilisation. Vérifier le format et la présence des valeurs de durée, du nombre d’images et des compteurs. Les mouvements, la compilation et les mesures de temps rendent l’égalité de pixels et de débit inadaptée. Examiner les images côte à côte.
- Conserver un cas autonome à géométrie synthétique et le lancer avec un écran Vulkan. Ne réclamer aucune copie de la scène de provenance en CI. Ne pas introduire de SDK ni d’exécutable dans le dépôt. La validation de développement reste séparée de la validation sur un casque.

## Résultats du 27 décembre 2026

- Le témoin immuable contient 122 maillages, 869 358 triangles et 53 453 placements. Leurs 4 276 240 octets réencodés à l’identique ont l’empreinte SHA-256 `e8bc5cbda8df5e6891d55eae126de66f2f73dc547d51ed4302aaf7369388aab3`. Le second export de travail contient 127 maillages, 881 062 triangles et 54 047 placements. Les deux lecteurs donnent les mêmes comptes sur les deux lots. La réécriture conserve aussi les 4 323 760 octets du second lot.
- Sous Godot 4.8, Vulkan Forward+, GTX 1070, angle vertical 68°, 1 440 × 810, les quatre couples de vues et profils du second lot ont conservé exactement cadrage, nom, options, délais, dimensions, primitives et appels. Pour la première vue, 2 445 458 primitives et 1 217 appels puis 8 560 079 et 5 473. Pour la seconde, 2 886 118 et 1 199 puis 9 147 868 et 5 568. Vérification visuelle des quatre paires. Contrôle du schéma et des valeurs positives sur une séquence de 30 trames après stabilisation. Ce test court ne mesure aucune amélioration de débit.
- Exemple indépendant sous le même moteur en 800 × 450. Quatre images et deux séries de mesures sur des cubes, et rejet d’une vue répétée avec code 2. La création différée de la caméra corrige la fuite de l’ancien chemin d’échec. Neuf tests synthétiques Python couvrent le contrat et les erreurs attendues.
- En cas d’écart, retrouver les trois implémentations de référence au commit indiqué plus haut et la révision du contrat épinglée chez le consommateur. Décider du retour avec le projet concerné. Aucun mécanisme de mise à jour automatique entre dépôts.

## Extension audit d'intérieurs — 31 décembre 2026

- Base immuable : Agent Toolkit `817e076633d78a16231f258a8daaad2108c82e45`; API `scene_assets.audit`, `transform_row`, `encode_rows` et banc Godot inchangés. Nouveau module original distribué sous MIT, sans copie de données de jeu ni de code tiers. Seul l'encodage du conteneur GLB 2.0 déjà documenté est employé.
- Hypothèse : une empreinte canonique des triangles locaux, quantifiée, détecte la réexportation d'un même meuble malgré modification du nom, de la couleur, de l'ordre ou de l'échelle uniforme. Critères fixés avant essai : signatures égales pour cette copie et différentes pour une modification réelle des triangles ; rapport distinct et erreurs explicites pour artefact non conforme. Le témoin à même enveloppe mais triangle différent doit être distingué.
- Essai Python 3.11 : onze tests synthétiques positifs et négatifs (dont GLB non indexé, index invalide, duplication de carte/porte, SHA des preuves, doublon de capture, contrôle non réalisé, CLI 0/1/2), neuf tests de l'API historique. Quatre maillages issus de deux exports locaux autorisés ont également pu être lus, sans copie d'asset et sans publication de nom, dimensions ou données du projet ; ce n'était pas un essai du moteur. Aucune affirmation de rendu graphique ou de collision n'en découle.
- La fixture est générée en mémoire ; aucune donnée d'un consommateur n'est intégrée aux tests. Les commandes et limites sont dans le [contrat](README.md#vérifier-la-variété-et-les-preuves-dune-collection-dintérieurs). Ce complément reste facultatif et son adoption dans un projet est une livraison séparée.
- Passage à l’échelle : index inversé des signatures primaires, compteurs exacts et détails bornés ; un test de 19 745 ensembles de deux formes disjointes dénombre exactement 194 922 640 paires possibles sans créer de ligne de comparaison. Le test d’intersection partielle vérifie les comptes, le seuil strict et la troncature des détails. Le pire cas reste quadratique quand toutes les pièces partagent une forme primaire ; le rapport n’est cependant pas quadratique.

## Diagnostic inter-lots et revue artistique — 31 décembre 2026

Base immuable Agent Toolkit `592edf2`; module original MIT, aucune donnée de jeu intégrée. Hypothèse : une vraie traversée intérieure non coplanaire entre géométries exportées doit être détectée, tandis qu'une scène séparée, une tangence ou une face coplanaire ne doivent pas être présentées comme traversées strictes. Deux exports locaux autorisés, avant/après correction d'une décoration traversant la structure, confirment 180 paires de triangles traversantes dans le même volume avant correction, zéro après. Le préfiltre élimine toutes les paires de composants corrigés dans le volume. Les fichiers, noms, coordonnées et preuves propres à ce consommateur restent chez lui.

Neuf tests synthétiques du diagnostic : traversée, séparation, tangence/coplanarité, région, exception documentée, exemption partielle, double déclaration et transformée refusées, composants soudés et 1 000 objets séparés, CLI. Trois tests synthétiques du lint d'arguments : position et mot-clé, absence d'évaluation des expressions/expansions, paramètre invalide. Aucune régression des tests historiques à la qualification. Les mesures sont un diagnostic ciblé, pas une certification de collision, d'étanchéité, de rendu ni de qualité. L'ancien outil d'identité des formes et le banc restent inchangés.

## Extension composition planaire – 31 décembre 2026

Noyau original utilisant uniquement la bibliothèque standard. Contrat et tests isolés synthétiques, aucune donnée d'un projet consommateur. Protocole : comparer plan vide et plan enrichi à paramètres identiques, contrôler la séparation des niveaux, les unions et exclusions de grille, les projections de mur sans double compte, le refus de seuils et segments invalides. Quatre nouveaux tests. Mesures purement planaires, ne prouvant ni qualité artistique ni navigation.

## Extension placement planaire sémantique – 31 décembre 2026

Prototype original, généralisé sur contrat neutre ; contrôle de proximité paroi, budget des orientations, entrées strictes et erreurs JSON ajoutés. Six tests synthétiques indépendants : reproductibilité et variation, espace réservé et mutuel, proximité/orientation de paroi, entrées et témoins incorrects, budget et cas impossible. Aucun actif, nom de projet ni chemin local du prototype consommateur. Les empreintes déclarées ne sont pas recalculées : l'audit d'actifs reste séparé.

## Extension de diagnostic géométrique de cadrage - 31 décembre 2026

Noyau original MIT sur la base c589a58, réutilisant le décodeur GLB et
l'arbre AABB sans modifier les APIs historiques. Protocole préenregistré :
une plaque au premier plan masque celle de derrière, le déplacement de la
cible derrière une cloison annule sa fraction de rayons, une surface
rapprochée augmente la fraction proche, l'orientation déclarée change
de signe quand sa normale est retournée. Huit tests synthétiques isolés,
dont entrée invalide, transformation rigide, rayon sans impact, bords,
déterminisme, CLI/empreintes et absence de verdict artistique. Un lot
localement autorisé de vues réelles avant/après a confirmé l'intérêt des
fractions d'objets visibles et dominants en prévol; l'essai initial
incluant les volumes de collision invisibles était trompeur, corrigé en
les excluant explicitement d'après le moteur. Les indices ne distinguent
pas automatiquement la face visible d'un meuble agrégé, ni sa qualité
perçue. Les données, rapports et noms du consommateur restent chez lui ;
aucune preuve native ni seuil esthétique n'est transféré.

## Extension capsule et parcours échantillonné - 31 décembre 2026

Noyau extrait d'un prototype de contrôle en amont et rendu indépendant
du moteur, sur base e9757eb (MIT). Les coordonnées, dimensions et données
du consommateur ne sont pas incluses. Protocole : une paroi à distance
0,28 doit être signalée pour un rayon 0,31 ; une paroi à 0,32 est seulement
dans la marge 0,34 ; déplacer le pied au-delà de cette marge doit
supprimer le témoin. Une surface au-dessus de la tête dans la marge
doit rester détectable. Vérifier supports ignorés, dégénérescences,
transitions non échantillonnées, déterminisme et budgets.
Six tests synthétiques indépendants. Une comparaison privée autorisée
avant/après correction d'un repère natif occupé sur GLB identique
a donné 0,275000572 unité du maillage de collision (<0,31), puis aucun
triangle à portée 0,34 après déplacement. Cela ne démontre ni contrôle
du moteur ni succès du cheminement global. Les rapports et leur provenance
exacte restent chez le consommateur. Pas de remplacement des tests
natifs, pas de gate automatique.

## Extension diagnostic des éventails étroits - 31 décembre 2026

Prototype de prévol extrait et généralisé avec sélection par nom, paramètres finis/validés, ordre déterministe et suppression des faces dupliquées ; base fc49c2a, MIT. Protocole synthétique : un cône de rayon .018 et hauteur .84 doit lever une alerte, le rayon identique et hauteur .04 aucune ; longues tiges, disque, triangle isolé ou pointes sous seuil ne correspondent pas au motif. Neuf tests synthétiques et CLI, incluant entrée mal formée, ordre et doublons. Sur un cas privé autorisé avant/après correction d'une hauteur absolue en hauteur relative, mêmes sélections historiques ont produit 172 alertes sur sept maillages avant et zéro après, comparables au prototype d'origine. Les fichiers, noms, chemins et empreintes des données du consommateur restent chez lui ; les tests CI ne les lisent pas. Une alerte sur une pointe intentionnelle n'est pas un défaut ; aucun score, aucune certification ou gate automatique.

## Profil de surfaces et matériaux GLB - 31 décembre 2026

Noyau autonome construit à partir des décodeurs MIT du toolkit, base fc49c2a. Huit tests synthétiques et CLI couvrent triangle d'aire nulle, UV nulle, normale non unitaire, absence attribut/texture UV, UV normalisée exclue du diagnostic de valeurs, incompatibilité de compteurs/paramètres, couche entière explicite et indépendance du verdict. Contrôle privé sur un export de 13 maillages sélectionnés (45 648 triangles), aucun triangle d'aire nulle ni UV nulle, normales/UV présentes partout, cinq couches explicites et zéro triangle mixte/non entier. Le facteur roughness du GLB était uniforme mais le moteur du consommateur le remplaçait par un shader qui exploite les couches ; donc un facteur GLB ne prouve pas l'apparence. Les actifs, noms, chemins et références exactes restent chez le consommateur. Aucun test CI n'y accède, aucune validation graphique ni conclusion globale.

Extension additive COLOR_n : huit fixtures synthétiques (alignement, float VEC3, U8/U16 normalisés et stride, valeurs hors plage, non finies, format invalide, sparse non évalué) ; une vérification d’export local autorisé confirme que la variation de couleur par sommet peut être conservée dans un conteneur normalisé. Les données restent chez le consommateur. Les plages/quantiles ne remplacent ni un rendu ni un jugement artistique.

## Diagnostics d'appui et de position des vues - 31 décembre 2026

Base Agent Toolkit `2d1b671e5745dd3e6bb3b0d60f3c3c1fad5ae043`, modules génériques originaux MIT, extension additive du décodeur GLB, des composantes et des distances capsule-triangle existants. Hypothèses vérifiées : un objet démonté de son plateau de 24 mm doit être repéré alors qu'un appui réel, une tangence ou une boîte englobante sans rayon réel ne justifient pas une alerte ; un œil trop bas, une tête sous une dalle ou une capsule introduite dans un mur doivent être signalés, mais pas un œil au niveau correct de deux sols séparés. Les fixtures synthétiques sont générées localement. Un témoin local autorisé de mobilier avant/après correction a vu disparaître les 17 alertes de plusieurs grands objets vérifiés visuellement (les petits joints et un panneau du meuble peuvent subsister). Un second témoin local de vues a reproduit les six vues à l'origine de neuf écarts physiques du moteur et relevé trois anciennes vues libres en plus ; après correction des positions, 23 vues sans alerte avec le même GLB. Les données, identités, images et contrats de ces consommateurs restent dans leurs projets. Pas de généralisation en précision universelle, aucun verdict esthétique ni moteur sur la seule base de ce calcul.

## Comparaison des silhouettes de géométrie secondaire - 31 décembre 2026

Prototype orthographique d'un consommateur autorisé (code original MIT), généralisation additive sur base Agent Toolkit `7df1c375fce1cfa6015e6ae83ca91aca9f9b1720`. Même rasteriseur Pillow, viewport commun, axes et vues explicites, dépendance locale documentée. Dix tests synthétiques et CLI couvrent identité, tessellation équivalente, différence de dimension/translation, axe vertical, sommets/indices invalides, sommets inutilisés, faces dégénérées, paramètres et écrasement interdit. Vérification privée sur trois formes secondaires réellement exportées de référence et variante : 48/48 IoU exactement identiques au prototype (16 par forme) avec Pillow 12.3.0, même viewport. Données, noms, chemins des consommateurs et empreintes des fichiers réels restent chez eux. Le test ne mesure pas ni ne certifie la finition, les collisions ou l'apparence du moteur et ne produit aucun LOD. Pas de gate automatique.

## Appuis entre occurrences rigides - 31 décembre 2026

Extension additive originale MIT depuis Agent Toolkit `22cbfb2823fd6666568e838ca0a1015a27d53922`, réutilisant les projections et échantillons bas de `mesh_support_gap.py` et le contrat de yaw du cadrage. Le diagnostic local intra-maillage demeure inchangé. Neuf tests synthétiques/CLI couvrent orientations 0/90/180°, élévation, contact et décalage réels, support non déclaré, couverture partielle, centre vide, champs de transformation non supportés, remplacement de supports par cible, support de soi refusé et budget de probes. Vérification privée autorisée sur deux scènes : 107 et 92 cibles, intégralité des témoins et classifications identiques avant/après durcissement du schéma et des budgets (25 948 884 et 25 496 116 visites au dernier rejeu). Les actifs, noms, chemins et contrats des consommateurs restent chez eux. Le centre est indépendant des échantillons ; aucun verdict de stabilité ou d’art. Retour arrière : conserver l’outil intra-maillage, retirer l’usage optionnel de ce diagnostic du consommateur ; aucune modification d’export ou de moteur.

## Diagnostic de recouvrements coplanaires alignés - 31 décembre 2026

Prototype local original MIT (chaîne de fabrication d'un consommateur autorisé) sur base Agent Toolkit `fb0206a0f822ee021db1a5710cd8ca05dca25161`. Extension additive du décodeur de maillages existant; celui-ci et les contrôles historiques ne changent pas. Six tests synthétiques/CLI couvrent aire positive, contact bord, offset, faces inversées, permutation et translation, rotation hors scope, budgets, non-fini, noms invalides et écrasement interdit. Parité locale de trois témoins autorisés : un joint initial à 28 paires positives est passé à zéro après correction; un maillage à 38 paires same-facing du plan critique est passé à zéro dans une autre scène, les artefacts sombres observés ont disparu; une boîte à 14 paires positives du même secteur est passée à zéro lors du remplacement de rails par un cadre continu. Les fichiers, identités, chemins, rapports et empreintes des consommateurs restent chez eux. Le total d'aire est non-union et les joints voulus peuvent être légitimes; aucune règle générale, pas de certification de collision, matière ou rendu. CI utilise des fixtures synthétiques. Retour arrière: retirer seulement l'appel optionnel du consommateur; aucune migration ni remplacement d'outil source.

## Primitives métriques de tressage volumétrique - 31 décembre 2026

Noyau original MIT extrait d'une recette de consommateur autorisée; version source publique `0ad2573ca83bd9261cec24c955081fd0834a28b2`, SHA256 module V1 `2d71b44aee62b7c368a08986bf59719175978148b11397377bd3193346d093c2`. Contrat métrique avec récepteur de faces générique, pas d'actif ni dépendance projet, paramètres invalides explicitement refusés. Cinq tests synthétiques : tubes fermés et ouverts avec arêtes soudées, normales et orientation, rangs alternés, trois témoins V1 exacts au même runtime et signatures quantifiées à 1e-10, variantes, palette/matière, domaines invalides. La fixture historique source est locale, immuable, non exécutable en production et épinglée à son SHA-256 ; elle sert exclusivement au test de parité sur le même interpréteur. La divergence de signatures JSON brutes Windows/Python3.11 et Linux a été constatée, les trois témoins couvrent positions/normales/UV et non identité globale d'un GLB. Les rendus et maillages réels restent chez le consommateur. Pas de modification ou migration automatique des recettes existantes. Retour arrière: réutiliser la recette épinglée et retirer l'appel optionnel.

## Recherche facultative de pose de suspension - 31 décembre 2026

Extension originale MIT sur base Agent Toolkit `fb0206a0f822ee021db1a5710cd8ca05dca25161` : généralisation du diagnostic manuel d’un consommateur 3D, uniquement les noyaux de triangle et projection existants, transformations yaw explicites et recherche horizontale bornée. Neuf tests synthétiques couvrent ancrage valide, intersection latérale, absence de support, multi-échantillons, transformations interdites, ancre vide, cap non-plan local, grille et CLI. Rejeu privé sur 56 poses autorisées (28 anciennes, 28 finales, deux scènes) : 14 défauts détectés, les 28 poses anciennes retrouvent exactement les corrections ou maintiens validés précédemment par le diagnostic manuel (écart max1.78e−15 unité), les 28 finales restent à offset nul. Après validation de la surface réelle du cap et comparaison de la hauteur locale de chaque échantillon plutôt que du maximum global, parité intégrale des résultats `candidate` et des statuts initiaux. Actifs, identités, chemins et contrats restent privés dans le consommateur. Aucun verdict physique, artistique ou automatique ; retour arrière par abandon de l’usage facultatif sans changement de scène ni d’outil existant.

## Primitive de panneaux à couleurs échantillonnées - 31 décembre 2026

Extension originale MIT sur base Agent Toolkit `ea3430b1846ec977cd40ea4dd2a68f56dcd08ba6`, généralisation d’une boucle de construction de panneaux dans un consommateur autorisé. API indépendante de Blender et de tout motif. Huit tests synthétiques couvrent axes/segments, cache et continuité UV/couleurs, orientation et métrique, parité avec évaluation directe, budget, valeurs finies, axes local/monde/UV/normalisé collapsés et couleur invalide sans émission partielle. Rejeu privé de trois grilles (7020, 4032, 840 faces): empreintes binaires complètes positions/normales/UV/couleurs/ordre identiques avec version directe; appels sampler 35100→14209, 20160→8193, 4200→1739. Après durcissement, mêmes empreintes et compteurs. Microbenchmarks locaux médianes de trois passages, gains 2.08×–2.40×, pas de promesse de gain export ou FPS. Les motifs, actifs et rapports exacts restent chez le consommateur. Aucun choix automatique de résolution. Retour arrière: réutiliser sa boucle épinglée et retirer appel optionnel; aucun moteur ou asset existant modifié.

Comparaison séparée de densité : deux panneaux d’une génération privée, uniforme 114×114 vs segmentée 78×90, plan/caméra/lumière/motif identiques, −45,98% quads par panneau, −9,05% octets GLB total, −9,09% triangles uniques, −8,12% occurrences rendables avant culling. Le calcul du cache ne modifie pas cette topologie. Image CPU rapprochée non identique, MAE canal descriptive 0.386/255 plein cadre, 1.36/255 panneau et 1.79/255 zone centrale. Vue CPU normale MAE 0.064/255 plein cadre et 0.785/255 panneau. Revue indépendante aveugle rapprochée sans préférence nette, petites nuances seulement et aucun détail essentiel manifestement perdu. Compromis acceptable pour ce témoin, pas de généralisation. Ce témoin informe un choix de résolution, n’est pas une garantie de parité esthétique ni de performance native.

## Primitives d’ornements et plateaux décoratifs — 31 décembre 2026

Extraction de deux primitives originales MIT déjà utilisées dans des recettes de décor indépendantes du consommateur public Aincrad, sans transfert d’asset ni donnée privée. Sources épinglées : [médaillons](https://github.com/goldaj/aincrad/blob/84756aa5b8be20e287c12f2bcb2909b512988330/outils/plateau/medaillons_artisanaux.py) fixture SHA-256 `854c1eb1dc2ed9e236abea23183817d2a632f64cbe04120337f327f8acceef1b` ; [plateaux](https://github.com/goldaj/aincrad/blob/e3ced937c43bd7c118a8d80beaab04ece7fac2a2/outils/plateau/jeux_plateaux.py) fixture `8298fc216202958aa7d4c8d6fc263424dc15a8acfd6046794d7ddbe352c95910`. Cinq tests synthétiques sur les noyaux exacts sur même interpréteur, paramètres bornés et refus explicites, signatures quantifiées 1e-10 et géométrie orientée. Les maillages historiques et recettes restent inchangés. Pas de parité du moteur ni validation artistique. Adoption facultative puis QA du consommateur et retour arrière par conservation de sa version épinglée.

## Diagnostic facultatif de répétitions exactes de maillages par zones - 31 décembre 2026

Extension générique originale sous MIT sur base Agent Toolkit `8e546d0c3a994dec3f8e4d529ccce4939c9cd40e`, utilisant le décodeur GLB existant sans le modifier. Issue d'un prototype local de fabrication de scènes, sans transfert d'actif, contrat, données, chemin, nom ou rapport privé. 25 fixtures synthétiques couvrent identité à travers accessors et strides différents, rôles/zone, recoloration, variantes et entrées malformées, SHA brut et budgets. Le diagnostic a été relu indépendamment : l'ancienne version acceptait des déclarations et données malformées, la version proposée durcit le schéma et les contrôles d'accessors. La preuve réelle sur un consommateur autorisé reste dans son projet. Le programme ne juge ni beauté, ni symétrie, ni authenticité d'un rôle déclaré, ni répétitions internes aux maillages fusionnés. Aucun changement de moteur ni d'export. Retour arrière : retirer l'appel optionnel du consommateur ; garder audit de collection, exports et versions épinglés.

## Topographie locale des régions — 31 décembre 2026

Noyau original MIT, généralisation facultative d’un diagnostic manuel de surfaces dans un consommateur 3D. Réutilise les noyaux triangulaires et de projection existants du toolkit, sur la base de develop 8e546d0c3a994dec3f8e4d529ccce4939c9cd40e. Douze tests synthétiques sur données neutres et parité locale exacte des six grilles et métriques entre prototype et version épinglée ; cas volontaire de fente sous-échantillonnée et d’ambiguïté de normalisation. Les données, identifiants, preuves visuelles et contrats privés restent dans le consommateur. Pas de score artistique, contrôle physique, shader ou moteur ; retour arrière par abandon de l’usage facultatif, sans modification de scène ni des anciens diagnostics.

## Continuité échantillonnée des joints — 31 décembre 2026

Noyau original MIT, généralisation facultative d’un contrôle manuel de joint sur consommateur 3D. Réutilise lecteur GLB, BVH et noyau rayon-triangle du toolkit sur base develop 025d933935ada570c252014a5599dd15c3773842. Prototype source SHA-256 61dbf5bcd676f29947987215e76bca2e9c5ca0967ca0218481b80f61295aa4fe, dix tests neutres et revue indépendante, témoins locaux comparatifs favorables ; paramètres, données et résultats privés restent dans le consommateur. Pas de score artistique, étanchéité, collision ni moteur ; retour arrière par abandon du diagnostic opt-in, sans modification de scène.

## Écart vertical projeté entre surfaces - 31 décembre 2026

Noyau original MIT, généralisation facultative d’un contrôle manuel de pénétration locale, base Agent Toolkit ccb2c9808140f52f61a4af037d98e40405419c5b. Réutilise lecteur GLB, composantes soudées et arbre AABB existants sans les modifier. Dix-neuf tests synthétiques locaux et revue indépendante, oracle rationnel neutre sur 300 cas, dont bande étroite entre centres d’une grille, intersection d’arêtes créant l’extremum, et surfaces superposées. Preuves sur consommateur autorisé conservées localement chez le consommateur ; aucun actif, nom, chemin, mesure de modèle privé ni rapport transféré. Ne remplace pas topographie échantillonnée, contact, collision ou revue artistique. Retour arrière par retrait de l’appel facultatif ; aucun changement de scène ni export.
