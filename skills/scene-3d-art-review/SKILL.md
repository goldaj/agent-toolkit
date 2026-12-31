---
name: scene-3d-art-review
description: Revisiter des scènes 3D jouables et leurs assets avant livraison, comparer la composition à un témoin, détecter raccords et intersections involontaires, examiner des rendus multi-angle et consigner un verdict artistique indépendant avec preuves et limites.
---

# Revue artistique de scènes 3D

Cette compétence structure la décision humaine/agentique, pas une notation automatique. Elle complète [scene-3d-qa](../scene-3d-qa/SKILL.md), les tests fonctionnels du consommateur et la méthode GOLD-R&D. Aucun seuil géométrique ne garantit la beauté.

## Fixer le contrat avant les mesures

- Identifier le commit, le GLB et ses empreintes, le plan, la provenance/licence des assets, l'usage des pièces, les contraintes d'échelle et le niveau de finition témoin. Identifier ce qui relève de l'héritage, de l'invention ou de la référence attestée. Ne pas modifier des lieux ou décors hors périmètre.
- Choisir une scène de référence effectivement livrée et comparable (même profil/échelle/FOV). Fixer les vues requises, points de contact, critères bloquants et limites. Réserver un verdict indépendant de la création.
- Conserver les preuves d'une version rejetée et les exacts artefacts corrigés pour ne pas comparer des versions différentes.

