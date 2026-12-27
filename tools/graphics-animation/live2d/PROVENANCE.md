# Provenance — extraction interne du 23 décembre 2026

> **Mise à jour de licence — 27 décembre 2026.** Les restrictions historiques ci-dessous décrivent l’autorisation initiale d’extraction. Le propriétaire a depuis autorisé la publication sous MIT des composants dont il détient les droits, inclus dans Agent Toolkit. Les droits de tiers et des dépôts sources non distribués restent inchangés. Voir la [politique de licences](../../../docs/LICENSING.md).

Autorisation du propriétaire : généraliser l'existant vers le dépôt privé Agent Toolkit, en préservant les projets sources. Source épinglée Jade : [37350073a1a786cb55c83d3b510af178ea65eda7](https://github.com/goldaj/jade-vtuber/tree/37350073a1a786cb55c83d3b510af178ea65eda7).

| Outil central | Source exacte | Blob Git | Modification |
|---|---|---|---|
| motion.py | jade-modeling/tools/export_r21_intent_motions.py | 3a18c6a4b69734f4ac697fc65ff1547f22bf30fa | Noyau de conversion conservé ; nom et message génériques ; rapport et protection des destinations |
| package_audit.py | jade-modeling/tools/validate_jade_vts_package.py | 493986b97680f4f938c245188dc02a7b9262b9d9 | Contrôles existants adaptés à un modèle/profil explicite, sans identifiants Jade codés en dur ; protection des références locales |

Aucun dossier d'assets, logiciel propriétaire, bibliothèque externe, données privées ni fichiers de modèles n'ont été transférés. Jade ne présente pas de licence générale explicite et son document de provenance ne démontre pas tous les droits historiques. Cette extraction est maintenue uniquement dans le référentiel privé sur instruction du propriétaire ; elle n'accorde aucun droit de redistribution ni nouvelle licence. Une publication publique ou commerciale nécessite de vérifier les droits de chacun des composants. Les cinq bundles déjà portables, notamment les fichiers MIT du Lab, demeurent inchangés.

Le contrôle croisé utilise les deux scripts sources de référence, avec fixtures neutres. Les différences intentionnelles sont les contrats d'entrée/sortie, le profil générique et l'écriture explicite. Aucun résultat de rendu natif ou scientifique n'est revendiqué.
