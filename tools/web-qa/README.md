# QA locale des interfaces web (P3)

Outils existants et classés, utilisables sans navigateur, sans service ni déploiement ; profils, artefacts et mesures locaux explicitement choisis. Voir [cartographie P3](../../docs/P3-WEB-QA-AUDIT.md) pour les projets, motivations, provenance, preuve et limites.

| Besoin | Entrée de documentation | Origine |
|---|---|---|
| Contrôle SEO textuel de build local : robots, sitemap, canonical, indexabilité, issu de Site Laurent. | [check-seo.mjs](static-seo/README.md) | Site Laurent |
| Contrôle déclaratif de contenu et ressources locales avant publication, de Site Laurent. | [check-content.mjs](content-validation/README.md) | Site Laurent |
| Contrôle de géométrie des zones visibles, overflow, intersection, viewport sur relevé local Moonrail. | [layout_snapshot.cjs](layout-snapshot/README.md) | Moonrail |
| Cohérence catalogue/manifeste/renderer/queue, en-têtes et métadonnées déclarées WebP, Fishinggame. | [webp_manifest.cjs](asset-manifest/README.md) | Fishinggame |
| Inventaire local des doublons exacts et noms similaires d'assets, extrait de Jade. | [asset_inventory.py](asset-inventory/README.md) | Jade |
| Contrôle de déclarations manifeste PWA et dimension minimale PNG, extrait de Jade. | [pwa_manifest.py](pwa-manifest/README.md) | Jade |
| Présence de fichiers et marqueurs HTML/JS sur artefacts locaux, issu de Twitch Streamer Dashboard. | [check.mjs](static-page-contract/README.md) | Twitch Streamer Dashboard |

Contrôles textuels, géométriques, déclaratifs et d'inventaire seulement ; ne pas les présenter comme recette réelle, certification SEO/accessibilité ou validation complète des images. Tous les profils doivent être adaptés et conservés dans le projet consommateur, sans données personnelles ou secrets. Voir aussi [QA mobile/WebView et JS inline](../mobile-qa/android/README.md), [simulation et mesure AR](../data-measurement/ar/README.md) et [évaluation IA](../ai/README.md). Ne pas créer de doublon.
