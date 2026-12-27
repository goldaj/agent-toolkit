# Autonomie de la CI et vérifications de provenance

Depuis le 26 décembre 2026, la CI d’Agent Toolkit utilise uniquement son propre dépôt comme source de projet. Aucun jeton inter-dépôts. Les actions standard, les interpréteurs et les dépendances Python et npm documentées restent nécessaires. Le terme autonome concerne les projets, sans garantie de fonctionnement hors ligne de GitHub Actions.

| Fichiers modifiés | Contrôles attendus sur PR et push main/develop |
|---|---|
| Catalogue seul | Toolkit contracts (métadonnées des capacités et des skills, cohérence du fournisseur, isolation) |
| Guide du fournisseur littéraire ou skill narrative-review | Toolkit contracts et Literary provider reference, vérifications locales |
| Noyau ou tests d’un outil | Toolkit contracts et contrôles synthétiques du domaine concerné |
| Scripts ou interface d’un des cinq bundles portables | Toolkit contracts et Portable skills |
| Workflow | Toolkit contracts et workflow modifié |

Le catalogue contient des références de provenance. Elles n’autorisent ni lecture distante, ni exécution. Le fournisseur littéraire teste ses propres sources dans son dépôt. Le contrat local vérifie que les sept entrées externes renvoient à la même révision que le guide. Les audits datés décrivent la CI historique. Les résultats actuels de la CI centrale attestent exclusivement les tests et métadonnées locaux.

## Vérification depuis un clone seul

```powershell
python -m pip install -r requirements-skills.txt
python -B scripts/validate-tool-catalog.py
python -B scripts/check-media-skills.py --catalog-only
python -B scripts/check-ci-isolation.py
python -B scripts/check-publication.py
python -B scripts/test-publication-check.py
```

Le dernier contrôle vérifie les sélecteurs simples push et pull_request, les actions employées, les paramètres de checkout, les commandes de récupération courantes et les appels directs aux comparateurs. Il ne prouve pas l’absence de tout accès réseau indirect. Relire le code invoqué lors de la revue. Aucun test de domaine ne doit surveiller tout le catalogue. Ajouter ou modifier une règle de routage avec un test correspondant.

## Rejouer une parité de source séparément