Avant le rendu, le [diagnostic de composition planaire](../../tools/game-development/scene-3d/README.md#diagnostic-de-composition-planaire-préflight-facultatif) peut repérer des zones lointaines du mobilier ou de longs murs nus. Choisir les boîtes de mobilier, décor et ouvertures explicitement, comparer des témoins, conserver les faux négatifs ; aucun seuil ne remplace la revue.

Avant la création, une [proposition sémantique planaire](../../tools/game-development/scene-3d/README.md#proposition-de-placement-planaire-sémantique-facultative) aide à diversifier dispositions et variantes en respectant les zones déclarées. Ne pas traiter la proposition comme un modèle, un test moteur ou un verdict artistique.

Avant le rendu, le [diagnostic géométrique de cadrage](../../tools/game-development/scene-3d/README.md#diagnostic-géométrique-de-cadrage-facultatif) peut quantifier surface proche, rayon central, dominance architecturale et cible déclarée pour les caméras prévues. Exclure les volumes invisibles avec preuve moteur; vérifier cadrage et orientation réellement utilisés, puis inspecter chaque image. Un gros plan volontaire ou une architecture dominante n'est pas nécessairement un défaut.

## Contrôles successifs

1. **Composition et usage** : regarder les volumes depuis l'entrée, le contrechamp, les coins et le point focal, puis à hauteur d'œil sur le trajet. L'identité doit être reconnaissable sans étiquette: usage quotidien crédible, rôle des occupants et pièces distingués (travail, accueil, repos, rangement), mobilier et objets utiles plutôt que showroom; présence et variété de mobilier métier, vides intentionnels, cohérence d'échelle, matériaux, couleurs, éclairage, décoration différenciée. Comparer les meubles identitaires dans la collection; lire les signatures, mais détecter aussi les copies visuellement malgré signatures différentes.
2. **Détails natifs** : examiner au moins une vue par objet principal, assemblages des éléments mobiles ou statiques, contacts supports/sol, proportions, raccords physiques (ex. conduite, appui, suspension), occultation des fenêtres, matériaux, ombres de contact, géométrie écrasée/texture. Une planche contact sert à couvrir chaque vue; un doute est vérifié à résolution native, avec autre angle ou coupe.
3. **Interférences** : un recouvrement en projection ne prouve pas une intersection. Vérifier l'API et les unités de fabrication, lancer le [diagnostic inter-lots](../../tools/game-development/scene-3d/README.md#diagnostic-de-traversées-entre-lots) avec paires/régions choisies, puis examiner les coordonnées et le rendu. Documenter les contacts volontaires (ancrages, mortaises, surfaces de pose) dans une région précise. Ne pas considérer les exclusions ou un zéro comme garantie globale. Lancer les tests du moteur pour collisions, chemins et appuis séparément.
4. **Lumière et interface** : comparer éclairages utiles (jour/soir ou équivalents) avec profil fixé; vérifier lisibilité, textures et effets, portes réellement accessibles, changement de scène, retour, carte, prompts et états résiduels. Une vue masquée ou camera dans un mur est une preuve invalide, non une preuve de défaut du décor.
5. **Décision** : enregistrer PASS, RETOUCHE ou NON TESTÉ par critère. En cas de défaut bloquant, noter l'image exacte, la localisation, le comportement observé, test discriminant et correction minimum. Rejouer après correction en gardant les critères fixes. Ne jamais assimiler une preuve de compilateur, une capture décorative ou une mesure de géométrie à une validation artistique.

## Dossier reproductible

Garder localement/manifester les identifiant du commit et les SHA-256 du GLB, plan, captures originales, journaux moteur, contrats et rapports; indiquer moteur, pilote, profil, pose/FOV, résolution et preuves de marche. Les contenus propres au projet et images restreintes restent chez le consommateur. Les rapports doivent distinguer ce que le relecteur a observé, ce que le banc a testé, ce que le producteur a déclaré et ce qui n'a pas été testé. Comparer aux témoins et aux autres scènes, puis décrire précisément les faiblesses restantes. Le verdict indépendant ne vaut pas validation utilisateur ni garantie pour un autre matériel/profil.

En cas d'artefact sombre local à une jointure, le [diagnostic coplanaire aligné](../../tools/game-development/scene-3d/COPLANAR_AXIS_PROBE.md) peut identifier les recouvrements positifs sur un même axe local dans un maillage nommé. Aire par paires non-union, contacts de bord et surfaces opposées distingués; joints voulus possibles. Une absence de témoin ne certifie ni matériau ni rendu. Comparer les mêmes poses natives et confirmer après retouche; le contrôle inter-lots et collisions reste séparé.

Pour fabriquer des paniers, claies ou autres objets tressés originaux, les [primitives de tressage métrique](../../tools/game-development/scene-3d/TRESSAGE_ARTISANAL.md) permettent de varier la structure et les matériaux en préservant les vrais brins. Choisir les profils, vérifier contacts/croisements, examiner les preuves proches et vues natives. Aucun remplacement automatique d'asset ni de verdict artistique.

Pour une toile, une signalétique ou un panneau coloré d’origine autorisée, [sampled_panel_grid.py](../../tools/game-development/scene-3d/SAMPLED_PANEL_GRID.md) émet une grille plane uniforme ou segmentée à UV métriques et couleurs de coins continues. Le cache préserve les échantillons directs d’un sampler pur; une résolution plus faible peut perdre les détails. Prévoir témoin et rendus rapprochés, vérifier les UV et le cadre/assemblage. Aucun asset, remplacement de texture, intégration ou verdict automatique.

[Ornements et plateaux décoratifs](../../tools/game-development/scene-3d/ORNEMENTS_PLATEAUX.md) : primitives métriques facultatives pour motifs originaux, pions et joints. Préserver la singularité finale, les supports, les matériaux et les vues natives; aucun verdict artistique automatique.

Pour des surfaces dont on attend un profil explicite (textile couvrant, coussin, objet sur table), la [topographie locale](../../tools/game-development/scene-3d/MESH_REGION_TOPOGRAPHY.md) mesure les intersections hautes dans une tranche Y et compare deux régions déclarées. Conserver ROI, support, marge et grille comparables, vérifier les limites de projection et confronter aux vues rapprochées natives. Ne jamais en déduire une fonction, une qualité de tissu, un contact ou un score artistique automatique.

Pour un doute sur un joint mur/plafond, le [prévol de continuité échantillonnée](../../tools/game-development/scene-3d/MESH_SEAM_CONTINUITY.md) utilise les maillages visibles exacts, une région, un segment horizontal et des hauteurs explicitement déclarés. Distinguer exclusions voulues des manques inattendus, vérifier source et images rapprochées natives ; ne pas déduire une étanchéité ou un verdict artistique des seuls hits.
