# Provenance P2-B

> **Mise à jour de licence — 27 décembre 2026.** Les restrictions historiques ci-dessous décrivent l’autorisation initiale d’extraction. Le propriétaire a depuis autorisé la publication sous MIT des composants dont il détient les droits, inclus dans Agent Toolkit. Les droits de tiers et des dépôts sources non distribués restent inchangés. Voir la [politique de licences](../../../docs/LICENSING.md).

Code générique issu des dépôts du propriétaire, révisions et blobs contrôlés. Aucun transfert de captures, trace réelle, image personnelle, avatar, serveur, modèle métier ou configuration.

| Source figée | Blob | Adaptation |
|---|---|---|
| [jade-vtuber/tests/fixtures/ar-lite-camera.js](https://github.com/goldaj/jade-vtuber/blob/37350073a1a786cb55c83d3b510af178ea65eda7/tests/fixtures/ar-lite-camera.js) | `2295f9da9e148c5ca6cdd805ebfec45a9eded861` | Paramètres explicites et validation ; défauts inchangés |
| [jade-vtuber/tests/fixtures/ar-lite-room.js](https://github.com/goldaj/jade-vtuber/blob/37350073a1a786cb55c83d3b510af178ea65eda7/tests/fixtures/ar-lite-room.js) | `b0910d61401249223400afbbb2d4b6a0a64f0008` | Paramètres existants, validation des poses intérieures ; raycast inchangé |
| [arpet/tools/check-delay.py](https://github.com/goldaj/arpet/blob/28cdce01f837a0b5ef5c11ad6e0e07ed6ab05e27/tools/check-delay.py) | `f9dc29b9bcc89db39d18d02535cc6610834b46c3` | Noyau measure, format JSON neutre et résumé ; gestion du journal spécifique laissée locale |
| [arpet/tools/check-motion.py](https://github.com/goldaj/arpet/blob/28cdce01f837a0b5ef5c11ad6e0e07ed6ab05e27/tools/check-motion.py) | `43a161c1736eba12f557086f64ffedc099f570a5` | overlap/calculate, hauteur d’image configurable avec défaut historique ; collecte métier locale |
| [japan-architecture-ar/archive/experiments/tracking-2d/web/tracking.js](https://github.com/goldaj/japan-architecture-ar/blob/72911a6d2646eb41f3e2df930d75a27d25d3b638/archive/experiments/tracking-2d/web/tracking.js) | `0b5f42227c3b7cea6a2bc3a53befba417dc515db` | CommonJS sans global navigateur ; validation d'entrées, comportement historique sur entrées valides |
| [japan-architecture-ar/live/core/telemetry.mjs](https://github.com/goldaj/japan-architecture-ar/blob/72911a6d2646eb41f3e2df930d75a27d25d3b638/live/core/telemetry.mjs) | `9f855dede0ebbad80d50f654731dd7734ce9647f` | Module existant conservé, sans connexions ou exploitation du navigateur |

Licence Japan Architecture AR : [MIT d'origine](LICENSE-japan-architecture-ar) (copyright conservé). Jade et AR Pet n'ont pas de LICENSE racine détectée ; réemploi interne autorisé par le propriétaire dans Agent Toolkit privé, sans présumer une licence de redistribution. Les dépendances de SDK et les ressources tierces ne sont pas importées.

Parité : 5 frames floor, 10 expositions room (comparaison byte à byte), 3 estimations patch + résumé et télémétrie, 5 retards, 3 recouvrements et 3 calculs optiques. Source historique et cible testées uniquement sur fixtures neutres. Les assertions fonctionnelles de la trajectoire AR Jade (erreur max/finale m, contact pieds px) restent dans le test ArPresenceReplay ; la dynamique réelle et la fusion de capteurs restent non validées. Aucun projet source modifié.
