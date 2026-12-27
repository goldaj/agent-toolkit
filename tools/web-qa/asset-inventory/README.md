# Inventaire des doublons d'assets locaux

> **Mise à jour de licence — 27 décembre 2026.** Les restrictions historiques ci-dessous décrivent l’autorisation initiale d’extraction. Le propriétaire a depuis autorisé la publication sous MIT des composants dont il détient les droits, inclus dans Agent Toolkit. Les droits de tiers et des dépôts sources non distribués restent inchangés. Voir la [politique de licences](../../../docs/LICENSING.md).

Noyau extrait du script d'inventaire artistique et web de Jade. Python 3.11+, bibliothèque standard. Exclusivement en lecture seule sur des répertoires d'assets explicitement choisis dans le projet local.

```sh
python tools/web-qa/asset-inventory/asset_inventory.py --root /chemin/projet --source public/assets --source media --ext .png --ext .webp
```

- `--root` : répertoire racine local. `--source` répétable : sous-répertoire relatif explicite, existant, non chevauchant, sans symlink ni parent '..'.
- Extensions historiques par défaut : CMO3, MOC3, KRA, PSD, PNG, WEBP, JPG, JPEG, JSON, SVG, CLIP, ASEPRITE ; `--ext` répété remplace ce jeu. Ne sélectionner que les répertoires d'assets autorisés ; pas de dossiers personnels, fichiers de configuration ou répertoires de sauvegarde.
- SHA-256 et taille déterminent les groupes exactement identiques selon la méthode source. `--max-hash-bytes` (défaut 250 000 000) limite par fichier la taille à hacher ; les fichiers plus grands restent comptés pour les noms communs, pas comme doublons binaires. Le script ne lit pas les liens symboliques et ignore les dossiers .git, .venv, __pycache__ et node_modules.
- Les groupes de noms sont rapprochés par stem insensible à la casse. `audit(root, sources, extensions=..., max_hash_bytes=...)` retourne les mêmes clés historiques `files`, `exact`, `similar_names`. Le rendu Markdown limite la section noms communs à 100 groupes ; toute décision reste humaine. Aucun fichier supprimé, déplacé ou modifié.
- Un fichier non lisible est ignoré comme dans la source. Un doublon peut avoir une fonction importante ; similitude de nom ne prouve rien sur le contenu. Aucun contrôle de référence dynamique ni analyse sémantique ou apparence d'image. Ne pas traiter la sortie comme une liste de suppression ou un audit exhaustif. Répertoires ordinaires de confiance uniquement ; pas de protection contre modifications concurrentes du système de fichiers.

## Provenance

[Script source Jade](https://github.com/goldaj/jade-vtuber/blob/37350073a1a786cb55c83d3b510af178ea65eda7/tools/jade_art_asset_audit.py), blob `c37c67685a2e2620ea203ee9797c36459d0d4403`. Généralisation des racines, extensions et limite de hachage ; validations des racines et exclusion des liens symboliques avec parcours local sans suivi de liens, comportement des groupes et rendu issus de la source. Aucun asset réel, référence métier ou mécanisme de déploiement copié. Pas de licence racine détectée à cette révision ; réemploi dans le toolkit du propriétaire uniquement, aucune autorisation de redistribution présumée.

```sh
python -m unittest discover -s tools/web-qa/asset-inventory/tests -p 'test_*.py' -v
python tools/web-qa/asset-inventory/tests/compare_source.py /chemin/source/jade_art_asset_audit.py
```

Comparaison des sorties exactes sur trois états synthétiques d'un répertoire, sans scanner le véritable projet. Vérifier le blob de la source avant la comparaison. Les fichiers d'assets ou leur inventaire de production restent locaux.
