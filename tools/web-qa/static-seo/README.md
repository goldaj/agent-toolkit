# Contrôle SEO statique des sorties de build

> **Mise à jour de licence — 27 décembre 2026.** Les restrictions historiques ci-dessous décrivent l’autorisation initiale d’extraction. Le propriétaire a depuis autorisé la publication sous MIT des composants dont il détient les droits, inclus dans Agent Toolkit. Les droits de tiers et des dépôts sources non distribués restent inchangés. Voir la [politique de licences](../../../docs/LICENSING.md).

Reprise du vérificateur de site_laurent : robots.txt, sitemap.xml, balises robots/canonical, présence d'un type de données structurées déclaré, pages provisoires. Node.js 22+ sans dépendance (module ES). Il lit seulement des fichiers locaux existants ; ne construit pas le site, ne l'héberge pas, n'ouvre aucune URL et n'appelle aucun moteur de recherche.

## Utilisation

Le site doit avoir produit son build sous un dossier explicite. Préparer un profil JSON local :

```json
{
  "origin": "https://example.invalid",
  "indexable": true,
  "pages": [
    {"route": "", "structuredType": "ExampleBusiness"},
    {"route": "presentation", "structuredType": "ExampleBusiness"}
  ],
  "noindexRoutes": ["provisoire"]
}
```

```sh
node tools/web-qa/static-seo/check-seo.mjs ./dist ./profile-seo.json
node --test tools/web-qa/static-seo/tests/seo.test.mjs
```

`origin` : origine HTTPS sans barre finale, chemin, requête ni identifiants. `indexable` booléen fixe la politique de toutes les pages de `pages`. Routes relatives sans .., segments ASCII alphanumériques, point, tiret ou underscore ; chaîne vide pour accueil. Ordre des pages déterminant pour le sitemap. Le programme cherche `route/index.html` puis `route.html`, et `index.html` pour accueil, dans le dossier sélectionné. `structuredType` facultatif : contrôle textuel des marqueurs `application/ld+json` et type demandé ; `noindexRoutes` facultatif : pages provisoires exigeant un marqueur `noindex,follow` ou `noindex,nofollow`. L'état des contenus légaux/provisoires est décidé par l'appelant, pas déduit de leur validité juridique.

### Règles historiques conservées

- robots.txt : User-agent joker, Allow racine, référence au sitemap attendu.
- sitemap.xml : déclaration XML et espace de noms attendus, balise finale, liste exacte et ordonnée des valeurs loc (vide en mode non indexable).
- Chaque page principale : balise robots `index,follow` ou `noindex,nofollow` selon le profil ; canonical absolu dont l'origine est identique au profil ; marqueurs de données structurées si demandés.
- Pages provisoires : marqueur noindex historique.

Retour JSON (indexable, checkedPages, checkedNoindexPages, indexedURLs). Premier écart, fichier manquant, profil malformé ou chemin hors build : code 1. Test des chemins réels et des fichiers réguliers ; aucun script de page exécuté. Les profils et sorties restent privés et minimisés si leurs données ne sont pas publiables.

**Limites** : les vérifications reproduisent des règles textuelles de build Astro, avec ordre et guillemets d'attributs HTML spécifiques. Ce n'est pas un parseur HTML/XML/JSON-LD complet, ni une validation de canonical page par page, ni une vérification d'indexation réelle, d'accessibilité, de performances ou de conformité légale. Ne pas interpréter un succès comme une certification de SEO.

## Provenance et parité

[site_laurent/scripts/check-seo.mjs](https://github.com/goldaj/site_laurent/blob/bab8a6486d8e012bc178efec56c25daede2b4bde/scripts/check-seo.mjs), commit `bab8a6486d8e012bc178efec56c25daede2b4bde`, blob `fb2c6f6ba3643412955e078923b47a124938bcef`. Le script source vérifiait un domaine, deux routes, un type métier et des mentions légales conditionnelles fixes. Extraction du même noyau en fonction `checkSeo(buildRoot, profile)` et CLI ; origine, routes, type et pages provisoires explicites, garde locale des fichiers ajoutée. Pas de licence racine détectée : réemploi interne autorisé par le propriétaire dans son référentiel privé, pas d'autorisation de redistribution déduite. Aucune donnée ni configuration du site reprise.

Comparaison sur sept builds synthétiques (deux modes valides et cinq cas en échec), avec empreinte Git du script historique vérifiée puis **seule la littérale du domaine** remplacée par example.invalid. Le script historique n'est pas transféré dans Agent Toolkit. Fournir l'exemplaire local exact :

```sh
node tools/web-qa/static-seo/tests/compare-source.mjs /chemin/source/check-seo.mjs
```
