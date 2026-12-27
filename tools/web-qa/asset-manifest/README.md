# Contrôle de manifeste d'assets WebP

> **Mise à jour de licence — 27 décembre 2026.** Les restrictions historiques ci-dessous décrivent l’autorisation initiale d’extraction. Le propriétaire a depuis autorisé la publication sous MIT des composants dont il détient les droits, inclus dans Agent Toolkit. Les droits de tiers et des dépôts sources non distribués restent inchangés. Voir la [politique de licences](../../../docs/LICENSING.md).

Extraction du test existant `tests/card-art-manifest.test.js` de Fishinggame. Node.js 22+, module standard ; aucun navigateur, aucun appel réseau, aucune génération ni modification de données. Le vérificateur lit uniquement un répertoire local d'assets destiné à la recette et les fichiers explicitement fournis.

```sh
node tools/web-qa/asset-manifest/webp_manifest.cjs profil.json
```

Le profil référence des chemins relatifs à son propre répertoire (ou absolus) :

```json
{"manifest":"manifest.json","catalog":"catalog.json","assetDir":"assets",
 "renderer":"renderer.js","setName":"GENERATED_IDS","queueFiles":["queue.json"],
 "expectedCount":10,"width":256,"height":256,"transparent":true,
 "idWidth":3,"orphanMaxDigits":4,"queueStart":3,
 "queueStatus":"generation-pending","minReferenceLength":20}
```

Catalogue JSON tableau de `{id,name}`, IDs numériques uniques. Manifeste JSON tableau de `{id,name,file,width,height,transparent,sha256}`. Les noms de fichiers suivent historiquement les IDs numériques complétés à 3 chiffres, extension .webp, largeur maximale de détection des orphelins 4 chiffres (paramètres explicites). Le renderer est un fichier texte dont on lit seulement le littéral `GENERATED_IDS=new Set([1,2])`, jamais exécuté ; IDs et ordre doivent correspondre au manifeste. Les files sont des tableaux d'entrées `{id,name,file,status,reference}` ; si des fichiers de queue sont fournis, queueStart (premier ID attendu) est requis et les IDs en attente doivent être contigus. La taille attendue du catalogue et queueStart sont explicitement renseignées, pas de règle métier Fishinggame (504 cartes/500+4 déchets). Le résultat donne les nombres d'assets intégrés, attendus et en attente, erreur non nulle à divergence.

Comme le test source, le contrôle valide la correspondance catalogue/manifeste, en-têtes RIFF + WEBP et taille minimale, dimensions/transparence **déclarées**, format SHA-256 déclaré (64 caractères hexadécimaux), et la file de génération ; il ne valide **ni** les pixels/dimensions effectifs, **ni** la transparence réelle, **ni** le contenu du hash. Ne pas le présenter comme décodeur WebP ou contrôle cryptographique. Seuls les noms correspondant au motif numérique de largeur configurée sont inspectés pour les orphelins. L'outil n'accepte pas un asset intégré qui pointe vers un autre chemin par lien symbolique. Aucune actualisation automatique du catalogue, renderer, manifeste ou file de génération, aucun téléchargement. Faire une recette d'image indépendante lorsque nécessaire.

## Tests

```sh
node --test tools/web-qa/asset-manifest/tests/manifest.test.cjs
node tools/web-qa/asset-manifest/tests/compare_source.cjs /chemin/fishinggame-checkout-fige
```

6 tests synthétiques et 10 cas acceptation/rejet comparés avec le test source figé après vérification de son blob. Les fixtures d'en-tête WebP factice valident uniquement le contrat statique d'origine, pas une image décodable.

## Provenance

[Fishinggame — tests/card-art-manifest.test.js](https://github.com/goldaj/fishinggame/blob/8b2b3a991bbd9315f673ecd191402c6e84910fed/tests/card-art-manifest.test.js) ; commit `8b2b3a991bbd9315f673ecd191402c6e84910fed`, blob `486d31cbf887af8323773559bbacd6f7072b9289`. Le catalogue runtime et le manifeste/renderer/queues de Fishinggame restent au projet. Adaptations : entrées JSON explicites ; constantes de dimensions, taille du catalogue, noms et queue configurables ; extraction du littéral du renderer et contrôles historiques sans import du jeu. Aucun art, aucune référence visuelle métier copiée. Réemploi interne au référentiel privé du propriétaire ; vérifier droits avant redistribution.
