---
name: live2d-runtime-tooling
description: "Orienter la création et la comparaison de coiffures animées et de gestes articulés ou réutiliser les outils locaux d'export motion3 et de contrôle structurel d'un modèle Live2D, à partir de clés et fichiers autorisés."
---
# Export et contrôle de livraison Live2D

## Coiffures et accessoires

Utiliser [live2d-hair](https://github.com/goldaj/vtube-physics-lab/blob/f7e55ea8e93f312e7fdc0f799d2a8adc3617e78c/skills/live2d-hair/SKILL.md) et le [guide du Lab](https://github.com/goldaj/vtube-physics-lab/blob/f7e55ea8e93f312e7fdc0f799d2a8adc3617e78c/tools/wardrobe/hair/README.md). Le fournisseur maintient le compilateur, les deux lecteurs et l’atelier HTML. Le consommateur choisit ses dessins et contrôle la rotation à pose identique dans son application.

Depuis le Lab, lancer `python tools/wardrobe/hair_lab.py demo --out "$OUT" --trace`. Depuis Agent Toolkit, lancer `node skills/animation-quality-testing/scripts/inspect.mjs "$OUT/strand-trace.json" --strands`. Vérifier les racines puis comparer les pointes après soustraction du déplacement du parent. Pour le rendu réel, garder le HTML texturé et les traces du personnage hors Git et tester les raccords, les changements de coupe et les yeux ouverts aux deux angles extrêmes.

## Gestuelle, bras et manches

Pour un geste de corps, utiliser le fournisseur autonome [VTube Physics Lab](https://github.com/goldaj/vtube-physics-lab/blob/f7e55ea8e93f312e7fdc0f799d2a8adc3617e78c/skills/live2d-gesture/SKILL.md) à la révision du catalogue. Depuis sa racine, produire une démo anonyme, puis une trajectoire en pixels.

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
