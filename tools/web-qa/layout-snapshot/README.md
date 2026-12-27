# Contrôle de placement web sur un relevé local

> **Mise à jour de licence — 27 décembre 2026.** Les restrictions historiques ci-dessous décrivent l’autorisation initiale d’extraction. Le propriétaire a depuis autorisé la publication sous MIT des composants dont il détient les droits, inclus dans Agent Toolkit. Les droits de tiers et des dépôts sources non distribués restent inchangés. Voir la [politique de licences](../../../docs/LICENSING.md).

Extraction des mesures existantes de `tools/combat_fit_smoke.cjs` de Moonrail. Node.js 22+, modules standard ; aucun navigateur lancé, aucun serveur, aucune navigation ni exécution d'application. L'outil travaille uniquement sur les données numériques exportées par une recette d'interface **locale et autorisée**.

```sh
node tools/web-qa/layout-snapshot/layout_snapshot.cjs snapshot.json profil.json
```

Entrée `snapshot.json` :

```json
{"viewport":{"width":1280,"height":800},"elements":[
 {"id":"header","rect":{"left":0,"right":1280,"top":0,"bottom":60,"width":1280,"height":60},
  "style":{"display":"block","visibility":"visible","opacity":"1"},
  "scrollWidth":1280,"clientWidth":1280,"scrollHeight":60,"clientHeight":60}
]}
```

Profil : `required` (IDs présents), `requiredVisible` (IDs visibles selon la formule d'origine), `overflowChecks` (IDs à contrôler pour dépassement interne), `viewportChecks` (IDs à contrôler hors viewport, par défaut tous), `disjointPairs` (paires d'IDs ne devant pas se chevaucher), `verticalOrder` (ordre de zones visibles), `tolerance` (pixels, 2 par défaut). Tableau vide possible pour un groupe de contrôles non applicable. Ex. `{"requiredVisible":["header"],"overflowChecks":["header"],"disjointPairs":[["header","footer"]],"verticalOrder":["header","main","footer"]}`. Le profil d'exemple nécessite aussi les éléments footer/main sur le relevé.

Les éléments sont visibles si display différent de none, visibility différente de hidden, opacity positive et largeur/hauteur > 1px. Les rectangles sont arrondis aux pixels, le rapport d'aspect conserve les valeurs brutes. Les intersections nécessitent un chevauchement strict des rectangles arrondis ; l'ordre vertical accepte la tolérance historique de 2px ; le cadrage viewport utilise les positions brutes. Une zone absente et requise produit un échec. La sortie JSON rapporte `ok` et les constats (identifiants, catégorie d'écart), code non nul à l'échec. Ne pas considérer tout dépassement comme défaut : certaines zones sont volontairement scrollables/recouvertes ; déclarer le profil en conséquence.

Le relevé des métriques et les seuils de cartes, typographie ou jauges propres à Moonrail restent dans son dépôt. Le contrôle n'évalue pas l'occlusion CSS réelle, les styles hérités, l'accessibilité complète, la qualité visuelle subjective, le comportement utilisateur ou un navigateur réel. Aucun site tiers n'est visité ni sondé.

## Tests

```sh
node --test tools/web-qa/layout-snapshot/tests/layout.test.cjs
node tools/web-qa/layout-snapshot/tests/compare_source.cjs /chemin/moonrail-checkout-fige
```

7 tests de contrat synthétiques et 35 cas de parité avec le blob original vérifié, sans lancer Playwright ni l'application.

## Provenance

[Moonrail — tools/combat_fit_smoke.cjs](https://github.com/goldaj/moonrail-narrative-deckbuilder/blob/8973c9df0b96973d19445eac2bf7fecf46050c27/tools/combat_fit_smoke.cjs) ; commit `8973c9df0b96973d19445eac2bf7fecf46050c27`, blob `b0abc4546d2c6fc101b473b306c76ec32a88c9e6`. Formules existantes de visibilité, rectOf, overflowOf, rectsIntersect, débordement viewport et ordre vertical. Adaptation : profil explicite et relevé JSON plutôt que DOM Playwright, vérifications d'entrées, tolérance paramétrable. Aucun asset, écran de jeu, scénario ou code de navigation copié. Réemploi interne au référentiel privé du propriétaire ; vérifier droits avant redistribution.
