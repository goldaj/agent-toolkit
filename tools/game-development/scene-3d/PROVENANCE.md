# Provenance et contrÃ´les de compatibilitÃ©

Le propriÃ©taire a demandÃ© le 27 dÃ©cembre 2026 la centralisation des capacitÃ©s 3D existantes. Lâ€™autorisation concerne les outils communs. Les ressources et les dÃ©cisions artistiques restent chez le consommateur.

Les sources [ressources.py](https://github.com/goldaj/aincrad/blob/31fce5857d04ac26748a00c58a00967068b459fa/outils/horunka/ressources.py), [instances.py](https://github.com/goldaj/aincrad/blob/31fce5857d04ac26748a00c58a00967068b459fa/outils/horunka/instances.py) et [comparer.gd](https://github.com/goldaj/aincrad/blob/31fce5857d04ac26748a00c58a00967068b459fa/outils/horunka/comparer.gd) appartiennent Ã  [Aincrad au commit 31fce5857d04ac26748a00c58a00967068b459fa](https://github.com/goldaj/aincrad/tree/31fce5857d04ac26748a00c58a00967068b459fa). [Licence MIT et avis de 2026](https://github.com/goldaj/aincrad/blob/31fce5857d04ac26748a00c58a00967068b459fa/LICENSE) identiques Ã  [lâ€™avis du dÃ©pÃ´t](../../../LICENSE). Extraction depuis la base Toolkit `5162b543abb6336f280a310a72b36fcbdb436581`. Aucun modÃ¨le, niveau, texture, son, profil matÃ©riel ou capture du jeu nâ€™est inclus.

## CritÃ¨res retenus avant la confrontation

- Relire sur les mÃªmes exports les nombres de maillages, de triangles de base et dâ€™instances. Ã‰galitÃ© entiÃ¨re obligatoire. RÃ©encoder les enregistrements Ã  20 flottants sans Ã©cart binaire sur le tÃ©moin. Une perte de canal demandÃ©, un doublon de nom, un renvoi orphelin et un dÃ©calage dâ€™octets doivent tous Ãªtre rejetÃ©s.
- Comparer les vues nommÃ©es dâ€™une mÃªme scÃ¨ne, aux mÃªmes dimensions et au mÃªme angle de vue. VÃ©rifier par Ã©galitÃ© les noms de fichier, le profil, les poses, la taille et la phase de stabilisation. VÃ©rifier le format et la prÃ©sence des valeurs de durÃ©e, du nombre dâ€™images et des compteurs. Les mouvements, la compilation et les mesures de temps rendent lâ€™Ã©galitÃ© de pixels et de dÃ©bit inadaptÃ©e. Examiner les images cÃ´te Ã  cÃ´te.
- Conserver un cas autonome Ã  gÃ©omÃ©trie synthÃ©tique et le lancer avec un Ã©cran Vulkan. Ne rÃ©clamer aucune copie de la scÃ¨ne de provenance en CI. Ne pas introduire de SDK ni dâ€™exÃ©cutable dans le dÃ©pÃ´t. La validation de dÃ©veloppement reste sÃ©parÃ©e de la validation sur un casque.

## RÃ©sultats du 27 dÃ©cembre 2026

- Le tÃ©moin immuable contient 122 maillages, 869 358 triangles et 53 453 placements. Leurs 4 276 240 octets rÃ©encodÃ©s Ã  lâ€™identique ont lâ€™empreinte SHA-256 `e8bc5cbda8df5e6891d55eae126de66f2f73dc547d51ed4302aaf7369388aab3`. Le second export de travail contient 127 maillages, 881 062 triangles et 54 047 placements. Les deux lecteurs donnent les mÃªmes comptes sur les deux lots. La rÃ©Ã©criture conserve aussi les 4 323 760 octets du second lot.
- Sous Godot 4.8, Vulkan Forward+, GTX 1070, angle vertical 68Â°, 1 440 Ã— 810, les quatre couples de vues et profils du second lot ont conservÃ© exactement cadrage, nom, options, dÃ©lais, dimensions, primitives et appels. Pour la premiÃ¨re vue, 2 445 458 primitives et 1 217 appels puis 8 560 079 et 5 473. Pour la seconde, 2 886 118 et 1 199 puis 9 147 868 et 5 568. VÃ©rification visuelle des quatre paires. ContrÃ´le du schÃ©ma et des valeurs positives sur une sÃ©quence de 30 trames aprÃ¨s stabilisation. Ce test court ne mesure aucune amÃ©lioration de dÃ©bit.
- Exemple indÃ©pendant sous le mÃªme moteur en 800 Ã— 450. Quatre images et deux sÃ©ries de mesures sur des cubes, et rejet dâ€™une vue rÃ©pÃ©tÃ©e avec code 2. La crÃ©ation diffÃ©rÃ©e de la camÃ©ra corrige la fuite de lâ€™ancien chemin dâ€™Ã©chec. Neuf tests synthÃ©tiques Python couvrent le contrat et les erreurs attendues.
- En cas dâ€™Ã©cart, retrouver les trois implÃ©mentations de rÃ©fÃ©rence au commit indiquÃ© plus haut et la rÃ©vision du contrat Ã©pinglÃ©e chez le consommateur. DÃ©cider du retour avec le projet concernÃ©. Aucun mÃ©canisme de mise Ã  jour automatique entre dÃ©pÃ´ts.

## Extension audit d'intÃ©rieurs â€” 31 dÃ©cembre 2026

- Base immuable : Agent Toolkit `817e076633d78a16231f258a8daaad2108c82e45`; API `scene_assets.audit`, `transform_row`, `encode_rows` et banc Godot inchangÃ©s. Nouveau module original distribuÃ© sous MIT, sans copie de donnÃ©es de jeu ni de code tiers. Seul l'encodage du conteneur GLB 2.0 dÃ©jÃ  documentÃ© est employÃ©.
- HypothÃ¨se : une empreinte canonique des triangles locaux, quantifiÃ©e, dÃ©tecte la rÃ©exportation d'un mÃªme meuble malgrÃ© modification du nom, de la couleur, de l'ordre ou de l'Ã©chelle uniforme. CritÃ¨res fixÃ©s avant essai : signatures Ã©gales pour cette copie et diffÃ©rentes pour une modification rÃ©elle des triangles ; rapport distinct et erreurs explicites pour artefact non conforme. Le tÃ©moin Ã  mÃªme enveloppe mais triangle diffÃ©rent doit Ãªtre distinguÃ©.
- Essai Python 3.11 : onze tests synthÃ©tiques positifs et nÃ©gatifs (dont GLB non indexÃ©, index invalide, duplication de carte/porte, SHA des preuves, doublon de capture, contrÃ´le non rÃ©alisÃ©, CLI 0/1/2), neuf tests de l'API historique. Quatre maillages issus de deux exports locaux autorisÃ©s ont Ã©galement pu Ãªtre lus, sans copie d'asset et sans publication de nom, dimensions ou donnÃ©es du projet ; ce n'Ã©tait pas un essai du moteur. Aucune affirmation de rendu graphique ou de collision n'en dÃ©coule.
- La fixture est gÃ©nÃ©rÃ©e en mÃ©moire ; aucune donnÃ©e d'un consommateur n'est intÃ©grÃ©e aux tests. Les commandes et limites sont dans le [contrat](README.md#vÃ©rifier-la-variÃ©tÃ©-et-les-preuves-dune-collection-dintÃ©rieurs). Ce complÃ©ment reste facultatif et son adoption dans un projet est une livraison sÃ©parÃ©e.
- Passage Ã  lâ€™Ã©chelle : index inversÃ© des signatures primaires, compteurs exacts et dÃ©tails bornÃ©s ; un test de 19 745 ensembles de deux formes disjointes dÃ©nombre exactement 194 922 640 paires possibles sans crÃ©er de ligne de comparaison. Le test dâ€™intersection partielle vÃ©rifie les comptes, le seuil strict et la troncature des dÃ©tails. Le pire cas reste quadratique quand toutes les piÃ¨ces partagent une forme primaire ; le rapport nâ€™est cependant pas quadratique.

## Diagnostic inter-lots et revue artistique â€” 31 dÃ©cembre 2026

Base immuable Agent Toolkit `592edf2`; module original MIT, aucune donnÃ©e de jeu intÃ©grÃ©e. HypothÃ¨se : une vraie traversÃ©e intÃ©rieure non coplanaire entre gÃ©omÃ©tries exportÃ©es doit Ãªtre dÃ©tectÃ©e, tandis qu'une scÃ¨ne sÃ©parÃ©e, une tangence ou une face coplanaire ne doivent pas Ãªtre prÃ©sentÃ©es comme traversÃ©es strictes. Deux exports locaux autorisÃ©s, avant/aprÃ¨s correction d'une dÃ©coration traversant la structure, confirment 180 paires de triangles traversantes dans le mÃªme volume avant correction, zÃ©ro aprÃ¨s. Le prÃ©filtre Ã©limine toutes les paires de composants corrigÃ©s dans le volume. Les fichiers, noms, coordonnÃ©es et preuves propres Ã  ce consommateur restent chez lui.

Neuf tests synthÃ©tiques du diagnostic : traversÃ©e, sÃ©paration, tangence/coplanaritÃ©, rÃ©gion, exception documentÃ©e, exemption partielle, double dÃ©claration et transformÃ©e refusÃ©es, composants soudÃ©s et 1 000 objets sÃ©parÃ©s, CLI. Trois tests synthÃ©tiques du lint d'arguments : position et mot-clÃ©, absence d'Ã©valuation des expressions/expansions, paramÃ¨tre invalide. Aucune rÃ©gression des tests historiques Ã  la qualification. Les mesures sont un diagnostic ciblÃ©, pas une certification de collision, d'Ã©tanchÃ©itÃ©, de rendu ni de qualitÃ©. L'ancien outil d'identitÃ© des formes et le banc restent inchangÃ©s.

## Extension composition planaire â€“ 31 dÃ©cembre 2026

Noyau original utilisant uniquement la bibliothÃ¨que standard. Contrat et tests isolÃ©s synthÃ©tiques, aucune donnÃ©e d'un projet consommateur. Protocole : comparer plan vide et plan enrichi Ã  paramÃ¨tres identiques, contrÃ´ler la sÃ©paration des niveaux, les unions et exclusions de grille, les projections de mur sans double compte, le refus de seuils et segments invalides. Quatre nouveaux tests. Mesures purement planaires, ne prouvant ni qualitÃ© artistique ni navigation.

## Extension placement planaire sÃ©mantique â€“ 31 dÃ©cembre 2026

Prototype original, gÃ©nÃ©ralisÃ© sur contrat neutre ; contrÃ´le de proximitÃ© paroi, budget des orientations, entrÃ©es strictes et erreurs JSON ajoutÃ©s. Six tests synthÃ©tiques indÃ©pendants : reproductibilitÃ© et variation, espace rÃ©servÃ© et mutuel, proximitÃ©/orientation de paroi, entrÃ©es et tÃ©moins incorrects, budget et cas impossible. Aucun actif, nom de projet ni chemin local du prototype consommateur. Les empreintes dÃ©clarÃ©es ne sont pas recalculÃ©es : l'audit d'actifs reste sÃ©parÃ©.

## Extension de diagnostic gÃ©omÃ©trique de cadrage - 31 dÃ©cembre 2026

Noyau original MIT sur la base c589a58, rÃ©utilisant le dÃ©codeur GLB et
l'arbre AABB sans modifier les APIs historiques. Protocole prÃ©enregistrÃ© :
une plaque au premier plan masque celle de derriÃ¨re, le dÃ©placement de la
cible derriÃ¨re une cloison annule sa fraction de rayons, une surface
rapprochÃ©e augmente la fraction proche, l'orientation dÃ©clarÃ©e change
de signe quand sa normale est retournÃ©e. Huit tests synthÃ©tiques isolÃ©s,
dont entrÃ©e invalide, transformation rigide, rayon sans impact, bords,
dÃ©terminisme, CLI/empreintes et absence de verdict artistique. Un lot
localement autorisÃ© de vues rÃ©elles avant/aprÃ¨s a confirmÃ© l'intÃ©rÃªt des
fractions d'objets visibles et dominants en prÃ©vol; l'essai initial
incluant les volumes de collision invisibles Ã©tait trompeur, corrigÃ© en
les excluant explicitement d'aprÃ¨s le moteur. Les indices ne distinguent
pas automatiquement la face visible d'un meuble agrÃ©gÃ©, ni sa qualitÃ©
perÃ§ue. Les donnÃ©es, rapports et noms du consommateur restent chez lui ;
aucune preuve native ni seuil esthÃ©tique n'est transfÃ©rÃ©.

## Extension capsule et parcours Ã©chantillonnÃ© - 31 dÃ©cembre 2026

Noyau extrait d'un prototype de contrÃ´le en amont et rendu indÃ©pendant
du moteur, sur base e9757eb (MIT). Les coordonnÃ©es, dimensions et donnÃ©es
du consommateur ne sont pas incluses. Protocole : une paroi Ã  distance
0,28 doit Ãªtre signalÃ©e pour un rayon 0,31 ; une paroi Ã  0,32 est seulement
dans la marge 0,34 ; dÃ©placer le pied au-delÃ  de cette marge doit
supprimer le tÃ©moin. Une surface au-dessus de la tÃªte dans la marge
doit rester dÃ©tectable. VÃ©rifier supports ignorÃ©s, dÃ©gÃ©nÃ©rescences,
transitions non Ã©chantillonnÃ©es, dÃ©terminisme et budgets.
Six tests synthÃ©tiques indÃ©pendants. Une comparaison privÃ©e autorisÃ©e
avant/aprÃ¨s correction d'un repÃ¨re natif occupÃ© sur GLB identique
a donnÃ© 0,275000572 unitÃ© du maillage de collision (<0,31), puis aucun
triangle Ã  portÃ©e 0,34 aprÃ¨s dÃ©placement. Cela ne dÃ©montre ni contrÃ´le
du moteur ni succÃ¨s du cheminement global. Les rapports et leur provenance
exacte restent chez le consommateur. Pas de remplacement des tests
natifs, pas de gate automatique.

## Extension diagnostic des Ã©ventails Ã©troits - 31 dÃ©cembre 2026

Prototype de prÃ©vol extrait et gÃ©nÃ©ralisÃ© avec sÃ©lection par nom, paramÃ¨tres finis/validÃ©s, ordre dÃ©terministe et suppression des faces dupliquÃ©es ; base fc49c2a, MIT. Protocole synthÃ©tique : un cÃ´ne de rayon .018 et hauteur .84 doit lever une alerte, le rayon identique et hauteur .04 aucune ; longues tiges, disque, triangle isolÃ© ou pointes sous seuil ne correspondent pas au motif. Neuf tests synthÃ©tiques et CLI, incluant entrÃ©e mal formÃ©e, ordre et doublons. Sur un cas privÃ© autorisÃ© avant/aprÃ¨s correction d'une hauteur absolue en hauteur relative, mÃªmes sÃ©lections historiques ont produit 172 alertes sur sept maillages avant et zÃ©ro aprÃ¨s, comparables au prototype d'origine. Les fichiers, noms, chemins et empreintes des donnÃ©es du consommateur restent chez lui ; les tests CI ne les lisent pas. Une alerte sur une pointe intentionnelle n'est pas un dÃ©faut ; aucun score, aucune certification ou gate automatique.

## Profil de surfaces et matÃ©riaux GLB - 31 dÃ©cembre 2026

Noyau autonome construit Ã  partir des dÃ©codeurs MIT du toolkit, base fc49c2a. Huit tests synthÃ©tiques et CLI couvrent triangle d'aire nulle, UV nulle, normale non unitaire, absence attribut/texture UV, UV normalisÃ©e exclue du diagnostic de valeurs, incompatibilitÃ© de compteurs/paramÃ¨tres, couche entiÃ¨re explicite et indÃ©pendance du verdict. ContrÃ´le privÃ© sur un export de 13 maillages sÃ©lectionnÃ©s (45 648 triangles), aucun triangle d'aire nulle ni UV nulle, normales/UV prÃ©sentes partout, cinq couches explicites et zÃ©ro triangle mixte/non entier. Le facteur roughness du GLB Ã©tait uniforme mais le moteur du consommateur le remplaÃ§ait par un shader qui exploite les couches ; donc un facteur GLB ne prouve pas l'apparence. Les actifs, noms, chemins et rÃ©fÃ©rences exactes restent chez le consommateur. Aucun test CI n'y accÃ¨de, aucune validation graphique ni conclusion globale.

Extension additive COLOR_n : sept fixtures synthÃ©tiques (float VEC3, U8/U16 normalisÃ©s et stride, valeurs hors plage, non finies, format invalide, sparse non Ã©valuÃ©) ; une vÃ©rification dâ€™export local autorisÃ© confirme que la variation de couleur par sommet peut Ãªtre conservÃ©e dans un conteneur normalisÃ©. Les donnÃ©es restent chez le consommateur. Les plages/quantiles ne remplacent ni un rendu ni un jugement artistique.
