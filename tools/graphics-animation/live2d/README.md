# Extraction générique Live2D — deux outils existants

Ce lot ne fabrique pas une nouvelle gamme d'outils. Il rend portables deux scripts déjà utilisés dans le projet Jade, en retirant leurs conventions métier. VTube Physics Lab demeure autonome. Utiliser Python 3.11+ ; bibliothèque standard uniquement. Aucun SDK, avatar, API, appel réseau ni compte requis. Les binaires et images de travail ne sont pas inclus.

## 1. Export de mouvements existant

Le noyau `export_motion` et son format viennent de [export_r21_intent_motions.py](https://github.com/goldaj/jade-vtuber/blob/37350073a1a786cb55c83d3b510af178ea65eda7/jade-modeling/tools/export_r21_intent_motions.py). Il transforme une liste de mouvements éditables (durée, FPS, fondus, paramètres et clés) en fichiers motion3 v3. Les paramètres restent libres ; les clés doivent couvrir 0 → durée. Les interpolations LINEAR et BEZIER restreintes (poignées à un tiers de l'intervalle, valeurs relatives à la clé) sont prises en charge. Métadonnées, arrondis et format de sortie de la source sont conservés.

Depuis ce dossier, avec une destination neuve :

```sh
python motion.py examples/editable-motion.json out
python motion.py examples/editable-motion.json out --check
```

La commande retourne un rapport JSON et un code 0 en cas de succès, 1 si erreur. `--check` est une comparaison sémantique sans écriture. L'ancien script écrasait par défaut : ici le remplacement est explicite via `--overwrite`. Les fichiers préexistants, noms dupliqués et noms de sortie ambigus sont refusés avant écriture par défaut. Ne pas utiliser un dossier de production. Les références et les assets ne sont pas modifiés. Le rendu final doit toujours être observé dans le logiciel de livraison.

## 2. Validation de package existante

Le comportement est généralisé à partir de [validate_jade_vts_package.py](https://github.com/goldaj/jade-vtuber/blob/37350073a1a786cb55c83d3b510af178ea65eda7/jade-modeling/tools/validate_jade_vts_package.py). Fournir le chemin d'un modèle explicite et, lorsqu'elles s'appliquent, les exigences métier d'un profil JSON.

```sh
python package_audit.py /chemin/Avatar.model3.json
python package_audit.py /chemin/Avatar.model3.json --profile examples/package-profile.json
```

Le contrôle lit le modèle3, les références Moc et textures, les fichiers de physique, expressions, groupes et DisplayInfo/CDI. Les champs obligatoires propres à un modèle sont déclarés dans le profil, pas dans le code : `require_physics`, `require_expressions`, `require_display_info`, `required_groups`, `required_cdi_parameters`, `expected_names` (basenames Moc, Physics, DisplayInfo) et `fallback_display_info` (nom du CDI adjacent à vérifier si non référencé). Par défaut les composants optionnels ne sont pas imposés. Les chemins doivent rester dans le dossier du modèle ; les fichiers vides, pointeurs LFS non matérialisés, doublons et JSON illisibles sont signalés. Retour JSON et code 0/1.

Ce programme ne vérifie pas le contenu natif des fichiers Moc3 ou PNG, les mouvements, les hotkeys VTube Studio, leur rendu ou la recette Cubism ; il ne remplace ni le contrôle spécialisé du Lab ni une validation native. Le format du rapport a été généralisé ; une intégration consommateur devra mapper les champs et conserver les exigences locales. Le profil de l'exemple est synthétique et ne correspond pas à un modèle réel.

## Test et parité

```sh
python -m unittest discover -s tests -p "test_*.py" -v
```

Le script `tests/compare_source.py --jade-root CHEMIN` compare le noyau généralisé aux deux modules source vérifiés du SHA de référence, uniquement sur des données synthétiques. Il est optionnel pour une utilisation locale ; le workflow de validation réalise le contrôle croisé sur une récupération ciblée de ces seuls fichiers. Il n'exécute pas le projet Jade, ne charge pas de véritable modèle et ne lance pas de SDK. Consulter [la cartographie P1-A et les limites](../../../docs/P1-A-LIVE2D-AUDIT.md).

Les fichiers et le droit d'usage interne sont documentés dans [PROVENANCE.md](PROVENANCE.md). Ne pas redistribuer sans vérifier les droits applicables.
