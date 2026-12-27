# Vérification du contenu local et des ressources référencées

> **Mise à jour de licence — 27 décembre 2026.** Les restrictions historiques ci-dessous décrivent l’autorisation initiale d’extraction. Le propriétaire a depuis autorisé la publication sous MIT des composants dont il détient les droits, inclus dans Agent Toolkit. Les droits de tiers et des dépôts sources non distribués restent inchangés. Voir la [politique de licences](../../../docs/LICENSING.md).

Reprise des contrôles de contenu de site_laurent : présence des titres/textes, formats syntaxiques téléphone et courriel, références aux ressources, listes non vides et vérification des marqueurs provisoires avant publication. Node.js 22+ (module ES, bibliothèque standard). Aucun téléchargement, aucune vérification HTTP, aucun lancement d'application, aucun accès automatique à une configuration distante.

## Utilisation

Entrée `content.json` : un objet JSON regroupant les données fournies localement, par exemple :

```json
{
  "site": {"title": "Mon exemple", "ready": false},
  "home": {"hero": "/logo.svg"},
  "gallery": {"items": [{"title": "Exemple", "image": "/logo.svg", "placeholder": true}]}
}
```

`profile.json` (toutes les catégories sont facultatives, au moins une règle nécessaire) :

```json
{
  "text": ["site.title"],
  "assets": ["home.hero"],
  "collections": [
    {
      "field": "gallery.items",
      "text": ["title", "image"],
      "assets": ["image"],
      "placeholderField": "placeholder"
    }
  ],
  "publication": {"readyField": "site.ready"}
}
```

```sh
node tools/web-qa/content-validation/check-content.mjs content.json profile.json ./public
node --test tools/web-qa/content-validation/tests/content.test.mjs
```

Utiliser le dossier local des ressources publiques à vérifier, pas une racine système. Les clés des profils sont des chemins JSON séparés par des points, segments alphanumériques, underscore ou tiret. L'application convertit au besoin ses propres JSON en objet d'entrée (aucun format Astro/CMS requis). Règles disponibles :

- `text` : champs chaîne non vide après trim ;
- `phones` : chaîne syntaxique internationale (+ suivi de 7 à 15 chiffres, premier non nul) ;
- `emails` : chaîne de forme simple adresse@domaine.extension ;
- `assets` : valeurs facultatives ; si renseignées, chemin local commençant par / vers un fichier régulier situé dans PUBLIC_ROOT ou chaîne commençant par https:// ; pas de traversée, lien symbolique hors dossier, query string ou chemin encodé ;
- `collections` : objets field, listes text et assets relatives à chaque élément d'un tableau non vide ; placeholderField facultatif dont toutes les valeurs doivent être fausses/absentes avant publication ;
- `httpsMaps` : chemins d'objets dont les valeurs renseignées doivent commencer par https:// ;
- `publication` : readyField désigne le booléen ; quand vrai, text et completedText contrôlent respectivement présence et absence de marqueurs de brouillon. incompleteMarkers : liste de chaînes littérales, insensible à la casse ; défaut historique « à compléter », « à confirmer », « provisoire ».

Résultat JSON `{ valid, ready, errors: [{field, reason}] }` ; les champs inspectés sont des noms, pas les valeurs du contenu. Code 0 : aucune erreur ; 1 : écart au contenu ; 2 : profil/JSON/dossier inadmissible. `checkContent(data, profile, publicRoot)` utilisable en bibliothèque. L'outil ne modifie aucun fichier. Les données réelles potentiellement privées, coordonnées, identifiants et contenus ne doivent pas être intégrés au dépôt central.

**Limites** : contrôle textuel et structurel minimal (pas schema JSON complet). Le préfixe HTTPS ne prouve ni disponibilité, ni légitimité de la ressource ; les formats téléphone/courriel ne prouvent ni existence ni consentement ; la présence des champs légaux n'est pas une validation juridique. La décision de publier, le rendu et les vérifications du CMS restent dans le projet consommateur.

## Provenance et parité

[site_laurent/scripts/check-content.mjs](https://github.com/goldaj/site_laurent/blob/bab8a6486d8e012bc178efec56c25daede2b4bde/scripts/check-content.mjs), commit `bab8a6486d8e012bc178efec56c25daede2b4bde`, blob `29b1b8e327c3c39eb69aa0200883af1d2da72709`. Les règles historiques restent présentes ; chemins de champs et collections explicités, ressources bornées dans le dossier choisi, données malformées rejetées ou signalées au lieu de les convertir implicitement. Aucun contenu, nom, adresse, logo, secret ou fichier de production importé. Pas de licence racine détectée : réemploi interne autorisé par le propriétaire dans son référentiel privé, pas d'autorisation de redistribution déduite.

Tests sur six jeux de contenus synthétiques reproduisant la structure source, comparant verdict et nombre d'erreurs à l'original dont le blob est contrôlé. Fournir le fichier source épinglé via un accès autorisé :

```sh
node tools/web-qa/content-validation/tests/compare-source.mjs /chemin/source/check-content.mjs
```
