# Sources et parité

| Source figée | Blob | Fonction reprise |
|---|---|---|
| [AR Pet check-package.py](https://github.com/goldaj/arpet/blob/28cdce01f837a0b5ef5c11ad6e0e07ed6ab05e27/tools/check-package.py) | `10065e2d4d71727493720d3427a9a9924a19ea8f` | metadata, lecture badging/signature, contrôles zipalign, ZIP, inventaire et update (même signataire/code croissant) |
| [Jade check_delivery.py](https://github.com/goldaj/jade-vtuber/blob/37350073a1a786cb55c83d3b510af178ea65eda7/android/jade/check_delivery.py) | `6f6dccd87157d9bff70954c4b9d371452bc08250` | Comparaison SHA-256 du contenu incorporé avec les références ; seul le contrôle statique générique est repris, pas le gateway ni la recette de livraison |
| [Luciole de poche tools/qa.py](https://github.com/goldaj/luciole-de-poche/blob/1be8b649570548ed0f2882e9c7f7936c0a69c55b/tools/qa.py) | `2ef597f00320322b4a46f9b33db0f843cf2c57bb` | check_javascript, check_android_release_config, check_web_shell (ordre et zoom), check_asset_references (SVG/OGG) ; règles métier et tests d'exécution non repris |
| [Mini LLM Local check_mobile_js_syntax.py](https://github.com/goldaj/mini-llm-local/blob/c413697e95ffb0f8c19b328c7cbc48b7feb1d958/tests/check_mobile_js_syntax.py) | `4b9f1f09d881cd43467708f2eb56e347daed33f0` | Extraction AST de constantes et syntaxe Node ; chemins/variables paramétrés |

Adaptations : entrées explicites, profiles JSON, assertions structurées, vérifications des chemins et échecs propres, fixtures neutres. La révision Jade main et develop était identique au moment de la lecture ; aucune modification de sa production. Les dépôts sources et leurs variantes spécifiques restent intacts. Le code est celui du propriétaire avec généralisation autorisée ; pas de transfert de média, configurations privées ou licences tierces.

La [procédure locale](../../../docs/CI-AUTONOMY.md) compare trois valeurs metadata d'AR Pet en isolant uniquement la fonction source inspectée avec sorties simulées et vérifie son blob ; l'analyse de syntaxe Node et les contrôles ZIP/digest utilisent des fixtures réelles. Les autres contrôles sont des extractions ciblées dont les contrats sont testés par cas positifs/négatifs ; pas de comparaison exhaustive de toutes les sorties des scripts métier. Tests des SDK réels, UI et appareils à faire lors de l'adoption.