Procédure locale facultative réservée aux sources explicitement autorisées et déjà disponibles. Ne rien télécharger automatiquement. Choisir uniquement la commande utile et ses entrées. Les comparateurs peuvent exécuter des fragments historiques, utiliser des sources de confiance et les dépendances des guides de domaine. Les exclusions du propriétaire priment toujours. Pour Jade, le [profil du consommateur](https://github.com/goldaj/jade-vtuber/blob/133cddbb696646c8cd3aaf13304c944bbf135361/PROJECT_TOOLKIT.md) permet de vérifier ses sept contrôles locaux sans préparer les autres projets cités dans les comparaisons historiques. Les deux CI fonctionnent sans accès réciproque. Les vérifications privées P3 restent documentées chez le consommateur.

Les tableaux ci-dessous préservent les 31 témoins et les 17 commandes autrefois répartis entre les workflows de la [révision historique](https://github.com/goldaj/agent-toolkit/tree/1131991451fb2603fd05c3cf8e6dcc05804b7ed2/.github/workflows). Préparer les seuls blobs nécessaires sous une racine temporaire neuve hors dépôt, en respectant les sous-dossiers de la colonne destination. Vérifier l’empreinte sur les octets Git, sans normalisation des fins de ligne. Exemple de copie locale d’un seul témoin avec le protocole réseau désactivé.

```python
import os
from pathlib import Path
import subprocess

def prepare(clone, commit, file, expected, destination):
    env = {**os.environ, "GIT_ALLOW_PROTOCOL": "", "GIT_NO_LAZY_FETCH": "1"}
    git = ["git", "--no-replace-objects", "-C", str(clone)]
    raw = subprocess.check_output(git + ["cat-file", "blob", commit + ":" + file], env=env)
    if subprocess.check_output(git + ["hash-object", "--stdin"], input=raw, env=env).decode().strip() != expected:
        raise ValueError("Unexpected source")
    target = Path(destination) / file
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("xb") as out:
        out.write(raw)
```

Lancer les commandes depuis la racine du toolkit en remplaçant chaque argument de source commençant par un point par son chemin absolu sous cette racine temporaire. Aucun témoin ni rapport à committer. Une indisponibilité de la source empêche de conclure à la parité, sans empêcher les tests synthétiques du toolkit.

### ai-evaluation-extraction

| Dépôt et révision | Destination | Fichier relatif | Blob Git |
|---|---|---|---|
| goldaj/jade-vtuber `37350073a1a786cb55c83d3b510af178ea65eda7` | `.p2c-source/jade` | `src/jade_runtime/turn_metrics.py` | `b1599230be1e00c38e9d74229be2801a984a4eea` |
| goldaj/jade-vtuber `37350073a1a786cb55c83d3b510af178ea65eda7` | `.p2c-source/jade` | `tools/jade_context_benchmark.py` | `c0bccf0690aac96aef525b92eb68ade505680482` |
| goldaj/prompt-engineering-lab `b200b1a994ec183aea024cd6df666e7045a67377` | `.p2c-source/prompt` | `tools/evaluate.py` | `14fa007816d084b975ef290345a95978c3b7531a` |
| goldaj/inference-optimisation-lab `73d7c2d9c0533637f5c0c270a68d12393bf28694` | `.p2c-source/inference` | `lab/scripts/verify_run.py` | `df8e5dc49a0ae17d40262762de863f0ed8d222e4` |
| goldaj/inference-optimisation-lab `73d7c2d9c0533637f5c0c270a68d12393bf28694` | `.p2c-source/inference` | `lab/scripts/audit_experiment.py` | `37c4bb7942d2b5ccd304172897bd9dd91694bbf6` |
| goldaj/tuto-mini-llm-from-scratch `9681e96cc4329a78a41a4d52b982d8ec1630bb4f` | `.p2c-source/tutorial` | `mini_llm/corpus.py` | `39ab65d2b1c102f180b8fd6512030c3319ffb020` |
| goldaj/tuto-mini-llm-from-scratch `9681e96cc4329a78a41a4d52b982d8ec1630bb4f` | `.p2c-source/tutorial` | `mini_llm/evaluation.py` | `7d6ff56659a3c69c8ada40f769cea576d5952ebf` |
| goldaj/tuto-mini-llm-from-scratch `9681e96cc4329a78a41a4d52b982d8ec1630bb4f` | `.p2c-source/tutorial` | `pretrained_llm/assessment.py` | `b7b5e9c1ecc5536ea5d19b95df8a5e8acbb3a0ac` |
| goldaj/trame-chartist-research `7be7eb18b2fa09dc27b5c53e66841c8c040f215a` | `.p2c-source/trame` | `research/benchmark_synthetic/bootstrap.py` | `a3c803eab60d09cfc7f8112cbdb10f23dce49203` |
| goldaj/trame-chartist-research `7be7eb18b2fa09dc27b5c53e66841c8c040f215a` | `.p2c-source/trame` | `research/p1b0_numerics/calibration.py` | `80257c4317abac950556e1b5c08ee916a74adffe` |
| goldaj/trame-chartist-research `7be7eb18b2fa09dc27b5c53e66841c8c040f215a` | `.p2c-source/trame` | `research/p1b0_numerics/rollout.py` | `a6a239b427385f964b803422b571b43e09e95548` |
| goldaj/arpet `28cdce01f837a0b5ef5c11ad6e0e07ed6ab05e27` | `.p2c-source/arpet` | `tools/train-forecast.py` | `17a9e1a459e17606998705b56dc9a5e2993ea8e9` |

```sh
python -B tools/ai/forecast-evaluation/tests/compare_source.py .p2c-source
python -B tools/ai/turn-measurement/tests/compare_source.py .p2c-source/jade/src/jade_runtime/turn_metrics.py
python -B tools/ai/retrieval-evaluation/tests/compare_source.py .p2c-source/jade/tools/jade_context_benchmark.py
python -B tools/ai/paired-evaluation/tests/compare_source.py .p2c-source/prompt/tools/evaluate.py
python -B tools/ai/inference-evidence/tests/compare_source.py .p2c-source/inference/lab/scripts/verify_run.py .p2c-source/inference/lab/scripts/audit_experiment.py
python -B tools/ai/human-review/tests/compare_source.py .p2c-source/tutorial
python -B tools/ai/corpus-audit/tests/compare_source.py .p2c-source/tutorial
```

### ar-simulation-extraction

| Dépôt et révision | Destination | Fichier relatif | Blob Git |
|---|---|---|---|
| goldaj/jade-vtuber `37350073a1a786cb55c83d3b510af178ea65eda7` | `.p2b-source/jade` | `tests/fixtures/ar-lite-camera.js` | `2295f9da9e148c5ca6cdd805ebfec45a9eded861` |
| goldaj/jade-vtuber `37350073a1a786cb55c83d3b510af178ea65eda7` | `.p2b-source/jade` | `tests/fixtures/ar-lite-room.js` | `b0910d61401249223400afbbb2d4b6a0a64f0008` |
| goldaj/arpet `28cdce01f837a0b5ef5c11ad6e0e07ed6ab05e27` | `.p2b-source/arpet` | `tools/check-delay.py` | `f9dc29b9bcc89db39d18d02535cc6610834b46c3` |
| goldaj/arpet `28cdce01f837a0b5ef5c11ad6e0e07ed6ab05e27` | `.p2b-source/arpet` | `tools/check-motion.py` | `43a161c1736eba12f557086f64ffedc099f570a5` |
| goldaj/japan-architecture-ar `72911a6d2646eb41f3e2df930d75a27d25d3b638` | `.p2b-source/japan` | `archive/experiments/tracking-2d/web/tracking.js` | `0b5f42227c3b7cea6a2bc3a53befba417dc515db` |
| goldaj/japan-architecture-ar `72911a6d2646eb41f3e2df930d75a27d25d3b638` | `.p2b-source/japan` | `live/core/telemetry.mjs` | `9f855dede0ebbad80d50f654731dd7734ce9647f` |
| goldaj/recherche-anciens-brevets `f5f6f1ee535fafbd25eeef9e27385addcf331c99` | `.p2b-source/retro` | `tools/check_results.py` | `2cfb931569b19d766a2d9e5c6d7ce8df3e12199b` |

```sh
node tools/data-measurement/ar/tests/compare-source.cjs .p2b-source
python tools/data-measurement/ar/tests/compare_source.py .p2b-source
```

### game-balancing-extraction

| Dépôt et révision | Destination | Fichier relatif | Blob Git |
|---|---|---|---|
| goldaj/moonrail-narrative-deckbuilder `8973c9df0b96973d19445eac2bf7fecf46050c27` | `.source-moonrail` | `tools/balance_ritual.py` | `bc014b40180b44179b227344b62e4d03b0f77c98` |
| goldaj/chess-roguelite `ca0bdf3f432a42c5b9178f7be59975611203e597` | `.source-chess` | `tools/campaign_balance.py` | `d3682def7621433e8f822db988bfc32443d4c99c` |
| goldaj/roguelite-bestiary-deckbuilder `86f82726752b0d81ebbcf4b4546e884e201a2603` | `.source-bestiary` | `core/balance.py` | `76b5423c0658b747f614b2726b3ecd8bb85038d5` |
| goldaj/game-prototypes `d75504e47953871ae1871d6ec227d524d8719977` | `.source-prototypes` | `idle-clicker/idle_economy.py` | `5ab4e0a6f63faa632065ab067337d6829e26aeb1` |

```sh
python tools/game-development/balancing/tests/compare_source.py --moonrail-root .source-moonrail --chess-root .source-chess --bestiary-root .source-bestiary --prototypes-root .source-prototypes
```

### live2d-extraction

| Dépôt et révision | Destination | Fichier relatif | Blob Git |
|---|---|---|---|
| goldaj/jade-vtuber `37350073a1a786cb55c83d3b510af178ea65eda7` | `.source-jade` | `jade-modeling/tools/export_r21_intent_motions.py` | `3a18c6a4b69734f4ac697fc65ff1547f22bf30fa` |
| goldaj/jade-vtuber `37350073a1a786cb55c83d3b510af178ea65eda7` | `.source-jade` | `jade-modeling/tools/validate_jade_vts_package.py` | `493986b97680f4f938c245188dc02a7b9262b9d9` |

```sh
python tools/graphics-animation/live2d/tests/compare_source.py --jade-root .source-jade
```

### mobile-qa-extraction

| Dépôt et révision | Destination | Fichier relatif | Blob Git |
|---|---|---|---|
| goldaj/arpet `28cdce01f837a0b5ef5c11ad6e0e07ed6ab05e27` | `.source-arpet` | `tools/check-package.py` | `10065e2d4d71727493720d3427a9a9924a19ea8f` |

```sh
python tools/mobile-qa/android/tests/compare_source.py .source-arpet/tools/check-package.py
```

### web-qa-extraction

| Dépôt et révision | Destination | Fichier relatif | Blob Git |
|---|---|---|---|
| goldaj/twitch-streamer-dashboard `776c0b1d24aab0f6faf57c88bbbc3755c0eaf488` | `.p3-source/twitch` | `tests/module-layout.test.cjs` | `5f4934f4e707e1df753e159571c7f88909ca0d0d` |
| goldaj/moonrail-narrative-deckbuilder `8973c9df0b96973d19445eac2bf7fecf46050c27` | `.p3-source/moonrail` | `tools/combat_fit_smoke.cjs` | `b0abc4546d2c6fc101b473b306c76ec32a88c9e6` |
| goldaj/fishinggame `8b2b3a991bbd9315f673ecd191402c6e84910fed` | `.p3-source/fishinggame` | `tests/card-art-manifest.test.js` | `486d31cbf887af8323773559bbacd6f7072b9289` |
| goldaj/jade-vtuber `37350073a1a786cb55c83d3b510af178ea65eda7` | `.p3-source/jade` | `tools/jade_art_asset_audit.py` | `c37c67685a2e2620ea203ee9797c36459d0d4403` |
| goldaj/jade-vtuber `37350073a1a786cb55c83d3b510af178ea65eda7` | `.p3-source/jade` | `tests/test_jade_botanical_ui.py` | `88e8b7679737d6dcf4ecaae834f5c4cd6df6fbf8` |

```sh
node tools/web-qa/static-page-contract/tests/compare_source.mjs .p3-source/twitch/tests/module-layout.test.cjs
node tools/web-qa/layout-snapshot/tests/compare_source.cjs .p3-source/moonrail
node tools/web-qa/asset-manifest/tests/compare_source.cjs .p3-source/fishinggame
python -B tools/web-qa/asset-inventory/tests/compare_source.py .p3-source/jade/tools/jade_art_asset_audit.py
python -B tools/web-qa/pwa-manifest/tests/compare_source.py .p3-source/jade/tests/test_jade_botanical_ui.py
```

## Vérification du 26 décembre 2026

[Correction nº 5](https://github.com/goldaj/agent-toolkit/pull/5). Les dix workflows ont réussi sur la PR et sur develop. Vérification distincte à partir de `git archive` de `023ddf2` sans .git, avec un environnement Python 3.11.1 neuf et Node 24.22.3. Dépendances publiques installées avant les tests. Protocoles Git désactivés et variables de chemins des toolkits absentes durant les tests. Les 50 tests portables et les trois contrôles d’isolation passent. Parmi les tests des outils, 117 Python et 43 Node réussissent. Quatre essais de liens symboliques sont ignorés sous Windows faute de prise en charge locale. Les workflows correspondants sous Linux sont verts. L’empreinte du moteur de récit correspond à la référence. Aucun sous-module, paquet Git lié à un dépôt de projet ou récupération automatique de projet trouvé.

Les dix workflows ont également réussi sur main après la correction. Deux changements ultérieurs ont permis de vérifier la sélection sur PR, develop et main.

| Changement | Seuls workflows observés sur les trois étapes, liens sur main |
|---|---|
| [Sept références et guide littéraire, nº 6](https://github.com/goldaj/agent-toolkit/pull/6) | [Toolkit contracts](https://github.com/goldaj/agent-toolkit/actions/runs/51978903660) et [Literary provider reference](https://github.com/goldaj/agent-toolkit/actions/runs/51978903581) |
| [Lecture des scripts intégrés, nº 7](https://github.com/goldaj/agent-toolkit/pull/7) | [Toolkit contracts](https://github.com/goldaj/agent-toolkit/actions/runs/51980453810) et [Mobile QA extraction](https://github.com/goldaj/agent-toolkit/actions/runs/51980453794) |

Le contrôle d’isolation vérifie les étapes et les déclencheurs déclarés des workflows. Il ne constitue pas un pare-feu. Lors d’un changement de commande, examiner également les scripts appelés et leurs dépendances.
