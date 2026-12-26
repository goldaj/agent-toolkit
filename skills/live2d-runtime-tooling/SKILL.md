---
name: live2d-runtime-tooling
description: "Orienter la création et la comparaison de gestes articulés ou réutiliser les outils locaux d'export motion3 et de contrôle structurel d'un modèle Live2D, à partir de clés et fichiers autorisés."
---
# Export et contrôle de livraison Live2D

## Gestuelle, bras et manches

Pour un geste de corps, utiliser le fournisseur autonome [VTube Physics Lab](https://github.com/goldaj/vtube-physics-lab/blob/cfa0b4cf6e753e72d17584ce3836f43fb82e6b53/skills/live2d-gesture/SKILL.md) à la révision du catalogue. Depuis sa racine, produire une démo anonyme, puis une trajectoire en pixels.

```sh
python tools/wardrobe/gesture_lab.py demo --articulated -o "$WORK/demo"
python tools/wardrobe/gesture_lab.py trace --bundle "$WORK/demo/bundle.json" --clip lift --step 20 -o "$WORK/bras.json"
```

Ouvrir `studio.html` et comparer les interpolations. Pour comparer deux paquets aux mêmes instants, transmettre leurs traces à [animation-quality-testing](../animation-quality-testing/SKILL.md) avec `--chain R.shoulder,R.elbow,R.wrist`. Le consommateur vérifie le contact de la main, la peau et chaque catégorie de manche aux mêmes instants dans son lecteur. Conserver les preuves privées hors Git. La démo autonome ne demande aucun modèle sous licence.

## Choisir les outils existants

Consulter [le guide des deux scripts généralisés](../../tools/graphics-animation/live2d/README.md) et le [catalogue](../../TOOLING.md) à la révision approuvée. Préserver les règles locales, les assets et les protections du projet ; ne pas lancer de livraison implicite. Ne pas recopier le code du Lab, qui reste fournisseur autonome.

1. Pour convertir des clés éditables en motion3, suivre le contrat du convertisseur et privilégier une destination neuve. Comparer les sorties en lecture seule avec `--check`, puis faire observer le rendu.
2. Pour vérifier le package modèle3, identifier le fichier explicite et renseigner le profil correspondant aux exigences métier. Vérifier les références et les erreurs JSON ; ne pas supposer que le contrôle valide un rendu ou toutes les propriétés natives.
3. Exécuter les tests synthétiques et consigner la version, les résultats, les limites et toute adaptation. Les améliorations génériques reviennent dans Agent Toolkit après tests. Les tests de parité du dossier d'outils ne requièrent pas d'assets réels.

Ne pas prétendre avoir exécuté un outil en l'absence de terminal ou d'un environnement autorisé. Les nouvelles idées non livrées restent dans le [backlog P1-A](../../docs/P1-A-LIVE2D-AUDIT.md).
