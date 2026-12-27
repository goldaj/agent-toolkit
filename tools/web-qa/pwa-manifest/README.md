# Contrat statique du manifeste PWA et dimension PNG

> **Mise à jour de licence — 27 décembre 2026.** Les restrictions historiques ci-dessous décrivent l’autorisation initiale d’extraction. Le propriétaire a depuis autorisé la publication sous MIT des composants dont il détient les droits, inclus dans Agent Toolkit. Les droits de tiers et des dépôts sources non distribués restent inchangés. Voir la [politique de licences](../../../docs/LICENSING.md).

Contrôles existants dans le test UI botanique de Jade, sans serveur, navigateur, exécution de worker, réseau ou session. Python 3.11+, bibliothèque standard.

```sh
python tools/web-qa/pwa-manifest/pwa_manifest.py /chemin/manifest.webmanifest --theme-color '#126b88' --background-color '#ffffff' --icon '/icon.svg' any --icon '/icon-192.png' -
```

Les valeurs sont les attentes du projet : au moins une est requise en CLI. Comparaison des couleurs insensible à la casse ; déclarations iconiques littérales sur les champs src/sizes. `-` signifie qu'aucune valeur sizes n'est exigée. Aucune résolution des URI, récupération d'icône distante ou inspection d'une route.

Vérifier séparément la dimension des fichiers PNG locaux explicitement choisis :

```python
import sys
sys.path.insert(0,"tools/web-qa/pwa-manifest")
from pwa_manifest import png_dimensions,check_png
print(png_dimensions("/chemin/icon.png"))
check_png("/chemin/icon.png",192,192)
```

Lire 33 octets pour la signature, le type et la taille IHDR et les dimensions positives. Ce contrôle structurel minimal ne valide ni le CRC, ni le contenu des pixels, ni le format complet, ni l'installabilité PWA. La déclaration d'une icône ne prouve pas qu'elle est effectivement servie ou qu'elle s'affiche correctement. Aucun contrôle de login, cache privé ou runtime. Utiliser uniquement des fichiers locaux autorisés.

## Provenance

[Source Jade](https://github.com/goldaj/jade-vtuber/blob/37350073a1a786cb55c83d3b510af178ea65eda7/tests/test_jade_botanical_ui.py), blob `88e8b7679737d6dcf4ecaae834f5c4cd6df6fbf8`, méthode `test_manifest_flower_palette_and_png_contract`. Couleurs, icon sources, tailles attendues deviennent des entrées explicites. Le contrôle PNG historique signature/dimensions a été renforcé par la présence d'un IHDR minimal et des dimensions valides, sans décodeur. Aucune configuration ou route de Jade ni ressources importées. Pas de licence racine détectée à cette révision : réemploi dans le toolkit du propriétaire, pas de redistribution présumée.

```sh
python -m unittest discover -s tools/web-qa/pwa-manifest/tests -p 'test_*.py' -v
python tools/web-qa/pwa-manifest/tests/compare_source.py /chemin/source/test_jade_botanical_ui.py
```

Six verdicts synthétiques concordants avec la méthode source isolée, sans importer Jade. Vérifier le blob de la source avant exécution. Le contrôle IHDR plus strict rejette volontairement certains en-têtes incomplets qui auraient pu passer l'ancien test.
