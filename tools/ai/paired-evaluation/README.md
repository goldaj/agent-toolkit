# Évaluation appariée de réponses exactes

> **Mise à jour de licence — 27 décembre 2026.** Les restrictions historiques ci-dessous décrivent l’autorisation initiale d’extraction. Le propriétaire a depuis autorisé la publication sous MIT des composants dont il détient les droits, inclus dans Agent Toolkit. Les droits de tiers et des dépôts sources non distribués restent inchangés. Voir la [politique de licences](../../../docs/LICENSING.md).

Adaptation de l'évaluateur historique de Prompt Engineering Lab, sans corpus ni modèle. Python 3.11+ (bibliothèque standard, tests également compatibles avec 3.10). Entrées locales autorisées, pseudonymisées : ne jamais transférer de conversations, prompts privés, identifiants réels ou réponses sensibles dans le toolkit.

## Contrat et utilisation

Le fichier `cases.json` est une liste de cas : `id`, `task_id`, `variant` sont des chaînes non vides et chaque couple tâche/variante est unique. Une référence exacte (chaîne) par tâche dans `answers.json`. Chaque tâche doit déclarer exactement le même ensemble de variantes. Le séparateur " vs " est réservé et interdit dans leurs noms. Un manifeste incomplet rendrait certaines tâches impossibles à terminer et est rejeté. Les sorties partielles restent admises.

Exemple neutre :

```json
[
  {"id":"a","task_id":"addition","variant":"forme-1"},
  {"id":"b","task_id":"addition","variant":"forme-2"}
]
```

`answers.json` : `{"addition":"7"}` ; deux lignes dans `run.jsonl` :

```jsonl
{"run_id":"essai","model":"fixture","synthetic":true,"case_id":"a","output":"7"}
{"run_id":"essai","model":"fixture","synthetic":true,"case_id":"b","output":"0"}
```

Depuis la racine d'Agent Toolkit :

```sh
python tools/ai/paired-evaluation/paired_evaluate.py run.jsonl --cases cases.json --answers answers.json
python -B -m unittest discover -s tools/ai/paired-evaluation/tests -p 'test_*.py' -v
```

Le noyau `evaluate(rows, cases, answers)` prend un dictionnaire de cas indexés par ID, comme l'original. Les résultats sont séparés par run, modèle et indicateur synthétique. Le score compare `output.strip() == réponse exacte` (sans changement de casse ni normalisation sémantique). La tâche compte seulement si toutes les variantes sont observées dans le groupe :

- `complete` / `missing` : tâches complètes/incomplètes ; taux de complétude à interpréter avant les scores ;
- `accuracy` : proportion correcte par variante sur les seules tâches complètes ;
- `spread` : écart max/min des proportions correctes ;
- `discordance` : fraction des tâches pour lesquelles les variantes diffèrent en correction ;
- `all_correct` : fraction entièrement correcte ;
- `pairs` : nombres de tâches correctes exclusivement selon l'une des deux variantes comparées.

Aucune tâche complète : proportions à `null`, pas zéro. Un fichier de runs vide donne `[]`. Doublon, schéma invalide ou case inconnue : entrée rejetée, code 2 au CLI. Aucune classification de modèle ou de risque, aucune évaluation sémantique, aucun oracle, appel modèle ou API. Les résultats synthétiques ne sont pas des preuves empiriques. Les métriques sont descriptives, pas des tests statistiques ni des preuves de gain ; pré-enregistrer l'ensemble des cas et gérer le biais de sélection lié aux cas incomplets.

## Provenance

[Prompt Engineering Lab, tools/evaluate.py](https://github.com/goldaj/prompt-engineering-lab/blob/b200b1a994ec183aea024cd6df666e7045a67377/tools/evaluate.py), blob `14fa007816d084b975ef290345a95978c3b7531a`. Noyau de calcul conservé ; choix explicite des fichiers au lieu d'un protocole PE02/PE03 codé en dur, et validation d'entrées renforcée. Les corpus, protocoles et expérimentations PE02/PE03 restent dans leur dépôt, sans copie. Pas de licence racine détectée ; réemploi interne autorisé par le propriétaire dans son référentiel privé, pas d'autorisation de redistribution déduite.

Les tests vérifient les formules existantes, cas incomplets et erreurs, et le script `tests/compare_source.py` compare les sorties à la fonction d'origine sur 6 fixtures synthétiques après contrôle du blob. Pour cette parité, fournir en argument un exemplaire local exact de ce seul fichier source épinglé (obtenu via accès autorisé). Utiliser les octets Git originaux sans conversion LF/CRLF. Depuis la racine du toolkit, lancer `python -B tools/ai/paired-evaluation/tests/compare_source.py CHEMIN_EVALUATE_PY`. La vérification du blob et les six comparaisons restent actives sous `python -O`. Aucun besoin de données métier ou d'invocation de modèles.
